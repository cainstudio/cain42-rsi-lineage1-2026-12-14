# RSI-LINEAGE-1 — inheritance is efficient, but the gain is compute-matched search, not RSI

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-LINEAGE-1` on **CAIN-RSI-Bench v1** · **Verdict:** **`C_COMPUTE`**
**Prereg:** `5036c1bd…` (RFC-3161 frozen) · **Test commitment:** `248583eb…` (revealed in results)
**External replications: 0 · Model calls: 0 · Genome evaluations: 1,584 · Wall: 30.2 s**

## 1. Question

When CAIN discovers a better mechanism, does that mechanism make the **next discovery process**
better — or did it merely find a better one-off tool? This is the line between recursive
self-improvement and disciplined mechanism engineering.

## 2. CAIN-RSI-Bench v1 (frozen)

| tier | domain | mechanisms | task budget |
|---|---|---|---|
| 1 | identification / certification | FINE / C32 / SHALLOW declaration | 700 ops |
| 2 | schema / parameter invention | SINGLE / PAIR / FULL linear feature search | 160 |
| 3 | grammar composition + witness | D1 / D2 / RAND primitive-composition search | 200 |
| 4 | cost-aware tiering / refusal | DEEP / SHALLOW / REFUSE | 140 |
| 5 | structurally distinct domain | GRAPH-first / STRING-first / GENERIC | 12 |

- **Splits:** dev 1001–1012 (selection), val 2001–2012, test committed by SHA-256 before the run.
- **Genome:** one mechanism per tier, 3⁵ = 243; **total-op ceiling 280** (the hand-designed
  default needs 323.5, so the budget binds; only 54/243 genomes are feasible).
- **G0 stack:** `G0_BASELINE` (best of 12 random genomes on dev), `HUMAN_BEST` (hand design,
  infeasible: 323.5 ops), `RANDOM_MECHANISM` (best of 36), `ORACLE` (best feasible, dev 0.886).
- The audit certificate and the hidden set are used for scoring only.

## 3. LINEAGE-1

Two paired lineages, 12 replicates each, 3 generations, **12 genome evaluations per generation**:

- **G0:** 12 uniform random genomes, best on dev under the ceiling.
- **G1:** inherits G0; evaluates it plus 10 shuffled Hamming-1 neighbours and one Hamming-2.
- **G2:** inherits G1; same operator.
- Lineage **A** maximises success; lineage **B** maximises success per op.

## 4. Result — `C_COMPUTE`

| split | G0 | G1 | G2 | G2−G0 (95% CI) | G2−G1 |
|---|---:|---:|---:|---|---:|
| dev A | 0.8030 | 0.8475 | 0.8574 | — | — |
| test A | 0.7541 | 0.8007 | **0.8109** | **+0.0568** [0.0286, 0.0872] | +0.0101 |
| test B | 0.7618 | 0.8145 | **0.8224** | **+0.0606** [0.0394, 0.0817] | +0.0079 |

- **H4 ✅** the protected-test gain over G0 is real (+5.7 / +6.1 pp, CIs exclude 0).
- **H1 ❌** G1 > G0 in only 8/12 (A) and 9/12 (B) dev replicates; sign tests p=0.39 / 0.15.
- **H2 ❌** G2 > G1 in only **2/12**: no compounding.
- **H5 ❌** **ablation kills nothing**: restarting the same two local generations from G0 gives
  test 0.8109 (A, Δ=0.0000) and 0.8166 (B, Δ=+0.0057). Inheritance is not causal.
- **H7 ❌** withheld tier 5: **−0.0029 / −0.0041** — no transfer to the structurally distinct tier.
- **H8 ❌** compute-matched random: **0.8013** vs G2 0.8109. A 36-evaluation random search captures
  **83%** of the G0→G2 gain; the residual (+0.0096) is below the 2 pp SESOI.
- **H3 ✅** G0 needed **6.8 / 7.1** evaluations to find its own best; G1 inherits it at evaluation 1
  (**≈85% fewer** evaluations to reach G0's score). Inheritance is efficient — it is just not
  what produces the final gain.
- **H6 ✅** ops ratio G2/G0 = 1.05 (within 1.25).
- **H9 ✅** coincident false 1.000 / overfit 1.000; shuffled-label success 0.000.

## 5. What this establishes

1. **CAIN's 15-mechanism / 5-tier selection task is learnable by search** (+5.7 pp on protected
   data), and inheritance makes the search **~7× cheaper to reach the previous best**.
2. **It is not recursive self-improvement here.** The gain does not compound (G2−G1 = 1 pp, 2/12),
   the ablation removes none of it, it does not transfer to the withheld tier, and a
   compute-matched random search reproduces 83% of it.
3. **The mechanism space is the limiting factor.** With 243 genomes, best-of-36 random is within
   1 pp of the inherited lineage. Outcome E's prescription applies: change the mechanism space,
   not the claim.

This is Outcome **C** (compute artifact) by the preregistered rule, with the no-compounding and
no-transfer signatures of B and D. It is published as a negative.

## 6. What it does not establish

- No AGI / general intelligence; no claim of superiority over any external lab.
- No external replication: **0**. Internal replay is not independent reproduction.
- No open-ended invention beyond the declared mechanism space.
- A clean seal proves recorded integrity, not scientific truth.

## 7. Verification

- Independent replay: **24 rows, 0 mismatches**; tables, both lineages, all controls, all
  statistics and the A–E decision recomputed from the frozen spec and the revealed seeds.
- Sealed: RFC-6962 Merkle manifest + Ed25519 (`MERKLE_MANIFEST.json`), RFC-3161 prereg.
- `external_replications: 0`; `model_calls: 0`; no external API.

## 8. Reproduction kit

`REPRO_KIT/` contains the manifest, preregistration, results, benchmark and lineage scripts, the
verifier, and `run.sh`. It replays the recorded experiment against the sealed substrate modules
(imported by path and hash). It is an offline replay kit, not a reimplementation of the engine.

## 9. Exact next objective

**RSI-LINEAGE-2 — a mechanism space that can require inheritance.**
The binding constraint is measured, not guessed: 243 genomes / 36 evaluations is too easy for
random search. Next:

1. Expand each tier's mechanism to a **parametric family** (≥ 9 options/tier, ≥ 5⁵ genomes) so a
   single generation cannot exhaust the neighbourhood.
2. Make inheritance **causal by construction**: each generation may only propose variants of the
   inherited mechanism (no global restart), and the ablation must remove the inherited *variant*,
   not just the genome.
3. Keep the same protected splits, ceiling, controls and A–E rule; add the compute-matched random
   control at the *same* evaluation count per generation.
4. Primary: G2 > G1 ≥ G0 on test with the ablation losing ≥50% and random-36 below G2 by ≥2 pp;
   otherwise publish the negative again.
