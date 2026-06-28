# PRISM Model â€” Discrete-Time Markov Chain (DTMC)

## Files

| File | Description |
|------|-------------|
| `psoas_dtmc.prism` | DTMC model with 10 states and 12 transitions |
| `psoas_reward.props` | Reward property: `R{"steps"}=? [F s=7|s=8|s=9]` |

## States

| ID | State | Description |
|----|-------|-------------|
| s=0 | IDLE | Initial state |
| s=1 | INGEST | Loading NIfTI volume |
| s=2 | QC | Quality control |
| s=3 | EXTRACT | Feature extraction |
| s=4 | FEAT_SYNC | Feature synchronisation |
| s=5 | OUTLIER | Outlier scoring |
| s=6 | REGRESS | Regression preparation |
| s=7 | DONE | Success (absorbing) |
| s=8 | INGEST_FAIL | Failure: load error (absorbing) |
| s=9 | QC_FAIL | Failure: QC rejection (absorbing) |

## Parameters

| Parameter | Value | Source |
|-----------|-------|--------|
| `P_INGEST` | 0.97 | Empirical â€” 56 scan dataset |
| `P_QC_L` | 0.82 | Empirical |
| `P_QC_R` | 0.79 | Empirical |
| `P_QC_joint` | 0.648 | 0.82 Ã— 0.79 |

## Results

| Query | Result |
|-------|--------|
| `P=? [F s=7]` | **0.628366** |
| `P=? [F s=9]` | **0.341634** |
| `P=? [F s=8]` | **0.030000** |
| `R{"steps"}=? [F s=7\|s=8\|s=9]` | **5.483464** |

## Commands

```bash
prism psoas_dtmc.prism -pf 'P=? [F s=7]'
prism psoas_dtmc.prism -pf 'P=? [F s=9]'
prism psoas_dtmc.prism -pf 'P=? [F s=8]'
prism psoas_dtmc.prism psoas_reward.props
```

