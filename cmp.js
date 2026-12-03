const fs = require('fs');
const solc = require('solc');
const src = fs.readFileSync('contracts/EvidenceRegistry.sol', 'utf8');
const existing = fs.readFileSync('contracts_EvidenceRegistry_sol_EvidenceRegistry.bin', 'utf8').trim().toLowerCase().replace(/^0x/, '');
function compileWith(solcInstance, evm) {
  const input = { language: 'Solidity', sources: { 'EvidenceRegistry.sol': { content: src } },
    settings: { optimizer: { enabled: false }, ...(evm ? { evmVersion: evm } : {}),
      outputSelection: { '*': { '*': ['evm.bytecode.object'] } } } };
  const out = JSON.parse(solcInstance.compile(JSON.stringify(input)));
  return out.contracts['EvidenceRegistry.sol']['EvidenceRegistry'].evm.bytecode.object.toLowerCase();
}
function diffpos(a, b) { const n = Math.min(a.length, b.length); for (let i = 0; i < n; i++) if (a[i] !== b[i]) return i; return n; }
const mine = compileWith(solc);
console.log('solc 0.8.26 default evm: len', mine.length, 'firstDiffAt', diffpos(mine, existing));
for (const evm of ['shanghai', 'paris', 'cancun']) {
  const b = compileWith(solc, evm);
  console.log(`solc 0.8.26 evm=${evm}: len`, b.length, 'firstDiffAt', diffpos(b, existing), 'equal', b === existing);
}
const versions = ['v0.8.20+commit.a1b79de6', 'v0.8.21+commit.d9974bed', 'v0.8.22+commit.4fc1097e', 'v0.8.23+commit.f704f362', 'v0.8.24+commit.e11b9ed9', 'v0.8.25+commit.b61c2a91'];
let done = 0;
for (const v of versions) {
  solc.loadRemoteVersion(v, (err, s) => {
    if (err) { console.log(v, 'load failed', err.message); }
    else {
      for (const evm of [null, 'shanghai', 'paris']) {
        try { const b = compileWith(s, evm); console.log(`${v} evm=${evm}: len`, b.length, 'firstDiffAt', diffpos(b, existing), 'equal', b === existing); } catch (e) { console.log(v, evm, 'compile err'); }
      }
    }
    if (++done === versions.length) console.log('done');
  });
}
