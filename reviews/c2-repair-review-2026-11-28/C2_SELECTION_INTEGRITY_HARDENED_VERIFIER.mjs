import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';

const DOMAIN = Buffer.from('LC518-REV11-C2-v1', 'ascii');
const SYNTHETIC_SEED_HEX = '000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f';
const CANONICAL_UNIVERSE_SHA256 = 'd5e54cd8a071fde1fd06a897b611fb9d39bfa28f5aeecb06e46537a2f93149bd';
const MAX_UINT64 = (1n << 64n) - 1n;
const UINT256 = 1n << 256n;

export const VECTOR_SPECS = Object.freeze([
  { label: 'repeat-1', counter: 0n, universeSize: 28, expectedIndex: 5, expectedDigestHex: '996627683d5bd28b1445281d42762ae3c0fafaca315c33deb096582a9970f659' },
  { label: 'repeat-1', counter: 1n, universeSize: 28, expectedIndex: 23, expectedDigestHex: 'c59aff206cf93ecd342e7b6a70af095a0e40ff1d3cfffe38e13b74ec70fd0ddb' },
  { label: 'repeat-2', counter: 0n, universeSize: 27, expectedIndex: 19, expectedDigestHex: 'bce13a787bba4cf2849ecc7f9291e17459543545a9162f34b0f37a7256474881' },
  { label: 'repeat-2', counter: 1n, universeSize: 27, expectedIndex: 13, expectedDigestHex: '8f096ae539624f40ea1ad9a5bf6272e0673c0e85d33f48971d7719edb55f3561' },
]);

export function sha256(bytes) {
  return createHash('sha256').update(bytes).digest('hex');
}

export function canonicalPairUniverse() {
  const pairs = [];
  for (let left = 1; left <= 8; left += 1) {
    for (let right = left + 1; right <= 8; right += 1) {
      pairs.push(`M${String(left).padStart(2, '0')}/M${String(right).padStart(2, '0')}`);
    }
  }
  return pairs;
}

export function assertCanonicalPairUniverse(pairUniverse) {
  if (!Array.isArray(pairUniverse) || pairUniverse.length !== 28 || new Set(pairUniverse).size !== 28) {
    throw Object.assign(new Error('Selection requires 28 unique canonical unordered pairs'), { code: 'NONCANONICAL_UNIVERSE' });
  }
  const bytes = Buffer.from(`${pairUniverse.join('\n')}\n`, 'ascii');
  if (bytes.length !== 224 || sha256(bytes) !== CANONICAL_UNIVERSE_SHA256) {
    throw Object.assign(new Error('Pair universe is not the canonical 28-pair serialization'), { code: 'NONCANONICAL_UNIVERSE' });
  }
  return true;
}

export function selectionDigest(seedBytes, label, counter) {
  if (!Buffer.isBuffer(seedBytes) || seedBytes.length !== 32) throw new Error('Seed must be exactly 32 bytes');
  if (label !== 'repeat-1' && label !== 'repeat-2') throw new Error(`Unknown selection label: ${label}`);
  const c = BigInt(counter);
  if (c < 0n || c > MAX_UINT64) throw new Error('Counter must fit unsigned 64-bit range');
  const counterBytes = Buffer.alloc(8);
  counterBytes.writeBigUInt64BE(c);
  return createHash('sha256').update(Buffer.concat([
    DOMAIN, Buffer.from([0]), seedBytes, Buffer.from([0]), Buffer.from(label, 'ascii'), Buffer.from([0]), counterBytes,
  ])).digest();
}

export function rejectionLimit(n) {
  if (!Number.isInteger(n) || n < 1) throw new Error('Universe size must be positive integer');
  return (UINT256 / BigInt(n)) * BigInt(n);
}

export function deriveSelectionIndex(seedBytes, label, n, digestProvider = selectionDigest) {
  const limit = rejectionLimit(n);
  const rejected = [];
  for (let counter = 0n; counter <= MAX_UINT64; counter += 1n) {
    const digest = digestProvider(seedBytes, label, counter);
    if (!Buffer.isBuffer(digest) || digest.length !== 32) throw new Error('Digest provider must return 32 bytes');
    const value = BigInt(`0x${digest.toString('hex')}`);
    if (value >= limit) {
      rejected.push({ counter: counter.toString(), digestHex: digest.toString('hex') });
      continue;
    }
    return { label, universeSize: n, counter: counter.toString(), digestHex: digest.toString('hex'), index: Number(value % BigInt(n)), rejected };
  }
  throw new Error('Selection counter exhausted unsigned 64-bit range');
}

export function selectPairIndices(seedBytes, pairUniverse, digestProvider = selectionDigest) {
  assertCanonicalPairUniverse(pairUniverse);
  const first = deriveSelectionIndex(seedBytes, 'repeat-1', 28, digestProvider);
  const firstPair = pairUniverse[first.index];
  const reduced = pairUniverse.filter(pair => pair !== firstPair);
  if (reduced.length !== 27) throw new Error('Removing first pair must leave 27 pairs');
  const second = deriveSelectionIndex(seedBytes, 'repeat-2', 27, digestProvider);
  return {
    first: { ...first, pair: firstPair },
    second: { ...second, pair: reduced[second.index] },
    reducedUniverse: reduced,
  };
}

export function verifySelectionDigestVectors(digestProvider = selectionDigest) {
  const seed = Buffer.from(SYNTHETIC_SEED_HEX, 'hex');
  const results = VECTOR_SPECS.map(vector => {
    const digestHex = digestProvider(seed, vector.label, vector.counter).toString('hex');
    const index = Number(BigInt(`0x${digestHex}`) % BigInt(vector.universeSize));
    const fullDigestMatches = digestHex === vector.expectedDigestHex;
    const indexMatches = index === vector.expectedIndex;
    return { ...vector, counter: vector.counter.toString(), digestHex, index, fullDigestMatches, indexMatches, pass: fullDigestMatches && indexMatches };
  });
  const failed = results.filter(item => !item.pass);
  if (failed.length) {
    throw Object.assign(new Error(`Full-digest conformance failed for ${failed.map(x => `${x.label}/counter-${x.counter}`).join(', ')}`), {
      code: 'SELECTION_VECTOR_MISMATCH',
      details: failed,
    });
  }
  return results;
}

export async function main(options = {}) {
  const pairUniverse = options.pairUniverse ?? canonicalPairUniverse();
  const digestProvider = options.digestProvider ?? selectionDigest;
  assertCanonicalPairUniverse(pairUniverse);
  const vectors = verifySelectionDigestVectors(digestProvider);
  const seed = Buffer.from(SYNTHETIC_SEED_HEX, 'hex');
  const selection = selectPairIndices(seed, pairUniverse, digestProvider);
  const result = {
    status: 'SELECTION_CONFORMANCE_ONLY; NO_BEACON; NO_PRODUCTION_DRAW',
    pairUniverseCount: pairUniverse.length,
    pairUniverseBytes: Buffer.byteLength(`${pairUniverse.join('\n')}\n`, 'ascii'),
    pairUniverseSha256: sha256(Buffer.from(`${pairUniverse.join('\n')}\n`, 'ascii')),
    vectorCount: vectors.length,
    vectors,
    syntheticSelection: [selection.first.pair, selection.second.pair],
    expectedSyntheticSelection: ['M01/M07', 'M04/M07'],
    passed: JSON.stringify([selection.first.pair, selection.second.pair]) === JSON.stringify(['M01/M07', 'M04/M07']),
  };
  if (!result.passed) throw new Error('Synthetic selection pair mapping mismatch');
  return result;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().then(result => process.stdout.write(`${JSON.stringify(result, null, 2)}\n`)).catch(error => {
    process.stderr.write(`${error.code ?? 'ERROR'}: ${error.message}\n`);
    process.exitCode = 1;
  });
}
