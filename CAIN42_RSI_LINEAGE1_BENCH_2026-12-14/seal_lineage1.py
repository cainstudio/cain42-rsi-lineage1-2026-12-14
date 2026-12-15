#!/usr/bin/env python3
"""Seal the RSI-LINEAGE-1 evidence package (CAIN-RSI-Bench v1; outcome C_COMPUTE): RFC-6962 Merkle manifest, Ed25519 signature,
SHA256SUMS and a publication log.  Integrity only; this does not assert scientific truth."""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import time

HERE = pathlib.Path(__file__).resolve().parent
REPO = pathlib.Path("/root/cain-studio-platform")
KEY = pathlib.Path("/root/.cain-meta-evo-ed25519.pem")
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ALLOW = ["BENCH_V1_MANIFEST.json", "G0_BASELINE_STACK.json", "MECH_TABLE_DIGEST.json",
         "TEST_SEEDS_SEALED.json", "LINEAGE1_PREREGISTRATION.json",
         "LINEAGE1_PREREGISTRATION.tsq", "LINEAGE1_PREREGISTRATION.tsr",
         "LINEAGE1_PREREGISTRATION_TSA.json", "LINEAGE1_RESULTS.json", "REPORT.md",
         "bench_core.py", "bench_v1.py", "freeze_bench_v1.py", "prereg_lineage1.py",
         "run_lineage1.py", "verify_lineage1_offline.py", "VERIFY_LOG.txt"]


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def merkle(hexes):
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hexes]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest()
              if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
    return lv[0].hex()


def main():
    missing = [f for f in ALLOW if not (HERE / f).exists()]
    if missing:
        raise SystemExit(f"missing: {missing}")
    pub = subprocess.run(["openssl", "pkey", "-in", str(KEY), "-pubout"],
                         capture_output=True, text=True, check=True).stdout
    (HERE / "SIGNING_PUBLIC_KEY.pem").write_text(pub)
    entries = [{"path": f, "bytes": (HERE / f).stat().st_size, "sha256": sha(HERE / f)}
               for f in ALLOW]
    root = merkle([e["sha256"] for e in entries])
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    manifest = {
        "schema": "cain42.rfc6962_merkle_manifest.v1",
        "generated_at": now, "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_dir": HERE.name, "file_count": len(entries), "merkle_root": root,
        "key_disclosure": ("Signed with an internal FIRME AI CORPORATION Ed25519 key "
                           "(SIGNING_PUBLIC_KEY.pem). NOT an external CA signature and NOT a "
                           "statement that the scientific claims are true."),
        "files": entries,
    }
    mp = HERE / "MERKLE_MANIFEST.json"
    mp.write_text(json.dumps(manifest, indent=1) + "\n")
    sig = HERE / "MERKLE_MANIFEST.json.sig"
    subprocess.run(["openssl", "pkeyutl", "-sign", "-rawin", "-inkey", str(KEY),
                    "-in", str(mp), "-out", str(sig)], check=True)
    v = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey",
                        str(HERE / "SIGNING_PUBLIC_KEY.pem"), "-rawin", "-in", str(mp),
                        "-sigfile", str(sig)], capture_output=True, text=True)
    verified = v.returncode == 0 and "Signature Verified Successfully" in (v.stdout + v.stderr)
    if not verified:
        raise SystemExit(f"signature verification failed: {v.stdout}{v.stderr}")
    code = {f"cain/meta_evo_v10/{n}": sha(REPO / "cain/meta_evo_v10" / n)
            for n in ("label_bound.py", "observability_limit.py", "multi_axis.py",
                      "tiered_gate.py", "scaled_axis.py", "prereg_guard.py")}
    log = {
        "schema": "cain42.publication_log.v1", "generated_at": now, "status_line": STATUS,
        "directory": HERE.name, "sealed_files": len(entries), "merkle_root": root,
        "signature_verified_locally": verified, "code_hashes": code,
        "external_replications": 0, "external_review": "NOT OBTAINED",
        "note": ("Internal integrity only. Independent LINEAGE-1 replay of 24 rows (12 paired "
                 "replicates x 2 lineages) matched with 0 mismatches. Outcome C_COMPUTE: the "
                 "protected gain is 83% reproduced by a compute-matched random search, the "
                 "ablation removes none of it, and it does not transfer to the withheld tier. "
                 "No external replication. No AGI/RSI upgrade."),
    }
    (HERE / "PUBLICATION_LOG.json").write_text(json.dumps(log, indent=1) + "\n")
    all_files = sorted(p for p in HERE.iterdir() if p.is_file() and p.name != "SHA256SUMS.txt")
    (HERE / "SHA256SUMS.txt").write_text("".join(f"{sha(p)}  {p.name}\n" for p in all_files))
    print("sealed", HERE.name, len(entries), "files; merkle", root[:16], "sig", verified)


if __name__ == "__main__":
    main()
