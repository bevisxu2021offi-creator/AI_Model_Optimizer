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

results = pd.read_csv(ROOT / "experiments/results.csv")
minima = pd.read_csv(ROOT / "experiments/minimum_budgets.csv").set_index("threshold")
personal = pd.read_csv(ROOT / "experiments/personalization.csv").groupby("method").simulated_quality.mean()
scenario = results[(results.threshold == 0.55) & (results.budget_multiplier == 1.5)].set_index("method")
quality = scenario.loc["Quality IP"]
greedy = scenario.loc["Constrained Greedy"]
summary = (
    f"The minimum estimated budgets were USD {minima.at[0.50, 'nominal_minimum']:.3f} at floor 0.50 "
    f"and USD {minima.at[0.55, 'nominal_minimum']:.3f} at floor 0.55. "
    f"{results.feasibility.sum()} of {len(results)} solver or heuristic runs returned a feasible plan. "
    f"Validation chose k = {minima.at[0.55, 'selected_margin']:g}. "
    + ("The fixed 1.96 margin rules out assignments at floor 0.55 even without a budget cap. "
       if minima.at[0.55, "fixed_robust_status"] == "Infeasible"
       else f"The fixed 1.96 margin needs USD {minima.at[0.55, 'fixed_robust_minimum']:.3f} at floor 0.55. ")
    +
    f"At floor 0.55 and USD {quality.budget:.3f} estimated budget, quality IP reached "
    f"{quality.actual_quality:.3f} observed quality and greedy reached {greedy.actual_quality:.3f}. "
    "Both exceeded the budget on observed benchmark costs."
)
personal_summary = (
    f"Mean simulated quality was {personal['Public benchmark']:.3f} for benchmark only, "
    f"{personal['Personal history']:.3f} with equal history weights and "
    f"{personal['Recency-weighted']:.3f} with recency weighting."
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
            rows = [["Method at 1.5×", "Observed quality", "Observed cost", "Below floor"]]
            for method, row in scenario.iterrows():
                values = ([f"{row.actual_quality:.3f}", f"${row.actual_cost:.3f}", f"{row.quality_violation_rate:.1%}"]
                          if row.feasibility else ["Infeasible", "—", "—"])
                rows.append([method, *values])
            table = Table(rows, colWidths=[165, 115, 108, 100], hAlign="LEFT")
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#182C43")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#EFF3F6"), colors.white]),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(table)
        elif line == "[[PARETO]]":
            story.append(Image(str(ROOT / "experiments/figures/pareto.png"),
                               width=6.2 * inch, height=3.28 * inch))
        elif line in {"[[SUMMARY]]", "[[PERSONAL]]"}:
            story.append(Paragraph(summary if line == "[[SUMMARY]]" else personal_summary, styles["BodyText"]))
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

    shot = ROOT / "QA/screenshots/usage-desktop.png"
    if shot.exists():
        story.append(PageBreak())
        story.append(Paragraph("Appendix C · Local usage dashboard", styles["Heading1"]))
        story.append(Paragraph("Screenshot from the browser test using synthetic usage metadata.", styles["BodyText"]))
        story.append(Image(str(shot), width=6.7 * inch, height=4.72 * inch))
    figdir = ROOT / "experiments" / "figures"
    if figdir.exists():
        story.append(PageBreak())
        story.append(Paragraph("Appendix: Experimental Figures", styles["Heading1"]))
        figures = sorted(path for path in figdir.glob("*.png") if path.stem != "pareto")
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
        ("Adaptive AI model routing", "IEOR 240 · University of California, Berkeley",
         "How much can a batch save when model choice is constrained by quality and capacity?"),
        ("Research question", "What does each dollar of estimated budget buy?",
         "Choose one model for each task. Enforce a floor for every task and respect model capacity.\n"
         "Compare cost minimization with quality maximization on the same held-out prompts."),
        ("RouterBench data", "36,497 tasks  /  11 models  /  401,467 observations",
         "Matched quality and historical cost for every task-model pair.\n"
         "Train estimates by category. Sample 3,000 held-out tasks with a fixed seed."),
        ("Binary assignment", "x(i,j) = 1 when task i is assigned to model j.",
         "Minimize estimated batch cost or maximize total estimated quality.\n"
         "Constraints cover one assignment per task, a quality floor, a shared budget and model capacity."),
        ("Robust quality floor", "Lower bound = mean − k × standard error",
         "Use the lower endpoint in each quality constraint. The model remains a binary linear program.\n"
         "The margin reflects uncertainty in a category mean. Individual task outcomes can still miss the floor."),
        ("Cost and quality on 3,000 tasks", "Quality floor 0.55 · Shared estimated budget", ""),
        ("Product demo", "Local routing and optional usage import",
         "Route a math task, add a coding task, and lower the budget to zero.\n"
         "Import sample usage metadata and inspect the dashboard."),
        ("Results and limits", f"Validation chose k = {minima.at[0.55, 'selected_margin']:g}",
         "Larger margins did not reduce validation violations. Estimated constraints can still miss actual outcomes.\n"
         + personal_summary),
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
            slide.shapes.add_picture(str(ROOT / "experiments/figures/quality_by_budget.png"),
                                     Inches(0.68), Inches(2.38), width=Inches(7.35))
            add_text(slide, f"At ${quality.budget:.3f} estimated budget\n"
                     f"Quality IP: {quality.actual_quality:.3f} observed quality\n"
                     f"Greedy: {greedy.actual_quality:.3f} observed quality", 8.25, 2.74, 4.5, 3.5, 22)
    prs.save(str(submission / "IEOR240_Presentation.pptx"))


if __name__ == "__main__":
    make_pdf()
    make_ppt()
