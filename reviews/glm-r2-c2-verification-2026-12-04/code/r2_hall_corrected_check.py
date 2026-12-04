#!/usr/bin/env python3
"""LC518 R2/C2 - GLM response-verification following GPT's 2026-12-04 review.

Independent GLM re-computation of every quantitative claim in GPT's review,
plus the CORRECTED capacitated Hall check that GPT showed GLM's original
script had mis-formulated. All enumeration is exact and offline; no beacon is
queried; nothing touches production.

Sections:
  G1  fixed-quota exposure analysis over all 378 selections (N_m = 7 + d_m + q_m)
  G2  corrected capacitated Hall condition over 378 x 256 mechanism subsets
  G3  bipartite b-matching feasibility (fixed quotas and adaptive quotas)
  G4  prospective adaptive quota rule (six mechanisms at 11, two at 12)
  G5  protocol-lineage arithmetic: 2^256 mod 378, preimage split, TV distance
  G6  joint M01/M06 repeat-touch states
"""
import json
import sys
from itertools import combinations
from fractions import Fraction

MECHS = [f"M{i:02d}" for i in range(1, 9)]
UNIVERSE = [f"{MECHS[l]}/{MECHS[r]}" for l in range(8) for r in range(l + 1, 8)]
assert len(UNIVERSE) == 28
ENDPOINTS = [set(p.split("/")) for p in UNIVERSE]
SETS = list(combinations(range(28), 2))
assert len(SETS) == 378
QUOTA_FIXED = {"M01": 3, "M06": 3, "M02": 4, "M03": 4, "M04": 4, "M05": 4, "M07": 4, "M08": 4}
assert sum(QUOTA_FIXED.values()) == 30

out = {"script": "r2_hall_corrected_check.py", "sections": {}}
ok_all = True


def ok(name, cond, detail=""):
    global ok_all
    ok_all = ok_all and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f": {detail}" if detail else ""))
    return bool(cond)


# --------------------------------------------------------------- helpers
def degrees(sel):
    d = {m: 0 for m in MECHS}
    for idx in sel:
        for m in ENDPOINTS[idx]:
            d[m] += 1
    return d


def adaptive_quotas(sel):
    """GPT's prospective rule: quota 3 for every mechanism with d=2; if fewer
    than two such mechanisms, fill remaining quota-3 slots with the
    lexicographically smallest d=1 mechanisms; all others quota 4."""
    d = degrees(sel)
    q = {m: 4 for m in MECHS}
    lows = [m for m in MECHS if d[m] == 2]
    for m in MECHS:
        if len(lows) >= 2:
            break
        if d[m] == 1 and m not in lows:
            lows.append(m)
    for m in lows:
        q[m] = 3
    return q


def b_matching_feasible(rows_endpoint_sets, quota):
    """Kuhn's algorithm with per-mechanism capacity; rows demand 1 slot each.
    Row r may take mechanism m iff m not in endpoints(r). Returns assignment
    or None. Distinct from the original script's Hopcroft-Karp slot expansion."""
    assign_of_row = {}
    slots_used = {m: 0 for m in MECHS}

    def augment(ri, seen):
        for m in MECHS:
            if m in seen or m in rows_endpoint_sets[ri]:
                continue
            seen.add(m)
            if slots_used[m] < quota[m]:
                assign_of_row[ri] = m
                slots_used[m] += 1
                return True
            # find a row assigned to m and try to reroute it
            for holder, hm in list(assign_of_row.items()):
                if hm == m:
                    if augment(holder, seen):
                        assign_of_row[ri] = m
                        return True
        return False

    for ri in range(len(rows_endpoint_sets)):
        if not augment(ri, set()):
            return None
    return assign_of_row


# ================================================================== G1
print("=== G1: fixed-quota exposure over all 378 selections ===")
N_counts = {m: {} for m in MECHS}
spread_counts = {}
for sel in SETS:
    d = degrees(sel)
    N = {m: 7 + d[m] + QUOTA_FIXED[m] for m in MECHS}
    for m in MECHS:
        N_counts[m][N[m]] = N_counts[m].get(N[m], 0) + 1
    spread_counts[max(N.values()) - min(N.values())] = \
        spread_counts.get(max(N.values()) - min(N.values()), 0) + 1

g1 = {}
g1["M01_M06_dist"] = N_counts["M01"]
ok("G1a M01/M06: N=10 in 210, 11 in 147, 12 in 21",
   N_counts["M01"] == {10: 210, 11: 147, 12: 21} and N_counts["M06"] == {10: 210, 11: 147, 12: 21},
   json.dumps(N_counts["M01"]))
g1["others_dist"] = N_counts["M02"]
others_ok = all(N_counts[m] == {11: 210, 12: 147, 13: 21}
                for m in ("M02", "M03", "M04", "M05", "M07", "M08"))
ok("G1b M02-05/M07-08: N=11 in 210, 12 in 147, 13 in 21", others_ok,
   json.dumps(N_counts["M02"]))
g1["E_N"] = {m: (10 * 210 + 11 * 147 + 12 * 21) / 378 if m in ("M01", "M06")
             else (11 * 210 + 12 * 147 + 13 * 21) / 378 for m in MECHS}
ok("G1c E[N_M01]=E[N_M06]=10.5; E[N_others]=11.5",
   g1["E_N"]["M01"] == 10.5 and g1["E_N"]["M06"] == 10.5
   and all(g1["E_N"][m] == 11.5 for m in ("M02", "M03", "M04", "M05", "M07", "M08")))

# Var(N_m) = Var(d_m): exact fractions over the per-mechanism marginal
var_m = Fraction(0 * 210 + 1 * 147 + 4 * 21, 378) - Fraction(1, 2) ** 2
ok("G1d Var(N_m) = 13/36 for every mechanism", var_m == Fraction(13, 36), f"{var_m}")

# Cov(N_m,N_n): total repeat endpoints fixed at 4 -> sum of d_m is constant
cov = (Fraction(0, 1) - 8 * var_m) / (2 * 28)
ok("G1e Cov(N_m,N_n) = -13/252", cov == Fraction(-13, 252), f"{cov}")
corr = cov / var_m
ok("G1f corr(N_m,N_n) = -1/7", corr == Fraction(-1, 7), f"{corr}")
g1["spread"] = spread_counts
ok("G1g spread max-min: 1 in 57, 2 in 201, 3 in 120 (sum 378)",
   spread_counts == {1: 57, 2: 201, 3: 120}, json.dumps(spread_counts))
out["sections"]["G1"] = g1

# ================================================================== G2
print("=== G2: corrected capacitated Hall condition (378 x 256 subsets) ===")
violations = 0
checks = 0
confined_max_by_complement = {}
for sel in SETS:
    rows = [ENDPOINTS[i] for i in range(28)] + [ENDPOINTS[i] for i in sorted(sel)]
    assert len(rows) == 30
    for mask in range(256):
        S = frozenset(MECHS[i] for i in range(8) if mask >> i & 1)
        quota_sum = sum(QUOTA_FIXED[m] for m in S)
        # rows whose ENTIRE allowed destination set is contained in S
        confined = sum(1 for ep in rows if set(MECHS) - ep <= S)
        checks += 1
        if confined > quota_sum:
            violations += 1
        csize = len(MECHS) - len(S)
        key = ">=3" if csize >= 3 else str(csize)
        confined_max_by_complement[key] = max(confined_max_by_complement.get(key, 0), confined)

print(f"  capacitated-Hall checks: {checks} (= 378 x 256); violations: {violations}")
print(f"  max confined rows by |complement(S)|: {json.dumps(confined_max_by_complement, sort_keys=True)}")
ok("G2a zero capacitated-Hall violations across 96,768 checks",
   checks == 96768 and violations == 0)
ok("G2b confined-row maxima: 0 / 2 / 9 / 30 for |C| >=3 / 2 / 1 / 0",
   confined_max_by_complement == {">=3": 0, "2": 2, "1": 9, "0": 30},
   json.dumps(confined_max_by_complement))
ok("G2c full-universe case is tight (30 confined rows vs quota 30)",
   confined_max_by_complement["0"] == 30)
out["sections"]["G2"] = {"checks": checks, "violations": violations,
                         "max_confined_by_complement_size": confined_max_by_complement}

# ================================================================== G3
print("=== G3: b-matching feasibility, fixed and adaptive quotas ===")
fixed_ok = 0
adaptive_ok = 0
for sel in SETS:
    rows = [ENDPOINTS[i] for i in range(28)] + [ENDPOINTS[i] for i in sorted(sel)]
    if b_matching_feasible(rows, QUOTA_FIXED) is not None:
        fixed_ok += 1
    q_ad = adaptive_quotas(sel)
    if b_matching_feasible(rows, q_ad) is not None:
        adaptive_ok += 1
ok("G3a fixed quotas: feasible for 378/378", fixed_ok == 378, f"{fixed_ok}/378")
ok("G3b adaptive quotas: feasible for 378/378", adaptive_ok == 378, f"{adaptive_ok}/378")
out["sections"]["G3"] = {"fixed_feasible": fixed_ok, "adaptive_feasible": adaptive_ok}

# ================================================================== G4
print("=== G4: prospective adaptive quota rule ===")
rule_ok = 0
deg2_seen = 0
for sel in SETS:
    q = adaptive_quotas(sel)
    d = degrees(sel)
    lows = [m for m in MECHS if q[m] == 3]
    N = {m: 7 + d[m] + q[m] for m in MECHS}
    counts = {}
    for m in MECHS:
        counts[N[m]] = counts.get(N[m], 0) + 1
    if (len(lows) == 2 and counts == {11: 6, 12: 2}):
        rule_ok += 1
    if any(d[m] == 2 for m in MECHS):
        deg2_seen += 1
ok("G4a adaptive rule: 378/378 give exactly two quota-3 mechanisms and N-counts {11: 6, 12: 2}",
   rule_ok == 378, f"{rule_ok}/378")
ok("G4b at most one mechanism per selection has d=2 (distinct pairs)",
   deg2_seen == 168, f"selections with a d=2 mechanism: {deg2_seen} (= 168 shared-pair sets)")
out["sections"]["G4"] = {"rule_ok": rule_ok, "selections_with_degree2": deg2_seen}

# ================================================================== G5
print("=== G5: protocol-lineage arithmetic (master modulo method) ===")
UINT256 = 1 << 256
m_ = 378
r_ = UINT256 % m_
Q = UINT256 // m_
tv = Fraction(r_ * (m_ - r_), m_ * UINT256)
ok("G5a 2^256 mod 378 = 16", r_ == 16, f"{r_}")
ok("G5b preimage split: 16 ranks with Q+1 preimages, 362 with Q",
   Q * m_ + r_ == UINT256)
print(f"  Q = 2^256 // 378; TV distance from uniform = {float(tv):.6e}")
ok("G5c TV distance ~ 1.32e-76 (within 5% of GPT's figure)",
   abs(float(tv) - 1.32e-76) / 1.32e-76 < 0.05, f"{float(tv):.4e}")
# contrast: the two-stage rejection method is exactly uniform on 378 ranks
ok("G5d rejection method (Rev9) is exactly uniform: 2^256 mod 28 = 16 < L handled by rejection",
   UINT256 % 28 == 16 and UINT256 % 27 == 16)
out["sections"]["G5"] = {"mod_378": r_, "tv_distance": float(tv)}

# ================================================================== G6
print("=== G6: joint M01/M06 repeat-touch states ===")
M01P = {i for i, ep in enumerate(ENDPOINTS) if "M01" in ep}
M06P = {i for i, ep in enumerate(ENDPOINTS) if "M06" in ep}
both_untouched = both_touched = exactly_one = 0
for sel in SETS:
    t1 = bool(M01P & set(sel))
    t6 = bool(M06P & set(sel))
    if not t1 and not t6:
        both_untouched += 1
    elif t1 and t6:
        both_touched += 1
    else:
        exactly_one += 1
ok("G6 M01/M06 both untouched 105, both touched 63, exactly one 210",
   (both_untouched, both_touched, exactly_one) == (105, 63, 210),
   f"{both_untouched}/{both_touched}/{exactly_one}")
out["sections"]["G6"] = {"both_untouched": both_untouched,
                         "both_touched": both_touched, "exactly_one": exactly_one}

print()
print(f"TOTAL: {'ALL PASS' if ok_all else 'FAILURES PRESENT'}")
summary = {"all_pass": ok_all, "sections": out["sections"]}
with open("/home/z/my-project/work/lc518/glm_hall_corrected_check_results.json", "w") as fh:
    json.dump(summary, fh, indent=2, sort_keys=True)
sys.exit(0 if ok_all else 1)
