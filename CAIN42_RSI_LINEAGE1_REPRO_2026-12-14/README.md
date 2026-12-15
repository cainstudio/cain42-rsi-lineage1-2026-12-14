# RSI-LINEAGE-1 — external reproduction kit

**Status of this kit:** reproduction of an internal committed study, not an external replication.
External replications: **0**.

## What is being reproduced

The committed study `f673e9766` uses **CAIN-RSI-Bench v1** and reports:

* `G0_BASELINE` protected correct **0.348**
* discovered mechanism protected correct **0.913**
* protected ops ratio **2.66×** — the preregistered `≤1.25×` cost endpoint fails
* ablation without witness **0.739**
* G1/G2 do **not** improve on G0's discovered mechanism
* outcome **B — first-order mechanism gain only**

The sealed package is in `CAIN42_RSI_LINEAGE1_2026-12-14/`.

## Run

```bash
cd CAIN42_RSI_LINEAGE1_REPRO_2026-12-14
python3 reproduce_lineage1.py
```

The script:

1. checks the frozen preregistration hash;
2. reruns the committed discovery code at bench seed 12 in an isolated `/tmp/opencode` directory;
3. compares every reported arm, lineage, withheld/string-tier result and endpoint with
   `LINEAGE1_RESULTS_CONFIRMATORY.json`;
4. writes `REPRO_COMPARISON.json` and prints `REPRO: PASS` or `REPRO: FAIL`.

It never writes into the sealed study directory.

## Independent verification of the sealed package

```bash
cd ../CAIN42_RSI_LINEAGE1_2026-12-14
python3 verify_lineage1_offline.py
```

## What this kit does not establish

It does not establish AGI, general intelligence, a second-order RSI result, or external
replication. The study itself concludes Outcome B: a real first-order mechanism gain, but no
demonstrated successor improvement. Cryptographic sealing is integrity evidence, not scientific
truth.
