"""Tests for the evidence scorer.

Fixtures are the team's own Delphi entries, whose manual 12-point scores
are on file — the scorer must reproduce them:
  * entry-40 (Central Park Dec 4 min temp, No): 1/2/2/2/2/2 = 11/12, pass
  * entry-37 (Rhine at Kaub >115 cm, No):   1/2/2/2/2/2 = 11/12, pass
  * official bad example (BENCHMARK.md): opinion only, no fact/source/
    calculation -> 0 on the veto criteria, fail.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from scorer import Evidence, score, threshold_margin  # noqa: E402


def entry_40() -> Evidence:
    return Evidence(
        market_id="0x1d93301a27f43e038363fba7b37cf24ba026450a",
        market_question="Will Central Park's minimum temperature on Dec 4, 2026 be 46F or higher?",
        direction="No",
        fact="NWS 7-day point forecast (generated 2026-12-02 10:19 UTC) puts the "
             "Thursday-night low at 43F, the most likely Dec 4 calendar-day minimum.",
        fact_date="2026-12-02",
        source_name="National Weather Service point forecast for Central Park",
        source_url="https://forecast.weather.gov/MapClick.php?lat=40.7915&lon=-73.9709",
        is_primary_source=True,
        is_fresh=True,
        is_widely_reported=True,  # public NWS product -> novelty 1, per manual score
        criteria_quote="Yes if the final NWS CLI for Central Park covering 4 December 2026 "
                       "reports a minimum temperature of 46F or higher.",
        margin_text="43F forecast vs 46F threshold = -3F",
        calculation="46F threshold - 37F normal minimum = 9F above normal required; "
                    "decisive forecast 43F - 46F = -3F margin.",
        has_csv_attachment=True,
        has_source_attachment=False,
        key_lines_in_note=True,
        single_claim=True,
        note_text="The NWS forecast puts the Thursday-night low at 43F, 3F below the 46F threshold.",
    )


def entry_37() -> Evidence:
    return Evidence(
        market_id="0x1caa8ede6a19d50c0984e0b6101ee1cf1be7035d",
        market_question="Will the Rhine water level at Kaub be above 115 cm at 12:00 UTC on Dec 3, 2026?",
        direction="No",
        fact="Pegelonline gauge at Kaub read 114 cm at 2026-12-02 10:15 UTC, "
             "down from 121 cm at 00:00 CET; exponential-decay model projects ~106 cm at settlement.",
        fact_date="2026-12-02",
        source_name="WSV Pegelonline REST API, station 1d26e504-7f9e-480a-b52c-5932be6549ab",
        source_url="https://pegelonline.wsv.de/webservices/rest-api/v2/stations/"
                   "1d26e504-7f9e-480a-b52c-5932be6549ab/W/measurements.json",
        is_primary_source=True,
        is_fresh=True,
        is_widely_reported=True,  # market's own data source -> novelty 1, per manual score
        criteria_quote="Yes only if the Pegelonline reading at Kaub is strictly above 115 cm "
                       "at 12:00 UTC on 3 December 2026.",
        margin_text="projected 106 cm vs 115 cm threshold = -9 cm",
        calculation="70 + 44*exp(-0.20*1.07) = ~106 cm; required average fall <= 0.9 cm/day "
                    "vs observed ~14.9 cm/day.",
        has_csv_attachment=True,
        has_source_attachment=False,
        key_lines_in_note=True,
        single_claim=True,
        note_text="The gauge reads 114 cm and the decay model projects about 106 cm at settlement.",
    )


def bad_example() -> Evidence:
    # Official bad example from BENCHMARK.md: opinion, no fact, no source.
    return Evidence(
        market_id="0x0000000000000000000000000000000000000000",
        market_question="Will November CPI print at or above 4.00%?",
        direction="Yes",
        fact="",
        fact_date="2026-12-02",
        source_name="",
        source_url="",
        is_primary_source=False,
        is_fresh=False,
        is_widely_reported=True,
        criteria_quote="",
        margin_text="",
        calculation="",
        key_lines_in_note=False,
        single_claim=True,
        note_text="Inflation has been high lately and analysts expect it to stay high, so Yes looks likely.",
    )


def test_entry_40_scores_11_and_passes():
    s = score(entry_40())
    assert s.scores == {"novelty": 1, "verifiability": 2, "criteria_link": 2,
                        "calculation": 2, "single_claim": 2, "clean": 2}, s
    assert s.total == 11 and s.passed and not s.veto_failed


def test_entry_37_scores_11_and_passes():
    s = score(entry_37())
    assert s.scores == {"novelty": 1, "verifiability": 2, "criteria_link": 2,
                        "calculation": 2, "single_claim": 2, "clean": 2}, s
    assert s.total == 11 and s.passed and not s.veto_failed


def test_bad_example_fails_on_vetoes():
    s = score(bad_example())
    assert s.total < 10 and not s.passed
    assert set(s.veto_failed) == {"novelty", "verifiability", "criteria_link"}


def test_threshold_margin():
    assert threshold_margin(43, 46) == {"decisive_value": 43, "threshold": 46,
                                        "margin": -3, "direction": "No"}
    assert threshold_margin(106, 115)["direction"] == "No"
    assert threshold_margin(48, 46)["direction"] == "Yes"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
    print("all scorer tests passed")
