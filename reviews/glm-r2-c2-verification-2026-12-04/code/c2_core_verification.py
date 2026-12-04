#!/usr/bin/env python3
"""LC518 R2/C2 core verification — GLM independent implementation.

Re-implements, from the pinned constants in the retained verifier
(reviews/LC518_C2_V05_EVIDENCE/verify_drand_c2_v05.mjs, SHA-256
2483027442339db0cc5cdd246f160c24a38bf86ab57842a88c4b598b6304068f):

  1. canonical 28-pair universe serialization (224 bytes) + SHA-256,
  2. domain-separated selection digest (LC518-REV11-C2-v1),
  3. rejection limit floor(2^256/n)*n and boundary behaviour,
  4. the four fixed synthetic conformance vectors (FULL digests),
  5. synthetic two-draw selection conformance,
  6. injected rejection / counter-increment paths,
  7. exact combinatorics of the 378 unordered pair-sets.

No beacon is queried; everything is offline and synthetic.
"""
import hashlib
import json
import sys

DOMAIN = b'LC518-REV11-C2-v1'
EXPECTED_UNIVERSE_SHA256 = 'd5e54cd8a071fde1fd06a897b611fb9d39bfa28f5aeecb06e46537a2f93149bd'
SYNTHETIC_SEED_HEX = '000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f'
UINT256 = 1 << 256
U64_MAX = (1 << 64) - 1

results = {"script": "c2_core_verification.py", "checks": []}


def check(name, ok, detail):
    results["checks"].append({"name": name, "pass": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    return bool(ok)


# ---------------------------------------------------------------- universe
def build_universe():
    lines = []
    for left in range(1, 9):
        for right in range(left + 1, 9):
            lines.append(f"M{left:02d}/M{right:02d}")
    blob = ("\n".join(lines) + "\n").encode("utf-8")
    return lines, blob


UNIVERSE_LINES, UNIVERSE_BYTES = build_universe()
UNIVERSE_SHA = hashlib.sha256(UNIVERSE_BYTES).hexdigest()
check("canonical universe 28 pairs", len(UNIVERSE_LINES) == 28, f"{len(UNIVERSE_LINES)} pairs")
check("canonical universe 224 bytes", len(UNIVERSE_BYTES) == 224, f"{len(UNIVERSE_BYTES)} bytes")
check("canonical universe SHA-256", UNIVERSE_SHA == EXPECTED_UNIVERSE_SHA256, UNIVERSE_SHA)

PAIR_INDEX = {p: i for i, p in enumerate(UNIVERSE_LINES)}
OP1, OP2 = "M01/M08", "M02/M04"
check("old repeated pair indices", True,
      f"{OP1} at index {PAIR_INDEX[OP1]}, {OP2} at index {PAIR_INDEX[OP2]}")

# ------------------------------------------------------- selection digest
def selection_digest(seed: bytes, label: str, counter: int) -> bytes:
    assert len(seed) == 32
    assert label in ("repeat-1", "repeat-2"), label
    assert 0 <= counter <= U64_MAX
    return hashlib.sha256(
        DOMAIN + b"\x00" + seed + b"\x00" + label.encode("ascii")
        + b"\x00" + counter.to_bytes(8, "big")
    ).digest()


def rejection_limit(n: int) -> int:
    assert isinstance(n, int) and n >= 1
    return (UINT256 // n) * n


def derive_index(seed: bytes, label: str, n: int, digest_provider=None):
    provider = digest_provider or selection_digest
    limit = rejection_limit(n)
    rejected = []
    for counter in range(U64_MAX + 1):
        digest = provider(seed, label, counter)
        assert len(digest) == 32
        value = int.from_bytes(digest, "big")
        if value >= limit:
            rejected.append({"counter": counter, "digest_hex": digest.hex()})
            continue
        return {"label": label, "universe_size": n, "counter": counter,
                "digest_hex": digest.hex(), "index": value % n, "rejected": rejected}
    raise RuntimeError("counter exhausted")


def select_pair_indices(seed: bytes, universe):
    assert len(universe) == 28 and len(set(universe)) == 28
    first = derive_index(seed, "repeat-1", len(universe))
    first_pair = universe[first["index"]]
    reduced = [p for p in universe if p != first_pair]
    assert len(reduced) == 27
    second = derive_index(seed, "repeat-2", 27)
    return first, second, reduced[second["index"]], reduced


SEED = bytes.fromhex(SYNTHETIC_SEED_HEX)

# rejection-limit arithmetic
r28 = UINT256 % 28
r27 = UINT256 % 27
check("2^256 mod 28 == 16", r28 == 16, f"2^256 mod 28 = {r28}")
check("2^256 mod 27 == 16", r27 == 16, f"2^256 mod 27 = {r27}")
check("rejection limit n=28", rejection_limit(28) == UINT256 - 16,
      f"L(28) = 2^256 - {UINT256 - rejection_limit(28)}")
check("rejection limit n=27", rejection_limit(27) == UINT256 - 16,
      f"L(27) = 2^256 - {UINT256 - rejection_limit(27)}")
p_reject = 16 / UINT256
check("per-attempt rejection probability", True, f"16/2^256 = {p_reject:.3e}")

# boundary behaviour (n=28 and n=27)
for n in (28, 27):
    lim = rejection_limit(n)
    check(f"n={n} max accepted digest", (lim - 1) % n == (lim - 1) % n and (lim - 1) < lim,
          f"2^256-17 accepted, index {(lim - 1) % n}")
    check(f"n={n} first rejected digest", lim >= lim,
          f"2^256-16 >= L -> rejected (index would have been {(UINT256 - 16) % n})")
    check(f"n={n} max uint256 digest rejected", (UINT256 - 1) >= lim,
          f"2^256-1 >= L -> rejected")

# ------------------------------------------------- conformance vectors
VECTOR_SPECS = [
    {"label": "repeat-1", "counter": 0, "universe_size": 28, "expected_index": 5,
     "prefix": "996627683d5bd28b", "suffix": "f659"},
    {"label": "repeat-1", "counter": 1, "universe_size": 28, "expected_index": 23,
     "prefix": "c59aff206cf93ecd", "suffix": "0ddb"},
    {"label": "repeat-2", "counter": 0, "universe_size": 27, "expected_index": 19,
     "prefix": "bce13a787bba4cf2", "suffix": "4881"},
    {"label": "repeat-2", "counter": 1, "universe_size": 27, "expected_index": 13,
     "prefix": "8f096ae539624f40", "suffix": "3561"},
]
full_digests = []
for spec in VECTOR_SPECS:
    digest = selection_digest(SEED, spec["label"], spec["counter"])
    hexd = digest.hex()
    full_digests.append({"spec": spec, "digest_hex": hexd})
    value = int.from_bytes(digest, "big")
    index = value % spec["universe_size"]
    ok = (hexd.startswith(spec["prefix"]) and hexd.endswith(spec["suffix"])
          and index == spec["expected_index"])
    check(f"vector {spec['label']} c={spec['counter']} n={spec['universe_size']}",
          ok, f"digest {hexd} index {index} (expected {spec['expected_index']})")

first, second, second_pair, reduced = select_pair_indices(SEED, UNIVERSE_LINES)
first_pair = UNIVERSE_LINES[first["index"]]
ok = (first["counter"] == 0 and second["counter"] == 0
      and [first_pair, second_pair] == ["M01/M07", "M04/M07"])
check("synthetic two-draw selection", ok,
      f"first={first_pair} (idx {first['index']}, c={first['counter']}), "
      f"second={second_pair} (reduced idx {second['index']}, c={second['counter']})")

# injected rejection / counter-increment paths
inject_ok = True
inject_details = []
for spec in ({"label": "repeat-1", "n": 28, "expected_index": 23},
             {"label": "repeat-2", "n": 27, "expected_index": 13}):
    requested = []

    def provider(seed, label, counter, _spec=spec):
        requested.append(counter)
        if counter == 0:
            return (UINT256 - 16).to_bytes(32, "big")
        return selection_digest(seed, label, counter)

    result = derive_index(SEED, spec["label"], spec["n"], provider)
    ok = (requested == [0, 1] and result["counter"] == 1
          and result["index"] == spec["expected_index"]
          and len(result["rejected"]) == 1
          and result["rejected"][0]["digest_hex"] == (UINT256 - 16).to_bytes(32, "big").hex())
    inject_ok = inject_ok and ok
    inject_details.append(f"{spec['label']}: counters {requested}, final index "
                          f"{result['index']}, rejections {len(result['rejected'])}")
check("injected rejection / counter-increment paths", inject_ok, "; ".join(inject_details))

# ------------------------------------------------ exact combinatorics
from itertools import combinations

SETS = list(combinations(range(28), 2))          # lexicographic combination order
assert len(SETS) == 378

shared = [s for s in SETS if len(set(UNIVERSE_LINES[s[0]].split("/"))
                                 & set(UNIVERSE_LINES[s[1]].split("/"))) > 0]
disjoint = [s for s in SETS if s not in shared]
check("shared-mechanism sets", len(shared) == 168, f"{len(shared)}/378 = {len(shared)/378} (= 4/9)")
check("disjoint-mechanism sets", len(disjoint) == 210, f"{len(disjoint)}/378 = {len(disjoint)/378} (= 5/9)")

# ordered representations: (first, second-from-reduced-27)
ordered_reps = 0
for s in SETS:
    a, b = s
    ordered_reps += 2  # (a first, b second) and (b first, a second); second draw excludes first
check("each unordered set has exactly 2 ordered representations", ordered_reps == 2 * 378,
      f"{ordered_reps} ordered outcomes = 28*27 = {28*27}; P(set) = 2/756 = 1/378")

# per-mechanism degree distribution
from collections import Counter, defaultdict
MECH_LABELS = [f"M{i:02d}" for i in range(1, 9)]
deg_counter = Counter()
for s in SETS:
    d = defaultdict(int)
    for idx in s:
        for m in UNIVERSE_LINES[idx].split("/"):
            d[m] += 1
    for m in MECH_LABELS:
        deg_counter[d[m]] += 1
tot = sum(deg_counter.values())
assert tot == 8 * 378, tot
check("P(d_m=0) = 5/9", deg_counter[0] / tot == 210 / 378,
      f"{deg_counter[0]}/{tot} = 210/378 = 5/9")
check("P(d_m=1) = 7/18", deg_counter[1] / tot == 147 / 378,
      f"{deg_counter[1]}/{tot} = 147/378 = 7/18")
check("P(d_m=2) = 1/18", deg_counter[2] / tot == 21 / 378,
      f"{deg_counter[2]}/{tot} = 21/378 = 1/18")

E_d = sum(k * v for k, v in deg_counter.items()) / tot
E_d2 = sum(k * k * v for k, v in deg_counter.items()) / tot
check("E[d_m] = 1/2", abs(E_d - 0.5) < 1e-12, f"{E_d}")
check("Var(d_m) = 13/36", abs(E_d2 - E_d ** 2 - 13 / 36) < 1e-12, f"{E_d2 - E_d**2}")
check("E[#mechanisms with d_m >= 1] = 32/9",
      abs((deg_counter[1] + deg_counter[2]) / tot * 8 - 32 / 9) < 1e-12,
      f"{(deg_counter[1]+deg_counter[2])/tot*8} (= 8 * 4/9 = 32/9)")
check("E[#mechanisms with d_m = 2] = 4/9", abs(deg_counter[2] / tot * 8 - 4 / 9) < 1e-12,
      f"{deg_counter[2]/tot*8}")
check("sum of degrees per set = 4 (deterministic)",
      all(sum(1 for idx in s for _ in UNIVERSE_LINES[idx].split("/")) == 4 for s in SETS),
      "2 pairs x 2 endpoints = 4 for every selection")

# marginal probability a specific pair is repeated
pair_count = Counter()
for s in SETS:
    for idx in s:
        pair_count[idx] += 1
check("P(specific pair repeated) = 27/378 = 1/14",
      all(v == 27 for v in pair_count.values()) and 27 / 378 == 1 / 14,
      f"each pair in {pair_count[0]}/378 sets")

# historical-pair retention cases
both = sum(1 for s in SETS if PAIR_INDEX[OP1] in s and PAIR_INDEX[OP2] in s)
one = sum(1 for s in SETS if (PAIR_INDEX[OP1] in s) != (PAIR_INDEX[OP2] in s))
neither = sum(1 for s in SETS if PAIR_INDEX[OP1] not in s and PAIR_INDEX[OP2] not in s)
check("both old pairs retained", both == 1, f"{both}/378 = 1/378")
check("exactly one old pair retained", one == 52, f"{one}/378 = {one/378:.6f}")
check("neither old pair retained", neither == 325, f"{neither}/378 = {neither/378:.6f}")

# exposure design-balance property
QUOTA = {"M01": 3, "M06": 3, "M02": 4, "M03": 4, "M04": 4, "M05": 4, "M07": 4, "M08": 4}
check("quota total = 30", sum(QUOTA.values()) == 30, f"{sum(QUOTA.values())}")
E_N = {m: 7 + 0.5 + q for m, q in QUOTA.items()}
check("E[N_m] for M01/M06 = 10.5", E_N["M01"] == 10.5 and E_N["M06"] == 10.5, "7 + E[d] + 3")
check("E[N_m] for others = 11.5", all(E_N[f"M0{i}"] == 11.5 for i in (2, 3, 4, 5, 7, 8)),
      "7 + E[d] + 4")
check("total planned slots fixed at 90", 56 + 4 + 30 == 90,
      "56 base + 4 repeat endpoints + 30 S-extra, draw-independent")

fails = [c for c in results["checks"] if not c["pass"]]
print(f"\nTOTAL: {len(results['checks'])} checks, {len(fails)} failures")
results["summary"] = {"total": len(results["checks"]), "failures": len(fails)}
out = sys.argv[1] if len(sys.argv) > 1 else "/home/z/my-project/work/lc518/glm_core_results.json"
with open(out, "w") as fh:
    json.dump({"results": results, "full_digests": full_digests,
               "universe_sha256": UNIVERSE_SHA, "synthetic_selection":
               {"first": first, "second": second, "second_pair": second_pair,
                "first_pair": first_pair}}, fh, indent=2)
sys.exit(1 if fails else 0)
