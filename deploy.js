// Deploy EvidenceRegistry to Arbitrum Sepolia and write one test attestation.
//
// Usage: node deploy.js
// Reads the deployer private key from ./.deployer-key (gitignored, throwaway
// testnet wallet created for this project only — never a user wallet).
// Needs a small amount of Arbitrum Sepolia test ETH in that wallet.
// On success it appends the contract address + tx hashes to DEPLOYMENT.md.
const fs = require('fs');
const { ethers } = require('ethers');

const RPC = 'https://sepolia-rollup.arbitrum.io/rpc';
const EXPLORER = 'https://sepolia.arbiscan.io';

async function main() {
  const artifact = JSON.parse(fs.readFileSync('build/EvidenceRegistry.json', 'utf8'));
  const key = fs.readFileSync('.deployer-key', 'utf8').trim();
  const provider = new ethers.JsonRpcProvider(RPC);
  const wallet = new ethers.Wallet(key, provider);
  const balance = await provider.getBalance(wallet.address);
  console.log('deployer:', wallet.address);
  console.log('balance:', ethers.formatEther(balance), 'ETH (Arbitrum Sepolia)');
  if (balance === 0n) {
    console.log('BLOCKED: wallet has no test ETH. Fund it from a faucet (see DEPLOYMENT.md) and re-run.');
    process.exit(2);
  }
  const factory = new ethers.ContractFactory(artifact.abi, artifact.bytecode, wallet);
  const contract = await factory.deploy();
  const deployTx = contract.deploymentTransaction();
  await contract.waitForDeployment();
  const address = await contract.getAddress();
  console.log('contract:', address);
  console.log('deploy tx:', deployTx.hash);

  // One real test attestation: the entry-40 evidence (Central Park Dec 4 min
  // temp, No, scored 11/12 by scorer/scorer.py — see scorer/test_scorer.py).
  const note = 'The NWS forecast puts the Thursday-night low at 43F, 3F below the 46F threshold.';
  const evidenceHash = ethers.keccak256(ethers.toUtf8Bytes(note));
  const marketId = ethers.keccak256(ethers.toUtf8Bytes('entry-40-central-park-dec4-min-temp'));
  const tx = await contract.attest(evidenceHash, marketId, false, 11);
  await tx.wait();
  console.log('attest tx:', tx.hash);
  console.log('count:', (await contract.count()).toString());

  const lines = [
    '',
    `## Deployment record (${new Date().toISOString()})`,
    '',
    `- Contract: [${address}](${EXPLORER}/address/${address})`,
    `- Deploy tx: [${deployTx.hash}](${EXPLORER}/tx/${deployTx.hash})`,
    `- Test attestation (entry-40, score 11, No): [${tx.hash}](${EXPLORER}/tx/${tx.hash})`,
    `- Deployer (throwaway testnet wallet): ${wallet.address}`,
    '',
  ].join('\n');
  fs.appendFileSync('DEPLOYMENT.md', lines);
  console.log('DEPLOYMENT.md updated');
}

main().catch((e) => { console.error('FAILED:', e.message); process.exit(1); });
