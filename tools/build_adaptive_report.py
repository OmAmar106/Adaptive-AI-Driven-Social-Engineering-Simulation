from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path.cwd()
VERSION = "adaptive-20261116T173515Z"
VERSION_DIR = ROOT / "adaptive_ml" / "artifacts" / "models" / VERSION
OUTPUT_DIR = ROOT / "outputs" / "adaptive_scenario_ml"
OUTPUT_PATH = OUTPUT_DIR / "adaptive_scenario_ml_report.docx"
PLOTS = VERSION_DIR / "plots"
metadata = json.loads((VERSION_DIR / "metadata.json").read_text(encoding="utf-8"))
comparison = json.loads((VERSION_DIR / "comparison.json").read_text(encoding="utf-8"))
dataset_summary = json.loads((ROOT / "adaptive_ml" / "data" / "synthetic_employee_scenarios.summary.json").read_text(encoding="utf-8"))

DARK = "17324D"
BLUE = "2A6F97"
PALE = "EAF3F8"
LIGHT = "D9E2E8"
TEXT = RGBColor(32, 32, 32)


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=90, start=90, bottom=90, end=90) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color=LIGHT, size="5") -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = borders.find(qn(f"w:{edge}"))
        if tag is None:
            tag = OxmlElement(f"w:{edge}")
            borders.append(tag)
        tag.set(qn("w:val"), "single")
        tag.set(qn("w:sz"), size)
        tag.set(qn("w:color"), color)


def repeat_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def style_table(table, widths=None, header_fill=DARK) -> None:
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    repeat_header(table.rows[0])
    for row_index, row in enumerate(table.rows):
        for col_index, cell in enumerate(row.cells):
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            if widths and col_index < len(widths):
                cell.width = widths[col_index]
            if row_index == 0:
                set_cell_shading(cell, header_fill)
            elif row_index % 2 == 0:
                set_cell_shading(cell, PALE)
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                paragraph.paragraph_format.line_spacing = 1.0
                if row_index == 0:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in paragraph.runs:
                    run.font.name = "Arial"
                    run._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
                    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
                    run.font.size = Pt(9)
                    if row_index == 0:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
                    else:
                        run.font.color.rgb = TEXT


def add_caption(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(5)
    paragraph.paragraph_format.space_after = Pt(5)
    run = paragraph.add_run(text)
    run.bold = True
    run.font.name = "Arial"
    run.font.size = Pt(9)


def add_bullets(doc: Document, items) -> None:
    for item in items:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.add_run(item)


def add_numbered(doc: Document, items) -> None:
    for number, item in enumerate(items, start=1):
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.left_indent = Inches(0.24)
        paragraph.paragraph_format.first_line_indent = Inches(-0.24)
        paragraph.add_run(f"{number}. ")
        paragraph.add_run(item)


def add_code(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Inches(0.25)
    paragraph.paragraph_format.right_indent = Inches(0.25)
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(8)
    run = paragraph.add_run(text)
    run.font.name = "Courier New"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Courier New")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Courier New")
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(45, 45, 45)


def add_figure(doc: Document, path: Path, caption: str, width=6.35) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.keep_with_next = True
    paragraph.add_run().add_picture(str(path), width=Inches(width))
    add_caption(doc, caption)


def set_document_styles(doc: Document) -> None:
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Arial"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = TEXT
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12
    for name, size, before, after in (
        ("Title", 24, 0, 12),
        ("Subtitle", 13, 0, 18),
        ("Heading 1", 16, 18, 8),
        ("Heading 2", 12.5, 14, 5),
        ("Heading 3", 11, 10, 4),
    ):
        style = styles[name]
        style.font.name = "Arial"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.font.bold = name != "Subtitle"
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True
        if name == "Title":
            p_pr = style._element.get_or_add_pPr()
            border = p_pr.find(qn("w:pBdr"))
            if border is not None:
                p_pr.remove(border)


doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(0.75)
section.bottom_margin = Inches(0.75)
section.left_margin = Inches(0.85)
section.right_margin = Inches(0.85)
set_document_styles(doc)

title = doc.add_paragraph(style="Title")
title.alignment = WD_ALIGN_PARAGRAPH.LEFT
title.add_run("Adaptive Scenario Recommendation ML Component")
title_pr = title._p.get_or_add_pPr()
title_border = title_pr.find(qn("w:pBdr"))
if title_border is not None:
    title_pr.remove(title_border)
subtitle = doc.add_paragraph(style="Subtitle")
subtitle.add_run("Architecture Model Comparison Integration and Retraining Report")
date_line = doc.add_paragraph()
date_line.add_run("Final-year project evaluation | 16 November 2026").italic = True
doc.add_paragraph(
    "This report defines and evaluates an independent machine-learning component that ranks the next authorized "
    "security-awareness scenario for an employee. The selected initial model is Logistic Regression because it "
    "produced the strongest holdout macro F1 and the smallest overfitting gap in the common synthetic-data test. "
    "The saved model supports ranked probabilities, repetition control, a low-data fallback, versioning, and gated batch retraining."
)
warning = doc.add_paragraph()
lead = warning.add_run("Interpretation limit. ")
lead.bold = True
warning.add_run(
    "The model was trained and evaluated on synthetic data. Its metrics show how well candidates recover the generator's noisy decision process; they do not demonstrate real-world predictive accuracy."
)

doc.add_heading("1 ML Architecture and Workflow", level=1)
doc.add_paragraph(
    "The backend remains the system of record for employee authorization, simulation events, and feature aggregation. "
    "The ML package accepts a single feature dictionary and returns a ranked recommendation. It does not import FastAPI, SQLAlchemy, Redis, or database models."
)
add_numbered(doc, [
    "Collect approved outcomes from completed simulations and aggregate only events that occurred before the recommendation time.",
    "Validate categorical values, numeric ranges, scenario counts, and missing rates. Records with fewer than three prior simulations use the baseline fallback.",
    "Apply saved imputation, one-hot encoding, and numeric scaling through the serialized preprocessing pipeline.",
    "Generate five class probabilities, then apply a modest coverage bonus and a penalty for immediately repeating the last scenario.",
    "Return the ranked probabilities, confidence, training priority, model version, explanation, and whether the adaptive path was used.",
    "On a controlled schedule, compare a challenger with production and activate it only when validation gates pass."
])

doc.add_heading("2 Feature List and Dataset Schema", level=1)
doc.add_paragraph(
    "Features use organization-level role information and consented simulation outcomes. Age, private interests, personal background, personality labels, protected attributes, and non-work activity are excluded."
)
feature_rows = [
    ("department", "Categorical", "Organization department"),
    ("job_role", "Categorical", "Work role within the department"),
    ("employee_category", "Categorical", "Individual contributor, team lead, or manager"),
    ("years_experience", "Numeric", "Professional experience in years"),
    ("previous_simulations", "Numeric", "Completed historical simulations"),
    ("email_open_rate", "Rate", "Share of delivered simulation emails opened"),
    ("link_click_rate", "Rate", "Share of eligible simulations with a safe training-link click"),
    ("data_submission_rate", "Rate", "Share with simulated non-sensitive data submission"),
    ("phishing_reporting_rate", "Rate", "Share reported through the approved mechanism"),
    ("median_response_minutes", "Numeric", "Median time to first interaction"),
    ("failed_simulations", "Numeric", "Historical simulations with an unsafe training outcome"),
    ("performance_improvement", "Numeric", "Change in outcome rate across prior training periods"),
    ("last_scenario", "Categorical", "Most recently tested category or none"),
    ("<scenario>_failure_rate", "Rate x 5", "Historical unsuccessful-response rate for each category"),
    ("<scenario>_times_tested", "Count x 5", "Number of prior tests for each category"),
]
table = doc.add_table(rows=1, cols=3)
table.rows[0].cells[0].text = "Feature"
table.rows[0].cells[1].text = "Type"
table.rows[0].cells[2].text = "Definition"
for values in feature_rows:
    cells = table.add_row().cells
    for i, value in enumerate(values):
        cells[i].text = value
style_table(table, [Inches(2.0), Inches(1.0), Inches(3.4)])
add_caption(doc, "Table 1. Model feature schema")
doc.add_paragraph(
    "Leakage control: every rate and count must use only outcomes completed before the next-scenario decision. The current simulation category, its outcome, generated message content, and any post-recommendation event are excluded."
)

doc.add_heading("3 Synthetic Dataset Generator", level=1)
doc.add_paragraph(
    f"The reproducible generator created {dataset_summary['rows']:,} rows with seed 42. "
    f"It produced {dataset_summary['history_sufficient_rows']:,} records with sufficient history and "
    f"{dataset_summary['insufficient_history_rows']:,} low-history records for fallback testing."
)
class_table = doc.add_table(rows=1, cols=2)
class_table.rows[0].cells[0].text = "Scenario label"
class_table.rows[0].cells[1].text = "Rows"
for scenario, count in dataset_summary["class_distribution"].items():
    cells = class_table.add_row().cells
    cells[0].text = scenario
    cells[1].text = f"{count:,}"
style_table(class_table, [Inches(3.7), Inches(1.4)])
add_caption(doc, "Table 2. Synthetic target distribution")
doc.add_heading("Label generation", level=2)
doc.add_paragraph(
    "Each synthetic employee receives five unobserved susceptibility values based on a correlated general-risk component, "
    "scenario-specific variation, small organization-role effects, and a high-performing subgroup. Historical tested counts "
    "and outcomes are sampled from these values. The next-scenario label is the noisy maximum of 68% latent training need, "
    "20% coverage gap, a penalty for repeating the most recent scenario, and Gaussian noise. Latent values and priority scores "
    "are never written to the training table."
)
doc.add_paragraph(
    "This construction creates learnable but non-deterministic relationships. It includes category-specific training needs, "
    "employees who perform well across all categories, uneven historical coverage, and cases where the observed history is too limited for ML inference."
)

doc.add_heading("4 Model Training and Evaluation", level=1)
doc.add_paragraph(
    "Supervised fitting uses the 17,132 rows with at least three previous simulations. A stratified 80/20 split creates a common "
    "holdout set of 3,427 rows. The training partition uses three-fold stratified cross-validation. Every model receives the same "
    "median imputation, missingness indicators, categorical imputation, one-hot encoding, and numeric scaling."
)
config_rows = [
    ("Logistic Regression", "Balanced class weights; C=1.0; 1,500 maximum iterations"),
    ("Random Forest", "350 trees; minimum leaf size 3; balanced bootstrap weights"),
    ("Gradient Boosting", "180 estimators; learning rate 0.06; depth 3; 85% subsampling"),
    ("XGBoost", "320 estimators; depth 5; learning rate 0.06; row and feature subsampling 85%"),
]
config_table = doc.add_table(rows=1, cols=2)
config_table.rows[0].cells[0].text = "Model"
config_table.rows[0].cells[1].text = "Configuration"
for row in config_rows:
    cells = config_table.add_row().cells
    cells[0].text, cells[1].text = row
style_table(config_table, [Inches(1.8), Inches(4.6)])
add_caption(doc, "Table 3. Candidate model configurations")

doc.add_heading("5 Model Comparison and Selection", level=1)
metric_table = doc.add_table(rows=1, cols=8)
for i, header in enumerate(("Model", "Accuracy", "Precision", "Recall", "Macro F1", "ROC AUC", "CV F1", "Overfit gap")):
    metric_table.rows[0].cells[i].text = header
for item in comparison:
    values = (
        item["model"].replace("_", " ").title(),
        f"{item['accuracy']:.1%}", f"{item['precision_macro']:.1%}", f"{item['recall_macro']:.1%}",
        f"{item['f1_macro']:.1%}", f"{item['roc_auc_ovr']:.1%}", f"{item['cv_f1_macro_mean']:.1%}", f"{item['overfit_gap']:.1%}",
    )
    cells = metric_table.add_row().cells
    for i, value in enumerate(values):
        cells[i].text = value
style_table(metric_table, [Inches(1.35)] + [Inches(0.72)] * 7)
add_caption(doc, "Table 4. Common holdout and cross-validation comparison")
add_figure(doc, PLOTS / "model_comparison.png", "Figure 1. Holdout metric comparison across all four candidates", width=5.65)
doc.add_paragraph(
    "Logistic Regression is selected. Its 45.60% macro F1 is the highest, its weighted one-vs-rest ROC-AUC is 79.84%, "
    "and its 1.33-point cross-validation overfit gap is substantially smaller than Gradient Boosting (10.76 points), "
    "XGBoost (35.03 points), and Random Forest (55.95 points). Gradient Boosting has slightly higher accuracy and ROC-AUC, "
    "but weaker balanced class performance and materially greater overfitting."
)
add_figure(doc, PLOTS / "confusion_matrix_logistic_regression.png", "Figure 2. Logistic Regression holdout confusion matrix", width=4.85)
add_figure(doc, PLOTS / "feature_importance.png", "Figure 3. Mean absolute Logistic Regression coefficient magnitude", width=4.7)
doc.add_paragraph(
    "The strongest coefficients reflect the previous scenario and per-scenario coverage counts. This is expected because the "
    "generator deliberately penalizes immediate repetition and rewards under-tested categories. Behavioral rates also contribute. "
    "Coefficient magnitude is global association, not a causal explanation or an employee-level diagnosis."
)

doc.add_heading("6 Prediction Interface", level=1)
doc.add_paragraph(
    "The backend imports one class and supplies an employee identifier plus the complete feature dictionary. The active version is resolved from the local registry."
)
add_code(doc, "from adaptive_ml import AdaptiveScenarioRecommender\n\nrecommender = AdaptiveScenarioRecommender()\nresult = recommender.recommend(\n    employee_id=\"EMP001\",\n    features=employee_feature_dictionary,\n)")
doc.add_paragraph("The response schema is:")
add_code(doc, "{\n  \"employee_id\": \"EMP001\",\n  \"recommended_scenario\": \"suspicious_link\",\n  \"probabilities\": {\"urgency\": 0.15, \"authority\": 0.10, ...},\n  \"confidence\": \"HIGH\", \"training_priority\": \"MEDIUM\",\n  \"model_version\": \"adaptive-20261116T173515Z\",\n  \"reason\": \"...\", \"adaptive\": true\n}")
doc.add_heading("Low-data behavior", level=2)
doc.add_paragraph(
    "With fewer than three prior simulations, the component does not rely on the classifier. It returns LOW confidence and a "
    "coverage-balanced baseline recommendation. Ties are resolved deterministically from the employee identifier so repeated calls are stable."
)

doc.add_heading("7 Adaptive Recommendation Logic", level=1)
add_numbered(doc, [
    "Obtain calibrated class probabilities from the saved multiclass pipeline.",
    "Apply a maximum 18% bonus to categories with lower historical test coverage.",
    "Apply a 28% penalty to the immediately previous scenario to reduce repetition.",
    "Renormalize the five values so the adjusted probabilities sum to one.",
    "Assign HIGH, MEDIUM, or LOW confidence from the leading probability and its margin over the runner-up.",
    "Assign training priority from observed click, simulated-submission, and non-reporting rates.",
    "Generate a factual reason using the recommended category's observed failure rate and tested count when available."
])
doc.add_paragraph(
    "The result recommends a training topic. It must not be described as classifying an employee as an inherently vulnerable person."
)

doc.add_heading("8 Periodic Retraining and Model Versions", level=1)
doc.add_paragraph(
    "Periodic batch retraining is preferred over incremental learning. The dataset is moderate, the tree candidates do not support "
    "consistent partial updates, and batch runs allow the complete preprocessing pipeline and challenger to be evaluated as one reproducible artifact."
)
add_numbered(doc, [
    "The scheduler checks at the configured interval whether enough newly approved rows exist.",
    "Real rows must explicitly set approved_for_training and pass schema, range, missingness, scenario-label, and temporal-leakage validation.",
    "Training starts only after at least 1,000 eligible rows and 100 eligible rows per category are available.",
    "The challenger runs the same comparison protocol and remains inactive during evaluation.",
    "Activation requires macro recall of at least 0.50, an overfit gap no greater than 0.12, and macro F1 no more than 0.5 percentage points below production.",
    "The registry records the active and previous versions. Rollback swaps these pointers, and pruning retains recent artifacts."
])
doc.add_paragraph(
    "A frequent scheduler does not imply frequent model replacement. If data thresholds are not met, the run records SKIPPED and leaves production unchanged."
)

doc.add_heading("9 Backend Integration", level=1)
doc.add_paragraph(
    "The backend should aggregate features from CompanyEmployee, RequestEmployee, SimulationExecution, EmployeeSimulationResult, "
    "and EmployeeBehaviorEvent records. Aggregation must use a recommendation-time cutoff. The backend then calls the independent predictor and maps the returned category to its existing scenario catalog."
)
mapping = doc.add_table(rows=1, cols=3)
mapping.rows[0].cells[0].text = "ML category"
mapping.rows[0].cells[1].text = "Existing backend key"
mapping.rows[0].cells[2].text = "Integration note"
for scenario in ("urgency", "authority", "suspicious_link", "data_request"):
    cells = mapping.add_row().cells
    cells[0].text = scenario
    cells[1].text = scenario
    cells[2].text = "Direct mapping"
cells = mapping.add_row().cells
cells[0].text = "reporting_awareness"
cells[1].text = "reporting"
cells[2].text = "Map to the existing reporting catalog entry and reporting_awareness persuasion technique"
style_table(mapping, [Inches(1.7), Inches(1.5), Inches(3.2)])
add_caption(doc, "Table 5. Existing backend category mapping")
doc.add_paragraph(
    "No API route is included in this component. The backend teammate may wrap the Python call in the existing worker or service layer and store the returned model version, probabilities, selected category, and explanation with the execution record for auditability."
)

doc.add_heading("10 Limitations and Future Improvements", level=1)
add_bullets(doc, [
    "Synthetic metrics are not evidence of production effectiveness. A time-separated real-world validation set is required.",
    "The synthetic label reflects one explicit policy design. Organization-specific objectives may require different coverage and repetition weights.",
    "Probability calibration should be tested with real outcomes before confidence labels drive operational decisions.",
    "Subgroup performance should be reviewed for departments and job categories with adequate sample sizes; sensitive attributes should not be introduced for prediction.",
    "Recommendation impact should be measured through training improvement, reporting behavior, and reduced unsafe simulation outcomes rather than click rate alone.",
    "Future versions may use contextual bandits after sufficient approved sequential data exists, with exploration limits and human oversight.",
    "Data drift, label drift, missingness, class balance, and calibration should be monitored alongside predictive metrics.",
])

doc.add_heading("Implementation Deliverables", level=1)
deliverable_items = [
    ("Synthetic dataset generator", "adaptive_ml.synthetic_data"),
    ("Preprocessing pipeline", "adaptive_ml.preprocessing"),
    ("Model comparison and training", "adaptive_ml.train_compare"),
    ("Independent evaluation", "adaptive_ml.evaluate"),
    ("Saved model loading and ranking", "adaptive_ml.predictor"),
    ("Periodic gated retraining", "adaptive_ml.retrain"),
    ("Version activation and rollback", "adaptive_ml.registry"),
    ("Backend integration guide", "adaptive_ml/INTEGRATION.md"),
]
for name, implementation in deliverable_items:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(2)
    label = paragraph.add_run(name + ": ")
    label.bold = True
    code = paragraph.add_run(implementation)
    code.font.name = "Courier New"
    code._element.rPr.rFonts.set(qn("w:ascii"), "Courier New")
    code._element.rPr.rFonts.set(qn("w:hAnsi"), "Courier New")
    code.font.size = Pt(9)

footer = section.footer
footer_paragraph = footer.paragraphs[0]
footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer_paragraph.add_run("Adaptive scenario ML evaluation | Model version " + VERSION)
run.font.name = "Arial"
run.font.size = Pt(8)
run.font.color.rgb = RGBColor(90, 90, 90)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
doc.save(OUTPUT_PATH)
print(OUTPUT_PATH)
