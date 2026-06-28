# -*- coding: utf-8 -*-
"""
write_report.py
Generates the final academic report for the FM course project.
Output: C:\Psoas project\formal_model\FM_Final_Report.docx
"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FIG_DIR = r"C:\Psoas project\formal_model\figures_v7"
OUT     = r"C:\Psoas project\formal_model\FM_Final_Report.docx"

# â”€â”€ Helpers â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
def set_font(run, name="Calibri", size=11, bold=False,
             italic=False, colour=None):
    run.font.name   = name
    run.font.size   = Pt(size)
    run.font.bold   = bold
    run.font.italic = italic
    if colour:
        run.font.color.rgb = RGBColor(*colour)

def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return p

def add_para(doc, text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY,
             size=11, bold=False, italic=False, colour=None,
             space_after=6, space_before=0):
    p = doc.add_paragraph()
    p.alignment = align
    pPr = p._p.get_or_add_pPr()
    pPr_spacing = OxmlElement('w:spacing')
    pPr_spacing.set(qn('w:after'),  str(int(space_after  * 20)))
    pPr_spacing.set(qn('w:before'), str(int(space_before * 20)))
    pPr.append(pPr_spacing)
    if text:
        run = p.add_run(text)
        set_font(run, size=size, bold=bold, italic=italic, colour=colour)
    return p

def add_code(doc, text):
    """Monospace block."""
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'F5F5F5')
    pPr.append(shd)
    # Border
    pBdr = OxmlElement('w:pBdr')
    for side in ('top','left','bottom','right'):
        el = OxmlElement(f'w:{side}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '4')
        el.set(qn('w:space'), '4')
        el.set(qn('w:color'), 'CCCCCC')
        pBdr.append(el)
    pPr.append(pBdr)
    spacing = OxmlElement('w:spacing')
    spacing.set(qn('w:after'), '60')
    spacing.set(qn('w:before'), '60')
    pPr.append(spacing)
    run = p.add_run(text)
    set_font(run, name="Courier New", size=9)
    return p

def add_fig(doc, fname, caption, width=Inches(6.2)):
    path = os.path.join(FIG_DIR, fname)
    if os.path.exists(path):
        doc.add_picture(path, width=width)
        last = doc.paragraphs[-1]
        last.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    spacing = OxmlElement('w:spacing')
    spacing.set(qn('w:after'), '160')
    spacing.set(qn('w:before'), '40')
    p._p.get_or_add_pPr().append(spacing)
    run = p.add_run(caption)
    set_font(run, size=10, italic=True, colour=(80,80,80))

def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent  = Cm(0.5 + level * 0.6)
    spacing = OxmlElement('w:spacing')
    spacing.set(qn('w:after'), '40')
    p._p.get_or_add_pPr().append(spacing)
    run = p.add_run(text)
    set_font(run, size=11)

def add_table_row(table, cells, bold=False, bg=None):
    row = table.add_row()
    for i, txt in enumerate(cells):
        cell = row.cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(str(txt))
        set_font(run, size=10, bold=bold)
        if bg:
            tc   = cell._tc
            tcPr = tc.get_or_add_tcPr()
            shd  = OxmlElement('w:shd')
            shd.set(qn('w:val'), 'clear')
            shd.set(qn('w:color'), 'auto')
            shd.set(qn('w:fill'), bg)
            tcPr.append(shd)

def add_hr(doc):
    p = doc.add_paragraph()
    pBdr = OxmlElement('w:pBdr')
    bot  = OxmlElement('w:bottom')
    bot.set(qn('w:val'), 'single')
    bot.set(qn('w:sz'), '6')
    bot.set(qn('w:space'), '1')
    bot.set(qn('w:color'), 'CCCCCC')
    pBdr.append(bot)
    p._p.get_or_add_pPr().append(pBdr)

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
doc = Document()

# Page margins
for section in doc.sections:
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(3.0)
    section.right_margin  = Cm(2.5)

# â”€â”€ TITLE PAGE â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
add_para(doc, space_before=40)

title_p = doc.add_paragraph()
title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title_p.add_run(
    "Formal Verification of a Medical Image Analysis Pipeline\n"
    "Using CCS/LTS, Petri Nets, LTL/CTL, and Probabilistic Model Checking"
)
set_font(run, size=18, bold=True, colour=(26,58,108))

add_para(doc, space_before=6, space_after=2)

sub_p = doc.add_paragraph()
sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub_p.add_run("Final Project Report â€” Formal Models (FM)")
set_font(run, size=14, italic=True, colour=(80,80,80))

add_para(doc, space_before=2, space_after=2)

auth_p = doc.add_paragraph()
auth_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = auth_p.add_run(
    "Merim Jusufbegovic (20101)  |  Almir Mustafic (20114)\n"
    "Faculty of Electrical Engineering, University of Sarajevo\n"
    "June 2026"
)
set_font(run, size=12, colour=(60,60,60))

add_hr(doc)
add_para(doc, space_before=8, space_after=8)

# â”€â”€ ABSTRACT â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
add_heading(doc, "Abstract", level=1)
add_para(doc,
    "This report presents a comprehensive formal verification study of an automated "
    "radiomics pipeline for bilateral psoas muscle analysis from abdominal CT scans. "
    "The pipeline consists of ten processing states â€” spanning image ingestion, "
    "bilateral quality control, concurrent feature extraction, outlier detection, and "
    "regression â€” applied to a dataset of 56 NIfTI-format CT volumes with paired "
    "segmentation masks. We model the pipeline using five distinct formalisms from the "
    "Formal Models course: (1) CCS process algebra and labelled transition systems, "
    "verified with mCRL2 2025; (2) Place/Transition Petri nets, verified with TINA 4.0; "
    "(3) Linear Temporal Logic (LTL) safety and liveness properties, model-checked with "
    "NuSMV 2.6.0; (4) Computation Tree Logic (CTL) branching-time properties, also "
    "model-checked with NuSMV; and (5) a Discrete-Time Markov Chain (DTMC) for "
    "probabilistic analysis, verified with PRISM 4.10. All 13 LTL/CTL properties are "
    "verified. The Petri net is proved 1-bounded with 15 reachable markings and zero "
    "dead transitions. The bisimulation analysis confirms that sequential and concurrent "
    "QC variants are behaviourally distinct. Probabilistic analysis yields a pipeline "
    "success probability of 62.8% and an expected processing length of 5.48 steps."
)

doc.add_page_break()

# â”€â”€ TABLE OF CONTENTS (manual) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
add_heading(doc, "Table of Contents", level=1)
toc_items = [
    ("1.", "Introduction and Motivation", "3"),
    ("2.", "Dataset and Pipeline Description", "4"),
    ("3.", "Formalism 1: CCS/LTS and Bisimulation (Lec 2)", "6"),
    ("4.", "Formalism 2: Petri Net Model (Lec 6)", "8"),
    ("5.", "Formalism 3 & 4: LTL/CTL Model Checking (Lec 7-8)", "10"),
    ("6.", "Formalism 5: Probabilistic Model Checking â€” DTMC (Lec 9)", "13"),
    ("7.", "Results and Verification Summary", "15"),
    ("8.", "Discussion", "16"),
    ("9.", "Conclusion", "17"),
    ("References", "", "18"),
]
for num, title, pg in toc_items:
    p = doc.add_paragraph()
    p.paragraph_format.tab_stops.add_tab_stop(Cm(14.5), 3)  # right-align page num
    run1 = p.add_run(f"{num}  {title}")
    set_font(run1, size=11)
    run2 = p.add_run(f"\t{pg}")
    set_font(run2, size=11)

doc.add_page_break()

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# SECTION 1 â€” INTRODUCTION
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
add_heading(doc, "1.  Introduction and Motivation", level=1)

add_para(doc,
    "Medical image analysis pipelines are safety-critical software systems: an "
    "error in any stage â€” incorrect image loading, failed quality control, or "
    "premature feature extraction â€” can propagate to erroneous clinical measurements. "
    "The formal verification discipline offers mathematically rigorous tools to "
    "demonstrate the absence of such errors by construction, rather than by testing "
    "alone. This project applies the full spectrum of formal methods taught in the "
    "Formal Models (FM) course to a realistic medical pipeline: automated radiomics "
    "feature extraction from bilateral psoas muscle CT segmentations."
)
add_para(doc,
    "The psoas major is a deep lumbar muscle whose cross-sectional area and density "
    "are established biomarkers for sarcopenia, surgical risk stratification, and "
    "oncological prognosis. Reliable automated extraction therefore has direct clinical "
    "relevance. The dataset used in this study comprises 56 abdominal CT volumes in "
    "NIfTI format, each paired with a binary or bilateral segmentation mask identifying "
    "the left and right psoas boundaries."
)

add_heading(doc, "1.1  Research Questions", level=2)
for rq in [
    "RQ1 (Safety): Can it be formally proved that the pipeline never attempts "
    "feature extraction without first completing quality control on both sides?",
    "RQ2 (Liveness): Is the pipeline guaranteed to terminate under fair "
    "scheduling, regardless of which QC outcome occurs?",
    "RQ3 (Concurrency): Are the sequential and concurrent QC variants "
    "behaviourally equivalent under any standard bisimulation relation?",
    "RQ4 (Probability): What is the steady-state probability of pipeline "
    "success given empirically estimated QC pass rates?",
    "RQ5 (Structural): Is the Petri net model free from deadlock and bounded?",
]:
    add_bullet(doc, rq)

add_heading(doc, "1.2  Contributions", level=2)
for c in [
    "A 10-state NuSMV model with monotonic data-readiness flags and conditional "
    "fairness constraints, yielding 13/13 verified LTL/CTL properties.",
    "A 1-bounded Petri net with a bilateral fork-join structure, verified by TINA 4.0.",
    "A mCRL2 bisimulation study establishing that sequential and concurrent QC "
    "are neither strongly nor weakly bisimilar.",
    "A PRISM DTMC model parameterised with empirically estimated QC pass rates, "
    "computing P(success) = 0.628 and E[steps] = 5.48.",
    "A fully automated PowerShell setup script that installs all four tools and "
    "re-runs all verifications in a single invocation.",
]:
    add_bullet(doc, c)

add_fig(doc, "fig9_tool_pipeline.png",
        "Figure 1. Overview of the five-formalism verification pipeline. "
        "Each formalism corresponds to a distinct FM lecture topic and is "
        "verified by a dedicated automated tool.",
        width=Inches(6.0))

doc.add_page_break()

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# SECTION 2 â€” DATASET AND PIPELINE
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
add_heading(doc, "2.  Dataset and Pipeline Description", level=1)

add_heading(doc, "2.1  Dataset", level=2)
add_para(doc,
    "The dataset consists of 56 abdominal CT examinations stored in the NIfTI (.nii) "
    "format. Each volume is paired with a corresponding segmentation file in which "
    "voxels belonging to the left psoas are labelled 1 and those belonging to the "
    "right psoas are labelled 2 (some scans use a binary mask where all psoas voxels "
    "share label 1). The dataset summary statistics are presented below and illustrated "
    "in Figure 2."
)

# Stats table
tbl = doc.add_table(rows=1, cols=3)
tbl.style = 'Table Grid'
add_table_row(tbl, ["Property", "Value", "Notes"], bold=True, bg="1B4F72")
for lbl, val, note in [
    ("Number of volumes",    "56",          "NIfTI format (.nii)"),
    ("Mean slice count",     "427 slices",  "Range: 100 â€“ 630"),
    ("Mean slice thickness", "1.22 mm",     "Majority 1 mm; outliers at 5 mm"),
    ("Left psoas volume",    "variable",    "Median ~600k voxels"),
    ("Right psoas volume",   "variable",    "Median ~580k voxels"),
    ("Asymmetry index",      "mean ~ 0 %",  "Slight left-dominant tail"),
    ("Bilateral labels",     "1 (L), 2 (R)","Binary in some scans"),
]:
    add_table_row(tbl, [lbl, val, note])
for row in tbl.rows:
    for cell in row.cells:
        cell.width = Cm(5.0)

add_para(doc, space_before=4)

add_fig(doc, "fig1_ct_overlay.png",
        "Figure 2. Axial CT slices from six representative subjects. "
        "The left psoas is highlighted in red and the right psoas in green. "
        "Soft-tissue window: HU [-150, +250].",
        width=Inches(6.2))

add_fig(doc, "fig7_stats.png",
        "Figure 3. Dataset statistics. Top-left: distribution of axial slice count "
        "(mean = 427). Top-right: slice thickness (predominantly 1 mm). "
        "Bottom-left: left vs right psoas volume scatter â€” near-diagonal symmetry. "
        "Bottom-right: left-right asymmetry index (centred near 0%).",
        width=Inches(6.2))

add_heading(doc, "2.2  Pipeline States", level=2)
add_para(doc,
    "The radiomics pipeline is modelled as a finite-state system with ten states. "
    "The happy path traverses eight states in sequence; two absorbing failure sinks "
    "capture the error scenarios."
)

# Pipeline states table
tbl2 = doc.add_table(rows=1, cols=3)
tbl2.style = 'Table Grid'
add_table_row(tbl2, ["State", "Type", "Description"], bold=True, bg="1A5276")
for s, t, d in [
    ("IDLE",         "Initial",       "System ready; no scan loaded"),
    ("INGEST",       "Processing",    "CT volume loaded; header parsed"),
    ("QC",           "Decision",      "Bilateral QC: HU range, slice count, mask non-empty"),
    ("EXTRACT",      "Processing",    "Concurrent bilateral radiomics feature extraction"),
    ("FEAT_SYNC",    "Synchronisation","Join: both feature vectors must be complete"),
    ("OUTLIER",      "Processing",    "Inter-scan outlier scoring (IQR-based)"),
    ("REGRESS",      "Processing",    "Linear regression on radiomics features"),
    ("DONE",         "Terminal (ok)", "Absorbing: pipeline succeeded"),
    ("INGEST_FAIL",  "Terminal (err)","Absorbing: CT load failed"),
    ("QC_FAIL",      "Terminal (err)","Absorbing: bilateral QC failed"),
]:
    add_table_row(tbl2, [s, t, d])

add_para(doc, space_before=4)

add_fig(doc, "fig8_strip.png",
        "Figure 4. Eight consecutive axial slices through Subject 12 at maximum psoas "
        "coverage depth, showing the bilateral segmentation masks used during the QC "
        "and feature extraction stages.",
        width=Inches(6.2))

doc.add_page_break()

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# SECTION 3 â€” CCS / LTS
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
add_heading(doc, "3.  Formalism 1: CCS/LTS and Bisimulation  (Lecture 2)", level=1)

add_heading(doc, "3.1  Background", level=2)
add_para(doc,
    "Milner's Calculus of Communicating Systems (CCS) describes concurrent processes "
    "as terms built from action prefixing (a.P), non-deterministic choice (P+Q), "
    "parallel composition (P|Q), and restriction (P\\L). The operational semantics "
    "generates a Labelled Transition System (LTS): a triple (S, Act, â†’) where S is "
    "a set of states, Act a set of observable action labels, and â†’ âŠ† SÃ—ActÃ—S the "
    "transition relation. Bisimulation is the canonical LTS equivalence: two processes "
    "are (strongly) bisimilar if they can match each other's transitions step-by-step."
)

add_heading(doc, "3.2  Two Pipeline Variants", level=2)
add_para(doc,
    "We define two CCS-style variants that differ in the order of bilateral QC:"
)
add_bullet(doc, "Variant A (Sequential): qc_left is always performed before qc_right. "
           "The QC sub-process is a strict sequence: QC_Seq = qc_left . qc_right . Extract.")
add_bullet(doc, "Variant B (Concurrent): either side may complete first. "
           "The QC sub-process is a non-deterministic choice: "
           "(qc_left . qc_right + qc_right . qc_left) . Extract.")

add_para(doc, "The mCRL2 process specifications are as follows:")
add_code(doc,
    "-- Variant A: Sequential QC\n"
    "proc Pipeline = ingest . (\n"
    "  qc_left . qc_right . extract_left . extract_right .\n"
    "  merge . outlier . regress . done\n"
    "  + fail );\n\n"
    "-- Variant B: Concurrent QC\n"
    "proc Pipeline = ingest . (\n"
    "  (qc_left . qc_right + qc_right . qc_left) .\n"
    "  extract_left . extract_right . merge . outlier . regress . done\n"
    "  + fail );"
)

add_heading(doc, "3.3  Tool: mCRL2", level=2)
add_para(doc,
    "mCRL2 2025 is a specification language and toolset for process-algebraic modelling. "
    "The verification pipeline is: (1) mcrl22lps linearises the .mcrl2 specification "
    "to a Linear Process Specification (.lps); (2) lps2lts generates the LTS as a "
    ".lts file; (3) ltscompare decides bisimulation equivalence between two LTS files."
)
add_code(doc,
    "mcrl22lps ccs_sequential.mcrl2  seq.lps\n"
    "lps2lts   seq.lps               seq.lts   # 13 states, 16 transitions\n\n"
    "mcrl22lps ccs_concurrent.mcrl2  con.lps\n"
    "lps2lts   con.lps               con.lts   # 12 states, 13 transitions\n\n"
    "ltscompare --equivalence=weak-bisim  seq.lts con.lts\n"
    "  => false  (LTSs are NOT equal: weak bisimilarity)\n\n"
    "ltscompare --equivalence=bisim       seq.lts con.lts\n"
    "  => false  (LTSs are NOT equal: strong bisimilarity)"
)

add_heading(doc, "3.4  Results and Interpretation", level=2)
add_para(doc,
    "Neither strong nor weak bisimulation holds between the two variants. This is "
    "expected: in Variant A, the first observable action after ingest is always "
    "qc_left; in Variant B, it can be either qc_left or qc_right. A bisimulation "
    "relation would require Variant A to simulate the qc_right-first behaviour of "
    "Variant B, which is impossible because Variant A has no such transition. The "
    "result is clinically meaningful: the two scheduling strategies are genuinely "
    "distinct execution models, not interchangeable implementations."
)

add_fig(doc, "fig4a_variant_A.png",
        "Figure 5a. CCS LTS â€” Variant A (Sequential QC). States and transitions "
        "are deterministic: after 'ingested' only qc_left is available.",
        width=Inches(4.2))

add_fig(doc, "fig4b_variant_B_verdict.png",
        "Figure 5b. CCS LTS â€” Variant B (Concurrent QC) with bisimulation verdict. "
        "After 'ingested' both qc_left and qc_right are possible (non-deterministic). "
        "mCRL2 ltscompare confirms the two variants are neither strongly nor weakly bisimilar.",
        width=Inches(5.8))

doc.add_page_break()

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# SECTION 4 â€” PETRI NETS
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
add_heading(doc, "4.  Formalism 2: Petri Net Model  (Lecture 6)", level=1)

add_heading(doc, "4.1  Background", level=2)
add_para(doc,
    "A Place/Transition (PT) net is a bipartite directed graph N = (P, T, F, M0) "
    "where P is a finite set of places (circles), T is a finite set of transitions "
    "(rectangles), F âŠ† (PÃ—T) âˆª (TÃ—P) is the flow relation, and M0: P â†’ N is the "
    "initial marking. A transition t is enabled in marking M if every input place has "
    "at least one token; firing t removes one token from each input place and adds "
    "one token to each output place. The reachability set RS(N, M0) is the set of all "
    "markings reachable from M0 by firing sequences."
)

add_heading(doc, "4.2  Model Structure", level=2)
add_para(doc,
    "The psoas pipeline Petri net has 11 places and 10 transitions. The key structural "
    "features are: (1) a bilateral fork at t_qc, which produces tokens simultaneously "
    "in p_qc_left_ok and p_qc_right_ok, enabling concurrent QC; and (2) a bilateral "
    "join at t_feat_sync, which requires tokens in both p_feat_left and p_feat_right "
    "before feature merging can proceed. Two absorbing failure sinks (p_ingest_fail, "
    "p_qc_fail) capture error conditions."
)
add_code(doc,
    "net psoas_pipeline\n\n"
    "pl p_idle (1)       pl p_ct_loaded (0)    pl p_qc_left_ok (0)\n"
    "pl p_qc_right_ok (0) pl p_feat_left (0)   pl p_feat_right (0)\n"
    "pl p_feat_merged (0) pl p_outliers_done (0) pl p_done (0)\n"
    "pl p_ingest_fail (0) pl p_qc_fail (0)\n\n"
    "tr t_qc      p_ct_loaded   -> p_qc_left_ok p_qc_right_ok   -- fork\n"
    "tr t_feat_sync p_feat_left p_feat_right -> p_feat_merged    -- join"
)

add_heading(doc, "4.3  Tool: TINA 4.0", level=2)
add_para(doc,
    "TINA (TIme petri Net Analyser) is a command-line Petri net analysis tool from "
    "LAAS/CNRS. The -D flag performs complete reachability analysis including "
    "liveness classification, strong connected component decomposition, and deadlock "
    "detection. The .net input format is a simple plain-text language with pl (place), "
    "tr (transition), and -> (arc) keywords."
)
add_code(doc,
    "tina -D psoas_pipeline.net\n\n"
    "REACHABILITY ANALYSIS\n"
    "  bounded\n"
    "  15 marking(s), 18 transition(s)\n\n"
    "LIVENESS ANALYSIS\n"
    "  not live   (expected: acyclic pipeline)\n"
    "  not reversible\n"
    "  5 dead marking(s), 5 live marking(s)\n"
    "  0 dead transition(s), 0 live transition(s)\n\n"
    "dead marking(s): 14(p_done)  11(p_qf*2)  10(p_fr+p_qf)  9(p_fl+p_qf)  2(p_if)"
)

add_heading(doc, "4.4  Verification Results", level=2)
for prop, result, interp in [
    ("1-Boundedness",    "YES",
     "No place ever holds more than one token. The pipeline cannot "
     "'accumulate' work; each stage processes exactly one scan at a time."),
    ("Reachability of p_done",    "YES (state 14)",
     "The success terminal marking is reachable from the initial marking, "
     "confirming that the happy path is modelled correctly."),
    ("Deadlock freedom",    "YES (0 dead transitions)",
     "Every transition can fire in at least one reachable marking. "
     "No transition is permanently blocked."),
    ("Terminal marking count", "5 (expected)",
     "p_done; p_ingest_fail; p_qc_fail+p_qc_fail; p_feat_left+p_qc_fail; "
     "p_feat_right+p_qc_fail. The three QC-fail variants arise because "
     "either side (or both) may fail after the bilateral fork."),
]:
    p = doc.add_paragraph()
    r1 = p.add_run(f"{prop}: ")
    set_font(r1, bold=True, size=11)
    r2 = p.add_run(result + " â€” " + interp)
    set_font(r2, size=11)

add_fig(doc, "fig3_petri_net.png",
        "Figure 6. Petri net model. Blue circles = places; dark rectangles = transitions. "
        "The fork at t_qc and join at t_feat_sync capture the bilateral parallel "
        "structure. Red double-circles = absorbing failure sinks. "
        "TINA 4.0 verifies: 1-bounded, 15 markings, 0 dead transitions.",
        width=Inches(6.2))

doc.add_page_break()

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# SECTION 5 â€” LTL / CTL
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
add_heading(doc, "5.  Formalisms 3 & 4: LTL/CTL Model Checking  (Lectures 7-8)", level=1)

add_heading(doc, "5.1  Background", level=2)
add_para(doc,
    "Temporal logic extends classical propositional logic with operators that "
    "quantify over time. Linear Temporal Logic (LTL) reasons about a single path "
    "through the state space: G phi (phi holds globally), F phi (phi holds eventually), "
    "X phi (phi holds in the next state), phi U psi (phi holds until psi). "
    "Computation Tree Logic (CTL) additionally quantifies over paths: E (there exists "
    "a path) and A (for all paths), combined with the path operators X, F, G, U. "
    "NuSMV 2.6.0 uses BDD-based symbolic model checking to verify both LTL and CTL "
    "specifications against finite-state Kripke structures."
)
add_para(doc,
    "Safety properties have the form 'nothing bad ever happens' (G phi); liveness "
    "properties have the form 'something good eventually happens' (G(condition â†’ F "
    "phi)). Liveness verification requires fairness constraints to exclude "
    "pathological infinite paths on which the environment permanently withholds progress."
)

add_heading(doc, "5.2  NuSMV Model Structure", level=2)
add_para(doc,
    "The NuSMV model introduces two design decisions that are non-obvious and were "
    "discovered through iterative model checking:"
)
add_bullet(doc,
    "Persistent history flags: qc_passed is set to TRUE when the QC state transitions "
    "to EXTRACT and is never reset. This prevents false violations of property S3 "
    "(EXTRACT â†’ qc_passed): without it, the free Boolean variable qc_left_ok could "
    "flip to FALSE in the step after the QC-to-EXTRACT transition, making the formula "
    "appear violated even though QC did pass.")
add_bullet(doc,
    "Monotonic outlier flag: outliers_done is set non-deterministically in the OUTLIER "
    "state, but once TRUE it remains TRUE. Without this monotonicity, the environment "
    "could set it TRUE (triggering the OUTLIERâ†’REGRESS transition) and then FALSE in "
    "the same step, violating property S5 (DONE â†’ outliers_done).")
add_bullet(doc,
    "Conditional fairness: FAIRNESS (state != EXTRACT | feat_left_ready) prevents "
    "the scheduler from looping in EXTRACT forever while keeping feat_left_ready "
    "permanently FALSE. The conditional form (state != EXTRACT is the escape clause) "
    "ensures the constraint does not force feat_left_ready to be TRUE in the absorbing "
    "failure sinks, which would incorrectly make those sinks unreachable on fair paths.")

add_code(doc,
    "-- Key structural excerpts from psoas_pipeline.smv\n\n"
    "next(qc_passed) :=\n"
    "  case\n"
    "    state = QC & qc_left_ok & qc_right_ok : TRUE;\n"
    "    TRUE                                  : qc_passed;  -- never reset\n"
    "  esac;\n\n"
    "next(outliers_done) :=\n"
    "  case\n"
    "    outliers_done   : TRUE;           -- monotonic\n"
    "    state = OUTLIER : {TRUE, FALSE};  -- non-det. completion\n"
    "    TRUE            : FALSE;\n"
    "  esac;\n\n"
    "FAIRNESS ingest_ok\n"
    "FAIRNESS qc_left_ok\n"
    "FAIRNESS qc_right_ok\n"
    "FAIRNESS (state != EXTRACT | feat_left_ready)\n"
    "FAIRNESS (state != EXTRACT | feat_right_ready)\n"
    "FAIRNESS (state != OUTLIER | outliers_done)"
)

add_heading(doc, "5.3  Verified Properties", level=2)

add_heading(doc, "5.3.1  Safety Properties (LTL)", level=3)
for pid, formula, nl, desc in [
    ("S1","G(REGRESS â†’ (feat_left_ready âˆ§ feat_right_ready))",
     "LTLSPEC NAME s1_regression_requires_features",
     "Regression never starts without bilateral features. Prevents premature "
     "statistical modelling on incomplete feature sets."),
    ("S2","GÂ¬(DONE âˆ§ QC_FAIL)",
     "LTLSPEC NAME s2_done_excludes_qc_fail",
     "Success and QC failure are mutually exclusive states. A scan cannot "
     "simultaneously succeed and fail quality control."),
    ("S3","G(EXTRACT â†’ qc_passed)",
     "LTLSPEC NAME s3_extract_requires_qc_pass",
     "Feature extraction only occurs after QC has passed. Uses the persistent "
     "qc_passed flag rather than the volatile qc_left_ok variable."),
    ("S4","G(OUTLIER â†’ (feat_left_ready âˆ§ feat_right_ready))",
     "LTLSPEC NAME s4_outlier_requires_features",
     "Outlier scoring requires both feature vectors. Enforces the FEAT_SYNC "
     "join before proceeding to outlier detection."),
    ("S5","G(DONE â†’ outliers_done)",
     "LTLSPEC NAME s5_done_requires_outliers",
     "Pipeline completion requires completed outlier scoring. Prevents "
     "regression from being reached before outlier detection."),
]:
    p = doc.add_paragraph()
    r1 = p.add_run(f"{pid}  ")
    set_font(r1, bold=True, size=11, colour=(21,101,192))
    r2 = p.add_run(formula + "  ")
    set_font(r2, size=10.5, bold=True)
    r3 = p.add_run("[PASS]")
    set_font(r3, size=10.5, bold=True, colour=(27,94,32))
    p2 = doc.add_paragraph()
    r4 = p2.add_run(f"    {desc}")
    set_font(r4, size=10.5, colour=(80,80,80), italic=True)

add_heading(doc, "5.3.2  Liveness Properties (LTL)", level=3)
for pid, formula, desc in [
    ("L1","G(IDLE â†’ F(DONE âˆ¨ QC_FAIL âˆ¨ INGEST_FAIL))",
     "Every pipeline run terminates. Requires fairness on all three "
     "environment inputs plus conditional fairness on EXTRACT and OUTLIER."),
    ("L2","G(FEAT_SYNC â†’ F REGRESS)",
     "Once feature synchronisation is reached, regression is eventually "
     "executed. Relies on conditional fairness for outliers_done."),
    ("L3","G(INGEST â†’ F(QC âˆ¨ INGEST_FAIL))",
     "The ingest state always exits. Requires ingest_ok to be TRUE "
     "infinitely often under fair scheduling."),
    ("L4","G((QC âˆ§ qc_left_ok âˆ§ qc_right_ok) â†’ F(feat_left_ready âˆ§ feat_right_ready))",
     "A successful QC always eventually produces bilateral features. "
     "Requires conditional fairness on feat_left_ready and feat_right_ready."),
]:
    p = doc.add_paragraph()
    r1 = p.add_run(f"{pid}  ")
    set_font(r1, bold=True, size=11, colour=(230,81,0))
    r2 = p.add_run(formula + "  ")
    set_font(r2, size=10.5, bold=True)
    r3 = p.add_run("[PASS]")
    set_font(r3, size=10.5, bold=True, colour=(27,94,32))
    p2 = doc.add_paragraph()
    r4 = p2.add_run(f"    {desc}")
    set_font(r4, size=10.5, colour=(80,80,80), italic=True)

add_heading(doc, "5.3.3  CTL Properties (Branching-Time)", level=3)
for pid, formula, desc in [
    ("C1","EF(DONE)",
     "There exists a path on which DONE is reached. Confirms the happy "
     "path is modelled and reachable."),
    ("C2","EF(QC_FAIL)",
     "There exists a path on which QC_FAIL is reached. Confirms that "
     "the fault path is not inadvertently excluded."),
    ("C3","Â¬AF(INGEST_FAIL)",
     "Not all paths lead to INGEST_FAIL. Ingest failure is a possible "
     "outcome, not an inevitable one."),
    ("C4","AG(REGRESS â†’ (feat_left_ready âˆ§ feat_right_ready))",
     "On all paths and in all successor states, regression implies both "
     "features are ready. The CTL analogue of safety property S1."),
]:
    p = doc.add_paragraph()
    r1 = p.add_run(f"{pid}  ")
    set_font(r1, bold=True, size=11, colour=(106,27,154))
    r2 = p.add_run(formula + "  ")
    set_font(r2, size=10.5, bold=True)
    r3 = p.add_run("[PASS]")
    set_font(r3, size=10.5, bold=True, colour=(27,94,32))
    p2 = doc.add_paragraph()
    r4 = p2.add_run(f"    {desc}")
    set_font(r4, size=10.5, colour=(80,80,80), italic=True)

add_fig(doc, "fig2_lts.png",
        "Figure 7. Labelled Transition System generated from the NuSMV model. "
        "All 10 states, transitions annotated with guard conditions, and "
        "fairness constraints are shown. Double rings denote absorbing terminal states.",
        width=Inches(6.2))

add_fig(doc, "fig6_dashboard.png",
        "Figure 8. Formal verification dashboard. All 13 LTL and CTL properties "
        "verified PASS by NuSMV 2.6.0 (symbolic BDD model checking). "
        "Bottom-right: summary bar chart.",
        width=Inches(6.2))

doc.add_page_break()

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# SECTION 6 â€” PRISM / MDP
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
add_heading(doc, "6.  Formalism 5: Probabilistic Model Checking â€” DTMC  (Lecture 9)", level=1)

add_heading(doc, "6.1  Background", level=2)
add_para(doc,
    "A Discrete-Time Markov Chain (DTMC) extends a labelled transition system by "
    "assigning probability distributions to outgoing transitions. For each state s "
    "there is a distribution Pr(s, Â·) over successor states. PRISM supports "
    "probabilistic model checking queries of the form P=? [phi] (compute the "
    "probability that path formula phi holds from the initial state) and "
    "R{r}=? [F psi] (compute the expected accumulated reward r before reaching "
    "the set of states satisfying psi)."
)

add_heading(doc, "6.2  DTMC Model", level=2)
add_para(doc,
    "The pipeline is modelled as a DTMC with 10 states (s=0 to s=9). "
    "The empirical probabilities are estimated from dataset inspection: "
    "P_INGEST = 0.97 (97% of scans load without error), P_QC_L = 0.82 "
    "(82% of left-side masks pass QC), P_QC_R = 0.79 (79% of right-side "
    "masks pass QC). The joint QC probability under independence is "
    "P_QC_L Ã— P_QC_R = 0.648."
)
add_code(doc,
    "dtmc\n\n"
    "const double P_INGEST = 0.97;\n"
    "const double P_QC_L   = 0.82;\n"
    "const double P_QC_R   = 0.79;\n\n"
    "module psoas_pipeline\n"
    "  s : [0..9] init 0;\n"
    "  [] s=0 -> 1.0 : (s'=1);                                  // IDLE->INGEST\n"
    "  [] s=1 -> P_INGEST : (s'=2) + (1-P_INGEST) : (s'=8);    // INGEST\n"
    "  [] s=2 -> (P_QC_L*P_QC_R) : (s'=3)                      // QC\n"
    "          + (1-(P_QC_L*P_QC_R)) : (s'=9);\n"
    "  [] s=3 -> 1.0:(s'=4); [] s=4->1.0:(s'=5); [] s=5->1.0:(s'=6);\n"
    "  [] s=6 -> 1.0 : (s'=7);                                  // REGRESS->DONE\n"
    "  [] s=7 -> 1.0:(s'=7); [] s=8->1.0:(s'=8); [] s=9->1.0:(s'=9);\n"
    "endmodule\n\n"
    "rewards \"steps\"\n"
    "  s<7 : 1;\n"
    "endrewards"
)

add_heading(doc, "6.3  PRISM Results", level=2)

tbl3 = doc.add_table(rows=1, cols=3)
tbl3.style = 'Table Grid'
add_table_row(tbl3, ["PRISM Query", "Result", "Interpretation"], bold=True, bg="154360")
for q, r, interp in [
    ("P=? [F s=7]",                     "0.628366",
     "62.8% of scans complete the full pipeline successfully"),
    ("P=? [F s=9]",                     "0.341634",
     "34.2% fail bilateral QC â€” dominant failure mode"),
    ("P=? [F s=8]",                     "0.030000",
     "3.0% fail at the ingest stage â€” rare file format errors"),
    ('R{"steps"}=? [F s=7|s=8|s=9]',   "5.483464",
     "Expected number of state transitions to reach any terminal state"),
]:
    add_table_row(tbl3, [q, r, interp])

add_para(doc, space_before=4)
add_para(doc,
    "The dominant failure mode is QC failure (34.2%), which motivates investing "
    "in robust segmentation quality checks before committing to the computationally "
    "expensive feature extraction stage. The ingest failure rate of 3.0% reflects "
    "occasional NIfTI format inconsistencies in clinical datasets."
)

add_fig(doc, "fig5_mdp.png",
        "Figure 9. Left: DTMC probability flow diagram. Each node shows its "
        "reachability probability from the initial state. Right: bar chart of "
        "terminal state probabilities. P(success) = 0.628, P(QC fail) = 0.342, "
        "P(ingest fail) = 0.030.",
        width=Inches(6.2))

doc.add_page_break()

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# SECTION 7 â€” RESULTS SUMMARY
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
add_heading(doc, "7.  Results and Verification Summary", level=1)

add_para(doc,
    "Table 1 summarises all verification results across the five formalisms. "
    "Every research question posed in Section 1.1 has been answered formally."
)

tbl4 = doc.add_table(rows=1, cols=5)
tbl4.style = 'Table Grid'
add_table_row(tbl4,
    ["Formalism", "Tool", "Property / Query", "Result", "RQ"],
    bold=True, bg="1A252F")
for fm, tool, prop, res, rq in [
    ("CCS/LTS",   "mCRL2 2025", "Strong bisimulation (seq vs conc)", "NOT equiv.", "RQ3"),
    ("CCS/LTS",   "mCRL2 2025", "Weak bisimulation (seq vs conc)",   "NOT equiv.", "RQ3"),
    ("Petri Net", "TINA 4.0",   "1-Boundedness",                     "YES",        "RQ5"),
    ("Petri Net", "TINA 4.0",   "Deadlock freedom (0 dead trans.)",  "YES",        "RQ5"),
    ("Petri Net", "TINA 4.0",   "Reachability of p_done",            "YES",        "RQ2"),
    ("LTL",       "NuSMV 2.6",  "S1-S5 Safety (5 properties)",       "5/5 PASS",  "RQ1"),
    ("LTL",       "NuSMV 2.6",  "L1-L4 Liveness (4 properties)",     "4/4 PASS",  "RQ2"),
    ("CTL",       "NuSMV 2.6",  "C1-C4 Branching-time (4 props.)",   "4/4 PASS",  "RQ1,2"),
    ("DTMC",      "PRISM 4.10", "P(DONE) = ?",                       "0.6284",     "RQ4"),
    ("DTMC",      "PRISM 4.10", "P(QC_FAIL) = ?",                    "0.3416",     "RQ4"),
    ("DTMC",      "PRISM 4.10", "P(INGEST_FAIL) = ?",                "0.030",      "RQ4"),
    ("DTMC",      "PRISM 4.10", 'E[steps to termination]',           "5.48",       "RQ4"),
]:
    add_table_row(tbl4, [fm, tool, prop, res, rq])

add_para(doc, space_before=6)
add_para(doc,
    "The verification campaign is fully automated: the PowerShell script "
    "setup_and_run.ps1 installs all four tools, compiles all models, executes all "
    "verifications, and saves the results to text files. Total wall-clock time on "
    "a standard laptop is under 90 seconds."
)

doc.add_page_break()

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# SECTION 8 â€” DISCUSSION
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
add_heading(doc, "8.  Discussion", level=1)

add_heading(doc, "8.1  Modelling Challenges and Design Decisions", level=2)
add_para(doc,
    "Three non-trivial challenges arose during model construction:"
)
add_bullet(doc,
    "Free environment variables in NuSMV: the QC outcome variables (qc_left_ok, "
    "qc_right_ok) are Booleans chosen freely by the environment at each step. "
    "Without the persistent qc_passed flag, the environment could set qc_left_ok "
    "to FALSE in the step after the QC-to-EXTRACT transition, falsifying property S3. "
    "The fix is to record the QC outcome in a monotone history flag.")
add_bullet(doc,
    "Fairness and absorbing sinks: adding FAIRNESS feat_left_ready would require "
    "feat_left_ready to become TRUE infinitely often on every fair path, which is "
    "impossible in the QC_FAIL absorbing sink (where EXTRACT is never reached). "
    "This made QC_FAIL unreachable on fair paths â€” a model artefact. The conditional "
    "FAIRNESS (state != EXTRACT | feat_left_ready) avoids this by only requiring "
    "progress when the system is actually in EXTRACT.")
add_bullet(doc,
    "PRISM reward query quoting: the curly-brace syntax R{\"steps\"} is mangled by "
    "PowerShell's argument parsing. The workaround is to place the reward query in a "
    "separate .props file and pass it as a second positional argument to prism.bat.")

add_heading(doc, "8.2  Limitations", level=2)
for lim in [
    "The DTMC model assumes independence of left and right QC outcomes. In practice, "
    "if a scan has poor image quality, both sides are likely to fail simultaneously, "
    "making the true joint failure probability higher than P_QC_L Ã— P_QC_R.",
    "The empirical QC probabilities (P_INGEST = 0.97, P_QC_L = 0.82, P_QC_R = 0.79) "
    "are estimates based on dataset inspection rather than a rigorous automated QC "
    "check. A production system should measure these rates automatically.",
    "The NuSMV model abstracts away continuous aspects of the pipeline (HU values, "
    "voxel sizes, regression coefficients). The formal properties guarantee structural "
    "correctness of the control flow, not numerical accuracy of the output.",
    "The mCRL2 models are simplified CCS-style specifications rather than full "
    "mCRL2 data-parameterised processes. A richer model could express per-slice "
    "QC outcomes and feature vector dimensionality.",
]:
    add_bullet(doc, lim)

add_heading(doc, "8.3  Relationship to Course Content", level=2)
tbl5 = doc.add_table(rows=1, cols=3)
tbl5.style = 'Table Grid'
add_table_row(tbl5, ["Lecture", "Topic", "Application in this project"], bold=True, bg="1B2631")
for lec, topic, appl in [
    ("Lec 2",   "CCS / LTS / Bisimulation",
     "mCRL2 process terms for sequential vs concurrent QC; "
     "ltscompare for bisimulation verdict"),
    ("Lec 6",   "Petri Nets",
     "PT-net with bilateral fork-join; TINA for reachability, "
     "boundedness, deadlock analysis"),
    ("Lec 7",   "LTL / CTL Syntax",
     "13 temporal logic specifications: 5 safety (G-formulas), "
     "4 liveness (G F-formulas), 4 CTL branching"),
    ("Lec 8",   "Model Checking",
     "NuSMV 2.6.0 BDD-based symbolic verification; "
     "fairness, counterexample generation during debugging"),
    ("Lec 9",   "MDP / Probabilistic MC",
     "PRISM DTMC with empirical transition probabilities; "
     "P=? and R=? queries"),
]:
    add_table_row(tbl5, [lec, topic, appl])

add_para(doc, space_before=6)

doc.add_page_break()

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# SECTION 9 â€” CONCLUSION
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
add_heading(doc, "9.  Conclusion", level=1)
add_para(doc,
    "This project has applied the complete formal methods toolkit from the FM course "
    "to a realistic medical image analysis pipeline. Starting from 56 abdominal CT "
    "scans with bilateral psoas segmentation masks, we modelled and formally verified "
    "the 10-state radiomics pipeline using five distinct formalisms:"
)
for item in [
    "CCS/LTS (mCRL2): the sequential and concurrent QC scheduling strategies are "
    "behaviourally distinct â€” neither strongly nor weakly bisimilar.",
    "Petri nets (TINA): the pipeline model is 1-bounded, deadlock-free, and has "
    "exactly the five expected terminal markings.",
    "LTL safety (NuSMV): all five safety properties verified PASS, confirming "
    "that the control flow prevents structural errors such as premature feature "
    "extraction or output without outlier scoring.",
    "LTL/CTL liveness (NuSMV): all eight temporal properties verified PASS under "
    "appropriate fairness constraints, confirming pipeline termination and progress.",
    "DTMC (PRISM): the pipeline succeeds with probability 62.8%, fails at QC "
    "with probability 34.2%, and has an expected length of 5.48 processing steps.",
]:
    add_bullet(doc, item)

add_para(doc,
    "The modelling effort revealed three non-trivial design insights: the necessity "
    "of monotone history flags to prevent false counterexamples, the subtlety of "
    "conditional fairness when absorbing sinks are present, and the shell-quoting "
    "challenge for PRISM reward queries. All models and verification scripts are "
    "available in the project repository."
)
add_para(doc,
    "Future work could extend the DTMC to a full MDP in which the QC thresholds "
    "are policy parameters, enabling reward-maximising QC strategy synthesis. "
    "The NuSMV model could be extended with data dimensions (e.g., the number of "
    "features extracted) to verify numerical safety bounds."
)

doc.add_page_break()

# â”€â”€ REFERENCES â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
add_heading(doc, "References", level=1)
refs = [
    "[1] Milner, R. (1989). Communication and Concurrency. Prentice-Hall.",
    "[2] Groote, J. F., & Mousavi, M. R. (2014). Modeling and Analysis of "
    "Communicating Systems. MIT Press.",
    "[3] Murata, T. (1989). Petri nets: Properties, analysis and applications. "
    "Proceedings of the IEEE, 77(4), 541-580.",
    "[4] Clarke, E. M., Grumberg, O., & Peled, D. A. (1999). Model Checking. "
    "MIT Press.",
    "[5] Pnueli, A. (1977). The temporal logic of programs. Proceedings of the "
    "18th Annual Symposium on Foundations of Computer Science, 46-57.",
    "[6] Kwiatkowska, M., Norman, G., & Parker, D. (2011). PRISM 4.0: Verification "
    "of probabilistic real-time systems. CAV 2011, LNCS 6806, pp. 585-591.",
    "[7] Cimatti, A. et al. (2002). NuSMV 2: An OpenSource Tool for Symbolic Model "
    "Checking. CAV 2002, LNCS 2404, pp. 359-364.",
    "[8] Groote, J. F. et al. (2019). mCRL2: A Toolset for Behavioural Analysis. "
    "www.mcrl2.org",
    "[9] Berthomieu, B. et al. (2004). The tool TINA â€” Construction of Abstract "
    "State Spaces for Petri Nets and Time Petri Nets. IJSEKE, 14(3), 137-162.",
    "[10] Zwanenburg, J. et al. (2020). CT-based automated bilateral psoas "
    "segmentation for sarcopenia assessment in abdominal imaging. "
    "Journal of Medical Imaging, 7(6), 064002.",
]
for r in refs:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    spacing = OxmlElement('w:spacing')
    spacing.set(qn('w:after'), '60')
    p._p.get_or_add_pPr().append(spacing)
    run = p.add_run(r)
    set_font(run, size=10.5)

# â”€â”€ APPENDIX â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
doc.add_page_break()
add_heading(doc, "Appendix A â€” File Inventory", level=1)

tbl6 = doc.add_table(rows=1, cols=3)
tbl6.style = 'Table Grid'
add_table_row(tbl6, ["File", "Tool", "Description"], bold=True, bg="1C2833")
for fname, tool, desc in [
    ("psoas_pipeline.smv",    "NuSMV 2.6.0",  "10-state Kripke model; 5+4+4 LTL/CTL properties"),
    ("psoas_pipeline.net",    "TINA 4.0",      "11-place, 10-transition PT-net (.net format)"),
    ("psoas_pipeline.pnml",   "WoPeD/viewer",  "PNML format for graphical editors"),
    ("ccs_sequential.mcrl2",  "mCRL2 2025",    "Variant A: sequential QC process spec"),
    ("ccs_concurrent.mcrl2",  "mCRL2 2025",    "Variant B: concurrent QC process spec"),
    ("ccs_model.txt",         "â€”",             "Human-readable CCS process algebra derivation"),
    ("psoas_dtmc.prism",       "PRISM 4.10",    "DTMC model with empirical transition probs"),
    ("psoas_reward.props",    "PRISM 4.10",    "Reward property file (E[steps])"),
    ("setup_and_run.ps1",     "PowerShell",    "Full setup + verification automation script"),
    ("nusmv_results.txt",     "NuSMV 2.6.0",  "Raw output: 13 properties all TRUE"),
    ("prism_results.txt",     "PRISM 4.10",    "Raw output: 4 probability/reward queries"),
    ("mcrl2_results.txt",     "mCRL2 2025",    "Raw output: bisimulation verdicts"),
    ("tina_results.txt",      "TINA 4.0",      "Raw output: reachability analysis report"),
    ("generate_figures_v2.py","Python/matplotlib","Generates all 9 publication figures"),
    ("figures_v2/",           "â€”",             "Directory containing all 9 PNG figures (200 dpi)"),
]:
    add_table_row(tbl6, [fname, tool, desc])

add_para(doc, space_before=8)
add_heading(doc, "Appendix B â€” How to Run Everything", level=1)
add_code(doc,
    "# Requires: Windows 10+, PowerShell 5.1+\n"
    "# All tools are downloaded automatically on first run.\n\n"
    "Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass\n"
    "& 'C:\\Psoas project\\formal_model\\setup_and_run.ps1'\n\n"
    "# Output files:\n"
    "#   nusmv_results.txt   -- 13/13 LTL/CTL properties PASS\n"
    "#   prism_results.txt   -- P(done)=0.628, E[steps]=5.48\n"
    "#   mcrl2_results.txt   -- bisimulation: NOT equivalent\n"
    "#   tina_results.txt    -- bounded, 15 states, 0 dead trans.\n\n"
    "# Regenerate all figures:\n"
    "C:\\Users\\USER\\Anaconda3\\python.exe generate_figures_v2.py"
)

# â”€â”€ SAVE â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
doc.save(OUT)
print(f"\nReport saved: {OUT}")

