# NuSMV Model — LTL / CTL Verification

## File

`psoas_pipeline.smv` — Complete symbolic model with 13 temporal properties.

## Model Variables

| Variable | Type | Description |
|----------|------|-------------|
| `state` | enum | Current pipeline state (10 values) |
| `ingest_ok` | bool | Environment: scan loads successfully |
| `qc_left_ok` | bool | Environment: left mask passes QC |
| `qc_right_ok` | bool | Environment: right mask passes QC |
| `feat_left_ready` | bool | Left feature vector computed |
| `feat_right_ready` | bool | Right feature vector computed |
| `outliers_done` | bool | Outlier scoring complete |
| `qc_passed` | bool | Persistent history flag: QC was passed |
| `feat_joined` | bool | Persistent history flag: features were merged |

## States

`IDLE` → `INGEST` → `QC` → `EXTRACT` → `FEAT_SYNC` → `OUTLIER` → `REGRESS` → `DONE`  
Failure sinks: `INGEST_FAIL`, `QC_FAIL`

## Fairness Constraints

Five `FAIRNESS` statements ensure infinite-often progress of environment inputs and prevent infinite loops in `EXTRACT` and `OUTLIER`.

## Verification Results

All 13 properties verified **PASS** (NuSMV 2.6.0, symbolic BDD engine).

## Command

```bash
NuSMV psoas_pipeline.smv
```
