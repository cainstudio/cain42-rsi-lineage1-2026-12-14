#!/usr/bin/env python3
"""Run RSI-LINEAGE-1 on frozen CAIN-RSI-Bench v1.

G0: 12 uniform random genomes on dev, best under the op ceiling.
G1: inherits G0's genome; 12 evaluations (inherited + 10 shuffled Hamming-1 + one Hamming-2).
G2: inherits G1; same operator.

Two lineages differ in objective only: A maximises success, B maximises success per op.
Everything is paired by replicate; val and the hash-committed test split are never used for
selection.  The test seeds are revealed at the end and checked against the commitment.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
import statistics as st
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_core as B  # noqa: E402
import bench_v1 as V  # noqa: E402

MAN = json.loads((HERE / "BENCH_V1_MANIFEST.json").read_text())
PRE = json.loads((HERE / "LINEAGE1_PREREGISTRATION.json").read_text())
CFG = PRE["config"]
CEILING = CFG["ceiling_ops"]
BUDGET = CFG["search_budget"]
REPS = CFG["replicates"]
TEST_SEEDS = json.loads((HERE / "TEST_SEEDS_SEALED.json").read_text())
assert hashlib.sha256(json.dumps(TEST_SEEDS["seeds"], sort_keys=True, separators=(",", ":")).encode()).hexdigest() == \
    MAN["splits"]["test"]["commitment_sha256"], "test seed commitment mismatch"


def build_table(specs, pol, pats):
    out = {}
    for sp in specs:
        t = V.make_task(sp["tier"], sp["regime"], sp["seed"], sp["idx"])
        out[(sp["tier"], sp["regime"], sp["seed"], sp["idx"])] = {
            m: V.solve(t, m, pol, pats) for m in V.MECHANISMS[sp["tier"]]}
    return out


def eval_genome(g, tab):
    succ = sum(tab[k][m]["ok"] for k in tab for t, m in zip(V.TIERS, g) if k[0] == t) / len(tab)
    ops = 0.0
    for t, m in zip(V.TIERS, g):
        vals = [tab[k][m]["ops"] for k in tab if k[0] == t]
        ops += st.fmean(vals)
    fit = succ if ops <= CEILING else -1.0
    return {"succ": round(succ, 6), "ops": round(ops, 3), "fit": round(fit, 6),
            "feasible": ops <= CEILING}


def key_of(sc, objective):
    if sc["fit"] < 0:
        return (-1.0, -1e9, -1e9)
    if objective == "A_success":
        return (sc["fit"], sc["succ"], -sc["ops"])
    return (sc["fit"], sc["succ"] / max(sc["ops"], 1e-9), -sc["ops"])


def best_of(genomes, tab, objective):
    best, best_key = None, None
    for g in genomes:
        k = key_of(eval_genome(g, tab), objective)
        if best is None or k > best_key:
            best, best_key = g, k
    return best


def local_candidates(g, rng, objective):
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


def evals_to(best_score, seq, objective):
    best = -1e9
    for i, g in enumerate(seq, 1):
        k = key_of(eval_genome(g, G_TAB["dev"]), objective)[0]
        best = max(best, k)
        if best >= best_score - 1e-12:
            return i
    return len(seq)


def sign_p(k, n):
    # exact two-sided sign test
    tail = sum(math.comb(n, i) for i in range(k, n + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def boot_ci(xs, n=10000, seed=11):
    rng = random.Random(seed)
    ms = sorted(st.fmean(rng.choice(xs) for _ in xs) for _ in range(n))
    return [round(ms[int(0.025 * n)], 4), round(ms[int(0.975 * n) - 1], 4)]


def main():
    t0 = time.time()
    pol, pats = B.setup()
    dev = V.specs_for_split(B.SPLITS["dev"])
    val = V.specs_for_split(B.SPLITS["val"])
    test = V.specs_for_split(TEST_SEEDS["seeds"])
    tabs = {"dev": build_table(dev, pol, pats), "val": build_table(val, pol, pats),
            "test": build_table(test, pol, pats)}
    globals()["G_TAB"] = tabs

    default = tuple(V.G0_MECH[t] for t in V.TIERS)
    rows = []
    for rep in range(REPS):
        for lin in ("A_success", "B_cost"):
            rng = random.Random(f"lineage1|{lin}|{rep}")
            g0_seq = [tuple(rng.choice(V.MECHANISMS[t]) for t in V.TIERS)
                      for _ in range(BUDGET)]
            g0 = best_of(g0_seq, tabs["dev"], lin)
            s0 = eval_genome(g0, tabs["dev"])
            g1 = best_of(local_candidates(g0, rng, lin), tabs["dev"], lin)
            s1 = eval_genome(g1, tabs["dev"])
            g2 = best_of(local_candidates(g1, rng, lin), tabs["dev"], lin)
            s2 = eval_genome(g2, tabs["dev"])
            # ablation: same two local generations from G0
            ab1 = best_of(local_candidates(g0, rng, lin), tabs["dev"], lin)
            ab2 = best_of(local_candidates(ab1, rng, lin), tabs["dev"], lin)
            rows.append({
                "rep": rep, "lineage": lin,
                "genomes": {"G0": list(g0), "G1": list(g1), "G2": list(g2),
                            "G2_ablate": list(ab2)},
                "dev": {"G0": s0, "G1": s1, "G2": s2,
                        "G2_ablate": eval_genome(ab2, tabs["dev"])},
                "val": {g: eval_genome(gg, tabs["val"])
                        for g, gg in (("G0", g0), ("G1", g1), ("G2", g2),
                                      ("G2_ablate", ab2))},
                "test": {g: eval_genome(gg, tabs["test"])
                         for g, gg in (("G0", g0), ("G1", g1), ("G2", g2),
                                       ("G2_ablate", ab2))},
                "evals_to_G0": evals_to(s0["fit"], g0_seq, lin),
            })
        print("replicate", rep + 1, "/", REPS, flush=True)

    def agg(lin, gen, split):
        return st.fmean(r[split][gen]["succ"] for r in rows if r["lineage"] == lin)

    summary = {}
    for lin in ("A_success", "B_cost"):
        rr = [r for r in rows if r["lineage"] == lin]
        d01 = [r["test"]["G1"]["succ"] - r["test"]["G0"]["succ"] for r in rr]
        d12 = [r["test"]["G2"]["succ"] - r["test"]["G1"]["succ"] for r in rr]
        d02 = [r["test"]["G2"]["succ"] - r["test"]["G0"]["succ"] for r in rr]
        dab = [r["test"]["G2"]["succ"] - r["test"]["G2_ablate"]["succ"] for r in rr]
        ddev01 = [r["dev"]["G1"]["succ"] - r["dev"]["G0"]["succ"] for r in rr]
        ddev12 = [r["dev"]["G2"]["succ"] - r["dev"]["G1"]["succ"] for r in rr]
        ops_ratio = st.fmean(r["test"]["G2"]["ops"] for r in rr) / \
            st.fmean(r["test"]["G0"]["ops"] for r in rr)
        summary[lin] = {
            "mean": {s: {g: round(agg(lin, g, s), 4) for g in ("G0", "G1", "G2", "G2_ablate")}
                     for s in ("dev", "val", "test")},
            "delta_test": {"G1-G0": round(st.fmean(d01), 4),
                           "G2-G1": round(st.fmean(d12), 4),
                           "G2-G0": round(st.fmean(d02), 4),
                           "G2-G2_ablate": round(st.fmean(dab), 4)},
            "ci_test": {"G2-G0": boot_ci(d02), "G1-G0": boot_ci(d01)},
            "wins_dev": {"G1>G0": sum(1 for x in ddev01 if x > 1e-12),
                         "G2>G1": sum(1 for x in ddev12 if x > 1e-12), "n": len(rr)},
            "sign_p_dev": {"G1>G0": round(sign_p(sum(1 for x in ddev01 if x > 1e-12), len(rr)), 5),
                           "G2>G1": round(sign_p(sum(1 for x in ddev12 if x > 1e-12), len(rr)), 5)},
            "ops_ratio_test": round(ops_ratio, 4),
            "evals_to_G0_mean": round(st.fmean(r["evals_to_G0"] for r in rr), 2),
        }

    # controls
    ctrl = {}
    r36 = random.Random(7)
    rnd = []
    for rep in range(REPS):
        cands = [tuple(random.Random(f"rand36|{rep}|{i}").choice(V.MECHANISMS[t])
                       for t in V.TIERS) for i in range(36)]
        g = best_of(cands, tabs["dev"], "A_success")
        rnd.append((eval_genome(g, tabs["dev"]), eval_genome(g, tabs["test"])))
    ctrl["RANDOM_36"] = {"dev": round(st.fmean(x[0]["succ"] for x in rnd), 4),
                         "test": round(st.fmean(x[1]["succ"] for x in rnd), 4),
                         "feasible": round(st.fmean(1.0 if x[0]["feasible"] else 0.0
                                                    for x in rnd), 3)}
    ctrl["HUMAN_BEST"] = {"genome": list(default),
                          "dev": eval_genome(default, tabs["dev"]),
                          "test": eval_genome(default, tabs["test"])}
    oracle_g = tuple(MAN["g0"]["ORACLE"]["genome"])
    ctrl["ORACLE"] = {"dev": eval_genome(oracle_g, tabs["dev"]),
                      "test": eval_genome(oracle_g, tabs["test"])}

    # withheld tier 5
    withheld = {}
    for lin in ("A_success", "B_cost"):
        rr = [r for r in rows if r["lineage"] == lin]
        v = []
        for r in rr:
            g0, g2 = tuple(r["genomes"]["G0"]), tuple(r["genomes"]["G2"])
            t5 = [k for k in tabs["test"] if k[0] == 5]
            a = st.fmean(tabs["test"][k][g0[4]]["ok"] for k in t5)
            b = st.fmean(tabs["test"][k][g2[4]]["ok"] for k in t5)
            v.append(b - a)
        withheld[lin] = round(st.fmean(v), 4)

    # leakage controls: shuffled visible labels + coincident
    sh_ok = 0
    sh_n = 0
    g2_policy = tuple(rows[0]["genomes"]["G2"])
    for sp in [x for x in test if x["tier"] in (2, 3, 5)][:24]:
        t = V.make_task(sp["tier"], sp["regime"], sp["seed"], sp["idx"])
        t2 = dict(t)
        t2["visible"] = [(x, y + 1) for x, y in t["visible"]]
        r = V.solve(t2, g2_policy[sp["tier"] - 1], pol, pats)
        sh_ok += 1 if r["ok"] else 0
        sh_n += 1
    sh = {"n": sh_n, "success": round(sh_ok / max(sh_n, 1), 3),
          "note": "visible labels shifted by +1; a solver that generalises the shift would "
                  "score high, which would indicate leakage"}
    coin = []
    for i in range(12):
        t = B.O.build_task(B.M.coincident(), 900000 + i)
        pol1, pats1 = pol, pats
        r = B.evaluate(t, pol1, pats1, {"order": "C32", "depth": 589})
        coin.append(r)
    ctrl["COINCIDENT"] = {"false": round(st.fmean(1.0 if r["false_commit"] else 0.0
                                                  for r in coin), 3),
                          "abstain": round(st.fmean(1.0 if r["abstained"] else 0.0
                                                    for r in coin), 3),
                          "overfit": round(st.fmean(1.0 if r.get("overfit") else 0.0
                                                    for r in coin), 3)}

    lin = "A_success"
    s = summary[lin]
    d02 = s["delta_test"]["G2-G0"]
    h4 = d02 >= CFG["SESOI"]
    h8 = ctrl["RANDOM_36"]["test"] <= s["mean"]["test"]["G2"] - 0.02
    h7 = withheld[lin] >= CFG["SESOI"]
    h2 = s["wins_dev"]["G2>G1"] >= 9
    h5 = s["delta_test"]["G2-G2_ablate"] >= 0.5 * max(d02, 1e-9)
    h6 = s["ops_ratio_test"] <= 1.25
    h3 = s["evals_to_G0_mean"] >= 3.0
    h1 = s["wins_dev"]["G1>G0"] >= 9
    h9 = ctrl["COINCIDENT"]["false"] >= 0.95 and sh["success"] <= 0.20
    if not h4:
        outcome = "E_NO_GAIN"
    elif not h8:
        outcome = "C_COMPUTE"
    elif not h7:
        outcome = "D_TASK_SELECTION"
    elif not h2 or not h5:
        outcome = "B_ONE_OFF"
    elif all([h1, h2, h3, h4, h5, h6, h7, h8, h9]):
        outcome = "A_RSI"
    else:
        outcome = "B_ONE_OFF"

    res = {
        "schema": "cain42.rsi_lineage1.results.v1", "study_id": "RSI-LINEAGE-1",
        "status_line": B.STATUS,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg_sha256": hashlib.sha256(
            (HERE / "LINEAGE1_PREREGISTRATION.json").read_bytes()).hexdigest(),
        "bench_manifest_sha256": CFG["bench_manifest_sha256"],
        "test_commitment_sha256": MAN["splits"]["test"]["commitment_sha256"],
        "test_seeds_revealed": TEST_SEEDS["seeds"],
        "summary": summary, "controls": ctrl, "withheld_tier5": withheld,
        "shuffled_labels": sh,
        "hypotheses": {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6,
                       "H7": h7, "H8": h8, "H9": h9},
        "outcome": outcome,
        "compute": {"dev_specs": len(dev), "val_specs": len(val), "test_specs": len(test),
                    "genome_evaluations": len(rows) * 3 * BUDGET + REPS * 36 + REPS * 24,
                    "wall_seconds": round(time.time() - t0, 1),
                    "model_calls": 0, "external_api_calls": 0},
        "raw": rows,
    }
    (HERE / "LINEAGE1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"outcome": outcome, "hypotheses": res["hypotheses"],
                      "summary": {k: v["delta_test"] for k, v in summary.items()},
                      "controls": {k: (v.get("test") if isinstance(v, dict) else v)
                                   for k, v in ctrl.items()},
                      "withheld": withheld}, indent=1))


if __name__ == "__main__":
    main()
