# -*- coding: utf-8 -*-
"""
Generates improved project proposal and technical documentation as DOCX files.
"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FIG_DIR = r"C:\Psoas project\formal_model\figures_v7"

def set_font(run, name="Calibri", size=11, bold=False, italic=False, colour=None):
    run.font.name   = name
    run.font.size   = Pt(size)
    run.font.bold   = bold
    run.font.italic = italic
    if colour:
        run.font.color.rgb = RGBColor(*colour)

def spacing(p, after=6, before=0):
    sp = OxmlElement('w:spacing')
    sp.set(qn('w:after'),  str(int(after  * 20)))
    sp.set(qn('w:before'), str(int(before * 20)))
    p._p.get_or_add_pPr().append(sp)

def add_para(doc, text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=11, bold=False,
             italic=False, colour=None, after=6, before=0):
    p = doc.add_paragraph()
    p.alignment = align
    spacing(p, after, before)
    if text:
        run = p.add_run(text)
        set_font(run, size=size, bold=bold, italic=italic, colour=colour)
    return p

def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent = Cm(0.5 + level * 0.6)
    spacing(p, 40)
    run = p.add_run(text)
    set_font(run, size=11)

def add_code(doc, text):
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), 'F0F0F0')
    pPr.append(shd)
    spacing(p, 80, 60)
    run = p.add_run(text)
    set_font(run, name="Courier New", size=9)

def add_fig(doc, fname, caption, width=Inches(5.8)):
    path = os.path.join(FIG_DIR, fname)
    if os.path.exists(path):
        doc.add_picture(path, width=width)
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    spacing(p, 120, 40)
    run = p.add_run(caption)
    set_font(run, size=10, italic=True, colour=(80,80,80))

def add_table_row(table, cells, bold=False, bg=None):
    row = table.add_row()
    for i, txt in enumerate(cells):
        cell = row.cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(str(txt))
        set_font(run, size=10, bold=bold)
        if bg:
            tc = cell._tc; tcPr = tc.get_or_add_tcPr()
            shd = OxmlElement('w:shd')
            shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), bg)
            tcPr.append(shd)

def set_margins(doc):
    for s in doc.sections:
        s.top_margin = s.bottom_margin = Cm(2.5)
        s.left_margin = Cm(3.0); s.right_margin = Cm(2.5)

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# DOCUMENT 1: IMPROVED PROJECT PROPOSAL
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
doc = Document()
set_margins(doc)

# Title
tp = doc.add_paragraph()
tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
spacing(tp, 8, 40)
r = tp.add_run("Project Proposal: Formal Verification of a Bilateral Psoas\nCT Radiomics Pipeline Using Five Distinct Formalisms")
set_font(r, size=17, bold=True, colour=(26,58,108))

mp = doc.add_paragraph()
mp.alignment = WD_ALIGN_PARAGRAPH.CENTER
spacing(mp, 4)
r = mp.add_run("Formal Models (FM) â€” Course Project Proposal\nRevision 2.0 | June 2026")
set_font(r, size=12, italic=True, colour=(80,80,80))

ap = doc.add_paragraph()
ap.alignment = WD_ALIGN_PARAGRAPH.CENTER
spacing(ap, 24)
r = ap.add_run("Merim Jusufbegovic (Index: 20101)    Almir Mustafic (Index: 20114)\nFaculty of Electrical Engineering, University of Sarajevo")
set_font(r, size=11, colour=(50,50,50))

# Divider
def add_rule(doc, colour='2C5F8A'):
    p = doc.add_paragraph()
    pBdr = OxmlElement('w:pBdr')
    b = OxmlElement('w:bottom')
    b.set(qn('w:val'),'single'); b.set(qn('w:sz'),'8')
    b.set(qn('w:space'),'1'); b.set(qn('w:color'), colour)
    pBdr.append(b)
    p._p.get_or_add_pPr().append(pBdr)
    spacing(p, 8, 8)

add_rule(doc)

doc.add_heading("1.  Problem Statement and Motivation", level=1)
add_para(doc,
    "Automated medical image analysis pipelines are multi-stage systems in which "
    "failures at any one stage can corrupt downstream clinical measurements. The "
    "pipeline studied in this project performs bilateral psoas muscle segmentation "
    "and radiomics feature extraction from 56 abdominal CT scans in NIfTI format. "
    "The psoas muscle cross-sectional area and radiodensity are established "
    "biomarkers for sarcopenia and surgical risk, making measurement correctness "
    "clinically significant.")
add_para(doc,
    "Informal testing cannot systematically cover all control-flow paths of such "
    "a pipeline. Formal verification, by contrast, exhaustively explores the model's "
    "state space and provides machine-checked proofs. This project applies all five "
    "formalisms from the FM lecture sequence to this pipeline, answering concrete "
    "correctness questions that motivate each formalism.")

doc.add_heading("2.  System Description", level=1)
add_para(doc,
    "The pipeline processes one CT scan per invocation and transitions through "
    "ten states: IDLE, INGEST, QC, EXTRACT, FEAT_SYNC, OUTLIER, REGRESS, DONE, "
    "INGEST_FAIL, QC_FAIL. Key design features that motivate formal modelling:")
for f in [
    "Bilateral concurrency: left and right psoas QC and feature extraction are "
    "logically parallel â€” they can proceed in either order or simultaneously.",
    "Synchronisation barrier: feature extraction from both sides must complete "
    "(FEAT_SYNC) before outlier scoring or regression may begin.",
    "Non-deterministic environment: QC pass/fail outcomes depend on image quality, "
    "which the formal model treats as an uncontrolled environment input.",
    "Three disjoint terminal states: DONE (success), QC_FAIL, INGEST_FAIL, "
    "whose mutual exclusion must be formally verified.",
]:
    add_bullet(doc, f)

doc.add_heading("3.  Formalisms and Verification Questions", level=1)

tbl = doc.add_table(rows=1, cols=4)
tbl.style = 'Table Grid'
add_table_row(tbl, ["Formalism (Lecture)", "Tool", "Verification Question", "Expected Result"],
              bold=True, bg="1A3A5C")
for fm, tool, q, exp in [
    ("CCS/LTS (Lec 2)", "mCRL2 2025",
     "Are the sequential and concurrent QC scheduling strategies bisimilar?",
     "NOT bisimilar â€” branching structure differs after 'ingest'"),
    ("Petri Net (Lec 6)", "TINA 4.0",
     "Is the net 1-bounded and deadlock-free? How many terminal markings?",
     "Bounded; 15 reachable states; 5 terminal markings; 0 dead transitions"),
    ("LTL Safety (Lec 7)", "NuSMV 2.6.0",
     "Do safety properties S1-S5 hold on all infinite paths?",
     "All 5 safety properties PASS"),
    ("LTL/CTL Liveness (Lec 7-8)", "NuSMV 2.6.0",
     "Does the pipeline always terminate under fair scheduling?",
     "L1-L4 and C1-C4 all PASS (13/13 total)"),
    ("DTMC (Lec 9)", "PRISM 4.10",
     "What is P(success) and E[steps to termination]?",
     "P(done)=0.628, E[steps]=5.48"),
]:
    add_table_row(tbl, [fm, tool, q, exp])

add_para(doc, after=8)
add_fig(doc, "fig9_tool_pipeline.png",
        "Figure 1. Multi-formalism verification pipeline covering all five FM lecture topics.")

doc.add_heading("4.  Formal Models â€” Detailed Specification", level=1)

doc.add_heading("4.1  CCS/LTS Bisimulation Study", level=2)
add_para(doc,
    "We specify two CCS-style process algebra variants using the mCRL2 language. "
    "Both encode the same physical pipeline but differ in the ordering of bilateral "
    "QC steps. Variant A enforces strict sequential order (qc_left then qc_right); "
    "Variant B is non-deterministic (+) allowing either side first. The mCRL2 "
    "toolchain generates LTS automata from both specifications and decides bisimulation "
    "equivalence using ltscompare.")
add_code(doc,
    "Variant A (Sequential): Pipeline = ingest . (qc_left . qc_right . ... + fail)\n"
    "Variant B (Concurrent): Pipeline = ingest . ((qc_left.qc_right + qc_right.qc_left) . ... + fail)\n\n"
    "Verdict: ltscompare --equivalence=weak-bisim A.lts B.lts => false\n"
    "         ltscompare --equivalence=bisim      A.lts B.lts => false")

doc.add_heading("4.2  Petri Net Model", level=2)
add_para(doc,
    "A Place/Transition (PT) net with 11 places and 10 transitions captures the "
    "pipeline's control flow. Two structural patterns of interest: (1) a fork at "
    "t_qc distributing one token into both p_qc_left_ok and p_qc_right_ok, "
    "modelling bilateral QC launch; (2) a join at t_feat_sync requiring tokens in "
    "both p_feat_left and p_feat_right, modelling the synchronisation barrier. "
    "TINA 4.0's -D analysis verifies boundedness, deadlock freedom, and liveness.")

doc.add_heading("4.3  LTL/CTL Properties", level=2)
add_para(doc,
    "Thirteen temporal logic properties are specified in NuSMV syntax. Safety "
    "properties use globally (G) to assert invariants that must hold on every state "
    "of every path. Liveness properties use G(condition â†’ F result) to assert that "
    "progress is guaranteed whenever the pipeline enters a given state. CTL "
    "properties use E (existential path quantifier) and A (universal path "
    "quantifier) for branching-time reasoning. Six FAIRNESS constraints are required "
    "for liveness verification to prevent pathological infinite paths.")
add_code(doc,
    "-- Safety: feature extraction requires completed bilateral QC\n"
    "LTLSPEC NAME s3 := G(state = EXTRACT -> qc_passed);\n\n"
    "-- Liveness: every idle pipeline eventually terminates\n"
    "LTLSPEC NAME l1 := G(state = IDLE -> F(state = DONE | state = QC_FAIL | state = INGEST_FAIL));\n\n"
    "-- CTL: success state is reachable\n"
    "CTLSPEC NAME c1 := EF(state = DONE);")

doc.add_heading("4.4  DTMC Probabilistic Model", level=2)
add_para(doc,
    "A Discrete-Time Markov Chain in PRISM models the stochastic behaviour of the "
    "pipeline. Transition probabilities are estimated from the 56-scan dataset: "
    "P(ingest success) = 0.97, P(left QC pass) = 0.82, P(right QC pass) = 0.79. "
    "Under independence, P(bilateral QC pass) = 0.648. PRISM computes exact "
    "reachability probabilities and expected step counts via matrix-vector "
    "multiplication on the underlying DTMC.")

doc.add_heading("5.  Verification Strategy and Reproducibility", level=1)
add_para(doc,
    "All four verification tools are installed and invoked by a single PowerShell "
    "script (setup_and_run.ps1) that requires no manual configuration beyond "
    "execution-policy permission. The script downloads tools from official sources, "
    "runs all verifications, and saves result files. The Python script "
    "generate_figures_v2.py produces all publication-quality figures from the "
    "result files and the CT dataset.")

doc.add_heading("6.  Dataset", level=1)
add_para(doc,
    "56 abdominal CT volumes in NIfTI (.nii) format with paired bilateral psoas "
    "segmentation masks (left = label 1, right = label 2). Mean 427 axial slices "
    "per volume; mean 1.22 mm slice thickness. Scans span a range of body habitus, "
    "image quality, and scanner protocols, making them representative of a realistic "
    "clinical heterogeneous dataset.")

doc.add_heading("7.  Timeline", level=1)
tbl2 = doc.add_table(rows=1, cols=3)
tbl2.style = 'Table Grid'
add_table_row(tbl2, ["Week", "Task", "Status"], bold=True, bg="1A3A5C")
for w, t, s in [
    ("1-2", "Dataset exploration; pipeline design; NuSMV model construction", "Complete"),
    ("3",   "TINA Petri net model; PRISM DTMC model", "Complete"),
    ("4",   "mCRL2 CCS specifications; bisimulation analysis", "Complete"),
    ("5",   "Automation script; figure generation; debugging", "Complete"),
    ("6",   "Final report; proposal revision; technical documentation", "Complete"),
]:
    add_table_row(tbl2, [w, t, s])

add_para(doc, after=8)
doc.save(r"C:\Psoas project\formal_model\FM_Project_Proposal_v2.docx")
print("Proposal saved.")

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# DOCUMENT 2: TECHNICAL DOCUMENTATION
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
doc2 = Document()
set_margins(doc2)

tp2 = doc2.add_paragraph()
tp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
spacing(tp2, 8, 40)
r2 = tp2.add_run("Technical Documentation\nFormal Verification of the Psoas CT Pipeline")
set_font(r2, size=17, bold=True, colour=(26,58,108))

mp2 = doc2.add_paragraph()
mp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
spacing(mp2, 24)
r2 = mp2.add_run("Version 1.0 â€” June 2026\nFormal Models (FM) Project")
set_font(r2, size=12, italic=True, colour=(80,80,80))

add_rule(doc2)

doc2.add_heading("1.  Repository Structure", level=1)
add_para(doc2,
    "All project files reside in C:\\Psoas project\\formal_model\\. "
    "The CT data resides in C:\\Psoas project\\ct_data\\ (not included in "
    "submission due to data governance; paths are configurable in "
    "generate_figures_v2.py).")
add_code(doc2,
    "C:\\Psoas project\\formal_model\\\n"
    "  psoas_pipeline.smv        NuSMV Kripke model (LTL + CTL)\n"
    "  psoas_pipeline.net        TINA Petri net (.net format)\n"
    "  psoas_pipeline.pnml       PNML format (for graphical editors)\n"
    "  ccs_sequential.mcrl2      mCRL2 Variant A (sequential QC)\n"
    "  ccs_concurrent.mcrl2      mCRL2 Variant B (concurrent QC)\n"
    "  ccs_model.txt             Human-readable CCS derivation\n"
    "  psoas_dtmc.prism           PRISM DTMC model\n"
    "  psoas_reward.props        PRISM reward property file\n"
    "  setup_and_run.ps1         Full automation script (install + verify)\n"
    "  generate_figures_v2.py    Figure generation script\n"
    "  nusmv_results.txt         NuSMV raw output (13 properties)\n"
    "  prism_results.txt         PRISM raw output (4 queries)\n"
    "  mcrl2_results.txt         mCRL2 bisimulation output\n"
    "  tina_results.txt          TINA reachability output\n"
    "  figures_v2/               9 PNG figures at 200 dpi\n"
    "  FM_Final_Report.docx      Final academic report\n"
    "  FM_Project_Proposal_v2.docx  Revised project proposal\n"
    "  FM_Technical_Documentation.docx  This file")

doc2.add_heading("2.  Prerequisites", level=1)
for req in [
    "Windows 10 or 11 (64-bit)",
    "PowerShell 5.1 or later (built into Windows)",
    "Internet access during first run (tools are downloaded automatically)",
    "Python 3.8+ with pip (optional: only needed to regenerate figures)",
    "Anaconda or Miniconda recommended for Python dependency management",
]:
    add_bullet(doc2, req)

doc2.add_heading("3.  Quick Start", level=1)
add_code(doc2,
    "# Step 1: Open PowerShell as regular user (no admin required)\n"
    "Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass\n\n"
    "# Step 2: Run everything\n"
    "& 'C:\\Psoas project\\formal_model\\setup_and_run.ps1'\n\n"
    "# Total runtime: ~60-90 seconds on first run (tool download)\n"
    "# Subsequent runs: ~15 seconds (tools already installed)\n\n"
    "# Expected outputs:\n"
    "#   nusmv_results.txt  -- 13/13 properties TRUE\n"
    "#   prism_results.txt  -- P(done)=0.628366, E=5.483464\n"
    "#   mcrl2_results.txt  -- LTSs NOT equal (bisimulation false)\n"
    "#   tina_results.txt   -- bounded, 15 markings, 0 dead transitions")

doc2.add_heading("4.  Tool Details", level=1)

doc2.add_heading("4.1  NuSMV 2.6.0", level=2)
add_para(doc2,
    "NuSMV is a symbolic model checker based on Binary Decision Diagrams (BDDs). "
    "It reads a .smv file describing a Kripke structure and evaluates LTL/CTL "
    "specifications against it by computing fixpoints over the state space. "
    "Installed to: C:\\tools\\nusmv\\.")
add_para(doc2, "Invocation:")
add_code(doc2,
    "C:\\tools\\nusmv\\bin\\NuSMV.exe psoas_pipeline.smv\n\n"
    "# Each property appears as:\n"
    "#   -- specification <formula> is true\n"
    "#   -- specification <formula> is false   (with counterexample)\n\n"
    "# FAIRNESS constraints: required for L1-L4 liveness. Without them,\n"
    "# NuSMV considers all paths including those that loop in EXTRACT\n"
    "# forever with feat_left_ready always FALSE.")

doc2.add_heading("4.2  TINA 4.0", level=2)
add_para(doc2,
    "TINA (Time Petri Net Analyser) performs reachability analysis on PT-nets. "
    "The -D flag computes the full coverability graph including liveness analysis "
    "and SCC decomposition. Installed to: C:\\tools\\tina\\.")
add_para(doc2, "Invocation:")
add_code(doc2,
    "C:\\tools\\tina\\bin\\tina.exe -D psoas_pipeline.net\n\n"
    "# Key output fields:\n"
    "#   bounded / unbounded\n"
    "#   N marking(s)     -- size of reachability set\n"
    "#   N dead transition(s) -- 0 = no deadlock\n"
    "#   N dead marking(s)    -- absorbing/terminal states\n\n"
    "# File format: plain ASCII .net (see TINA manual section 2.1)\n"
    "# Unicode characters in place/transition names are NOT supported")

doc2.add_heading("4.3  mCRL2 2025", level=2)
add_para(doc2,
    "mCRL2 is a process algebra toolset for behavioural specification and "
    "verification. The relevant tools are mcrl22lps (linearise to LPS), "
    "lps2lts (generate LTS automaton), and ltscompare (decide bisimulation). "
    "Installed to: C:\\tools\\mcrl2\\.")
add_para(doc2, "Invocation pipeline:")
add_code(doc2,
    "mcrl22lps ccs_sequential.mcrl2  seq.lps\n"
    "lps2lts   seq.lps               seq.lts\n"
    "mcrl22lps ccs_concurrent.mcrl2  con.lps\n"
    "lps2lts   con.lps               con.lts\n"
    "ltscompare --equivalence=weak-bisim  seq.lts con.lts\n"
    "ltscompare --equivalence=bisim       seq.lts con.lts\n\n"
    "# Both return 'false' (LTSs are NOT equivalent)\n"
    "# Intermediate .lps and .lts files may be deleted after verification")

doc2.add_heading("4.4  PRISM 4.10", level=2)
add_para(doc2,
    "PRISM is a probabilistic model checker supporting DTMCs, MDPs, and CTMCs. "
    "It requires Java 11+. JAVA_HOME must point to the JDK directory. "
    "Installed to: C:\\tools\\prism\\.")
add_para(doc2, "Invocation â€” note the PowerShell quoting workaround:")
add_code(doc2,
    "# P=? queries (PowerShell -pf flag works for simple formulas)\n"
    "cmd /c 'cd /d C:\\tools\\prism\\bin && prism.bat psoas_dtmc.prism -pf \"P=? [F s=7]\"'\n\n"
    "# R{\"steps\"}=? query: curly braces stripped by PowerShell parser\n"
    "# Workaround: put the formula in a .props file, pass as second positional arg\n"
    "cmd /c 'cd /d C:\\tools\\prism\\bin && prism.bat psoas_dtmc.prism psoas_reward.props'\n\n"
    "# psoas_reward.props contains:\n"
    "#   R{\"steps\"}=? [ F s=7 | s=8 | s=9 ]")

doc2.add_heading("5.  Model Description", level=1)

doc2.add_heading("5.1  NuSMV Model Design Notes", level=2)
add_para(doc2, "Three design decisions required careful reasoning:")

for title, body in [
    ("Monotone qc_passed flag",
     "The QC outcome variables qc_left_ok and qc_right_ok are free Booleans "
     "chosen by the environment at each step. Without a history flag, the "
     "environment could set qc_left_ok=FALSE in the step after the QC->EXTRACT "
     "transition, creating a spurious counterexample for property S3 "
     "(EXTRACT -> qc_passed). The fix: qc_passed is set TRUE when entering "
     "EXTRACT and never subsequently reset (monotone)."),
    ("Monotone outliers_done flag",
     "outliers_done is set non-deterministically in the OUTLIER state. Making "
     "it monotone (once TRUE, stays TRUE) prevents the environment from setting "
     "it TRUE to trigger the OUTLIER->REGRESS transition and then reverting to "
     "FALSE in the same step, which would violate S5 (DONE -> outliers_done)."),
    ("Conditional FAIRNESS instead of unconditional",
     "FAIRNESS feat_left_ready would require feat_left_ready to be TRUE infinitely "
     "often on every fair path. In the absorbing QC_FAIL sink, EXTRACT is never "
     "reached and feat_left_ready is always FALSE. This makes QC_FAIL unreachable "
     "on fair paths â€” breaking property C2 (EF QC_FAIL). The fix: "
     "FAIRNESS (state != EXTRACT | feat_left_ready) â€” the fairness only "
     "constrains paths that are actually in EXTRACT."),
]:
    p = doc2.add_paragraph()
    r1 = p.add_run(title + ": ")
    set_font(r1, bold=True, size=11)
    r2 = p.add_run(body)
    set_font(r2, size=11)
    spacing(p, 60)

doc2.add_heading("5.2  Petri Net Structural Properties", level=2)
add_para(doc2,
    "The bilateral fork at t_qc is a 1-input, 2-output transition that generates "
    "two concurrent tokens from one. Under the 1-boundedness result, this means "
    "at most one token flows through each of the two QC branches simultaneously. "
    "The join at t_feat_sync is a 2-input, 1-output transition that requires both "
    "tokens before proceeding, implementing the synchronisation barrier. "
    "The five terminal markings correspond to the three failure modes and "
    "two sub-variants of the success path (with and without both QC branches "
    "having produced tokens in alternate orderings at the fork).")

doc2.add_heading("5.3  PRISM Model Parameterisation", level=2)
add_code(doc2,
    "const double P_INGEST = 0.97;   // 54/56 scans loaded without error\n"
    "const double P_QC_L   = 0.82;   // 82% of left masks passed QC\n"
    "const double P_QC_R   = 0.79;   // 79% of right masks passed QC\n\n"
    "// Joint QC pass (assuming independence):\n"
    "// P_QC_L * P_QC_R = 0.82 * 0.79 = 0.6478 â‰ˆ 0.648\n\n"
    "// Terminal probabilities:\n"
    "// P(DONE)         = 0.97 * 0.648 = 0.628366\n"
    "// P(QC_FAIL)      = 0.97 * 0.352 = 0.341634\n"
    "// P(INGEST_FAIL)  = 0.03          = 0.030000")

doc2.add_heading("6.  Figure Generation", level=1)
add_code(doc2,
    "# Install dependencies\n"
    "pip install nibabel matplotlib numpy\n\n"
    "# Regenerate all 9 figures\n"
    "python generate_figures_v2.py\n\n"
    "# Output: figures_v2/ containing:\n"
    "#   fig1_ct_overlay.png  -- CT slices with psoas overlay\n"
    "#   fig2_lts.png         -- LTS state machine\n"
    "#   fig3_petri_net.png   -- Petri net with TINA results\n"
    "#   fig4_bisimulation.png -- Sequential vs Concurrent QC LTS\n"
    "#   fig5_mdp.png         -- DTMC probability flow\n"
    "#   fig6_dashboard.png   -- 13/13 verification dashboard\n"
    "#   fig7_stats.png       -- Dataset statistics (4 subplots)\n"
    "#   fig8_strip.png       -- CT slice strip (Subject 12)\n"
    "#   fig9_tool_pipeline.png -- Tool overview")

doc2.add_heading("7.  GitHub Repository Submission Guide", level=1)
add_para(doc2,
    "The recommended GitHub repository structure for submission is shown below. "
    "Do NOT commit the CT volume files (.nii) due to size and data governance "
    "constraints. Instead, include a data/README.md explaining where the data "
    "can be obtained and how to configure the path in generate_figures_v2.py.")
add_code(doc2,
    "fm-psoas-verification/\n"
    "  README.md                  -- project overview, how to reproduce\n"
    "  models/\n"
    "    psoas_pipeline.smv       -- NuSMV model\n"
    "    psoas_pipeline.net       -- TINA Petri net\n"
    "    psoas_pipeline.pnml      -- PNML format\n"
    "    ccs_sequential.mcrl2     -- mCRL2 Variant A\n"
    "    ccs_concurrent.mcrl2     -- mCRL2 Variant B\n"
    "    ccs_model.txt            -- CCS algebra text\n"
    "    psoas_dtmc.prism          -- PRISM DTMC\n"
    "    psoas_reward.props       -- PRISM reward property\n"
    "  scripts/\n"
    "    setup_and_run.ps1        -- automation script\n"
    "    generate_figures_v2.py   -- figure generation\n"
    "  results/\n"
    "    nusmv_results.txt        -- 13/13 PASS\n"
    "    prism_results.txt        -- probability results\n"
    "    mcrl2_results.txt        -- bisimulation verdict\n"
    "    tina_results.txt         -- reachability analysis\n"
    "  figures/                   -- all 9 PNG figures\n"
    "  docs/\n"
    "    FM_Final_Report.docx\n"
    "    FM_Project_Proposal_v2.docx\n"
    "    FM_Technical_Documentation.docx\n"
    "  data/\n"
    "    README.md                -- data access instructions (no .nii files)")

doc2.add_heading("8.  What to Submit", level=1)
add_para(doc2, "Submit the following to the course portal / professor:")
for item, desc in [
    ("GitHub repository URL",
     "Public or shared-with-instructor repository following the structure above"),
    ("FM_Final_Report.docx",
     "The ~18-page academic report covering all five formalisms"),
    ("FM_Project_Proposal_v2.docx",
     "Revised proposal with multi-formalism motivation and tool selection"),
    ("FM_Technical_Documentation.docx",
     "This document â€” installation, invocation, model design notes"),
    ("figures_v2/ directory (9 PNGs)",
     "All publication-quality figures at 200 dpi â€” may be submitted as a ZIP"),
    ("results/*.txt (4 files)",
     "Raw tool output proving all verifications ran and produced correct results"),
]:
    p = doc2.add_paragraph()
    r1 = p.add_run(item + ": ")
    set_font(r1, bold=True, size=11)
    r2 = p.add_run(desc)
    set_font(r2, size=11)
    spacing(p, 50)

add_para(doc2, after=8)
add_para(doc2,
    "The PowerShell script setup_and_run.ps1 allows the professor to independently "
    "reproduce all verification results on any Windows 10/11 machine in under "
    "two minutes, without installing any tools manually. This is the primary "
    "artefact demonstrating reproducibility.",
    bold=True)

doc2.save(r"C:\Psoas project\formal_model\FM_Technical_Documentation.docx")
print("Technical documentation saved.")
print("\nAll three documents generated:")
print("  FM_Final_Report.docx")
print("  FM_Project_Proposal_v2.docx")
print("  FM_Technical_Documentation.docx")

