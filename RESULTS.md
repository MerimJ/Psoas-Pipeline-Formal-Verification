# Verification Results Summary

All raw tool outputs are in the `results/` directory.

---

## mCRL2 — Bisimulation

| Equivalence | Result |
|-------------|--------|
| Strong bisimilarity | **NOT equal** |
| Weak bisimilarity | **NOT equal** |

**Interpretation:** Sequential QC (Variant A) and Concurrent QC (Variant B) are architecturally distinct. After the `ingest` action, Variant A is deterministic (only `qc_left` possible), while Variant B is non-deterministic (either `qc_left` or `qc_right` first). No bisimulation relation can reconcile this divergence.

---

## TINA — Petri Net

| Property | Value |
|----------|-------|
| Reachable markings | 15 |
| Reachability graph transitions | 18 |
| 1-safe (bounded) | YES |
| Dead transitions | 0 |
| Terminal markings | 5 |

**Interpretation:** The pipeline is safe (at most one job in flight), has no deadlocks, and always terminates in one of five known states.

---

## NuSMV — LTL / CTL

| Category | Passed | Total |
|----------|--------|-------|
| Safety (S1–S5) | 5 | 5 |
| Liveness (L1–L4) | 4 | 4 |
| CTL (C1–C4) | 4 | 4 |
| **Total** | **13** | **13** |

**Key results:**
- Pipeline always terminates (L1)
- Regression never starts without bilateral features (S1, C4)
- Success (DONE) and both failure modes are all reachable (C1, C2, ¬C3)
- No state invariants are ever violated

---

## PRISM — DTMC

| Query | Result |
|-------|--------|
| P(pipeline succeeds) | **0.628366** |
| P(QC failure) | **0.341634** |
| P(ingest failure) | **0.030000** |
| Expected steps to termination | **5.483464** |

**Interpretation:** With the observed QC acceptance rates (82% left, 79% right), approximately **63% of scans successfully complete the full pipeline**. The dominant failure mode is bilateral QC rejection (34%). The pipeline completes in an average of **5.5 steps**.
