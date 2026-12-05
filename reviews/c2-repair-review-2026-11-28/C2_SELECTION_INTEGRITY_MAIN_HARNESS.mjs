import assert from 'node:assert/strict';
import { main, canonicalPairUniverse, selectionDigest } from './C2_SELECTION_INTEGRITY_HARDENED_VERIFIER.mjs';

const results = [];
async function check(name, fn) {
  try { await fn(); results.push({ name, pass: true }); }
  catch (error) { results.push({ name, pass: false, message: error.message, code: error.code ?? null }); }
}

await check('baseline main() accepts all four exact 64-hex vectors and canonical universe', async () => {
  const result = await main();
  assert.equal(result.passed, true);
  assert.equal(result.vectorCount, 4);
  assert.deepEqual(result.syntheticSelection, ['M01/M07', 'M04/M07']);
  assert.equal(result.pairUniverseSha256, 'd5e54cd8a071fde1fd06a897b611fb9d39bfa28f5aeecb06e46537a2f93149bd');
});

await check('main() rejects forged interior-byte digest despite preserved prefix, suffix and modulo index', async () => {
  const original = Buffer.from('996627683d5bd28b1445281d42762ae3c0fafaca315c33deb096582a9970f659', 'hex');
  const forged = Buffer.from('996627683d5bd28b1445281d42762ae3c0fafaca315c33deb096582a998cf659', 'hex');
  assert.equal(forged.toString('hex').slice(0, 16), original.toString('hex').slice(0, 16));
  assert.equal(forged.toString('hex').slice(-4), original.toString('hex').slice(-4));
  assert.equal(BigInt(`0x${forged.toString('hex')}`) % 28n, BigInt(`0x${original.toString('hex')}`) % 28n);
  const provider = (seed, label, counter) => label === 'repeat-1' && counter === 0n ? forged : selectionDigest(seed, label, counter);
  await assert.rejects(() => main({ digestProvider: provider }), error => error.code === 'SELECTION_VECTOR_MISMATCH');
});

await check('main() rejects a reversed 28-item universe before selecting any pair', async () => {
  const reversed = canonicalPairUniverse().reverse();
  await assert.rejects(() => main({ pairUniverse: reversed }), error => error.code === 'NONCANONICAL_UNIVERSE');
});

const failures = results.filter(x => !x.pass);
process.stdout.write(`${JSON.stringify({ status: failures.length ? 'FAIL' : 'PASS', checks: results.length, failures: failures.length, results }, null, 2)}\n`);
if (failures.length) process.exitCode = 1;
