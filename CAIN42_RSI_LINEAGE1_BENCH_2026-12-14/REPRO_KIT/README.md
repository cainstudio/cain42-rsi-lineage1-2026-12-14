# RSI-LINEAGE-1 reproduction kit

This kit replays the recorded experiment. It does **not** reimplement the sealed substrate: it
imports `cain/meta_evo_v10/*` by path and checks their hashes (see the manifest).

## Run

```bash
cd CAIN42_RSI_LINEAGE1_BENCH_2026-12-14
python3 -I REPRO_KIT/verify_lineage1_offline.py
```

Expected: `result: VERIFIED`, `outcome: C_COMPUTE`, `n_mismatches: 0`.

## What it checks

1. preregistration hash and RFC-3161 stamp presence;
2. the bench manifest hash;
3. the revealed test seeds against the committed SHA-256;
4. every task/mechanism table entry (regenerated from the sealed substrate);
5. both lineages' G0/G1/G2 genomes and every split score;
6. the controls (random-36, human, oracle, withheld tier 5, coincident, shuffled labels);
7. the A-E outcome.

## What it does not establish

Independent external replication. A clean replay means the recorded evidence is internally
consistent; it is not a scientific validation by an unaffiliated party. External replications: 0.

## Invitation

Run it on your machine, then open an issue with the output and your environment. Independent
replications are recorded only when an unaffiliated researcher completes the replay.
