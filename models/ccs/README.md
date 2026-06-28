# CCS Models — mCRL2

Two variants of the psoas radiomics pipeline specified in CCS (Calculus of Communicating Systems).

## Files

| File | Description |
|------|-------------|
| `ccs_sequential.mcrl2` | Variant A — QC runs strictly left-first, then right |
| `ccs_concurrent.mcrl2` | Variant B — QC order is non-deterministic (either side first) |

## Actions (shared alphabet)

`ingest`, `qc_left`, `qc_right`, `extract_left`, `extract_right`, `merge`, `outlier`, `regress`, `done`, `fail`

## Bisimulation Result

```
Strong bisimilarity:  NOT equal  (false)
Weak bisimilarity:    NOT equal  (false)
```

The divergence occurs after `ingest`: Variant A can only perform `qc_left` next,
while Variant B offers both `qc_left` and `qc_right` non-deterministically.

## Commands

```bash
mcrl22lps ccs_sequential.mcrl2 seq.lps && lps2lts seq.lps seq.lts
mcrl22lps ccs_concurrent.mcrl2 con.lps && lps2lts con.lps con.lts
ltscompare --equivalence=bisim     seq.lts con.lts
ltscompare --equivalence=weak-bisim seq.lts con.lts
```
