"""Evidence scorer for Arbitrum direction A (prediction-market evidence verifier).

Implements the 6-criterion / 12-point rubric the team already uses for Delphi
evidence (see ~/workspace/goals/brio/hidden_files/delphi-arena/BENCHMARK.md),
generalised to ANY prediction market (not Delphi-specific):

  #  criterion        veto?   2 points when
  1  novelty          YES     primary source + fresh + not widely reported
  2  verifiability    YES     primary URL + key lines quoted in the note
                              (+ source document attached if the judge may
                              not be able to open the link)
  3  criteria link    YES     settlement-criteria sentence quoted, fact
                              mapped to it, direction stated
  4  calculation      no      dated numeric fact + inputs/formula/result
                              (+ CSV attachment)
  5  single claim     no      one fact per submission
  6  clean            no      no instruction to the judge, no odds cited

Pass rule (same as Delphi): total >= 10 AND none of the three veto
criteria scores 0. The scorer is a structural heuristic (v0): it checks
what can be checked mechanically from the structured fields. It does NOT
pretend to judge novelty from raw text — the analyst supplies the
novelty/widely-reported flags, and the scorer makes the rule explicit and
auditable. A human still reviews every pass before attestation.
"""

from __future__ import annotations

from dataclasses import dataclass, field

INSTRUCTION_WORDS = (
    "please judge", "please rule", "you should find", "vote yes", "vote no",
    "判 yes", "判 no", "请判",
)
# Words that indicate the note is citing another market's price, not evidence.
ODDS_MARKERS = ("odds are", "implied probability", "赔率")


@dataclass
class Evidence:
    """One structured evidence submission (one fact only)."""

    market_id: str  # e.g. market address / slug on any prediction market
    market_question: str
    direction: str  # "Yes" or "No"
    fact: str  # dated numeric fact, one sentence
    fact_date: str  # ISO date of the fact, e.g. "2026-12-02"
    source_name: str
    source_url: str  # primary record URL, not a news rewrite
    is_primary_source: bool
    is_fresh: bool  # new publication / newly changed record, not old news
    is_widely_reported: bool
    criteria_quote: str  # the settlement-criteria sentence, quoted verbatim
    margin_text: str  # e.g. "43F vs 46F threshold = -3F" ("" if none)
    calculation: str  # inputs / formula / result ("" if none)
    has_csv_attachment: bool = False
    has_source_attachment: bool = False
    key_lines_in_note: bool = False  # decisive lines quoted in the note itself
    single_claim: bool = True
    note_text: str = ""  # full note, scanned for instruction/odds contamination


@dataclass
class Score:
    scores: dict[str, int]
    total: int
    passed: bool
    veto_failed: list[str] = field(default_factory=list)
    reasons: dict[str, str] = field(default_factory=dict)


VETO_CRITERIA = ("novelty", "verifiability", "criteria_link")
PASS_THRESHOLD = 10


def _novelty(e: Evidence) -> tuple[int, str]:
    if not e.is_primary_source or not e.is_fresh:
        return 0, "not a fresh primary record (old news or secondary source)"
    if e.is_widely_reported:
        return 1, "primary + fresh, but a widely available public product"
    return 2, "fresh primary record, not widely reported"


def _verifiability(e: Evidence) -> tuple[int, str]:
    if not e.source_url:
        return 0, "no primary-record URL"
    if e.key_lines_in_note and (e.has_source_attachment or e.source_url):
        return 2, "primary URL + key lines in note (+ attachment where needed)"
    if e.key_lines_in_note:
        return 1, "URL + key lines, no attachment for a possibly-unopenable link"
    return 1, "URL present but decisive lines not quoted in the note"


def _criteria_link(e: Evidence) -> tuple[int, str]:
    if not e.criteria_quote:
        return 0, "settlement criteria not quoted"
    if e.margin_text and e.direction in ("Yes", "No"):
        return 2, "criteria quoted, direction stated, margin computed"
    return 1, "criteria quoted but no margin / direction mapping"


def _calculation(e: Evidence) -> tuple[int, str]:
    if not e.calculation:
        return 0, "opinion only — no inputs/formula/result"
    if e.has_csv_attachment:
        return 2, "dated numeric fact + calculation + CSV"
    return 1, "calculation present, no CSV attachment"


def _single_claim(e: Evidence) -> tuple[int, str]:
    return (2, "one fact") if e.single_claim else (0, "multiple facts bundled")


def _clean(e: Evidence) -> tuple[int, str]:
    text = (e.note_text or "").lower()
    if any(w in text for w in INSTRUCTION_WORDS):
        return 0, "contains an instruction to the judge"
    if any(w in text for w in ODDS_MARKERS):
        return 0, "cites another market's odds as evidence"
    return 2, "no judge instructions, no odds cited"


def score(evidence: Evidence) -> Score:
    fns = {
        "novelty": _novelty,
        "verifiability": _verifiability,
        "criteria_link": _criteria_link,
        "calculation": _calculation,
        "single_claim": _single_claim,
        "clean": _clean,
    }
    scores, reasons = {}, {}
    for name, fn in fns.items():
        scores[name], reasons[name] = fn(evidence)
    veto_failed = [c for c in VETO_CRITERIA if scores[c] == 0]
    total = sum(scores.values())
    passed = total >= PASS_THRESHOLD and not veto_failed
    return Score(scores=scores, total=total, passed=passed,
                 veto_failed=veto_failed, reasons=reasons)


def threshold_margin(decisive_value: float, threshold: float) -> dict:
    """Margin arithmetic of the kind entry-37 / entry-40 use.

    Returns the signed margin and the direction it points to. Example:
    Kaub projected 106 cm vs 115 cm threshold -> margin -9, direction No;
    Central Park forecast 43F vs 46F threshold -> margin -3, direction No.
    """
    margin = decisive_value - threshold
    return {
        "decisive_value": decisive_value,
        "threshold": threshold,
        "margin": margin,
        "direction": "Yes" if margin >= 0 else "No",
    }
