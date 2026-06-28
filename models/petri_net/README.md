# Petri Net Model — TINA 4.0

## Files

| File | Description |
|------|-------------|
| `psoas_pipeline.net` | TINA native format |
| `psoas_pipeline.pnml` | PNML (standard XML format) |

## Net Statistics

- **11 places** · **10 transitions** · **22 arcs**
- Initial marking: 1 token in `p_idle`

## Places

| Place | Type | Token |
|-------|------|-------|
| p_idle | normal | initial (1) |
| p_ct_loaded | normal | — |
| p_qc_left_ok | normal | — |
| p_qc_right_ok | normal | — |
| p_feat_left | normal | — |
| p_feat_right | normal | — |
| p_feat_merged | normal | — |
| p_outliers_done | normal | — |
| p_done | terminal | — |
| p_ingest_fail | terminal | — |
| p_qc_fail | terminal | — |

## Key Structural Features

- **AND-fork** at `t_qc`: fires into both `p_qc_left_ok` and `p_qc_right_ok` simultaneously
- **AND-join** at `t_feat_sync`: requires both `p_feat_left` and `p_feat_right` to be marked

## TINA Reachability Results

```
States (markings)   :  15
Transitions in RG   :  18
Bounded (≤1 token)  :  YES
Dead transitions    :   0
Terminal markings   :   5
  • marking 14: p_done          (success)
  • marking  2: p_ingest_fail
  • markings 9, 10, 11: p_qc_fail variants
```

## Command

```bash
tina -R psoas_pipeline.net
```
