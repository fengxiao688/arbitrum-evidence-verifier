// Compile EvidenceRegistry.sol with solc 0.8.24, optimizer off — the same
// settings that reproduce the shipped contracts_EvidenceRegistry_sol_EvidenceRegistry.bin
// executable code byte-for-byte (verified 2026-12-03; only the CBOR metadata
// hash differs, because the original was compiled under a different file path).
const fs = require('fs');
const solc = require('solc');
const src = fs.readFileSync('contracts/EvidenceRegistry.sol', 'utf8');
solc.loadRemoteVersion('v0.8.24+commit.e11b9ed9', (err, s) => {
  if (err) throw err;
  const input = { language: 'Solidity', sources: { 'EvidenceRegistry.sol': { content: src } },
    settings: { optimizer: { enabled: false }, outputSelection: { '*': { '*': ['abi', 'evm.bytecode.object'] } } } };
  const out = JSON.parse(s.compile(JSON.stringify(input)));
  if (out.errors) for (const e of out.errors) if (e.severity === 'error') throw new Error(e.formattedMessage);
  const c = out.contracts['EvidenceRegistry.sol']['EvidenceRegistry'];
  fs.mkdirSync('build', { recursive: true });
  fs.writeFileSync('build/EvidenceRegistry.json', JSON.stringify({ abi: c.abi, bytecode: '0x' + c.evm.bytecode.object }, null, 2));
  const existing = fs.readFileSync('contracts_EvidenceRegistry_sol_EvidenceRegistry.bin', 'utf8').trim().toLowerCase();
  const mine = c.evm.bytecode.object.toLowerCase();
  let i = 0; while (i < Math.min(mine.length, existing.length) && mine[i] === existing[i]) i++;
  console.log('bytecode len', mine.length, '| existing len', existing.length, '| first diff at hex char', i, '(metadata tail region starts ~4136)');
  console.log('wrote build/EvidenceRegistry.json');
});
