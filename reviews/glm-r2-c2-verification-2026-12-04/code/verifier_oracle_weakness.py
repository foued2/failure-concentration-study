#!/usr/bin/env python3
"""LC518 retained-verifier test-oracle weakness — GLM independent reproduction.

The retained verifier's selection-vector predicate (line 509 of
verify_drand_c2_v05.mjs) is:

    digestHex.startsWith(vector.prefix)    // 16 hex chars = first 8 bytes
    && digestHex.endsWith(vector.suffix)   // 4 hex chars  = last 2 bytes
    && index === vector.expectedIndex      // digest mod universe size

It never compares the full 64-hex digest. This script constructs GLM's own
forged digests that preserve the tested prefix, suffix and modulo index while
differing in interior bytes, and shows (a) the original predicate accepts them,
(b) a patched full-digest predicate rejects them, (c) the GPT-proposed negative
test (interior byte altered by a multiple of the universe size) is exactly such
a forgery.

Synthetic only; no beacon, no production digest.
"""
import hashlib
import json
import sys

DOMAIN = b'LC518-REV11-C2-v1'
UINT256 = 1 << 256
SEED = bytes.fromhex('000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f')


def selection_digest(seed, label, counter):
    return hashlib.sha256(
        DOMAIN + b"\x00" + seed + b"\x00" + label.encode("ascii")
        + b"\x00" + counter.to_bytes(8, "big")).digest()


VECTOR_SPECS = [
    {"name": "repeat-1 c0 n28", "label": "repeat-1", "counter": 0, "n": 28,
     "prefix": "996627683d5bd28b", "suffix": "f659", "index": 5},
    {"name": "repeat-1 c1 n28", "label": "repeat-1", "counter": 1, "n": 28,
     "prefix": "c59aff206cf93ecd", "suffix": "0ddb", "index": 23},
    {"name": "repeat-2 c0 n27", "label": "repeat-2", "counter": 0, "n": 27,
     "prefix": "bce13a787bba4cf2", "suffix": "4881", "index": 19},
    {"name": "repeat-2 c1 n27", "label": "repeat-2", "counter": 1, "n": 27,
     "prefix": "8f096ae539624f40", "suffix": "3561", "index": 13},
]


def original_predicate(digest_hex, prefix, suffix, index, expected_index):
    """Verbatim semantics of verify_drand_c2_v05.mjs line 509."""
    return digest_hex.startswith(prefix) and digest_hex.endswith(suffix) and index == expected_index


def patched_predicate(digest_hex, full_expected_hex, prefix, suffix, index, expected_index):
    """GPT-proposed fix: full-digest comparison (plus the original checks)."""
    return (digest_hex == full_expected_hex and original_predicate(
        digest_hex, prefix, suffix, index, expected_index))


def forgeries(digest_hex, n):
    """Construct forged digests preserving prefix (chars 0-15), suffix
    (chars 60-63) and digest mod n, differing in interior bytes only.
    delta = k * n * 16^c with interior char weight 16^c, c in [4, 47]."""
    v = int(digest_hex, 16)
    limit = (UINT256 // n) * n
    out = []
    for c in range(4, 48):
        for k in (1, -1, 2, -2):
            delta = k * n * (16 ** c)
            v2 = v + delta
            if not (0 <= v2 < limit):
                continue
            h2 = format(v2, '064x')
            if (h2[:16] == digest_hex[:16] and h2[60:] == digest_hex[60:]
                    and h2[16:60] != digest_hex[16:60] and v2 % n == v % n):
                out.append({"delta": delta, "char_weight_pos": c, "digest_hex": h2})
                if len(out) >= 4:
                    return out
    return out


records = []
all_ok = True
for spec in VECTOR_SPECS:
    real = selection_digest(SEED, spec["label"], spec["counter"]).hex()
    assert real.startswith(spec["prefix"]) and real.endswith(spec["suffix"])
    assert int(real, 16) % spec["n"] == spec["index"]
    fakes = forgeries(real, spec["n"])
    assert len(fakes) == 4, (spec["name"], len(fakes))
    for f in fakes:
        h2 = f["digest_hex"]
        idx2 = int(h2, 16) % spec["n"]
        passes_original = original_predicate(h2, spec["prefix"], spec["suffix"],
                                             idx2, spec["index"])
        fails_patched = not patched_predicate(h2, real, spec["prefix"], spec["suffix"],
                                              idx2, spec["index"])
        interior_delta_bytes = sum(1 for a, b in zip(h2[16:60], real[16:60]) if a != b)
        rec = {"vector": spec["name"], "forged_digest": h2, "delta": f["delta"],
               "delta_kind": f"{'+' if f['delta'] > 0 else '-'}{abs(f['delta'])//spec['n']}x{spec['n']}x16^{f['char_weight_pos']}",
               "interior_hexchars_changed": interior_delta_bytes,
               "index_unchanged": idx2 == spec["index"],
               "prefix_suffix_unchanged": h2[:16] == real[:16] and h2[60:] == real[60:],
               "original_predicate_accepts": passes_original,
               "patched_predicate_rejects": fails_patched}
        ok = passes_original and fails_patched and idx2 == spec["index"]
        all_ok = all_ok and ok
        records.append(rec)
        print(f"[{'PASS' if ok else 'FAIL'}] {spec['name']} forgery "
              f"delta={rec['delta_kind']} interior_chars_changed={interior_delta_bytes} "
              f"original_accepts={passes_original} patched_rejects={fails_patched}")

# explicit GPT-style negative test: interior BYTE altered by a multiple of the
# universe size (delta = n * 256^b, interior LSB byte b in [2, 23])
neg_records = []
for spec in VECTOR_SPECS:
    real = selection_digest(SEED, spec["label"], spec["counter"]).hex()
    v = int(real, 16)
    limit = (UINT256 // spec["n"]) * spec["n"]
    done = 0
    for b in range(2, 24):
        for k in (1, -1):
            delta = k * spec["n"] * (256 ** b)
            v2 = v + delta
            if not (0 <= v2 < limit):
                continue
            h2 = format(v2, '064x')
            if (h2[:16] == real[:16] and h2[60:] == real[60:]
                    and h2 != real and int(h2, 16) % spec["n"] == spec["index"]):
                neg_records.append({"vector": spec["name"], "byte_pos_lsb": b,
                                    "delta": delta, "digest_hex": h2,
                                    "original_accepts": original_predicate(
                                        h2, spec["prefix"], spec["suffix"],
                                        int(h2, 16) % spec["n"], spec["index"]),
                                    "patched_rejects": h2 != real})
                done += 1
                break
        if done:
            break
    all_ok = all_ok and done == 1
    print(f"[{'PASS' if done else 'FAIL'}] {spec['name']} byte-multiple negative-test forgery constructed: {done}")

# hardened helper demo: original selectPairIndices accepts a permuted universe
UNIVERSE = [f"M{l:02d}/M{r:02d}" for l in range(1, 9) for r in range(l + 1, 9)]
CANON_SHA = hashlib.sha256(("\n".join(UNIVERSE) + "\n").encode()).hexdigest()
assert CANON_SHA == 'd5e54cd8a071fde1fd06a897b611fb9d39bfa28f5aeecb06e46537a2f93149bd'


def derive_index(seed, label, n):
    limit = (UINT256 // n) * n
    counter = 0
    while True:
        digest = selection_digest(seed, label, counter)
        v = int.from_bytes(digest, "big")
        if v < limit:
            return v % n
        counter += 1


def select_pairs_unsafe(seed, universe):
    assert len(universe) == 28 and len(set(universe)) == 28   # original check
    i1 = derive_index(seed, "repeat-1", 28)
    p1 = universe[i1]
    reduced = [p for p in universe if p != p1]
    i2 = derive_index(seed, "repeat-2", 27)
    return p1, reduced[i2]


def select_pairs_hardened(seed, universe):
    blob = ("\n".join(universe) + "\n").encode()
    if hashlib.sha256(blob).hexdigest() != CANON_SHA:
        raise ValueError("universe is not the canonical 28-pair serialization")
    return select_pairs_unsafe(seed, universe)


permuted = list(reversed(UNIVERSE))
unsafe_canon = select_pairs_unsafe(SEED, UNIVERSE)
unsafe_perm = select_pairs_unsafe(SEED, permuted)
hardened_rejected = False
try:
    select_pairs_hardened(SEED, permuted)
except ValueError:
    hardened_rejected = True
harden_ok = unsafe_canon == ("M01/M07", "M04/M07") and unsafe_perm != unsafe_canon and hardened_rejected
all_ok = all_ok and harden_ok
print(f"[{'PASS' if harden_ok else 'FAIL'}] permuted-universe hazard: unsafe helper accepts "
      f"(canonical -> {unsafe_canon}, permuted -> {unsafe_perm}); hardened helper rejects: {hardened_rejected}")

out = {"forged": records, "byte_multiple_negative_tests": neg_records,
       "hazard_demo": {"canonical": unsafe_canon, "permuted": unsafe_perm,
                       "hardened_rejects": hardened_rejected},
       "all_ok": all_ok}
with open("/home/z/my-project/work/lc518/glm_oracle_results.json", "w") as fh:
    json.dump(out, fh, indent=2)
print("OVERALL:", "PASS" if all_ok else "FAIL")
sys.exit(0 if all_ok else 1)
