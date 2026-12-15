#!/usr/bin/env python3
"""Freeze CAIN-RSI-Bench v1 (five tiers) and the G0 baseline stack.

Files:
  BENCH_V1_MANIFEST.json   frozen bench spec, splits, ceiling, digests, code hashes
  G0_BASELINE_STACK.json   G0_BASELINE / HUMAN_BEST / RANDOM_MECHANISM / ORACLE dev+val
  MECH_TABLE_DIGEST.json   digest of the per-(task,mechanism) result table
  TEST_SEEDS_SEALED.json   12 test seeds, committed by hash and NOT committed to git

The mechanism table (task x mechanism -> ok, ops) is precomputed once and cached; any genome is
then a table lookup.  The LINEAGE-1 policies are charged only for the genome evaluations they
request, and that count is reported.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import random
import secrets
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_core as B  # noqa: E402
import bench_v1 as V  # noqa: E402

SRC = Path("/root/cain-studio-platform/cain/meta_evo_v10")
CEILING = 280
BUDGET = 12


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def canned(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"))


def main():
    pol, pats = B.setup()
    dev = V.specs_for_split(B.SPLITS["dev"])
    val = V.specs_for_split(B.SPLITS["val"])

    while True:
        test_seeds = sorted({secrets.randbelow(8_000_000) + 1_000_000 for _ in range(12)})
        if len(test_seeds) == 12:
            break
    commitment = hashlib.sha256(canned(test_seeds).encode()).hexdigest()
    (HERE / "TEST_SEEDS_SEALED.json").write_text(json.dumps({
        "commitment": commitment, "seeds": test_seeds,
        "note": "Revealed only in the LINEAGE-1 results commit."}, indent=1) + "\n")

    def table(specs):
        out = {}
        for sp in specs:
            t = V.make_task(sp["tier"], sp["regime"], sp["seed"], sp["idx"])
            row = {}
            for m in V.MECHANISMS[sp["tier"]]:
                r = V.solve(t, m, pol, pats)
                row[m] = [bool(r["ok"]), int(r["ops"])]
            out[(sp["tier"], sp["regime"], sp["seed"], sp["idx"])] = row
        return out

    t0 = time.time()
    dev_table = table(dev)
    val_table = table(val)
    digest = {name: hashlib.sha256(canned({str(k): v for k, v in tab.items()}).encode())
              .hexdigest() for name, tab in (("dev", dev_table), ("val", val_table))}

    def fit(genome, tab):
        succ = sum(tab[k][m][0] for k in tab for t, m in zip(V.TIERS, genome)
                   if k[0] == t) / len(tab)
        ops = 0.0
        for t, m in zip(V.TIERS, genome):
            rows = [v[m][1] for k, v in tab.items() if k[0] == t]
            ops += sum(rows) / len(rows)
        return (succ if ops <= CEILING else -1.0), round(succ, 6), round(ops, 3)

    gens = list(itertools.product(*[V.MECHANISMS[t] for t in V.TIERS]))
    default = tuple(V.G0_MECH[t] for t in V.TIERS)
    scored = [(g,) + fit(g, dev_table) for g in gens]
    feasible = [x for x in scored if x[1] >= 0]
    oracle = max(feasible, key=lambda x: (x[2], -x[3]))
    def best_of(genomes):
        b = None
        for g in genomes:
            f, sc, op = fit(g, dev_table)
            key = (f, sc, -op)
            if b is None or key > b[0]:
                b = (key, g)
        return b[1]

    r12 = random.Random(20261214)
    g0_ref = best_of([tuple(r12.choice(V.MECHANISMS[t]) for t in V.TIERS) for _ in range(12)])
    r36 = random.Random(7)
    random_pick = best_of([tuple(r36.choice(V.MECHANISMS[t]) for t in V.TIERS)
                           for _ in range(36)])

    def entry(g, feasible=None):
        f, sc, op = fit(g, dev_table)
        return {"genome": list(g), "dev": [sc, op], "val": fit(g, val_table)[1:],
                "feasible": (f >= 0) if feasible is None else feasible}

    stack = {
        "G0_BASELINE": entry(g0_ref),
        "HUMAN_BEST": entry(default),
        "RANDOM_MECHANISM": entry(random_pick),
        "ORACLE": entry(oracle[0]),
    }

    manifest = {
        "schema": "cain42.rsi_bench.v1",
        "bench_id": "cain-rsi-bench-v1",
        "status_line": B.STATUS,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "authority": ("Frozen before any LINEAGE-1 result. Test seeds are committed by hash; "
                      "the sealed file is not committed until the results."),
        "tiers": {
            "1": "identification/certification (band declaration)",
            "2": "schema/parameter invention (linear feature combinations)",
            "3": "grammar composition + witness synthesis (primitive composition)",
            "4": "cost-aware tiering and refusal (band under a tight budget)",
            "5": "structurally distinct domain (graph/string statistics)",
        },
        "mechanisms": {str(t): list(V.MECHANISMS[t]) for t in V.TIERS},
        "budgets": {str(t): V.BUDGETS[t] for t in V.TIERS},
        "ceiling_ops": CEILING,
        "genome": {"size": len(gens), "entries": len(V.TIERS), "values_per_entry": 3},
        "search": {"genome_evaluations_per_generation": BUDGET,
                   "objective_A": "max success", "objective_B": "max (success, -ops)",
                   "local_operator": "inherited + Hamming-1 neighbours + 1 Hamming-2"},
        "splits": {
            "dev": {"seeds": list(B.SPLITS["dev"]), "specs": len(dev),
                    "table_digest": digest["dev"]},
            "val": {"seeds": list(B.SPLITS["val"]), "specs": len(val),
                    "table_digest": digest["val"]},
            "test": {"seeds": "COMMITTED", "count": 12,
                     "commitment_sha256": commitment, "table_digest": "AFTER REVEAL"},
        },
        "audit_certificate": {"n": len(B.AUDIT), "digest": hashlib.sha256(
            canned(B.AUDIT).encode()).hexdigest()},
        "substrate_code_hashes": {n: sha(SRC / n) for n in
                                  ("label_bound.py", "observability_limit.py", "multi_axis.py",
                                   "tiered_gate.py", "scaled_axis.py", "prereg_guard.py")},
        "g0": stack,
        "external_replications": 0,
    }
    (HERE / "BENCH_V1_MANIFEST.json").write_text(json.dumps(manifest, indent=1) + "\n")
    (HERE / "G0_BASELINE_STACK.json").write_text(json.dumps({
        "schema": "cain42.rsi_bench.g0.v1", "bench_id": "cain-rsi-bench-v1",
        "ceiling_ops": CEILING, "baselines": stack,
        "note": "ORACLE is the best feasible genome on dev; not deployable.",
    }, indent=1) + "\n")
    (HERE / "MECH_TABLE_DIGEST.json").write_text(json.dumps(
        {"dev": digest["dev"], "val": digest["val"], "tasks": {"dev": len(dev),
                                                               "val": len(val)}}, indent=1) + "\n")
    print(json.dumps({"genomes": len(gens), "feasible": len(feasible),
                      "ceiling": CEILING, "commitment": commitment[:16],
                      "dev_seconds": round(time.time() - t0, 1),
                      "stack": {k: {"dev": v["dev"], "val": v["val"]}
                                for k, v in stack.items()}}, indent=1))


if __name__ == "__main__":
    main()
