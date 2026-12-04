#!/usr/bin/env python3
"""LC518 R2 allocation feasibility — GLM independent verification.

Verifies, for every one of the 378 possible C2 selections, the deterministic
allocation-application rules fixed in
reviews/LC518_R2_C2_SELECTION_PREREGISTRATION_2026-11-27.md (SHA-256
ae12ec716ac3c664e996235e828551b2f2b42d5b2326a5d1548de5c6fd892a7a):

  Rule 1  one extra row freed per unselected old repeated pair
          (source rows: FRESH-PAIR-07/G01/K1, FRESH-PAIR-14/G29/K5 for M01/M08;
           FRESH-PAIR-09/G02/K1, FRESH-PAIR-29/G09/K2 for M02/M04)
  Rule 2  extra assignment family differs from the new pair's base-row family;
          lexicographically smallest tuple of source parent IDs in selected-pair
          order; base families are archive-dependent -> worst-case over K1..K5
  Rule 4  S-extra quotas M01=3 M06=3 others=4; no S_extra equal to either pair
          endpoint of its row; fallback = complete 30-row reassignment.

Archive-dependent quantities (which archive row is base vs extra, actual base
families, original S_extra values) are treated as worst-case variables; the
results are therefore conditional on the recorded rules, not on archive bytes.
"""
import json
import sys
from itertools import combinations

UNIVERSE = [f"M{l:02d}/M{r:02d}" for l in range(1, 9) for r in range(l + 1, 9)]
PAIR_INDEX = {p: i for i, p in enumerate(UNIVERSE)}
OP1, OP2 = "M01/M08", "M02/M04"
OLD_PAIRS = [OP1, OP2]

SOURCE_ROWS = {
    OP1: [("G01", "K1"), ("G29", "K5")],   # FRESH-PAIR-07, FRESH-PAIR-14
    OP2: [("G02", "K1"), ("G09", "K2")],   # FRESH-PAIR-09, FRESH-PAIR-29
}
QUOTA = {"M01": 3, "M06": 3, "M02": 4, "M03": 4, "M04": 4, "M05": 4, "M07": 4, "M08": 4}
MECHS = sorted(QUOTA, key=lambda m: int(m[1:]))
FAMILIES = ["K1", "K2", "K3", "K4", "K5"]
assert sum(QUOTA.values()) == 30

SETS = list(combinations(range(28), 2))    # lexicographic combination order
assert len(SETS) == 378


def selected_pairs(sel):
    return sorted(sel)  # universe order == REPEAT-1, REPEAT-2


def repeat_order_pairs(sel):
    return [UNIVERSE[i] for i in sorted(sel)]


# ------------------------------------------------------------------ Rule 2
def rule2_one_new(new_pair, base_family, source_options):
    """One freed source row must have family != base family.
    Returns (feasible, lexicographically smallest parent id or None)."""
    valid = sorted(pid for pid, fam in source_options if fam != base_family)
    return (len(valid) > 0, valid[0] if valid else None)


def rule2_two_new(pairs_and_families):
    """Two new pairs (REPEAT order) with worst-case base families.
    Pool: exactly one freed row per unselected old pair; both rows of each old
    pair are candidate sources; assignment one-to-one onto the two new pairs.
    Enumerate candidate mappings, keep valid ones, return lexicographically
    smallest tuple of parent IDs in selected-pair order."""
    (p1, f1), (p2, f2) = pairs_and_families
    candidates = []
    for src1 in SOURCE_ROWS[OP1]:
        for src2 in SOURCE_ROWS[OP2]:
            for assign in ((src1, src2), (src2, src1)):
                (row_for_p1, row_for_p2) = assign
                if row_for_p1[1] != f1 and row_for_p2[1] != f2:
                    candidates.append((row_for_p1[0], row_for_p2[0]))
    if not candidates:
        return False, None
    return True, min(candidates)


def verify_rule2():
    scenarios = 0
    failures = []
    lex_min_sample = []
    one_case_keys = set()
    for sel in SETS:
        sel_pairs = repeat_order_pairs(sel)
        has_op1, has_op2 = OP1 in sel_pairs, OP2 in sel_pairs
        if has_op1 and has_op2:
            continue  # both retained: 0 new pairs, nothing to test
        if has_op1 != has_op2:
            new_pair = sel_pairs[0] if not has_op1 else sel_pairs[1]
            freed_old = OP2 if has_op1 else OP1
            key = (freed_old,)
            for bf in FAMILIES:
                ok, lex = rule2_one_new(new_pair, bf, SOURCE_ROWS[freed_old])
                scenarios += 1
                if not ok:
                    failures.append(("one-new", sel, new_pair, freed_old, bf))
                elif key not in one_case_keys:
                    one_case_keys.add(key)
                    lex_min_sample.append({"case": "one-new", "freed_old": freed_old,
                                           "base_family": bf, "new_pair": new_pair,
                                           "lex_min_parent": lex})
        else:
            for f1 in FAMILIES:
                for f2 in FAMILIES:
                    ok, lex = rule2_two_new([(sel_pairs[0], f1), (sel_pairs[1], f2)])
                    scenarios += 1
                    if not ok:
                        failures.append(("two-new", sel, sel_pairs, f1, f2))
                    elif len(lex_min_sample) < 3 and (f1, f2) == ("K1", "K1"):
                        lex_min_sample.append({"case": "two-new", "pairs": sel_pairs,
                                               "base_families": [f1, f2],
                                               "lex_min_parents": list(lex)})
    return scenarios, failures, lex_min_sample


# ------------------------------------------- Rule 4 fallback: full 30 rows
def rows_for_selection(sel):
    """30 rows: each of the 28 pairs once (base) + the two selected pairs again.
    Row identity is what constrains S_extra; positions are archive-dependent."""
    rows = [("base", UNIVERSE[i]) for i in range(28)]
    rows += [("repeat", UNIVERSE[i]) for i in sorted(sel)]
    return rows


class Matching:
    """Bipartite matching rows -> mechanism quota slots (Hopcroft-Karp)."""

    def __init__(self, rows, mech_list, quota):
        self.rows = rows
        self.adj = {}
        for ri, (_, pair) in enumerate(rows):
            a, b = pair.split("/")
            self.adj[ri] = [m for m in mech_list if m not in (a, b)]

    def perfect(self, blocked_row=None, forced=None):
        """Max matching; if perfect matching of all rows exists return dict.
        forced: {row_index: mech} pre-assignments; blocked_row: index to skip."""
        quota_left = dict(QUOTA)
        pair_of = {}
        for ri, mech in (forced or {}).items():
            quota_left[mech] -= 1
            if quota_left[mech] < 0:
                return None
            pair_of[ri] = mech
        match_slot = {}   # (mech, slot) -> row
        match_row = {}

        def try_k(ri, seen):
            for m in self.adj[ri]:
                if m in seen:
                    continue
                seen.add(m)
                for slot in range(quota_left[m]):
                    key = (m, slot)
                    if key not in match_slot or try_k(match_slot[key], seen):
                        match_slot[key] = ri
                        match_row[ri] = m
                        return True
            return False

        order = [ri for ri in range(len(self.rows)) if ri not in pair_of]
        for ri in order:
            if not try_k(ri, set()):
                return None
        return {**pair_of, **match_row}


def lex_smallest_sextra(rows):
    """Lexicographically smallest feasible S-extra assignment, rows in list
    order (archive-independent proxy for parent-ID order), mechanisms by
    numeric suffix. Greedy with feasibility look-ahead."""
    matcher = Matching(rows, MECHS, QUOTA)
    if matcher.perfect() is None:
        return None
    assignment = {}
    quota_left = dict(QUOTA)
    for ri in range(len(rows)):
        a, b = rows[ri][1].split("/")
        for m in MECHS:
            if m in (a, b) or quota_left[m] == 0:
                continue
            trial = Matching(rows, MECHS, QUOTA)
            forced = dict(assignment)
            forced[ri] = m
            if trial.perfect(forced=forced) is not None:
                assignment[ri] = m
                quota_left[m] -= 1
                break
        else:
            return None
    return assignment


def verify_hall_and_constructions():
    hall_failures = []
    construction_failures = []
    lex_failures = []
    bound_max_single_forbidden = 0
    bound_max_pair_forbidden = 0
    for sel in SETS:
        rows = rows_for_selection(sel)
        assert len(rows) == 30
        # Hall bounds
        for m in MECHS:
            forbidden = sum(1 for _, p in rows if m in p.split("/"))
            bound_max_single_forbidden = max(bound_max_single_forbidden, forbidden)
            if 30 - forbidden < QUOTA[m]:
                hall_failures.append(("single", sel, m))
        for m1, m2 in combinations(MECHS, 2):
            both = sum(1 for _, p in rows
                       if set(p.split("/")) <= {m1, m2})
            bound_max_pair_forbidden = max(bound_max_pair_forbidden, both)
            if 30 - both < QUOTA[m1] + QUOTA[m2]:
                hall_failures.append(("pair", sel, m1, m2))
        for k in range(3, 9):
            for subset in combinations(MECHS, k):
                # row unavailable to every m in S  <=>  S ⊆ endpoints(row);
                # endpoints has exactly 2 elements, so for |S| >= 3: always 0.
                blocked = sum(1 for _, p in rows if set(subset) <= set(p.split("/")))
                if blocked != 0:
                    hall_failures.append(("triple+", sel, subset, blocked))
                if 30 - blocked < sum(QUOTA[m] for m in subset):
                    hall_failures.append(("subset", sel, subset))
        # explicit perfect matching
        m = Matching(rows, MECHS, QUOTA)
        assignment = m.perfect()
        if assignment is None or len(assignment) != 30:
            construction_failures.append(sel)
            continue
        # verify constraints of the constructed assignment
        for ri, mech in assignment.items():
            a, b = rows[ri][1].split("/")
            if mech in (a, b):
                construction_failures.append((sel, ri, mech))
        from collections import Counter
        cnt = Counter(assignment.values())
        if any(cnt.get(mm, 0) != QUOTA[mm] for mm in MECHS):
            construction_failures.append((sel, "quota"))
        # lexicographically smallest (proxy row order)
        lex = lex_smallest_sextra(rows)
        if lex is None:
            lex_failures.append(sel)
    return (hall_failures, construction_failures, lex_failures,
            bound_max_single_forbidden, bound_max_pair_forbidden)


scenarios, rule2_failures, lex_min_sample = verify_rule2()
print(f"Rule-2 family scenarios tested: {scenarios} "
      f"(expect 52*5 + 325*25 = {52*5 + 325*25})")
print(f"Rule-2 failures: {len(rule2_failures)}")
print(f"Rule-2 lexicographic-minimum samples: {json.dumps(lex_min_sample, indent=2)}")

hall_f, constr_f, lex_f, max_single, max_pair = verify_hall_and_constructions()
print(f"Hall-bound max single-mechanism forbidden rows: {max_single} (bound 9)")
print(f"Hall-bound max two-mechanism jointly-forbidden rows: {max_pair} (bound 2)")
print(f"Hall violations: {len(hall_f)}")
print(f"Explicit perfect-matchings constructed: {378 - len(constr_f)}/378; failures {len(constr_f)}")
print(f"Lexicographic-minimal S-extra constructions: {378 - len(lex_f)}/378; failures {len(lex_f)}")

out = {
    "rule2_scenarios": scenarios,
    "rule2_failures": len(rule2_failures),
    "rule2_lex_min_samples": lex_min_sample,
    "hall_max_single_forbidden": max_single,
    "hall_max_pair_forbidden": max_pair,
    "hall_violations": len(hall_f),
    "explicit_matchings": 378 - len(constr_f),
    "matching_failures": len(constr_f),
    "lex_min_sextra": 378 - len(lex_f),
    "lex_min_failures": len(lex_f),
}
with open("/home/z/my-project/work/lc518/glm_feasibility_results.json", "w") as fh:
    json.dump(out, fh, indent=2)
fails = bool(rule2_failures or hall_f or constr_f or lex_f)
print("OVERALL:", "FAIL" if fails else "PASS")
sys.exit(1 if fails else 0)
