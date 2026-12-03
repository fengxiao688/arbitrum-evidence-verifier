# 非 Delphi 演示案例 — Polymarket 真实市场

**市场**：Polymarket「Highest temperature in NYC on December 4?」
（事件 1493914，slug `highest-temperature-in-nyc-on-december-4-2026`，
2026-12-03 核实时为 live）。11 个温度区间各是一个 Yes/No 市场，本例取
**58-59°F** 区间。结算标准原文（事件描述）：以 LaGuardia 机场（KLGA）
12 月 4 日例行 METAR 观测逐小时温度备注中的最高值为准。

**证据**：NWS 对 KLGA 的逐点预报（2026-12-03 10:10 UTC 生成）给出
12 月 4 日（周五）白天最高 **59°F**，落在 58-59°F 区间内 → 方向 **Yes**。
门槛差值：59 − 58（区间下限）= **+1°F**（threshold_margin 方向 Yes）。

**打分（scorer.py，与 Delphi 同一套 12 分表）**：

| 项 | 分 | 理由 |
|---|----|------|
| novelty | 1 | primary + fresh, but a widely available public product |
| verifiability | 2 | primary URL + key lines in note (+ attachment where needed) |
| criteria_link | 2 | criteria quoted, direction stated, margin computed |
| calculation | 2 | dated numeric fact + calculation + CSV |
| single_claim | 2 | one fact |
| clean | 2 | no judge instructions, no odds cited |

**总分 11/12 — 通过（≥10 且无否决项为 0），可上链存证。**

原始数据（同目录）：`polymarket-event-1493914.json`（Polymarket Gamma API
事件原文）、`nws-klga-forecast.json`（NWS 预报原文）、
`polymarket-klga-forecast.csv`（预报时段表）。

**通用性说明**：这条证据与 Delphi 没有任何关系——市场在 Polymarket、
结算源是 METAR、事实源是 NWS，同一套打分法直接适用。这正是本工具与
Delphi 参赛作品的区别：打分 + 存证是市场无关的。
