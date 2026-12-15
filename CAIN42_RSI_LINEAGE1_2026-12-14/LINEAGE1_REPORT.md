# CAIN-42 — RSI-LINEAGE-1: the discovery process did not improve itself

**Organization:** FIRME AI CORPORATION
**System:** CAIN-42 AGI–RSI Superorganism
**Study:** `RSI-LINEAGE-1`
**Benchmark:** CAIN-RSI-Bench v1, bench seed 12 (confirmatory)
**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**External replications:** `0` · **Model calls:** `0`
**Prereg SHA-256:** `069c074f51c4f3efa76d43878adf530d769aabb2f827316f85feb742fda0cd62`
**Outcome:** **B — first-order mechanism gain only**

---

## Executive summary

CAIN-RSI-Bench v1 separates mechanisms: the static stack scores `0.348` on the protected split,
while a witness+critic+noise config scores `0.913`. Discovery finds that config from a declared
space of 96 mechanisms. The witness mechanism is causally necessary: removing it drops the
score to `0.739`.

But the inheritance question fails.

- The capability gain costs **`2.66×` protected ops**, so the preregistered `≤1.25×` endpoint
  **fails**.
- `G1` and `G2` **never improve on `G0`'s discovered successor**. From `STATIC`, the inherited
  local search lands in a worse optimum (`0.609`), and `G2` only recovers to `0.739`. From
  `HUMAN_BEST`, both generations match `0.913` and stop.
- Inheritance does make rediscovery cheaper (`27,876 → 1,331` or `2,576` ops), but cheaper
  rediscovery of the same mechanism is not second-order RSI.

**Verdict: strong mechanism engineering, not demonstrated recursive self-improvement.** This is
a publishable negative, not a success.

---

## 1. Question

> When CAIN discovers a better mechanism, does that mechanism make the next discovery process
> better — or did CAIN merely find a better one-off tool for one task family?

The primary endpoint is **successor improvement**: does `G1` or `G2` reach a protected score at
least `+0.05` above `G0`'s discovered mechanism?

---

## 2. Design

- **Benchmark:** CAIN-RSI-Bench v1, fixed train/dev/protected splits, seed 12. Tiers:
  1. declared identification/certification,
  2. schema/parameter invention + validation placement (one corrupted visible label),
  3. grammar composition / witness synthesis,
  4. cost-aware tiering and refusal (half under-budgeted),
  5. strings (structurally distinct domain).
- **Mechanism space:** 96 configs over `witness`, `validation`, `critic`, `noise`,
  `cost_cap ∈ {1.0,1.2,2.0}`, `witness_budget ∈ {1,2}`.
- **G0:** exhaustive discovery on dev; selects the best utility
  (`correct − 0.001 × ops`).
- **G1/G2:** Hamming-1 local search from the inherited config, same dev split.
- **Two lineages:** A starts from `STATIC`; B starts from `HUMAN_BEST`.
- Protected labels are never read by discovery.

---

## 3. Results (protected, 23 tasks)

| arm | correct | ops | utility |
|---|---:|---:|---:|
| `G0_BASELINE` (static) | 0.348 | 7.3 | 0.340 |
| **`DISCOVERED`** (G0) | **0.913** | **19.4** | **0.894** |
| `ABLATION_no_witness` | 0.739 | 8.0 | 0.731 |
| `HUMAN_BEST` | 0.913 | 22.7 | 0.890 |
| `ORACLE` (best on protected) | 0.913 | — | — |
| `RANDOM_MECHANISM` (expected) | ~0.65 | 2 | — |
| Withheld Tier 5 (discovered config) | 1.000 | — | — |
| Shuffled-label discovery | 0.913 | — | — |

### Lineages

| lineage | G1 protected | G1 discovery ops | G2 protected | G2 discovery ops |
|---|---:|---:|---:|---:|
| A from `STATIC` | 0.609 | 1,331 | 0.739 | 1,331 |
| B from `HUMAN_BEST` | **0.913** | 2,576 | **0.913** | 2,576 |

`G0` exhaustive discovery cost: `27,876` ops.

---

## 4. Endpoint verdicts

| endpoint | rule | result |
|---|---|---|
| **H1 capability** | gain ≥ 0.05 | **PASS** (`+0.565`) |
| **H1 cost** | ops ratio ≤ 1.25 | **FAIL** (`2.66×`) |
| **H2 ablation** | drop ≥ 0.05 | **PASS** (`−0.174`) |
| **H3 discovery efficiency** | G1 ops < G0 ops | **PASS** (`1,331 / 2,576 < 27,876`) |
| **H4 successor improvement** | G1 or G2 ≥ G0 + 0.05 | **FAIL** (best is `0.913 = G0`) |
| **H5 withheld family** | gain ≥ 0.05 on Tier 5 | **PASS** (`1.000`) |

The primary endpoint fails. The gain is real, causally attributable to the witness mechanism,
and transferable to an unfamiliar domain — but it does not compound across generations, and it
is not compute-competitive.

---

## 5. Outcome classification

| outcome | fits? |
|---|---|
| A — genuine second-order RSI | **No** |
| **B — first-order mechanism gain only** | **Yes** |
| C — compute artifact | Partly: high cost, but ablation shows the mechanism is causal |
| D — task-selection artifact | No: the withheld family transfers |
| E — no gain | No: discovery clearly improves the baseline |

**B, with a cost caveat.** This is exactly the negative the experiment was designed to expose.

---

## 6. What went wrong in the lineage

Local search is not a discovery method. Starting from `STATIC`, the Hamming-1 neighborhood is
dominated by configs that add witness without the critic or noise term, and the search stops at
`0.609`. `G2` expands one more step to `0.739` but cannot reach `0.913` without jumping across a
valley. Starting from `HUMAN_BEST`, the search is already at the optimum and has nothing to add.

Inheritance buys **speed**, not **quality**. That is why the result is B and not A.

---

## 7. Controls and limitations

- **Ablation:** removing `witness` drops `0.913 → 0.739`; the mechanism is causally necessary.
- **Withheld family:** Tier 5 strings score `1.000`; the gain is not pure dev overfitting.
- **Shuffled labels:** the discovered config still scores `0.913`. The control **does not
  discriminate**, because the selected mechanism is generic. This is a real limitation of the
  control, reported rather than hidden.
- **Random mechanism:** materially below `DISCOVERED`.
- Constructed microcosm; deterministic; finite mechanism space; no external replication.
- Seeds 7 and 11 were run before a determinism fix (salted `hash` → CRC32) and are
  **exploratory**; seed 12 is confirmatory.

---

## 8. What this establishes and what it does not

**Establishes:** a reusable protected benchmark, a frozen G0 baseline, a causal mechanism
attribution (witness), transfer to a string domain, and a clean negative on second-order RSI.

**Does not establish:** AGI, general intelligence, superiority over frontier labs, external
replication, or open-ended invention beyond the declared space.

---

## 9. Exact next objective

**Priority 3 — external replication of the strongest three results** (BOUND-6, GRAM-2,
SCHEMA-2): Docker/standard-library kits, expected outputs, runtime, and a submission protocol.
Then **Priority 4 — real-domain transfer** (code repair or SQL/schema inference) under the same
protected-split discipline. Do **not** expand the mechanism space until the RSI question is
answered with a genuinely different discovery operator (not local search).
