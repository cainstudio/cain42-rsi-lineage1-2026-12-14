#!/usr/bin/env python3
"""Standalone reproduction of RSI-LINEAGE-1 (committed study f673e9766).

This script re-runs the committed discovery code at the frozen bench seed 12 in an isolated
scratch directory, then compares the resulting metrics and endpoints with the sealed
LINEAGE1_RESULTS_CONFIRMATORY.json.  It never writes into the sealed study directory.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))

REFERENCE = REPO / "CAIN42_RSI_LINEAGE1_2026-12-14" / "LINEAGE1_RESULTS_CONFIRMATORY.json"
EXPECTED_PREREG = "069c074f51c4f3efa76d43878adf530d769aabb2f827316f85feb742fda0cd62"
FIELDS = ("G0_BASELINE", "DISCOVERED", "ABLATION_no_witness", "HUMAN_BEST",
          "ORACLE_protected", "lineages", "withheld_family", "shuffled_labels",
          "tier5_protected", "endpoints")


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def main() -> int:
    ref = json.loads(REFERENCE.read_text())
    pre = json.loads((REPO / "CAIN42_RSI_LINEAGE1_2026-12-14" /
                      "LINEAGE1_PREREGISTRATION.json").read_text())
    errors = []
    if pre.get("bench_seed") != 12:
        errors.append("reference bench seed is not 12")
    if sha(REPO / "CAIN42_RSI_LINEAGE1_2026-12-14" / "LINEAGE1_PREREGISTRATION.json") != EXPECTED_PREREG:
        errors.append("prereg hash mismatch")

    scratch = pathlib.Path(tempfile.mkdtemp(prefix="lineage1_repro_", dir="/tmp/opencode"))
    old = os.getcwd()
    try:
        os.chdir(scratch)
        from cain.lineage.discovery import main as discovery_main
        discovery_main(12, "repro")
        produced = scratch / "CAIN42_RSI_LINEAGE1_2026-12-14" / "LINEAGE1_RESULTS_repro.json"
        got = json.loads(produced.read_text())
        for f in FIELDS:
            if got.get(f) != ref.get(f):
                errors.append(f"mismatch: {f}")
        comp = {"bench_seed": 12, "reference": str(REFERENCE),
                "fields_compared": list(FIELDS), "errors": errors,
                "reference_sha256": sha(REFERENCE),
                "prereg_sha256": sha(REPO / "CAIN42_RSI_LINEAGE1_2026-12-14" /
                                     "LINEAGE1_PREREGISTRATION.json"),
                "outcome": "B" if not errors else "UNVERIFIED"}
        (HERE / "REPRO_COMPARISON.json").write_text(json.dumps(comp, indent=1) + "\n")
        print(json.dumps(comp, indent=1))
        if errors:
            print("REPRO: FAIL")
            return 1
        print("REPRO: PASS (all fields match)")
        return 0
    finally:
        os.chdir(old)
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
