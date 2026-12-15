#!/usr/bin/env python3
"""Preregister RSI-LINEAGE-1 against the frozen CAIN-RSI-Bench v1.

Frozen before any test task is built.  The test seeds are still sealed; the manifest holds only
their SHA-256 commitment.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, "/root/cain-studio-platform")
import bench_core as B  # noqa: E402
import bench_v1 as V  # noqa: E402
from cain.meta_evo_v3.phase4_rsi_so2 import tsr_stamp  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze  # noqa: E402

MANIFEST = json.loads((HERE / "BENCH_V1_MANIFEST.json").read_text())

CONFIG = {
    "bench_id": MANIFEST["bench_id"],
    "bench_manifest_sha256": hashlib.sha256(
        (HERE / "BENCH_V1_MANIFEST.json").read_bytes()).hexdigest(),
    "replicates": 12,
    "search_budget": 12,
    "ceiling_ops": MANIFEST["ceiling_ops"],
    "lineages": {
        "A_success": {"objective": "max success"},
        "B_cost": {"objective": "max (success, -ops)"},
    },
    "generations": ["G0", "G1", "G2"],
    "g0_operator": "12 uniform random genomes",
    "local_operator": ("inherited + 10 shuffled Hamming-1 neighbours + 1 random Hamming-2 "
                       "(12 evaluations per generation)"),
    "hypotheses": {
        "H1": "dev G1 > dev G0 in >=9/12 replicates (one-sided sign test p<0.05)",
        "H2": "dev G2 > dev G1 in >=9/12 replicates",
        "H3": "G1 reaches G0's dev score with <=1/3 of G0's evaluations",
        "H4": "test G2 - test G0 >= +0.03 (paired)",
        "H5": ("ablation: test G2 - test G2_ablated >= 0.5 * (test G2 - test G0); the ablated "
               "lineage starts from G0 and runs two local generations"),
        "H6": "ops(G2) <= 1.25 * ops(G0)",
        "H7": "withheld tier 5: test G2 - test G0 >= +0.03",
        "H8": "compute control: test RANDOM_36 <= test G2 - 0.02",
        "H9": ("leakage controls: shuffled-label success <= 0.20; coincident false >= 0.95 "
               "for the G2 policy"),
    },
    "outcomes": {
        "E_NO_GAIN": "H4 false",
        "C_COMPUTE": "H4 true and H8 false",
        "D_TASK_SELECTION": "H4 true, H8 true, H7 false",
        "B_ONE_OFF": "H4 true, H8 true, H7 true, and (H2 false or H5 false)",
        "A_RSI": "H1-H9 all true",
    },
    "decision_order": ["E_NO_GAIN", "C_COMPUTE", "D_TASK_SELECTION", "B_ONE_OFF", "A_RSI"],
    "SESOI": 0.03,
    "statistics": ("paired sign tests; mean paired delta with 10k bootstrap 95% CI; Holm "
                   "correction across H1,H2,H4,H7"),
    "budgets": {"genome_evaluations_per_generation": 12,
                "max_task_runs": 60000, "max_wall_seconds": 1800,
                "no_model_calls": True, "no_external_api": True},
    "protected": ("Dev seeds 1001-1012 are used for selection. Val 2001-2012 and the "
                  "hash-committed test split are never used for selection."),
}

pre = {
    "schema": "cain42.rsi_lineage1.preregistration.v1",
    "organization": "FIRME AI CORPORATION",
    "status_line": B.STATUS,
    "study_id": "RSI-LINEAGE-1",
    "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "question": ("When CAIN discovers a better mechanism, does that mechanism make the next "
                 "discovery process better (RSI), or did it merely find a better one-off tool "
                 "for one task family (mechanism engineering)?"),
    "prior_generation": ("LATTICE-1..6 established certified declarations and a free ordering "
                         "gain; no inheritance test across generations had been run."),
    "bench": MANIFEST,
    "config": CONFIG,
    "external_replications": 0,
}
path = HERE / "LINEAGE1_PREREGISTRATION.json"
freeze(path, pre)
ok, tsa = tsr_stamp(path)
(HERE / "LINEAGE1_PREREGISTRATION_TSA.json").write_text(
    json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")
print(json.dumps({"prereg_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                  "tsa": tsa, "verified": ok,
                  "bench_commitment": MANIFEST["splits"]["test"]["commitment_sha256"][:16]},
                 indent=1))
