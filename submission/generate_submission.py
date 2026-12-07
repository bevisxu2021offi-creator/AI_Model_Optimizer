import json
from pathlib import Path
from html import escape

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle, Preformatted
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

ROOT = Path(__file__).resolve().parents[1]
submission = ROOT / "submission"

release = ROOT / "experiments/v3"
results = pd.read_csv(release / "routing.csv")
measurements = pd.read_csv(release / "prediction_metrics.csv").query("split == 'test' and category == 'all'")
errors = measurements.set_index(["target", "method"])
classes = pd.read_csv(release / "classification.csv").query("split == 'test'").set_index("method")
robust = json.loads((release / "robustness.json").read_text())["selected_quantile"]
personal = pd.read_csv(release / "personalization.csv").groupby("method").simulated_quality.mean()
setting = results.query("floor == 0.10 and multiplier == 1.5")
scenario = setting.groupby("method").feasible.sum().to_frame("feasible")
for metric in ("actual_quality", "actual_cost", "budget_violation"):
    scenario[metric] = setting[setting.feasible].groupby("method")[metric].mean()
pair = setting[setting.feasible & setting.method.isin(["ML IP", "ML cost-robust IP"])].pivot(
    index="batch", columns="method", values="budget_violation").dropna()
prediction_summary = (
    f"Test macro F1 was {classes.at['Rules', 'macro_f1']:.3f} for the rules and "
    f"{classes.at['TF-IDF logistic', 'macro_f1']:.3f} for logistic regression. "
    f"Quality MAE fell from {errors.at[('quality', 'Category mean'), 'mae']:.3f} to "
    f"{errors.at[('quality', 'Text ridge'), 'mae']:.3f}. "
    f"Yet top-choice observed quality fell from {errors.at[('quality', 'Category mean'), 'top_choice_quality']:.3f} "
    f"to {errors.at[('quality', 'Text ridge'), 'top_choice_quality']:.3f}. "
    f"Cost MAE fell from USD {errors.at[('cost', 'Category mean'), 'mae']:.6f} to "
    f"USD {errors.at[('cost', 'Text ridge'), 'mae']:.6f} per call."
)
summary = (
    f"Validation selected the {robust:.0%} cost error quantile. "
    f"At 1.5× minimum budget and floor 0.10, nominal ML IP was feasible in "
    f"{scenario.at['ML IP', 'feasible']:.0f} of 20 batches. Cost-robust IP was feasible in "
    f"{scenario.at['ML cost-robust IP', 'feasible']:.0f}. "
    f"Across the {len(pair)} batches both could route, nominal and robust plans exceeded observed budgets "
    f"in {pair['ML IP'].sum():.0f} and {pair['ML cost-robust IP'].sum():.0f} batches, respectively."
)
personal_summary = (
    f"Mean simulated quality was {personal['Public']:.3f} with public estimates, "
    f"{personal['Equal history']:.3f} with equal-weight history and "
    f"{personal['Recent history']:.3f} with recency weighting."
)


def make_pdf():
    md = (submission / "report_source.md").read_text(encoding="utf-8")
    doc = SimpleDocTemplate(
        str(submission / "IEOR240_Final_Project.pdf"),
        pagesize=letter,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title="Adaptive AI Model Routing",
    )
    styles = getSampleStyleSheet()
    styles["Title"].fontSize = 20
    styles["Heading1"].fontSize = 14
    styles["Heading2"].fontSize = 12
    styles["BodyText"].fontSize = 11
    styles["BodyText"].leading = 15

    story = []
    for block in md.split("\n\n"):
        line = block.strip()
        if not line:
            continue
        if line == "[[PAGE]]":
            story.append(PageBreak())
        elif line == "[[RESULTS]]":
            rows = [["Method at 1.5×", "Feasible", "Quality", "Observed cost", "Overspend"]]
            for method in ("Category IP", "Constrained greedy", "ML IP", "ML cost-robust IP", "ML cost and quality robust"):
                row = scenario.loc[method]
                values = ([f"{row.actual_quality:.3f}", f"${row.actual_cost:.4f}", f"{row.budget_violation:.0%}"]
                          if row.feasible else ["—", "—", "—"])
                rows.append([method, f"{row.feasible:.0f}/20", *values])
            table = Table(rows, colWidths=[183, 65, 70, 88, 85], hAlign="LEFT")
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#182C43")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#EFF3F6"), colors.white]),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(table)
        elif line == "[[CHART]]":
            story.append(Image(str(release / "quality.png"),
                               width=6.2 * inch, height=3.28 * inch))
        elif line == "[[CLOSURE_RESULTS]]":
            routes = pd.read_csv(release / "closure_ablation.csv")
            groups = routes.groupby("method").agg(feasible=("feasible", "sum"),
                                                   quality=("simulated_quality", "mean"))
            values = [["Configuration", "Feasible", "Simulated quality"]]
            values.extend([method, f"{row.feasible:.0f}/20", f"{row.quality:.3f}"]
                          for method, row in groups.iterrows())
            story.append(Table(values, colWidths=[252, 90, 115], hAlign="LEFT", style=[
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#182C43")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#EFF3F6"), colors.white]),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            token_results = pd.read_csv(release / "closure_token_metrics.csv")
            errors = token_results.groupby("method").mae.mean()
            story.append(Spacer(1, 10))
            story.append(Paragraph(
                f"Across the inspected files, input bytes / 4 had mean absolute error of "
                f"{errors['Input: bytes/4']:.0f} tokens. The fixed 500-token output assumption "
                f"had an error of {errors['Output: fixed planning assumption']:,.0f} tokens.",
                styles["BodyText"]))
        elif line in {"[[SUMMARY]]", "[[PERSONAL]]", "[[PREDICTION]]"}:
            text = {"[[SUMMARY]]": summary, "[[PERSONAL]]": personal_summary, "[[PREDICTION]]": prediction_summary}[line]
            story.append(Paragraph(text, styles["BodyText"]))
        elif line == "[[CODE]]":
            story.append(Preformatted(
                'for i, (options, members) in enumerate(groups.items()):\n'
                '    ...\n'
                '    problem += pulp.lpSum(counts.values()) == len(members)\n'
                'if budget is not None:\n'
                '    problem += total_cost <= budget * scale\n'
                'for model, capacity in (model_capacity or {}).items():\n'
                '    problem += pulp.lpSum(per_model[model]) <= capacity',
                styles["Code"]))
        elif line.startswith("# "):
            story.append(Paragraph(line[2:], styles["Title"]))
        elif line.startswith("## "):
            story.append(Paragraph(line[3:], styles["Heading1"]))
        elif line.startswith("- "):
            story.append(Paragraph(line, styles["BodyText"]))
        elif line.startswith("**"):
            story.append(Paragraph(line, styles["BodyText"]))
        else:
            story.append(Paragraph(escape(line).replace("Σ_(i)", "Σ<sub>i</sub>").replace("Σ_(j)", "Σ<sub>j</sub>").replace("\n", "<br/>"), styles["BodyText"]))
        story.append(Spacer(1, 5))

    shot = ROOT / "QA/screenshots/v3/demo-recommendation.png"
    if shot.exists():
        story.append(PageBreak())
        story.append(Paragraph("Appendix C · Offline recommendation", styles["Heading1"]))
        story.append(Paragraph("Screenshot from the browser test using synthetic usage metadata.", styles["BodyText"]))
        story.append(Image(str(shot), width=6.7 * inch, height=4.72 * inch))
    figdir = release
    if figdir.exists():
        story.append(PageBreak())
        story.append(Paragraph("Appendix D · Experimental figures", styles["Heading1"]))
        figures = sorted(path for path in figdir.glob("*.png") if path.stem != "quality")
        for index, fig in enumerate(figures):
            if index and index % 2 == 0:
                story.append(PageBreak())
            story.append(Paragraph(fig.stem.replace("_", " ").title(), styles["Heading2"]))
            story.append(Image(str(fig), width=6.7 * inch, height=3.54 * inch))
            story.append(Spacer(1, 8))

    def footer(canvas, document):
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.HexColor("#40546A"))
        canvas.drawString(47, 28, "IEOR 240  /  Adaptive AI Model Routing")
        canvas.drawRightString(565, 28, str(document.page))

    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def make_ppt():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    navy = RGBColor(24, 44, 67)
    teal = RGBColor(26, 119, 94)

    def add_text(slide, text, x, y, width, height, size, color=navy, bold=False):
        shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(width), Inches(height))
        frame = shape.text_frame
        frame.word_wrap = True
        frame.text = text
        for paragraph in frame.paragraphs:
            paragraph.font.name = "Arial"
            paragraph.font.size = Pt(size)
            paragraph.font.color.rgb = color
            paragraph.font.bold = bold
            paragraph.space_after = Pt(13)

    slides = [
        ("AI model routing", "IEOR 240 · UC Berkeley · Fall 2026",
         "Model assignments from learned cost and quality estimates.\nConfirmed team roster to be added."),
        ("A shared planning problem", "Which model should handle each task?",
         "Different tasks call for different models.\nA shared budget and model capacity make the choices interdependent."),
        ("RouterBench", "36,497 prompts · 11 historical models",
         "Fit on training tasks. Calibrate and select on validation tasks.\nRoute a held-out batch of 3,000 tasks using prompt features."),
        ("Prompt-based learning", "Character TF-IDF, logistic regression and Ridge",
         prediction_summary),
        ("Integer assignment", "One binary choice per task and model",
         "Maximize estimated quality under the budget, capacity and per-task quality floor.\nCompare ML estimates with category means and a same-constraint greedy policy."),
        ("A cost reserve", f"Validation chose the {robust:.0%} residual quantile",
         "Calibrate underestimation separately for each model.\nPlace the upper cost in the budget constraint and measure held-out overspend."),
        ("Held-out decisions", "Quality floor 0.10 · Budgets scaled by batch",
         ""),
        ("Product feedback loop", "Recommendation → execution → outcome",
         "Store estimated assignments separately from the actual model used.\nUpdate the estimate with explicit feedback for that exact model and task category."),
        ("Live offline demo", "Synthetic usage and real algorithm execution",
         "Open the coding preset and recommend a model.\nRoute a batch, lower the budget, and inspect the research and usage views."),
        ("Limits and conclusions", "Prediction and decision quality need separate checks",
         personal_summary + "\nCurrent model evidence and personal feedback remain sparse."),
    ]
    for title, headline, body in slides:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = RGBColor(247, 250, 252)
        add_text(slide, title, 0.65, 0.59, 12, 0.85, 37, bold=True)
        add_text(slide, headline, 0.68, 1.64, 12, 0.72, 25, color=teal, bold=True)
        if body:
            add_text(slide, body, 0.68, 2.8, 11.3, 3.7, 27)
        else:
            slide.shapes.add_picture(str(release / "overspend.png"),
                                     Inches(0.68), Inches(2.38), width=Inches(7.35))
            add_text(slide, f"Among {len(pair)} matched feasible batches at 1.5×:\n"
                     f"Nominal overspend: {pair['ML IP'].sum():.0f}\n"
                     f"Robust overspend: {pair['ML cost-robust IP'].sum():.0f}",
                     8.25, 2.74, 4.5, 3.5, 22)
    prs.save(str(submission / "IEOR240_Presentation.pptx"))


if __name__ == "__main__":
    make_pdf()
    make_ppt()
    template = (submission / "video_script_source.md").read_text()
    for marker, content in {"[[PREDICTION]]": prediction_summary, "[[SUMMARY]]": summary,
                            "[[PERSONAL]]": personal_summary}.items():
        template = template.replace(marker, content)
    (submission / "video_script.md").write_text(template)
