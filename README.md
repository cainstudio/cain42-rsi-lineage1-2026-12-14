# CAIN-42 · RSI-LINEAGE-1 — original evidence (studies 1a and 1b; 1c is published separately)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · External verification of this repository: open**
Organization: FIRME AI CORPORATION. Published 2026-12-15 from the Miami node's local records. The files are byte-identical
copies; nothing in the study folders was edited.

> **Correction (2026-12-15).** An earlier version of this README said these results "existed only on that node" and that *two*
> studies share the ID. Both statements were wrong. The bench study (1b) was already public on 2026-12-14 in
> [cain42-rsi-bench-lineage1-2026-12-14](https://github.com/cainstudio/cain42-rsi-bench-lineage1-2026-12-14), and a **third**
> study, Stage 2b (1c), also carries the ID. This commit adds 1c; nothing else has changed.

## Three studies share the ID "RSI-LINEAGE-1"

The post-LINEAGE-3 forensic review
(github.com/cainstudio/cain42-rsi-post-lineage3-forensics-2026-12-15) found that different studies carry the same ID. There are three: this repository holds **1a** and **1b**, and **1c** is
published separately (row below). The labels are new; the files are not.

| label | folder | design | prereg SHA-256 | verdict |
|---|---|---|---|---|
| **1a** | `CAIN42_RSI_LINEAGE1_2026-12-14/` | 96-config mechanism space, bench seed 12 (seeds 7/11 exploratory), 23 protected tasks | `069c074f…cd62` | **B**: first-order mechanism gain only |
| **1b** | `CAIN42_RSI_LINEAGE1_BENCH_2026-12-14/` | CAIN-RSI-Bench v1, 243 genomes, 12 × 2 replicates | `5036c1bd…8f9b` (RFC-3161) | **C_COMPUTE** |
| 1a replay kit | `CAIN42_RSI_LINEAGE1_REPRO_2026-12-14/` | offline replay of 1a | — | REPRO: PASS (0 errors) |
| **1c** (Stage 2b) | not in this repo: [cain42-rsi-lineage1-stage2b-2026-12-14](https://github.com/cainstudio/cain42-rsi-lineage1-stage2b-2026-12-14); also `vault/CAIN42_RSI_LINEAGE1_STAGE2B_2026-12-14/` in [the evidence release](https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14) | Stage 2a freeze `c5bf46b8a` (dev/protected seeds, per-generation compute ceiling), **amended before the run** (evaluator, mechanisms, seeds, T5/P4); static baseline REL2; 64 protected tasks | evaluator reconstructed: `0ae87e96…c6d8` (the frozen `0982ada0…7d8d` is missing) | **NOT_SUPPORTED**: dev 1.000 → protected 0.125 vs baseline 0.625; G1 at best 0.5, G2 0.125; P1 gain −0.500 at 1.323× ops; 0.375 false-commit rate |

RSI-LINEAGE-2 and RSI-LINEAGE-3 build on **1b**. Its bench code is also published, hash-identical, inside those repositories.

## Integrity status (as found, not repaired)

- **1b:** `sha256sum -c SHA256SUMS.txt` passes. `VERIFY_LOG.txt` records a 24-row replay with 0 mismatches.
- **1a replay kit:** passes. `REPRO_COMPARISON.json` here is the original sealed version. A local re-run on 2026-12-15
  wrote a copy whose only change is the `reference` path string (`/root/cain-studio-platform/…` → `/root/cain-work/…`). That copy and
  its log (`REPRO: PASS (all fields match)`) are in `local-rerun-2026-12-15/` for transparency.
- **1a:** `SHA256SUMS.txt` lists `SIGNING_PUBLIC_KEY.pem`, but that file was not in the local 1a folder, so that one line
  fails. The listed hash, `c29739a4…67d3`, is identical to `CAIN42_RSI_LINEAGE1_BENCH_2026-12-14/SIGNING_PUBLIC_KEY.pem`, so it is the
  same Ed25519 public key. Every other 1a file verifies.
- Scripts refer to `/root/cain-studio-platform` and to a private-key *path*. No private key is included.

## Known limitations (from the forensic review)
1a: n = 1 confirmatory seed; the shuffled-label control scored 0.913, equal to the discovered config, so it did not discriminate; the
withheld tier scored 1.000 (ceiling). 1b: the ablation reruns the treatment operator from the same G0, so it could not show an effect;
the tier-5 transfer endpoint is 1.000 for every option, so it was untestable. 1c: it ran on a reconstructed evaluator rather than the
frozen one, and its protocol was amended after the Stage 2a freeze (its report says before the run, and discloses the amendment), so its NOT_SUPPORTED verdict applies
to the amended protocol. None of the three studies is independently replicated.

## External verification of CAIN-42
[Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) signed a paid offline review of 100 public repositories (165 checks, 8 December 2026). [Darla Brown](https://zenodo.org/records/25246277) signed a reproduction of the frozen KSR-81R engine (15 December 2026; raw output not public yet). Neither covered this repository.
