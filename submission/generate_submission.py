from pathlib import Path
import csv

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

ROOT = Path(__file__).resolve().parents[1]
submission = ROOT / "submission"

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
    styles["BodyText"].fontSize = 10
    styles["BodyText"].leading = 13

    story = []
    for block in md.split("\n\n"):
        line = block.strip()
        if not line:
            continue
        if line == "[[PAGE]]":
            story.append(PageBreak())
        elif line == "[[RESULTS]]":
            rows = [["Method at floor 0.55", "Observed quality", "Observed cost", "Below floor"]]
            with (ROOT / "experiments/results.csv").open() as handle:
                for row in csv.DictReader(handle):
                    if row["threshold"] == "0.55" and row["status"] == "Optimal":
                        rows.append([row["method"], f'{float(row["actual_quality"]):.3f}',
                                     f'${float(row["actual_cost"]):.2f}',
                                     f'{float(row["quality_violation_rate"]):.1%}'])
            with (ROOT / "experiments/baseline_results.csv").open() as handle:
                for row in csv.DictReader(handle):
                    rows.append([row["method"], f'{float(row["actual_quality"]):.3f}',
                                 f'${float(row["actual_cost"]):.2f}',
                                 f'{float(row["quality_violation_rate"]):.1%}'])
            table = Table(rows, colWidths=[165, 115, 108, 100], hAlign="LEFT")
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#182C43")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#EFF3F6"), colors.white]),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(table)
        elif line.startswith("# "):
            story.append(Paragraph(line[2:], styles["Title"]))
        elif line.startswith("## "):
            story.append(Paragraph(line[3:], styles["Heading1"]))
        elif line.startswith("- "):
            story.append(Paragraph(line, styles["BodyText"]))
        elif line.startswith("**"):
            story.append(Paragraph(line, styles["BodyText"]))
        else:
            story.append(Paragraph(line.replace("\n", "<br/>"), styles["BodyText"]))
        story.append(Spacer(1, 5))

    figdir = ROOT / "experiments" / "figures"
    if figdir.exists():
        story.append(PageBreak())
        story.append(Paragraph("Appendix: Experimental Figures", styles["Heading1"]))
        for fig in sorted(figdir.glob("*.png")):
            story.append(Paragraph(fig.stem.replace("_", " ").title(), styles["Heading2"]))
            story.append(Image(str(fig), width=5.9 * inch, height=3.37 * inch))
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
        ("Binary assignment", "xᵢⱼ = 1 when task i is assigned to model j.",
         "Minimize estimated batch cost or maximize total estimated quality.\n"
         "Constraints cover one assignment per task, a quality floor, a shared budget and model capacity."),
        ("Robust quality floor", "Lower bound = mean − 1.96 × standard error",
         "Use the lower endpoint in each quality constraint. The model remains a binary linear program.\n"
         "The margin reflects uncertainty in a category mean. Individual task outcomes can still miss the floor."),
        ("Cost and quality on 3,000 tasks", "Quality floor 0.55 · Estimated budget USD 6.84", ""),
        ("Product demo", "Local routing with a shared budget",
         "Route one math task, then add a coding task. Explain the assignments.\n"
         "Set the budget to zero to show infeasibility. Record a demo rating and inspect the evidence count."),
        ("What the experiment supports", "Five of 30 settings were feasible.",
         "The cost objective saved 88.5% against the best fixed model and gave up 0.179 observed mean quality.\n"
         "Robust IP was feasible at floor 0.50 only. Historical models and synthetic demo ratings limit product conclusions."),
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
            add_text(slide, "Observed quality / cost\nCost IP: 0.604 / USD 1.13\n"
                     "Quality IP: 0.743 / USD 6.74\nBest fixed: 0.783 / USD 9.84",
                     8.25, 2.74, 4.5, 3.5, 22)
    prs.save(str(submission / "IEOR240_Presentation.pptx"))


if __name__ == "__main__":
    make_pdf()
    make_ppt()
