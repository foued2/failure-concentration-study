#!/usr/bin/env python3
"""LC518 R2/C2 Monte-Carlo uniformity test of the implemented two-stage mapping.

Conditional on the 32-byte seed behaving as uniform pseudorandom bytes, the
implemented mapping (identical constants and construction as the retained
verifier) must make all 378 unordered pair-sets equally likely, with uniform
marginals over the 28-pair and reduced-27-pair index spaces.

Purely synthetic: seeds come from os.urandom; NO drand beacon is contacted.
"""
import hashlib
import json
import math
import os
import sys
from collections import Counter

DOMAIN = b'LC518-REV11-C2-v1'
UINT256 = 1 << 256
LIMIT = (UINT256 // 28) * 28          # == 2^256 - 16 for n=28 and n=27

UNIVERSE = [f"M{l:02d}/M{r:02d}" for l in range(1, 9) for r in range(l + 1, 9)]
assert len(UNIVERSE) == 28
PAIR_INDEX = {p: i for i, p in enumerate(UNIVERSE)}
OP1, OP2 = PAIR_INDEX["M01/M08"], PAIR_INDEX["M02/M04"]

N = int(sys.argv[1]) if len(sys.argv) > 1 else 500_000


def sel_digest(seed: bytes, label: str, counter: int) -> bytes:
    return hashlib.sha256(
        DOMAIN + b"\x00" + seed + b"\x00" + label.encode("ascii")
        + b"\x00" + counter.to_bytes(8, "big")).digest()


def draw_index(seed: bytes, label: str, n: int):
    # rejection sampling exactly as implemented (counter increments on rejection)
    counter = 0
    while True:
        digest = sel_digest(seed, label, counter)
        value = int.from_bytes(digest, "big")
        if value < LIMIT:
            return value % n, counter
        counter += 1


first_idx = Counter()
second_idx = Counter()
set_rank = Counter()
pair_marginal = Counter()
shared_count = 0
both_old = one_old = neither_old = 0
rejections = 0
max_counter_seen = 0

SUBSETS = []
for a in range(28):
    for b in range(a + 1, 28):
        SUBSETS.append((a, b))
RANK = {s: i for i, s in enumerate(SUBSETS)}

for i in range(N):
    seed = os.urandom(32)
    i1, c1 = draw_index(seed, "repeat-1", 28)
    first_idx[i1] += 1
    rejections += c1
    max_counter_seen = max(max_counter_seen, c1)
    p1 = UNIVERSE[i1]
    reduced = [p for p in UNIVERSE if p != p1]
    i2, c2 = draw_index(seed, "repeat-2", 27)
    second_idx[i2] += 1
    rejections += c2
    max_counter_seen = max(max_counter_seen, c2)
    p2 = reduced[i2]
    s = tuple(sorted((PAIR_INDEX[p1], PAIR_INDEX[p2])))
    set_rank[RANK[s]] += 1
    for idx in s:
        pair_marginal[idx] += 1
    ma, mb = set(UNIVERSE[s[0]].split("/")), set(UNIVERSE[s[1]].split("/"))
    if ma & mb:
        shared_count += 1
    if OP1 in s and OP2 in s:
        both_old += 1
    elif OP1 in s or OP2 in s:
        one_old += 1
    else:
        neither_old += 1


def chi_sq_stat(observed, expected):
    return sum((o - expected) ** 2 / expected for o in observed.values())


def chi_sq_consistent(stat, df):
    # Wilson-Hilferty normal approximation of chi-square
    z = (math.sqrt(2 * stat) - math.sqrt(2 * df - 1))
    return z, abs(z)


exp1 = N / 28
stat1, df1 = chi_sq_stat(first_idx, exp1), 27
exp2 = N / 27
stat2, df2 = chi_sq_stat(second_idx, exp2), 26
exp3 = N / 378
stat3, df3 = chi_sq_stat(set_rank, exp3), 377
exp4 = 2 * N / 28
stat4, df4 = chi_sq_stat(pair_marginal, exp4), 27
z1 = abs((math.sqrt(2 * stat1) - math.sqrt(2 * df1 - 1)))
z2 = abs((math.sqrt(2 * stat2) - math.sqrt(2 * df2 - 1)))
z3 = abs((math.sqrt(2 * stat3) - math.sqrt(2 * df3 - 1)))
z4 = abs((math.sqrt(2 * stat4) - math.sqrt(2 * df4 - 1)))

observed_shared = shared_count / N
z_shared = abs((observed_shared - 4 / 9) / math.sqrt((4 / 9) * (5 / 9) / N))

out = {
    "draws": N,
    "first_index_chi2": {"stat": stat1, "df": df1, "z_wh": z1},
    "second_index_chi2": {"stat": stat2, "df": df2, "z_wh": z2},
    "unordered_set_chi2": {"stat": stat3, "df": df3, "z_wh": z3},
    "pair_marginal_chi2": {"stat": stat4, "df": df4, "z_wh": z4,
                           "bins": 28, "target": "1/14 per pair"},
    "shared_vs_disjoint": {"shared": shared_count, "p_hat": observed_shared,
                           "target": 4 / 9, "z": z_shared},
    "old_pair_cases": {"both": both_old, "exact_one": one_old, "neither": neither_old,
                       "expected": {"both": N / 378, "one": N * 52 / 378,
                                    "neither": N * 325 / 378}},
    "rejections_observed": rejections,
    "max_counter_seen": max_counter_seen,
}
print(json.dumps(out, indent=2))
with open("/home/z/my-project/work/lc518/glm_mc_results.json", "w") as fh:
    json.dump(out, fh, indent=2)
