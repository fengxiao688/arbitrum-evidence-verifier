# Evidence Verifier — 预测市场证据核查助手

Arbitrum Open House Dubai Online Buildathon, 方向 A（DeFi / 开发者工具）。
提交截止 2026-12-06；奖池 $30,000；注册截止 2026-12-05（须用户本人在 HackQuest 注册）。

## 一句话

给任意预测市场的证据打分，达标的才上链存证——把 Delphi 备赛里跑通的
12 分打分法做成通用工具，不限 Delphi、不限某个市场。

## 为什么是这个方向（和 Delphi 参赛作品的区别）

Delphi 比赛做的是“为 Delphi 的市场写证据”；这个工具做的是“给任何市场的
证据打分 + 存证”：

- 输入：任意预测市场的问题、结算标准原文、一条带日期的事实、原始来源链接、计算过程。
- 输出：6 项打分（满分 12 分）+ 是否过线（≥10 且三个一票否决项都不为 0）+ 上链存证。
- 链上只存证据哈希、分数、市场、方向——不碰资金、不做市、不下注。

## 打分法（已验证，不是新编的）

6 项 × 2 分，见 `scorer/scorer.py`，与 Delphi 备赛 `BENCHMARK.md` 的 12 分表同一套：

| # | 项 | 一票否决 |
|---|----|---------|
| 1 | 新颖性 | 是 |
| 2 | 可核查性 | 是 |
| 3 | 与结算标准挂钩 | 是 |
| 4 | 计算 / 事实硬度 | 否 |
| 5 | 单一主张 | 否 |
| 6 | 干净（无指令、无赔率引用） | 否 |

验证：`scorer/test_scorer.py` 用两条真实 Delphi 备稿做夹具——
entry-40（Central Park 12 月 4 日最低温，No）和 entry-37（莱茵河 Kaub 水位，
No）人工打分都是 11/12，scorer 复现 11/12、通过；官方反例（只有观点没有事实）
三个否决项全 0 分、不通过。`python3 scorer/test_scorer.py` 全部通过。

## 结构

```
contracts/EvidenceRegistry.sol   # 存证合约：score>=10 才能 attest，防重复，零资金
build/EvidenceRegistry.json      # 编译产物（solc 0.8.24，已与原有 .bin 核对一致）
deploy.js                        # 一键部署 + 测试存证（钱包到账后运行）
DEPLOYMENT.md                    # 部署状态与卡点记录
scorer/scorer.py                 # 12 分打分 + 门槛差值算术（threshold_margin）
scorer/test_scorer.py            # entry-40 / entry-37 / 官方反例夹具
frontend/index.html              # 极简前端：JS 复刻打分逻辑，与 scorer.py 三预设逐项对拍一致
demo/DEMO-SCRIPT.md              # 3 分钟演示流程（12-04 录制，AI 旁白）
demo/polymarket-case-result.md   # 非 Delphi 演示案例结果（Polymarket 真实市场，11/12 通过）
SELF-CHECK.md                    # 对照 Arbitrum 获奖标准自检
SUBMISSION.md                    # 黑客松提交文案（HackQuest）
```

## 部署状态（2026-12-03）：✅ 已部署到 Arbitrum Sepolia

- **合约地址：[0x5C59A241DA680990e256652A58D683cb007a87b7](https://sepolia.arbiscan.io/address/0x5C59A241DA680990e256652A58D683cb007a87b7)**
- 部署 tx：[0x621ceb59df57ba004889c6cfd96e3f27f976ec164e6279ac192cd5ba403475c0](https://sepolia.arbiscan.io/tx/0x621ceb59df57ba004889c6cfd96e3f27f976ec164e6279ac192cd5ba403475c0)
- 首条存证 tx（entry-40，11 分，No）：[0xad63fc275c154c1f03c29ffa2d459b688f80e20f96d07f571f40540891507766](https://sepolia.arbiscan.io/tx/0xad63fc275c154c1f03c29ffa2d459b688f80e20f96d07f571f40540891507766)
- 合约编译已核对：`build/EvidenceRegistry.json` 与原有 .bin 可执行代码逐字节一致。
  部署全程见 `DEPLOYMENT.md`。
- 非 Delphi 通用性已证明：Polymarket 真实市场（NYC 12 月 4 日最高温，
  事件 1493914）证据打分 11/12 通过，见 `demo/polymarket-case-result.md`。

## 演示流程（一条真实证据走完全程）

1. 贴入一个真实市场（例如 Central Park 最低温市场）的问题与结算标准。
2. 贴入 NWS 预报事实（43°F vs 46°F 门槛，-3°F）+ 原始链接 + CSV。
3. 打分：11/12，通过，逐项展示理由。
4. 上链：Arbitrum Sepolia 上 `attest()`，回执哈希展示；再贴一条反例，打分不通过、合约拒绝（score < 10 revert）。
5. 结尾：同一套打分法可用于任何预测市场——Polymarket、Delphi、自定义市场。

## 五日排期（12-02 至 12-06）

- 12-02（Day 1，今天）：方向 A 定稿 + 打分引擎 + 存证合约骨架 + 自检。✅ 本目录即 Day 1 成果
- 12-03：核心功能跑通；部署 Arbitrum Sepolia；ETHGlobal 申请 01:00 截止是另一条线（用户填开发年限）
- 12-04：前端 + 演示流程；录 3 分钟演示视频（AI 旁白，用户不录不念英文）
- 12-05：HackQuest 注册截止（用户本人注册）；联调 + 对照获奖案例自检
- 12-06：提交截止，留半天缓冲

## 只有用户能做的事

1. HackQuest 注册（12-05 前，本人账号）。
2. 若想换方向：回 B、C 或“X Layer”一句话，本目录作废重排。
3. 中奖后的领奖钱包与身份核查——现阶段不用做。

## 事实来源（2026-12-02 复核）

- 赛事：Arbitrum Open House Dubai Online Buildathon，HackQuest 承办，奖池 $30,000，
  注册 10-31 至 12-05，提交 11-16 至 12-06，12-13 公布奖励；Solidity/Stylus，
  部署 Arbitrum One 或自建 Orbit 链。详情页：https://devgrantsdaily.com/items/2026-09-11-arbitrum-open-house-dubai-online-buildathon/
- 注意：HackQuest 原页自 10 月 28 日起不再显示 2026 年注册/提交日期——报名入口
  有效性在用户 12-05 注册时以 HackQuest 原页为准（开工准备文件已记此风险）。
- 奖项拆分、详细赛道与评审标准：详情页仍标注 coming soon / TBA（2026-12-02 复核）。
- 打分法来源：`~/workspace/goals/brio/hidden_files/delphi-arena/BENCHMARK.md`
  （官方 Gensyn evidence.md / competition.md，Docs v1.0）。
