// LC518 oracle-weakness harness — runs forged digests through the REAL
// production functions extracted (mechanically, by truncating the trailing
// main().catch block) from reviews/LC518_C2_V05_EVIDENCE/verify_drand_c2_v05.mjs.
// No beacon is contacted; selectionDigest is called directly.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import {
  selectionDigest,
  selectPairIndices,
  rejectionLimit,
} from './extracted_v05.mjs';

const forged = JSON.parse(readFileSync('/home/z/my-project/work/lc518/glm_oracle_results.json', 'utf8'));
const seed = Buffer.from('000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f', 'hex');

const VECTORS = [
  { name: 'repeat-1 c0 n28', label: 'repeat-1', counter: 0n, n: 28, prefix: '996627683d5bd28b', suffix: 'f659', index: 5 },
  { name: 'repeat-1 c1 n28', label: 'repeat-1', counter: 1n, n: 28, prefix: 'c59aff206cf93ecd', suffix: '0ddb', index: 23 },
  { name: 'repeat-2 c0 n27', label: 'repeat-2', counter: 0n, n: 27, prefix: 'bce13a787bba4cf2', suffix: '4881', index: 19 },
  { name: 'repeat-2 c1 n27', label: 'repeat-2', counter: 1n, n: 27, prefix: '8f096ae539624f40', suffix: '3561', index: 13 },
];

const UNIVERSE = [];
for (let l = 1; l <= 8; l++) {
  for (let r = l + 1; r <= 8; r++) {
    UNIVERSE.push(`M${String(l).padStart(2, '0')}/M${String(r).padStart(2, '0')}`);
  }
}
const CANON_SHA = createHash('sha256')
  .update(Buffer.from(`${UNIVERSE.join('\n')}\n`, 'utf8'))
  .digest('hex');

let total = 0;
let failures = 0;
const report = [];

// 1. full-digest agreement: REAL selectionDigest reproduces the pinned vectors.
for (const v of VECTORS) {
  const digestHex = selectionDigest(seed, v.label, v.counter).toString('hex');
  const index = Number(BigInt(`0x${digestHex}`) % BigInt(v.n));
  const originalPredicate = digestHex.startsWith(v.prefix) && digestHex.endsWith(v.suffix) && index === v.index;
  total += 1;
  if (!originalPredicate) failures += 1;
  report.push({ test: `real-digest ${v.name}`, digestHex, index, originalPredicate });
}

// 2. forged digests: the verifier's line-509 predicate ACCEPTS them; the
//    patched full-digest predicate REJECTS them.
for (const f of forged.forged) {
  const v = VECTORS.find((x) => x.name === f.vector);
  const h2 = f.forged_digest;
  const index = Number(BigInt(`0x${h2}`) % BigInt(v.n));
  const originalAccepts = h2.startsWith(v.prefix) && h2.endsWith(v.suffix) && index === v.index;
  const realDigestHex = selectionDigest(seed, v.label, v.counter).toString('hex');
  const patchedAccepts = h2 === realDigestHex && originalAccepts;
  total += 1;
  const ok = originalAccepts && !patchedAccepts && index === v.index && f.index_unchanged && f.prefix_suffix_unchanged;
  if (!ok) failures += 1;
  report.push({ test: `forged ${v.name}`, delta_kind: f.delta_kind, forged: h2, originalAccepts, patchedAccepts, ok });
}

// 3. byte-multiple negative tests (GPT-proposed hardening): the interior-byte
//    forgery must pass the original predicate and fail full-digest equality.
for (const n of forged.byte_multiple_negative_tests) {
  const v = VECTORS.find((x) => x.name === n.vector);
  const originalAccepts = n.digest_hex.startsWith(v.prefix) && n.digest_hex.endsWith(v.suffix);
  const patchedAccepts = n.digest_hex === selectionDigest(seed, v.label, v.counter).toString('hex');
  total += 1;
  const ok = originalAccepts && !patchedAccepts;
  if (!ok) failures += 1;
  report.push({ test: `byte-multiple ${n.vector}`, byte_pos_lsb: n.byte_pos_lsb, delta: n.delta.toString(), originalAccepts, patchedAccepts, ok });
}

// 4. permuted-universe hazard through the REAL selectPairIndices.
const permuted = [...UNIVERSE].reverse();
const canonSel = selectPairIndices(seed, UNIVERSE);
const permSel = selectPairIndices(seed, permuted); // helper accepts it: hazard confirmed
total += 1;
const hazardOk = JSON.stringify([canonSel.first.pair, canonSel.second.pair]) === JSON.stringify(['M01/M07', 'M04/M07'])
  && JSON.stringify([permSel.first.pair, permSel.second.pair]) !== JSON.stringify(['M01/M07', 'M04/M07']);
if (!hazardOk) failures += 1;
report.push({
  test: 'permuted-universe hazard (REAL helper)',
  canonical: [canonSel.first.pair, canonSel.second.pair],
  permutedUniverseSelection: [permSel.first.pair, permSel.second.pair],
  helperAcceptedPermutedUniverse: true,
  ok: hazardOk,
});

// 5. hardened wrapper: canonical-universe hash gate before calling the helper.
const selectHardened = (universe) => {
  const blob = Buffer.from(`${universe.join('\n')}\n`, 'utf8');
  const h = createHash('sha256').update(blob).digest('hex');
  if (h !== CANON_SHA) throw new Error(`universe is not canonical (sha256=${h})`);
  return selectPairIndices(seed, universe);
};
let hardenedRejected = false;
try { selectHardened(permuted); } catch { hardenedRejected = true; }
let hardenedCanonOk = false;
try {
  const s = selectHardened(UNIVERSE);
  hardenedCanonOk = s.first.pair === 'M01/M07' && s.second.pair === 'M04/M07';
} catch { hardenedCanonOk = false; }
total += 1;
if (!hardenedRejected || !hardenedCanonOk) failures += 1;
report.push({ test: 'hardened wrapper', hardenedRejectedPermuted: hardenedRejected, hardenedAcceptedCanonical: hardenedCanonOk });

console.log(JSON.stringify({
  total,
  failures,
  all_ok: failures === 0,
  rejectionLimit28_equals_2_256_minus_16: rejectionLimit(28) === (1n << 256n) - 16n,
  report,
}, null, 2));
