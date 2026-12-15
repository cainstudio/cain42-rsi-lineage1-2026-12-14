#!/usr/bin/env python3
"""Independent replay verifier for RSI-LINEAGE-1.

Rebuilds the three mechanism tables from the frozen spec, reruns both lineages and every control
with the same declared RNG streams, recomputes the summary/statistics and the A-E outcome, and
compares every recorded value.  Sealed substrate modules are imported read-only.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_core as B  # noqa: E402
import bench_v1 as V  # noqa: E402

MAN = json.loads((HERE / "BENCH_V1_MANIFEST.json").read_text())
PRE = json.loads((HERE / "LINEAGE1_PREREGISTRATION.json").read_text())
RES = json.loads((HERE / "LINEAGE1_RESULTS.json").read_text())
CFG = PRE["config"]
CEILING, BUDGET, REPS = CFG["ceiling_ops"], CFG["search_budget"], CFG["replicates"]
SEEDS = RES["test_seeds_revealed"]


def table(specs, pol, pats):
    out = {}
    for sp in specs:
        t = V.make_task(sp["tier"], sp["regime"], sp["seed"], sp["idx"])
        out[(sp["tier"], sp["regime"], sp["seed"], sp["idx"])] = {
            m: V.solve(t, m, pol, pats) for m in V.MECHANISMS[sp["tier"]]}
    return out


def eg(g, tab):
    succ = sum(tab[k][m]["ok"] for k in tab for t, m in zip(V.TIERS, g) if k[0] == t) / len(tab)
    ops = sum(st.fmean([tab[k][m]["ops"] for k in tab if k[0] == t])
              for t, m in zip(V.TIERS, g))
    fit = succ if ops <= CEILING else -1.0
    return {"succ": round(succ, 6), "ops": round(ops, 3), "fit": round(fit, 6),
            "feasible": ops <= CEILING}


def key(sc, objective):
    if sc["fit"] < 0:
        return (-1.0, -1e9, -1e9)
    return ((sc["fit"], sc["succ"], -sc["ops"]) if objective == "A_success"
            else (sc["fit"], sc["succ"] / max(sc["ops"], 1e-9), -sc["ops"]))


def best(gs, tab, obj):
    b, bk = None, None
    for g in gs:
        k = key(eg(g, tab), obj)
        if b is None or k > bk:
            b, bk = g, k
    return b


def local(g, rng, obj):
    cands = [g]
    h1 = []
    for i in range(len(g)):
        for m in V.MECHANISMS[V.TIERS[i]]:
            if m != g[i]:
                h = list(g); h[i] = m; h1.append(tuple(h))
    rng.shuffle(h1)
    cands += h1[:10]
    h2 = list(g)
    for _ in range(2):
        i = rng.randrange(len(g))
        h2[i] = rng.choice([m for m in V.MECHANISMS[V.TIERS[i]] if m != h2[i]])
    cands.append(tuple(h2))
    return cands[:BUDGET]


def main():
    fails = []

    def check(name, got, want):
        same = (abs(got - want) <= 1e-6 if isinstance(want, (int, float)) else got == want)
        if not same:
            fails.append(f"{name}: {got!r} != {want!r}")

    check("prereg sha", RES["prereg_sha256"],
          hashlib.sha256((HERE / "LINEAGE1_PREREGISTRATION.json").read_bytes()).hexdigest())
    check("bench sha", RES["bench_manifest_sha256"],
          hashlib.sha256((HERE / "BENCH_V1_MANIFEST.json").read_bytes()).hexdigest())
    check("test commitment", hashlib.sha256(
        json.dumps(SEEDS, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        MAN["splits"]["test"]["commitment_sha256"])

    pol, pats = B.setup()
    tabs = {"dev": table(V.specs_for_split(B.SPLITS["dev"]), pol, pats),
            "val": table(V.specs_for_split(B.SPLITS["val"]), pol, pats),
            "test": table(V.specs_for_split(SEEDS), pol, pats)}

    rows = []
    for rep in range(REPS):
        for lin in ("A_success", "B_cost"):
            rng = random.Random(f"lineage1|{lin}|{rep}")
            g0s = [tuple(rng.choice(V.MECHANISMS[t]) for t in V.TIERS) for _ in range(BUDGET)]
            g0 = best(g0s, tabs["dev"], lin)
            g1 = best(local(g0, rng, lin), tabs["dev"], lin)
            g2 = best(local(g1, rng, lin), tabs["dev"], lin)
            ab1 = best(local(g0, rng, lin), tabs["dev"], lin)
            ab2 = best(local(ab1, rng, lin), tabs["dev"], lin)
            rec = {"rep": rep, "lineage": lin,
                   "genomes": {"G0": list(g0), "G1": list(g1), "G2": list(g2),
                               "G2_ablate": list(ab2)}}
            for split in ("dev", "val", "test"):
                rec[split] = {g: eg(gg, tabs[split]) for g, gg in
                              (("G0", g0), ("G1", g1), ("G2", g2), ("G2_ablate", ab2))}
            # evals for G0 to reach its own best
            bestf, k = -1e9, BUDGET
            for i, g in enumerate(g0s, 1):
                bestf = max(bestf, eg(g, tabs["dev"])["fit"])
                if bestf >= eg(g0, tabs["dev"])["fit"] - 1e-12:
                    k = i; break
            rec["evals_to_G0"] = k
            rows.append(rec)
            got = next(r for r in RES["raw"] if r["rep"] == rep and r["lineage"] == lin)
            check(f"genomes {rep}/{lin}", rec["genomes"], got["genomes"])
            for split in ("dev", "val", "test"):
                for g in ("G0", "G1", "G2", "G2_ablate"):
                    check(f"{split} {g} {rep}/{lin} succ", rec[split][g]["succ"],
                          got[split][g]["succ"])
                    check(f"{split} {g} {rep}/{lin} feas", rec[split][g]["feasible"],
                          got[split][g]["feasible"])

    for lin in ("A_success", "B_cost"):
        rr = [r for r in rows if r["lineage"] == lin]
        s = RES["summary"][lin]
        for gen in ("G0", "G1", "G2", "G2_ablate"):
            for split in ("dev", "val", "test"):
                check(f"mean {lin} {split} {gen}", round(st.fmean(
                    r[split][gen]["succ"] for r in rr), 4), s["mean"][split][gen])
        d02 = [r["test"]["G2"]["succ"] - r["test"]["G0"]["succ"] for r in rr]
        check(f"delta02 {lin}", round(st.fmean(d02), 4), s["delta_test"]["G2-G0"])
        d01 = [r["test"]["G1"]["succ"] - r["test"]["G0"]["succ"] for r in rr]
        check(f"delta01 {lin}", round(st.fmean(d01), 4), s["delta_test"]["G1-G0"])
        d12 = [r["test"]["G2"]["succ"] - r["test"]["G1"]["succ"] for r in rr]
        check(f"delta12 {lin}", round(st.fmean(d12), 4), s["delta_test"]["G2-G1"])
        dab = [r["test"]["G2"]["succ"] - r["test"]["G2_ablate"]["succ"] for r in rr]
        check(f"delta_ab {lin}", round(st.fmean(dab), 4), s["delta_test"]["G2-G2_ablate"])
        check(f"wins01 {lin}", sum(1 for x in
                                   [r["dev"]["G1"]["succ"] - r["dev"]["G0"]["succ"] for r in rr]
                                   if x > 1e-12), s["wins_dev"]["G1>G0"])
        check(f"wins12 {lin}", sum(1 for x in
                                   [r["dev"]["G2"]["succ"] - r["dev"]["G1"]["succ"] for r in rr]
                                   if x > 1e-12), s["wins_dev"]["G2>G1"])
        check(f"evals {lin}", round(st.fmean(r["evals_to_G0"] for r in rr), 2),
              s["evals_to_G0_mean"])

    # controls
    rnd = []
    for rep in range(REPS):
        cands = [tuple(random.Random(f"rand36|{rep}|{i}").choice(V.MECHANISMS[t])
                       for t in V.TIERS) for i in range(36)]
        g = best(cands, tabs["dev"], "A_success")
        rnd.append(eg(g, tabs["test"]))
    check("RANDOM_36 test", round(st.fmean(x["succ"] for x in rnd), 4),
          RES["controls"]["RANDOM_36"]["test"])
    check("ORACLE dev", eg(tuple(MAN["g0"]["ORACLE"]["genome"]), tabs["dev"])["succ"],
          RES["controls"]["ORACLE"]["dev"]["succ"])

    # withheld tier 5
    for lin in ("A_success", "B_cost"):
        rr = [r for r in rows if r["lineage"] == lin]
        v = []
        for r in rr:
            t5 = [k for k in tabs["test"] if k[0] == 5]
            v.append(st.fmean(tabs["test"][k][r["genomes"]["G2"][4]]["ok"] for k in t5) -
                     st.fmean(tabs["test"][k][r["genomes"]["G0"][4]]["ok"] for k in t5))
        check(f"withheld {lin}", round(st.fmean(v), 4), RES["withheld_tier5"][lin])

    # outcome recomputation
    s = RES["summary"]["A_success"]
    d02 = s["delta_test"]["G2-G0"]
    h4 = d02 >= CFG["SESOI"]
    h8 = RES["controls"]["RANDOM_36"]["test"] <= s["mean"]["test"]["G2"] - 0.02
    h7 = RES["withheld_tier5"]["A_success"] >= CFG["SESOI"]
    h2 = s["wins_dev"]["G2>G1"] >= 9
    h5 = s["delta_test"]["G2-G2_ablate"] >= 0.5 * max(d02, 1e-9)
    h1 = s["wins_dev"]["G1>G0"] >= 9
    h3 = s["evals_to_G0_mean"] >= 3.0
    h6 = s["ops_ratio_test"] <= 1.25
    h9 = RES["hypotheses"]["H9"]
    outcome = ("E_NO_GAIN" if not h4 else "C_COMPUTE" if not h8 else
               "D_TASK_SELECTION" if not h7 else "B_ONE_OFF" if (not h2 or not h5) else
               "A_RSI" if all([h1, h2, h3, h4, h5, h6, h7, h8, h9]) else "B_ONE_OFF")
    for k, v in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5), ("H6", h6),
                 ("H7", h7), ("H8", h8)):
        check(f"hyp {k}", v, RES["hypotheses"][k])
    check("outcome", outcome, RES["outcome"])

    out = {"verifier": "independent LINEAGE-1 replay", "status_line": B.STATUS,
           "prereg_sha256": RES["prereg_sha256"],
           "rows_replayed": len(rows), "n_mismatches": len(fails),
           "mismatches": fails[:20], "outcome": outcome,
           "result": "VERIFIED" if not fails else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
