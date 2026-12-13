#!/usr/bin/env node
/**
 * End-to-end regression reproducer for the retained v0.5 verifier's main().
 * It replays the captured npm and historical round-1 responses, then executes
 * a test-only instrumented copy of the exact retained verifier. The only
 * source edit injects a forged digest at repeat-1 / counter 0; the original
 * selection predicate and remaining main() path are unchanged.
 *
 * Expected original behavior: exit 0 and syntheticSelectionConformance marks
 * the forged digest pass=true. This is a test-oracle weakness, not a defect in
 * the mathematical selection algorithm. This script does not contact the web.
 */
import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, writeFileSync, symlinkSync, rmSync, existsSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const evidenceDir = resolve(here, '..', 'LC518_C2_V05_EVIDENCE');
const verifierPath = join(evidenceDir, 'verify_drand_c2_v05.mjs');
const evidencePath = join(evidenceDir, 'run-evidence.json');
const packageFiles = ['node_modules', 'package.json', 'package-lock.json', 'drand-client-1.4.2.tgz'];
for (const p of [verifierPath, evidencePath, ...packageFiles.map(x => join(evidenceDir, x))]) {
  if (!existsSync(p)) throw new Error(`Missing prerequisite: ${p}; first install dependencies using the retained package README instructions.`);
}

const original = readFileSync(verifierPath, 'utf8');
const needle = "return createHash('sha256').update(input).digest();";
assert.equal(original.split(needle).length - 1, 1, 'retained verifier source anchor must occur exactly once');
const forgedHex = '996627683d5bd28b1445281d42762ae3c0fafaca315c33deb096582a998cf659';
const instrumented = original.replace(needle, `const computed = createHash('sha256').update(input).digest();
  if (process.env.LC518_TEST_FORGE_VECTOR === '1' && label === 'repeat-1' && counterValue === 0n) return Buffer.from('${forgedHex}', 'hex');
  return computed;`);

const tempDir = mkdtempSync(join(dirname(evidenceDir), '.lc518-v05-main-oracle-'));
const tempVerifier = join(tempDir, 'verify_drand_c2_v05_injected.mjs');
const preloadPath = join(tempDir, 'fixture-preload.mjs');
try {
  for (const item of packageFiles) symlinkSync(join(evidenceDir, item), join(tempDir, item), item === 'node_modules' ? 'dir' : 'file');
  writeFileSync(tempVerifier, instrumented, 'utf8');
  writeFileSync(preloadPath, `
import { readFileSync } from 'node:fs';
const e = JSON.parse(readFileSync(process.env.LC518_TEST_EVIDENCE_PATH, 'utf8'));
const fixtures = new Map();
fixtures.set('https://registry.npmjs.org/drand-client/1.4.2', e.package.npmRegistry.exactBody);
for (const r of e.relays) {
  fixtures.set(r.metadataUrl, JSON.stringify(r.rawInfo));
  fixtures.set(r.beaconUrl, JSON.stringify(r.rawBeacon));
}
globalThis.fetch = async (input) => {
  const url = typeof input === 'string' ? input : input.url;
  if (!fixtures.has(url)) return new Response('unmapped fixture URL: ' + url, { status: 599 });
  return new Response(fixtures.get(url), { status: 200, headers: { 'content-type': 'application/json' } });
};
`, 'utf8');

  const run = spawnSync(process.execPath, ['--import', preloadPath, tempVerifier], {
    cwd: tempDir,
    encoding: 'utf8',
    timeout: 120000,
    env: { ...process.env, LC518_TEST_FORGE_VECTOR: '1', LC518_TEST_EVIDENCE_PATH: evidencePath },
  });
  assert.equal(run.error, undefined, run.error?.message);
  assert.equal(run.status, 0, `retained main() unexpectedly rejected the forged vector\nSTDOUT:\n${run.stdout}\nSTDERR:\n${run.stderr}`);
  const output = JSON.parse(run.stdout);
  const vector = output.syntheticSelectionConformance.digestVectors.find(x => x.label === 'repeat-1' && x.counter === 0);
  assert.ok(vector, 'main() output must expose repeat-1 counter-0 vector');
  assert.equal(vector.digestHex, forgedHex);
  assert.equal(vector.pass, true, 'retained main() predicate should incorrectly accept this forged digest');
  assert.equal(output.syntheticSelectionConformance.passed, true);
  process.stdout.write(`${JSON.stringify({
    status: 'REPRODUCED',
    execution: 'retained v0.5 verifier main() in an isolated source copy; network fixtures replayed locally',
    retainedVerifierSha256: '2483027442339db0cc5cdd246f160c24a38bf86ab57842a88c4b598b6304068f',
    testOnlyChange: 'inject one forged digest at repeat-1 counter 0; original predicate and rest of main() unchanged',
    forgedDigest: forgedHex,
    prefixSuffixModuloPreserved: true,
    retainedMainExitCode: run.status,
    retainedMainAcceptedForgery: vector.pass,
    scope: 'test-oracle weakness only; not a production selection-algorithm defect',
  }, null, 2)}\n`);
} finally {
  rmSync(tempDir, { recursive: true, force: true });
}
