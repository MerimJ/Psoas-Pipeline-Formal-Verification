# Formal Verification of a Bilateral Psoas Muscle Radiomics Pipeline

> **Course:** Formal Models (FM) -- University Project  
> **Authors:** Merim Jusufbegovic (ID 20101) - Almir Mustafic (ID 20114)  
> **Date:** June 2026

---

[![NuSMV](https://img.shields.io/badge/NuSMV-2.6.0-blue)](https://nusmv.fbk.eu)
[![PRISM](https://img.shields.io/badge/PRISM-4.10.1-green)](https://www.prismmodelchecker.org)
[![mCRL2](https://img.shields.io/badge/mCRL2-2025-orange)](https://mcrl2.org)
[![TINA](https://img.shields.io/badge/TINA-4.0.0-purple)](http://projects.laas.fr/tina/)
[![Verification](https://img.shields.io/badge/Properties%20Verified-13%2F13-brightgreen)]()
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org)

---

## Abstract

This project applies **five formal modelling and verification techniques** to a real-world medical imaging pipeline that performs bilateral psoas muscle segmentation from CT scans. The pipeline ingests NIfTI volumes, runs dual-sided quality control, extracts radiomic features, scores outliers, and produces a regression-ready dataset.

We formally proved that the pipeline is **deadlock-free**, **bounded**, **terminates under all fair executions**, and satisfies **13 safety and liveness properties**. We also showed that a sequential and a concurrent QC strategy are **not bisimilar**, revealing a fundamental architectural difference between the two designs.

---

## Project Structure

```
.
+-- models/
|   +-- ccs/                    # CCS process algebra (mCRL2)
|   |   +-- ccs_sequential.mcrl2    # Variant A - deterministic QC order
|   |   +-- ccs_concurrent.mcrl2    # Variant B - non-deterministic QC order
|   +-- petri_net/              # Petri net (TINA)
|   |   +-- psoas_pipeline.net
|   |   +-- psoas_pipeline.pnml
|   +-- nusmv/                  # LTL / CTL model (NuSMV)
|   |   +-- psoas_pipeline.smv
|   +-- prism/                  # DTMC probabilistic model (PRISM)
|       +-- psoas_dtmc.prism
|       +-- psoas_reward.props
+-- results/                    # Raw tool output logs
|   +-- mcrl2_results.txt
|   +-- nusmv_results.txt
|   +-- prism_results.txt
|   +-- tina_results.txt
+-- figures/                    # All publication figures (PNG)
+-- docs/                       # Final deliverables (Word format)
|   +-- FM_Final_Report.docx
|   +-- FM_Project_Proposal_v2.docx
|   +-- FM_Technical_Documentation.docx
+-- scripts/                    # Python figure and report generators
    +-- generate_figures.py
    +-- write_report.py
    +-- write_proposal.py
```

---

## Pipeline Overview

The system models a **radiomics processing pipeline** operating on 56 bilateral CT scans from real clinical data:

```
IDLE -> INGEST -> QC (left + right) -> EXTRACT -> FEAT SYNC -> OUTLIER -> REGRESS -> DONE
                |                                                                      ^
           INGEST FAIL              QC FAIL --------------------------------------------+
```

| Stage | Description |
|-------|-------------|
| **INGEST** | Load NIfTI volume; fail if unreadable |
| **QC** | Validate bilateral psoas segmentation masks |
| **EXTRACT** | Compute left and right radiomic feature vectors |
| **FEAT SYNC** | Synchronise both feature sets into one record |
| **OUTLIER** | Score and flag statistical outliers |
| **REGRESS** | Produce final regression-ready dataset |

---

## Formal Methods Applied

### 1 - CCS / LTS Bisimulation (mCRL2 2025)

Two pipeline variants are specified in CCS and compared for behavioural equivalence.

| | Variant A - Sequential | Variant B - Concurrent |
|-|------------------------|------------------------|
| **QC order** | Fixed: left then right | Non-deterministic: either first |
| **States** | 13 | 12 |
| **Transitions** | 16 | 13 |
| **After `ingest`** | Only `qc_left` available | Both `qc_left` and `qc_right` available |

**Result:** `ltscompare` confirms the variants are **NOT bisimilar** under either strong or weak bisimilarity. The non-deterministic branching structure after `ingest` creates an irreconcilable divergence.

```
LTSs are not equal (strong bisimilarity)  -> false
LTSs are not equal (weak bisimilarity)    -> false
```

---

### 2 - Petri Net Reachability (TINA 4.0)

An 11-place, 10-transition, 22-arc Petri net with an AND-fork (bilateral QC) and AND-join (feature synchronisation).

| Property | Result |
|----------|--------|
| Markings (reachable states) | **15** |
| Transitions in reachability graph | **18** |
| Bounded (<=1 token per place) | **YES** |
| Dead transitions | **0** |
| Terminal markings | **5** (1 success + 4 failure variants) |

The net is **safe** (1-bounded) -- at most one job is in flight at any time -- and **deadlock-free** (no dead transitions).

---

### 3 - LTL / CTL Model Checking (NuSMV 2.6.0)

13 temporal logic properties verified using symbolic BDD model checking.

#### Safety Properties (all `G` invariants)

| ID | Property | Result |
|----|----------|--------|
| S1 | `G( REGRESS -> feat_left_ready AND feat_right_ready )` | PASS |
| S2 | `G NOT( DONE AND QC_FAIL )` -- mutually exclusive terminal states | PASS |
| S3 | `G( EXTRACT -> qc_passed )` | PASS |
| S4 | `G( OUTLIER -> feat_left_ready AND feat_right_ready )` | PASS |
| S5 | `G( DONE -> outliers_done )` | PASS |

#### Liveness Properties (all `GF` eventualities)

| ID | Property | Result |
|----|----------|--------|
| L1 | `G( IDLE -> F(DONE OR QC_FAIL OR INGEST_FAIL) )` -- pipeline always terminates | PASS |
| L2 | `G( FEAT_SYNC -> F REGRESS )` | PASS |
| L3 | `G( INGEST -> F(QC OR INGEST_FAIL) )` | PASS |
| L4 | `G( QC AND qc_left_ok AND qc_right_ok -> F(feat_left_ready AND feat_right_ready) )` | PASS |

#### CTL Properties

| ID | Property | Result |
|----|----------|--------|
| C1 | `EF( DONE )` -- success is reachable | PASS |
| C2 | `EF( QC_FAIL )` -- failure path is modelled | PASS |
| C3 | `NOT AF( INGEST_FAIL )` -- ingest failure is not inevitable | PASS |
| C4 | `AG( REGRESS -> feat_left_ready AND feat_right_ready )` | PASS |

**Score: 13 / 13 PASS**

---

### 4 - DTMC Probabilistic Analysis (PRISM 4.10)

A Discrete-Time Markov Chain with empirically estimated transition probabilities from the real dataset.

| Parameter | Value | Basis |
|-----------|-------|-------|
| `P_INGEST` | 0.97 | 97% of scans loaded without error |
| `P_QC_L` | 0.82 | 82% of left masks passed quality check |
| `P_QC_R` | 0.79 | 79% of right masks passed quality check |
| `P_QC_joint` | 0.648 | 0.82 x 0.79 (independent QC steps) |

| Query | Result |
|-------|--------|
| `P=? [F s=7]` -- P(DONE) | **0.628366** |
| `P=? [F s=9]` -- P(QC_FAIL) | **0.341634** |
| `P=? [F s=8]` -- P(INGEST_FAIL) | **0.030000** |
| `R{"steps"}=? [F done]` -- E[steps] | **5.483464** |

---

## Key Figures

<table>
<tr>
<td align="center"><img src="figures/fig1_ct_overlay.png" width="420"/><br/><b>Fig 1</b> - CT Overlay: 6 subjects with bilateral psoas segmentation (Red=left, Green=right)</td>
<td align="center"><img src="figures/fig8_strip.png" width="420"/><br/><b>Fig 8</b> - Consecutive axial CT slices showing psoas segmentation across z-planes</td>
</tr>
<tr>
<td align="center"><img src="figures/fig2_lts.png" width="420"/><br/><b>Fig 2</b> - Labelled Transition System</td>
<td align="center"><img src="figures/fig3_petri_net.png" width="420"/><br/><b>Fig 3</b> - Petri Net</td>
</tr>
<tr>
<td align="center"><img src="figures/fig4a_variant_A.png" width="320"/><br/><b>Fig 4a</b> - Bisimulation: Variant A (Sequential QC)</td>
<td align="center"><img src="figures/fig4b_variant_B_verdict.png" width="420"/><br/><b>Fig 4b</b> - Bisimulation: Variant B + Verdict</td>
</tr>
<tr>
<td align="center"><img src="figures/fig5_mdp.png" width="420"/><br/><b>Fig 5</b> - DTMC Probability Flow</td>
<td align="center"><img src="figures/fig6_dashboard.png" width="420"/><br/><b>Fig 6</b> - Verification Dashboard (13/13)</td>
</tr>
<tr>
<td align="center"><img src="figures/fig7_stats.png" width="420"/><br/><b>Fig 7</b> - Dataset Statistics</td>
<td align="center"><img src="figures/fig9_tool_pipeline.png" width="420"/><br/><b>Fig 9</b> - Tool Pipeline Overview</td>
</tr>
</table>

---

## How to Reproduce

### Requirements

| Tool | Version | Purpose |
|------|---------|---------|
| [mCRL2](https://mcrl2.org/web/user_manual/download.html) | 2025 | CCS/LTS bisimulation |
| [TINA](http://projects.laas.fr/tina/) | 4.0.0 | Petri net analysis |
| [NuSMV](https://nusmv.fbk.eu) | 2.6.0 | LTL/CTL model checking |
| [PRISM](https://www.prismmodelchecker.org) | 4.10+ | Probabilistic model checking (DTMC) |
| Python | 3.10+ | Figure and report generation |

### Reproduce LTS Bisimulation (mCRL2)

```bash
mcrl22lps models/ccs/ccs_sequential.mcrl2 seq.lps
mcrl22lps models/ccs/ccs_concurrent.mcrl2 con.lps
lps2lts seq.lps seq.lts
lps2lts con.lps con.lts
ltscompare --equivalence=bisim      seq.lts con.lts
ltscompare --equivalence=weak-bisim seq.lts con.lts
```

### Reproduce Petri Net Analysis (TINA)

```bash
tina -R models/petri_net/psoas_pipeline.net
```

### Reproduce LTL/CTL Verification (NuSMV)

```bash
NuSMV models/nusmv/psoas_pipeline.smv
```

### Reproduce Probabilistic Analysis (PRISM)

```bash
prism models/prism/psoas_dtmc.prism -pf 'P=? [F s=7]'
prism models/prism/psoas_dtmc.prism -pf 'P=? [F s=9]'
prism models/prism/psoas_dtmc.prism -pf 'P=? [F s=8]'
prism models/prism/psoas_dtmc.prism models/prism/psoas_reward.props
```

### Regenerate Figures and Reports

```bash
pip install matplotlib numpy nibabel python-docx
python scripts/generate_figures.py
python scripts/write_report.py
python scripts/write_proposal.py
```

---

## Dataset

- **56** bilateral psoas CT scans (NIfTI `.nii` format)
- Mean axial slice count: **~427 slices per volume**
- Slice thickness: 1.0 mm (60%), 1.5 mm, 2.0 mm, 5.0 mm
- Segmentation labels: **1** = left psoas, **2** = right psoas
- Mean left volume: ~620,000 voxels
- Mean right volume: ~590,000 voxels
- Mean left-right asymmetry: ~+5% (left dominant)

---

## Project Completeness Assessment

| Deliverable | Status |
|-------------|--------|
| CCS models (Variant A & B) | Complete |
| mCRL2 bisimulation verification | Complete -- NOT bisimilar confirmed |
| Petri net model (TINA) | Complete -- 1-bounded, 0 dead transitions |
| NuSMV LTL/CTL model | Complete -- 13/13 PASS |
| PRISM DTMC model | Complete -- 4 queries verified |
| Dataset statistics | Complete -- 56 scans analysed |
| Publication figures (9 total) | Complete |
| Final report (~18 pages) | Complete |
| Project proposal | Complete |
| Technical documentation | Complete |

**The project is complete and ready for submission.**

---

## Authors

| Name | Student ID |
|------|-----------|
| Merim Jusufbegovic | 20101 |
| Almir Mustafic | 20114 |

---

## License

This project is released for academic and educational use.  
Formal model files and scripts are provided as-is for reproducibility.
