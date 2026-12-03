# 部署记录 — Arbitrum Sepolia

## 当前状态（2026-12-03）：未部署 — 卡在测试币领取（水龙头需要人工浏览器步骤）

合约本身已就绪，只差部署钱包里的一点点 Arbitrum Sepolia 测试 ETH。
**没有任何真实 tx 哈希可报——部署尚未发生，本文件不编造结果。**

## 已就绪的部分

- 合约编译完成：`build/EvidenceRegistry.json`（solc 0.8.24、关闭优化）。
  与仓库里原有的 `contracts_EvidenceRegistry_sol_EvidenceRegistry.bin` 核对：
  长度相同（4222 个十六进制字符），前 4136 个字符（全部可执行代码）逐字节
  一致，差异仅在末尾 CBOR 元数据哈希（原始 .bin 编译时的源文件路径不同所致）。
  结论：**原有 .bin 与当前 .sol 一致**。
- 部署钱包：为本项目新建的临时测试网钱包，地址
  `0x5b1d6e955eDB087984C613D5616A620C59fa6E98`；私钥只存项目目录下
  `.deployer-key`（已被 .gitignore 排除，权限 600），不涉及用户任何钱包/资金。
- 部署脚本：`deploy.js`——已实跑验证：能连上 Arbitrum Sepolia RPC
  （chainId 421614）、读到余额 0 后干净退出并打印卡点。钱包到账后重跑
  `node deploy.js` 即完成部署 + 一条 entry-40 测试存证（11 分，No），
  并把合约地址、部署 tx、存证 tx 自动追加到本文件。

## 水龙头逐个试过的结果（2026-12-03）

| 水龙头 | 结果 |
|---|---|
| Chainlink faucet（faucets.chain.link） | API 从本机网络无响应；网页流程需浏览器连钱包 |
| QuickNode faucet | 要求领取地址在以太坊主网有 ≥0.001 ETH 余额——新钱包必然不合格 |
| Alchemy faucet | 同上（主网余额要求 + 账号） |
| ZalalenA faucet | 需过 hCaptcha / Turnstile |
| pk910 Sepolia PoW faucet（L1） | 开局需验证码（requiredForStart=true），且 CryptoNight PoW；就算领到还要再桥接到 Arbitrum Sepolia |
| L2Faucet | 需浏览器设备认证（WebAuthn），无头环境做不了 |
| Bware / Blast / Nodies faucet | 本机网络不可达 |

## 解卡办法（任选其一，都是测试币、零成本）

1. 在浏览器里打开 L2Faucet 或 Chainlink 水龙头，把测试 ETH 领到上面这个
   部署地址（`0x5b1d…6E98`），然后在项目目录跑 `node deploy.js`。
2. 或用任何已有 Arbitrum Sepolia 测试 ETH 的钱包给该地址转一点（0.01 即够）。
3. 到账后部署 + 测试存证由脚本一次完成，结果回填本文件与 README。

## 部署后应有的记录（尚未发生，留空待填）

- Contract: —
- Deploy tx: —
- Test attestation tx: —

## Deployment record (2026-12-03T12:12:28.119Z)

- Contract: [0x5C59A241DA680990e256652A58D683cb007a87b7](https://sepolia.arbiscan.io/address/0x5C59A241DA680990e256652A58D683cb007a87b7)
- Deploy tx: [0x621ceb59df57ba004889c6cfd96e3f27f976ec164e6279ac192cd5ba403475c0](https://sepolia.arbiscan.io/tx/0x621ceb59df57ba004889c6cfd96e3f27f976ec164e6279ac192cd5ba403475c0)
- Test attestation (entry-40, score 11, No): [0xad63fc275c154c1f03c29ffa2d459b688f80e20f96d07f571f40540891507766](https://sepolia.arbiscan.io/tx/0xad63fc275c154c1f03c29ffa2d459b688f80e20f96d07f571f40540891507766)
- Deployer (throwaway testnet wallet): 0x5b1d6e955eDB087984C613D5616A620C59fa6E98
