# CAIN-42 · RSI-LINEAGE-1 — original evidence (studies 1a and 1b)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**
Organization: FIRME AI CORPORATION. Published 2026-12-15 from the Miami node's local records. Until now, these
results existed only on that node. The files are byte-identical copies; nothing in the study folders was edited.

## Two studies share the ID "RSI-LINEAGE-1"

The post-LINEAGE-3 forensic review
(github.com/cainstudio/cain42-rsi-post-lineage3-forensics-2026-12-15) found that two different studies carry the same ID.
This repository labels them **1a** and **1b**. The labels are new; the files are not.

| label | folder | design | prereg SHA-256 | verdict |
|---|---|---|---|---|
| **1a** | `CAIN42_RSI_LINEAGE1_2026-12-14/` | 96-config mechanism space, bench seed 12 (seeds 7/11 exploratory), 23 protected tasks | `069c074f…cd62` | **B**: first-order mechanism gain only |
| **1b** | `CAIN42_RSI_LINEAGE1_BENCH_2026-12-14/` | CAIN-RSI-Bench v1, 243 genomes, 12 × 2 replicates | `5036c1bd…8f9b` (RFC-3161) | **C_COMPUTE** |
| 1a replay kit | `CAIN42_RSI_LINEAGE1_REPRO_2026-12-14/` | offline replay of 1a | — | REPRO: PASS (0 errors) |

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
the tier-5 transfer endpoint is 1.000 for every option, so it was untestable. Neither study is independently replicated.
