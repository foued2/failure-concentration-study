import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const { HttpCachingChain, HttpChainClient, fetchBeacon, defaultChainOptions } = require('drand-client');
const { bls12_381: bls } = require('@noble/curves/bls12-381');
const here = dirname(fileURLToPath(import.meta.url));
const expected = {
  beaconId: 'quicknet',
  chainHash: '52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971',
  publicKey: '83cf0f2896adee7eb8b5f01fcad3912212c437e0073e911fb90022d3e760183c8c4b450b6a0a6c3ac6a5776a2d1064510d1fec758c921cc22b0e17e63aaf4bcb5ed66304de9cf809bd274ca73bab4af5a6e9c76a4bc09e76eae8991ef5ece45a',
  scheme: 'bls-unchained-g1-rfc9380',
  genesisTime: 1692803367,
  period: 3,
  round: 1,
};
const urls = {
  npmVersion: 'https://registry.npmjs.org/drand-client/1.4.2',
  apiDocs: 'https://docs.drand.love/developer/http-api',
  v1Info: `https://drand.cloudflare.com/${expected.chainHash}/info`,
  v1Round: `https://drand.cloudflare.com/${expected.chainHash}/public/${expected.round}`,
  v2Info: 'https://api.drand.sh/v2/beacons/quicknet/info',
  v2Round: `https://api.drand.sh/v2/beacons/quicknet/rounds/${expected.round}`,
};
const registryExpected = {
  tarball: 'https://registry.npmjs.org/drand-client/-/drand-client-1.4.2.tgz',
  integrity: 'sha512-jeNJmrVplfgIA/GVndxxJ5mo8y63BS2pEdNhk1siU4pQ+z/BnxsqRnxjH9ag1ip887s12SEgo0MTZPbQNz27NA==',
  shasum: 'f9108eef6881e62c0c0f154f30f7bd0a818ea809',
};
const sha256 = (bytes) => createHash('sha256').update(bytes).digest('hex');
const sha1 = (bytes) => createHash('sha1').update(bytes).digest('hex');
const sha512Integrity = (bytes) => `sha512-${createHash('sha512').update(bytes).digest('base64')}`;
const nativeFetch = globalThis.fetch;
const clientHttp = [];

function stageError(stage, message) {
  const error = new Error(message);
  error.stage = stage;
  return error;
}

async function getRaw(url) {
  const response = await nativeFetch(url);
  return { url, status: response.status, body: await response.text() };
}

function parseJson(record) {
  if (!record || record.status < 200 || record.status >= 300) {
    throw stageError('HTTP_AND_JSON', `HTTP status ${record?.status ?? 'missing'}`);
  }
  try {
    return JSON.parse(record.body);
  } catch (error) {
    throw stageError('HTTP_AND_JSON', `JSON parse failed: ${error.message}`);
  }
}

function normalizeInfo(raw, flavor) {
  if (flavor === 'v1') {
    return {
      public_key: raw.public_key,
      period: raw.period,
      genesis_time: raw.genesis_time,
      hash: raw.hash,
      groupHash: raw.groupHash,
      schemeID: raw.schemeID,
      beaconID: raw.metadata?.beaconID,
    };
  }
  return {
    public_key: raw.public_key,
    period: raw.period,
    genesis_time: raw.genesis_time,
    hash: raw.chain_hash,
    groupHash: raw.genesis_seed,
    schemeID: raw.scheme,
    beaconID: raw.beacon_id,
  };
}

function assertChainIdentity(rawInfo, flavor) {
  const info = normalizeInfo(rawInfo, flavor);
  if (info.hash !== expected.chainHash ||
      info.public_key !== expected.publicKey ||
      info.schemeID !== expected.scheme ||
      info.genesis_time !== expected.genesisTime ||
      info.period !== expected.period ||
      info.beaconID !== expected.beaconId) {
    throw stageError('CHAIN_IDENTITY', 'Chain metadata did not match all pinned Quicknet values');
  }
  return {
    public_key: info.public_key,
    period: info.period,
    genesis_time: info.genesis_time,
    hash: info.hash,
    groupHash: info.groupHash,
    schemeID: info.schemeID,
    metadata: { beaconID: info.beaconID },
  };
}

function makePackageClient(info, beacon) {
  const chain = { baseUrl: 'fault-fixture://quicknet', info: async () => info };
  return {
    options: { ...defaultChainOptions, chainVerificationParams: { chainHash: expected.chainHash, publicKey: expected.publicKey } },
    chain: () => chain,
    get: async (round) => {
      if (round !== beacon.round) throw new Error('unexpected fixture round');
      return beacon;
    },
    latest: async () => beacon,
  };
}

async function verifyWithPinnedPackage(info, round, signatureHex, seedHex) {
  const beacon = { round, signature: signatureHex, randomness: seedHex };
  await fetchBeacon(makePackageClient(info, beacon), round);
}

async function stagedValidate(record, rawInfo, flavor, expectedRound) {
  const payload = parseJson(record);
  const info = assertChainIdentity(rawInfo, flavor);
  if (payload.round !== expectedRound) {
    throw stageError('ROUND_IDENTITY', `Expected round ${expectedRound}, got ${payload.round}`);
  }
  if (typeof payload.signature !== 'string' || !/^(?:[0-9a-fA-F]{2})+$/.test(payload.signature)) {
    throw stageError('SIGNATURE_HEX', 'Signature is not non-empty, even-length hexadecimal');
  }
  const signatureBytes = Buffer.from(payload.signature, 'hex');
  if (signatureBytes.length !== 48) {
    throw stageError('SIGNATURE_FORMAT', `Quicknet signature must be 48 bytes, got ${signatureBytes.length}`);
  }
  try {
    bls.G1.ProjectivePoint.fromHex(payload.signature);
  } catch (error) {
    throw stageError('SIGNATURE_FORMAT', `Signature is not a valid compressed G1 point: ${error.message}`);
  }
  const derivedSeed = sha256(signatureBytes);
  try {
    await verifyWithPinnedPackage(info, payload.round, signatureBytes.toString('hex'), derivedSeed);
  } catch (error) {
    throw stageError('BLS_VERIFICATION', `Pinned client rejected the signature: ${error.message}`);
  }
  if (Object.hasOwn(payload, 'randomness')) {
    if (typeof payload.randomness !== 'string' || !/^[0-9a-fA-F]{64}$/.test(payload.randomness) ||
        !Buffer.from(payload.randomness, 'hex').equals(Buffer.from(derivedSeed, 'hex'))) {
      throw stageError('RANDOMNESS_CONSISTENCY', 'Supplied randomness is malformed or differs from SHA-256(signature bytes)');
    }
  }
  return {
    round: payload.round,
    signatureHex: signatureBytes.toString('hex'),
    seedHex: derivedSeed,
    sourceFlavor: flavor,
    suppliedRandomness: Object.hasOwn(payload, 'randomness') ? payload.randomness : null,
  };
}

function compareRelays(left, right) {
  if (left.round !== right.round || left.signatureHex !== right.signatureHex || left.seedHex !== right.seedHex) {
    throw stageError('RELAY_AGREEMENT', 'Verified relay results differ in round, signature bytes, or derived seed');
  }
  return true;
}

async function expectedStage(name, expectedStageName, fn) {
  try {
    await fn();
    return { name, expectedStage: expectedStageName, actualStage: 'ACCEPTED', pass: false };
  } catch (error) {
    return {
      name,
      expectedStage: expectedStageName,
      actualStage: error.stage ?? 'UNCLASSIFIED',
      error: error.message,
      pass: error.stage === expectedStageName,
    };
  }
}

function requireSeedBelowRejectionBoundary(seedHex) {
  if (!/^[0-9a-fA-F]{64}$/.test(seedHex)) {
    throw stageError('SEED_FORMAT', 'Seed must be exactly 32 bytes encoded as hexadecimal');
  }
  const seed = BigInt(`0x${seedHex}`);
  const firstRejected = (1n << 256n) - 16n;
  if (seed >= firstRejected) {
    throw stageError('SEED_REJECTION', 'Seed is at or above the preregistered rejection boundary');
  }
  return true;
}

async function main() {
  const registryRecord = await getRaw(urls.npmVersion);
  const registry = parseJson(registryRecord);
  if (registry.name !== 'drand-client' || registry.version !== '1.4.2' ||
      registry.dist.tarball !== registryExpected.tarball ||
      registry.dist.integrity !== registryExpected.integrity ||
      registry.dist.shasum !== registryExpected.shasum) {
    throw new Error('npm registry package identity or integrity metadata did not match the pinned values');
  }

  const packageJson = require(join(here, 'node_modules', 'drand-client', 'package.json'));
  const packageExports = require('drand-client');
  const packageLockBytes = readFileSync(join(here, 'package-lock.json'));
  const packageLock = JSON.parse(packageLockBytes.toString('utf8'));
  const tarballBytes = readFileSync(join(here, 'drand-client-1.4.2.tgz'));
  const tarballHashes = { bytes: tarballBytes.length, sha1: sha1(tarballBytes), sha512Integrity: sha512Integrity(tarballBytes) };
  if (tarballHashes.sha1 !== registryExpected.shasum || tarballHashes.sha512Integrity !== registryExpected.integrity || packageJson.version !== '1.4.2') {
    throw new Error('Tarball or installed package failed the pinned registry identity check');
  }
  const httpClientSource = readFileSync(join(here, 'node_modules', 'drand-client', 'lib', 'http-chain-client.ts'), 'utf8');
  const indexSource = readFileSync(join(here, 'node_modules', 'drand-client', 'lib', 'index.ts'), 'utf8');
  const nativeV2ClientAvailable = Boolean(packageExports.defaultClientV2 || packageExports.quicknetClientV2 ||
    /apiVersion|\/v2\/beacons/.test(httpClientSource + indexSource));

  const options = {
    ...defaultChainOptions,
    chainVerificationParams: { chainHash: expected.chainHash, publicKey: expected.publicKey },
  };
  const v1Chain = new HttpCachingChain(`https://drand.cloudflare.com/${expected.chainHash}`, options);
  const v1Client = new HttpChainClient(v1Chain, options);
  globalThis.fetch = async (input, init) => {
    const response = await nativeFetch(input, init);
    clientHttp.push({
      url: typeof input === 'string' ? input : input.url,
      status: response.status,
      body: await response.clone().text(),
    });
    return response;
  };
  let v1ClientBeacon;
  let v1Info;
  try {
    v1Info = await v1Chain.info();
    v1ClientBeacon = await fetchBeacon(v1Client, expected.round);
  } finally {
    globalThis.fetch = nativeFetch;
  }
  assertChainIdentity(v1Info, 'v1');
  if (v1ClientBeacon.round !== expected.round) throw new Error('The v1 client returned the wrong round');

  const v2InfoRecord = await getRaw(urls.v2Info);
  const v2RoundRecord = await getRaw(urls.v2Round);
  const v2InfoRaw = parseJson(v2InfoRecord);
  const v2Payload = parseJson(v2RoundRecord);
  assertChainIdentity(v2InfoRaw, 'v2');
  if (v2Payload.round !== expected.round || typeof v2Payload.signature !== 'string') {
    throw new Error('The v2 endpoint returned an invalid historical round payload');
  }
  const v2Derived = sha256(Buffer.from(v2Payload.signature, 'hex'));
  const v2Info = assertChainIdentity(v2InfoRaw, 'v2');
  const v2AdapterClient = {
    options,
    chain: () => ({ baseUrl: urls.v2Info, info: async () => v2Info }),
    get: async () => ({ round: v2Payload.round, signature: v2Payload.signature, randomness: v2Derived }),
    latest: async () => ({ round: v2Payload.round, signature: v2Payload.signature, randomness: v2Derived }),
  };
  const v2ClientBeacon = await fetchBeacon(v2AdapterClient, expected.round);

  const v1Record = clientHttp.find((entry) => entry.url.endsWith(`/public/${expected.round}`));
  const v1InfoRecord = clientHttp.find((entry) => entry.url.endsWith('/info'));
  if (!v1Record || !v1InfoRecord) throw new Error('Could not retain v1 client HTTP responses');
  const v1Payload = parseJson(v1Record);
  const v1StagedResult = await stagedValidate(v1Record, JSON.parse(v1InfoRecord.body), 'v1', expected.round);
  const v2StagedResult = await stagedValidate(v2RoundRecord, v2InfoRaw, 'v2', expected.round);
  if (v1StagedResult.signatureHex !== v2StagedResult.signatureHex ||
      v1StagedResult.seedHex !== v2StagedResult.seedHex ||
      v1Payload.randomness !== v1StagedResult.seedHex || Object.hasOwn(v2Payload, 'randomness')) {
    throw new Error('Historical v1/v2 relay payload comparison failed');
  }
  compareRelays(v1StagedResult, v2StagedResult);

  const baseV1 = { status: 200, body: JSON.stringify(v1Payload) };
  const modifiedSignaturePoint = bls.G1.ProjectivePoint.fromHex(v1Payload.signature).add(bls.G1.ProjectivePoint.BASE);
  const tamperedSignature = modifiedSignaturePoint.toHex(true);
  const tamperedBytes = Buffer.from(tamperedSignature, 'hex');
  const tamperedSeed = sha256(tamperedBytes);
  const tamperedPayload = { ...v1Payload, signature: tamperedSignature, randomness: tamperedSeed };
  const wrongRandomnessPayload = { ...v1Payload, randomness: '00'.repeat(32) };
  const v1InfoRaw = JSON.parse(v1InfoRecord.body);
  const wrongHashInfo = { ...v1InfoRaw, hash: '00'.repeat(32) };
  const wrongKeyInfo = { ...v1InfoRaw, public_key: '00'.repeat(96) };
  const wrongRoundPayload = { ...v1Payload, round: expected.round + 1 };
  const malformedHexPayload = { ...v1Payload, signature: 'zz' };
  const shortHexPayload = { ...v1Payload, signature: 'aabb' };
  const negativeTests = [];
  negativeTests.push(await expectedStage('HTTP non-2xx', 'HTTP_AND_JSON', () => stagedValidate({ status: 503, body: '{}' }, v1InfoRaw, 'v1', expected.round)));
  negativeTests.push(await expectedStage('Malformed JSON', 'HTTP_AND_JSON', () => stagedValidate({ status: 200, body: '{' }, v1InfoRaw, 'v1', expected.round)));
  negativeTests.push(await expectedStage('Wrong chain hash', 'CHAIN_IDENTITY', () => stagedValidate(baseV1, wrongHashInfo, 'v1', expected.round)));
  negativeTests.push(await expectedStage('Wrong public key', 'CHAIN_IDENTITY', () => stagedValidate(baseV1, wrongKeyInfo, 'v1', expected.round)));
  negativeTests.push(await expectedStage('Wrong round', 'ROUND_IDENTITY', () => stagedValidate({ status: 200, body: JSON.stringify(wrongRoundPayload) }, v1InfoRaw, 'v1', expected.round)));
  negativeTests.push(await expectedStage('Malformed signature hex', 'SIGNATURE_HEX', () => stagedValidate({ status: 200, body: JSON.stringify(malformedHexPayload) }, v1InfoRaw, 'v1', expected.round)));
  negativeTests.push(await expectedStage('Decodable wrong signature length', 'SIGNATURE_FORMAT', () => stagedValidate({ status: 200, body: JSON.stringify(shortHexPayload) }, v1InfoRaw, 'v1', expected.round)));
  negativeTests.push(await expectedStage('Tampered signature with recomputed randomness', 'BLS_VERIFICATION', () => stagedValidate({ status: 200, body: JSON.stringify(tamperedPayload) }, v1InfoRaw, 'v1', expected.round)));
  negativeTests.push(await expectedStage('Valid signature with wrong v1 randomness', 'RANDOMNESS_CONSISTENCY', () => stagedValidate({ status: 200, body: JSON.stringify(wrongRandomnessPayload) }, v1InfoRaw, 'v1', expected.round)));
  if (!negativeTests.every((test) => test.pass)) throw new Error('One or more negative tests rejected at the wrong stage');

  const maxAcceptedSeed = ((1n << 256n) - 17n).toString(16).padStart(64, '0');
  const firstRejectedSeed = ((1n << 256n) - 16n).toString(16).padStart(64, '0');
  const maxUint256Seed = ((1n << 256n) - 1n).toString(16).padStart(64, '0');
  const seedBoundaryTests = [
    {
      name: 'Maximum accepted seed',
      expected: 'ACCEPTED_BELOW_BOUNDARY',
      actual: (() => {
        requireSeedBelowRejectionBoundary(maxAcceptedSeed);
        return 'ACCEPTED_BELOW_BOUNDARY';
      })(),
    },
    ...[
      ['Seed equal to first rejected value', firstRejectedSeed],
      ['Maximum 256-bit seed', maxUint256Seed],
    ].map(([name, seed]) => expectedStage(name, 'SEED_REJECTION', () => requireSeedBelowRejectionBoundary(seed))),
  ];
  const resolvedBoundaryTests = await Promise.all(seedBoundaryTests);
  if (!resolvedBoundaryTests.every((test) => test.pass ?? test.actual === test.expected)) {
    throw new Error('Seed rejection-boundary fixture failed');
  }

  const pairUniverseLines = [];
  for (let left = 1; left <= 8; left += 1) {
    for (let right = left + 1; right <= 8; right += 1) {
      pairUniverseLines.push(`M${String(left).padStart(2, '0')}/M${String(right).padStart(2, '0')}`);
    }
  }
  const pairUniverseBytes = Buffer.from(`${pairUniverseLines.join('\n')}\n`, 'utf8');
  const pairUniverseSha256 = sha256(pairUniverseBytes);
  if (pairUniverseLines.length !== 28 || pairUniverseBytes.length !== 224 ||
      pairUniverseSha256 !== 'd5e54cd8a071fde1fd06a897b611fb9d39bfa28f5aeecb06e46537a2f93149bd') {
    throw new Error('Canonical pair-universe serialization check failed');
  }

  let d1;
  try {
    await stagedValidate(baseV1, v1InfoRaw, 'v1', expected.round);
    await stagedValidate({ status: 200, body: JSON.stringify(tamperedPayload) }, v1InfoRaw, 'v1', expected.round);
    compareRelays(v1StagedResult, { ...v1StagedResult, signatureHex: tamperedSignature, seedHex: tamperedSeed });
    d1 = { pass: false, actualStage: 'ACCEPTED' };
  } catch (error) {
    d1 = { pass: error.stage === 'BLS_VERIFICATION', actualStage: error.stage ?? 'UNCLASSIFIED', error: error.message };
  }
  if (!d1.pass) throw new Error('D1 workflow did not abort at BLS_VERIFICATION');

  const faultInjectedVerifiedA = { ...v1StagedResult, fixtureLabel: 'FAULT_INJECTED_AS_VERIFIED_A' };
  const faultInjectedVerifiedB = {
    ...v1StagedResult,
    signatureHex: tamperedSignature,
    seedHex: tamperedSeed,
    fixtureLabel: 'FAULT_INJECTED_AS_VERIFIED_B_NOT_CRYPTOGRAPHICALLY_REVERIFIED',
  };
  let d2;
  try {
    compareRelays(faultInjectedVerifiedA, faultInjectedVerifiedB);
    d2 = { pass: false, actualStage: 'ACCEPTED' };
  } catch (error) {
    d2 = { pass: error.stage === 'RELAY_AGREEMENT', actualStage: error.stage ?? 'UNCLASSIFIED', error: error.message };
  }
  if (!d2.pass) throw new Error('D2 comparator did not reject fault-injected results at RELAY_AGREEMENT');

  const docsRecord = await getRaw(urls.apiDocs).catch((error) => ({ url: urls.apiDocs, status: 0, body: '', error: error.message }));
  const docsBytes = Buffer.from(docsRecord.body ?? '', 'utf8');
  if (docsRecord.status >= 200 && docsRecord.status < 300) {
    writeFileSync(join(here, 'drand-http-api-docs.snapshot.html'), docsBytes);
  }
  const lockPackages = Object.entries(packageLock.packages)
    .filter(([name]) => name.startsWith('node_modules/'))
    .map(([name, value]) => ({ name, version: value.version, resolved: value.resolved ?? null, integrity: value.integrity ?? null }))
    .sort((a, b) => a.name.localeCompare(b.name));
  const verificationScriptBytes = readFileSync(fileURLToPath(import.meta.url));
  const summary = {
    status: 'BOUNDED_HISTORICAL_AND_FIXTURE_CHECKS_ONLY; NO_DRAW',
    generatedUtc: new Date().toISOString(),
    runtime: { node: process.version, platform: process.platform, arch: process.arch },
    pinnedChain: expected,
    selectionIntegrity: {
      pairUniverse: { pairCount: pairUniverseLines.length, byteLength: pairUniverseBytes.length, sha256: pairUniverseSha256 },
      rejectionBoundary: {
        subsetCount: 378,
        maxAcceptedHex: maxAcceptedSeed,
        firstRejectedHex: firstRejectedSeed,
        tests: resolvedBoundaryTests,
        noRankOrPairIdentitiesCalculated: true,
      },
    },
    forbiddenActions: { requestedNewBeaconRound: false, queriedStoppedRound34323983: false, selectedPairs: false, constructedOrExecutedSolvers: false },
    package: {
      name: packageJson.name,
      version: packageJson.version,
      exports: packageJson.exports,
      dependencyRanges: packageJson.dependencies,
      installedExportNames: Object.keys(packageExports).sort(),
      nativeV2ClientAvailable,
      httpClientSourceExcerpt: httpClientSource.split('\n').slice(10, 19).join('\n'),
      dependencyVersionsFromLock: lockPackages,
      lockfile: { path: 'package-lock.json', bytes: packageLockBytes.length, sha256: sha256(packageLockBytes) },
      tarball: { path: 'drand-client-1.4.2.tgz', ...tarballHashes },
      registry: {
        url: urls.npmVersion,
        httpStatus: registryRecord.status,
        responseSha256: sha256(Buffer.from(registryRecord.body, 'utf8')),
        name: registry.name,
        version: registry.version,
        tarball: registry.dist.tarball,
        integrity: registry.dist.integrity,
        shasum: registry.dist.shasum,
        dependencies: registry.dependencies,
        exactBody: registryRecord.body,
      },
      verificationScriptSha256: sha256(verificationScriptBytes),
    },
    sourceSnapshot: {
      url: docsRecord.url,
      httpStatus: docsRecord.status,
      bytes: docsBytes.length,
      sha256: sha256(docsBytes),
      file: docsRecord.status >= 200 && docsRecord.status < 300 ? 'drand-http-api-docs.snapshot.html' : null,
      error: docsRecord.error ?? null,
    },
    registrySnapshot: {
      url: registryRecord.url,
      httpStatus: registryRecord.status,
      bytes: Buffer.byteLength(registryRecord.body, 'utf8'),
      sha256: sha256(Buffer.from(registryRecord.body, 'utf8')),
      file: 'npm-metadata.json',
    },
    fixedHistoricalRequests: {
      v1ClientHttpResponses: clientHttp,
      v1Info: { url: urls.v1Info, status: v1InfoRecord.status, rawBody: v1InfoRecord.body },
      v1Round: { url: urls.v1Round, status: v1Record.status, rawBody: v1Record.body },
      v2Info: { url: urls.v2Info, status: v2InfoRecord.status, rawBody: v2InfoRecord.body },
      v2Round: { url: urls.v2Round, status: v2RoundRecord.status, rawBody: v2RoundRecord.body },
    },
    clientVerification: {
      v1: { method: 'native HttpCachingChain + HttpChainClient + fetchBeacon from drand-client@1.4.2', verified: true, round: v1ClientBeacon.round, signature: v1ClientBeacon.signature, randomness: v1ClientBeacon.randomness },
      v2: { method: 'v2 HTTP response normalized by this test adapter, then drand-client@1.4.2 fetchBeacon verification', verified: true, nativeV2ClientAvailable, round: v2ClientBeacon.round, signature: v2ClientBeacon.signature, randomness: v2ClientBeacon.randomness },
      equality: { sameRound: v1StagedResult.round === v2StagedResult.round, sameSignatureBytes: v1StagedResult.signatureHex === v2StagedResult.signatureHex, v1RandomnessEqualsLocalHash: v1Payload.randomness === v1StagedResult.seedHex, v2RandomnessFieldAbsentAndDerived: !Object.hasOwn(v2Payload, 'randomness') && v2StagedResult.seedHex === v2Derived, relayAgreement: true },
    },
    negativeTests,
    relayDisagreementTests: {
      D1_fullWorkflow: { ...d1, relayA: 'verified fixed historical round 1 from Cloudflare', relayB: 'fault-injected distinct valid-format G1 signature, same round, randomness recomputed; must fail BLS before comparator' },
      D2_comparator: { ...d2, inputs: [faultInjectedVerifiedA, faultInjectedVerifiedB], note: 'Injected objects are deliberately labeled as already-verified only to exercise the comparator; relay B was not cryptographically verified in this D2 unit fixture.' },
    },
    stoppedAttempt34323983: {
      historicalRecord: 'reviews/LC518_R2_C2_SELECTION_ATTEMPT_2026-11-27.md',
      exactSuccessfulUrl: 'https://api.drand.sh/v2/beacons/quicknet/rounds/34323983',
      apiVersion: 'v2, established by the path /v2/beacons/quicknet/rounds/{round}',
      successfulStatus: 200,
      retainedRawBody: '{"round":34323983,"signature":"8aa9ab6fd871e73ed6c414cb03936e92b89d95af666c89a30e0ccf94dc00531659e4cd748a0cdc51df27784475479e84"}',
      absentField: 'randomness (expected omission for v2 wire response; derive SHA-256 from decoded signature bytes)',
      firstAttempt: 'same fixed v2 URL initially returned service text Requested future beacon; exact HTTP status/body were not retained, and status was reported as unavailable by the PowerShell exception path',
      preregisteredStopCondition: 'the locked pre-draw record required a 64-hex randomness response field and specified no local derivation; no rank or pair selection occurred',
      disposition: 'do not reuse this round; prior protocol-format-defect interpretation withdrawn; the procedural stop remains valid under the then-locked instructions',
    },
  };
  writeFileSync(join(here, 'npm-metadata.json'), registryRecord.body, 'utf8');
  writeFileSync(join(here, 'run-evidence.json'), JSON.stringify(summary, null, 2) + '\n', 'utf8');
  console.log(JSON.stringify({
    status: summary.status,
    packageVersion: packageJson.version,
    tarball: summary.package.tarball,
    v1ClientVerifiedRound: summary.clientVerification.v1.verified ? summary.clientVerification.v1.round : null,
    v2AdapterVerifiedRound: summary.clientVerification.v2.verified ? summary.clientVerification.v2.round : null,
    nativeV2ClientAvailable,
    negativeTestStages: negativeTests.map(({ name, expectedStage, actualStage, pass }) => ({ name, expectedStage, actualStage, pass })),
    D1: d1,
    D2: d2,
    pairUniverseSha256,
    seedBoundaryTests: resolvedBoundaryTests,
    evidenceFile: 'reviews/LC518_C2_V04_EVIDENCE/run-evidence.json',
    verificationScriptSha256: summary.package.verificationScriptSha256,
  }, null, 2));
}

main().catch((error) => {
  console.error(error.stack ?? error.message);
  process.exitCode = 1;
});
