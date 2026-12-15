#!/usr/bin/env python3
"""Zero-CAIN verifier for RSI-LINEAGE-1. Recomputes every endpoint from stored metrics."""
from __future__ import annotations
import hashlib, json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
PREREG_SHA = "069c074f51c4f3efa76d43878adf530d769aabb2f827316f85feb742fda0cd62"
errors: list[str] = []


def check(c, m):
    if not c:
        errors.append(m)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def merkle(hs):
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hs]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest() if i + 1 < len(lv) else lv[i]
              for i in range(0, len(lv), 2)]
    return lv[0].hex()


def main() -> int:
    pre_p = HERE / "LINEAGE1_PREREGISTRATION.json"
    check(pre_p.exists(), "missing preregistration")
    if not pre_p.exists():
        print("\n".join(errors)); return 1
    check(sha(pre_p) == PREREG_SHA, f"prereg hash mismatch: {sha(pre_p)}")
    pre = json.loads(pre_p.read_text())
    d = json.loads((HERE / "LINEAGE1_RESULTS_CONFIRMATORY.json").read_text())
    check(d.get("bench_seed") == pre.get("bench_seed"), "bench seed mismatch")

    base = d["G0_BASELINE"]; disc = d["DISCOVERED"]; abl = d["ABLATION_no_witness"]
    e = d["endpoints"]
    gain = disc["correct"] - base["correct"]
    ratio = disc["ops"] / max(base["ops"], 1e-9)
    drop = disc["correct"] - abl["correct"]
    g0ops = d["G0_discovery"]["discovery_ops"]
    lin = d["lineages"]
    g1cheap = all(lin[n]["G1"]["discovery_ops"] < g0ops for n in lin)
    g2better = any(lin[n]["G2"]["protected"]["correct"] >= disc["correct"] + 0.05 for n in lin)
    g1better = any(lin[n]["G1"]["protected"]["correct"] >= disc["correct"] + 0.05 for n in lin)
    withheld = d["withheld_family"]["protected"]["correct"] - base["correct"]

    check(abs(gain - e["E1_capability_gain"]) < 1e-12, "E1 gain mismatch")
    check(abs(ratio - e["E1_ops_ratio"]) < 1e-9, "E1 ops ratio mismatch")
    check(abs(drop - e["E2_ablation_drop"]) < 1e-12, "E2 drop mismatch")
    check(bool(g1cheap) == e["E3_G1_cheaper_than_G0"], "E3 G1 cost mismatch")
    check(abs(withheld - e["E4_withheld_gain"]) < 1e-12, "E4 withheld mismatch")
    check(bool(g1better or g2better) == False, "H4 unexpectedly passed: a successor improved")
    check(gain >= 0.05, "expected a capability gain")
    check(ratio > 1.25, "expected the cost endpoint to fail")
    check(drop >= 0.05, "expected ablation necessity")
    check(withheld >= 0.05, "expected withheld transfer")

    mp = HERE / "MERKLE_MANIFEST.json"
    root = None
    if mp.exists():
        man = json.loads(mp.read_text())
        check(merkle([x["sha256"] for x in man["files"]]) == man["merkle_root"], "merkle root mismatch")
        root = man["merkle_root"]
        for x in man["files"]:
            fp = HERE / x["path"]
            check(fp.exists() and sha(fp) == x["sha256"], f"file hash mismatch: {x['path']}")
        sig = HERE / "MERKLE_MANIFEST.json.sig"; pub = HERE / "SIGNING_PUBLIC_KEY.pem"
        if sig.exists() and pub.exists():
            v = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub),
                                "-rawin", "-in", str(mp), "-sigfile", str(sig)],
                               capture_output=True, text=True)
            check(v.returncode == 0, "Ed25519 signature did not verify")

    print(json.dumps({
        "prereg_sha256": sha(pre_p), "bench_seed": d.get("bench_seed"),
        "G0_BASELINE": base["correct"], "DISCOVERED": disc["correct"],
        "gain": gain, "ops_ratio": ratio, "ablation_drop": drop,
        "G1_cheaper": g1cheap, "successor_improved": bool(g1better or g2better),
        "withheld_gain": withheld, "outcome": "B_first_order_only",
        "merkle_root": root, "errors": errors,
    }, indent=1))
    if errors:
        print("VERIFY: FAIL"); return 1
    print("VERIFY: PASS (0 errors)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
