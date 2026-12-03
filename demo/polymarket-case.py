"""Non-Delphi demo case: a REAL Polymarket market, scored with scorer.py.

Market: Polymarket event 1493914 "Highest temperature in NYC on December 4?"
(slug highest-temperature-in-nyc-on-december-4-2026, live on 2026-12-03).
It resolves to the temperature range containing the highest temperature
reported at LaGuardia Airport (KLGA) on 4 Dec '26, from the hourly
temperature remark of routine METAR observations. Buckets include
"58-59°F" as a Yes/No market.

Evidence: NWS point forecast for KLGA (gridpoint OKX 37,46), generated
2026-12-03T10:10:51Z, puts the Friday 4 Dec daytime high at 59°F — inside
the 58-59°F bucket. Raw API responses are saved next to this file
(polymarket-event-1493914.json, nws-klga-forecast.json) and the forecast
periods as polymarket-klga-forecast.csv.

Run: python3 demo/polymarket-case.py  -> writes demo/polymarket-case-result.md
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scorer"))

from scorer import Evidence, score, threshold_margin  # noqa: E402

EVIDENCE = Evidence(
    market_id="polymarket/event/1493914/bucket/58-59F",
    market_question="Highest temperature in NYC on December 4? — bucket 58-59°F (Yes/No)",
    direction="Yes",
    fact="NWS point forecast for LaGuardia Airport (KLGA), generated 2026-12-03 "
         "10:10 UTC, puts the Friday 4 December daytime high at 59F, inside the "
         "market's 58-59F range.",
    fact_date="2026-12-03",
    source_name="National Weather Service point forecast for KLGA (gridpoint OKX 37,46)",
    source_url="https://api.weather.gov/gridpoints/OKX/37,46/forecast",
    is_primary_source=True,
    is_fresh=True,
    is_widely_reported=True,  # public NWS product -> novelty 1, same as entry-40
    criteria_quote="This market will resolve to the temperature range that contains "
                   "the highest temperature reported at LaGuardia Airport (KLGA) on "
                   "4 Dec '26. The qualifying value is the highest temperature "
                   "reported in the hourly temperature remark of any routine (METAR) "
                   "observation for LaGuardia Airport (KLGA) on that date.",
    margin_text="forecast high 59F vs bucket 58-59F: +1F above the bucket floor, "
                "at the bucket ceiling",
    calculation="Bucket floor 58F: 59 - 58 = +1F (inside range). Bucket ceiling "
                "59F: 59 - 59 = 0F headroom. Forecast is for the same station "
                "(KLGA) the market resolves on; forecast periods in the attached CSV.",
    has_csv_attachment=True,
    has_source_attachment=False,
    key_lines_in_note=True,
    single_claim=True,
    note_text="The NWS forecast for KLGA puts the Dec 4 daytime high at 59F, "
              "inside the 58-59F range this market resolves to.",
)


def main() -> None:
    s = score(EVIDENCE)
    m = threshold_margin(59, 58)
    rows = "\n".join(
        f"| {name} | {s.scores[name]} | {s.reasons[name]} |"
        for name in ("novelty", "verifiability", "criteria_link",
                     "calculation", "single_claim", "clean")
    )
    out = f"""# 非 Delphi 演示案例 — Polymarket 真实市场

**市场**：Polymarket「Highest temperature in NYC on December 4?」
（事件 1493914，slug `highest-temperature-in-nyc-on-december-4-2026`，
2026-12-03 核实时为 live）。11 个温度区间各是一个 Yes/No 市场，本例取
**58-59°F** 区间。结算标准原文（事件描述）：以 LaGuardia 机场（KLGA）
12 月 4 日例行 METAR 观测逐小时温度备注中的最高值为准。

**证据**：NWS 对 KLGA 的逐点预报（2026-12-03 10:10 UTC 生成）给出
12 月 4 日（周五）白天最高 **59°F**，落在 58-59°F 区间内 → 方向 **Yes**。
门槛差值：59 − 58（区间下限）= **+1°F**（threshold_margin 方向 {m['direction']}）。

**打分（scorer.py，与 Delphi 同一套 12 分表）**：

| 项 | 分 | 理由 |
|---|----|------|
{rows}

**总分 {s.total}/12 — {'通过（≥10 且无否决项为 0），可上链存证' if s.passed else '不通过'}。**

原始数据（同目录）：`polymarket-event-1493914.json`（Polymarket Gamma API
事件原文）、`nws-klga-forecast.json`（NWS 预报原文）、
`polymarket-klga-forecast.csv`（预报时段表）。

**通用性说明**：这条证据与 Delphi 没有任何关系——市场在 Polymarket、
结算源是 METAR、事实源是 NWS，同一套打分法直接适用。这正是本工具与
Delphi 参赛作品的区别：打分 + 存证是市场无关的。
"""
    Path(__file__).with_name("polymarket-case-result.md").write_text(out)
    print(f"total={s.total} passed={s.passed} scores={s.scores}")
    print("wrote demo/polymarket-case-result.md")


if __name__ == "__main__":
    main()
