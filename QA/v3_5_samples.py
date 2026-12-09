"""Generate the public V3.5 attachment examples from synthetic data."""
from pathlib import Path

from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

OUT = Path(__file__).resolve().parents[1] / "demo/fixtures/v3_5"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (850, 420), "#edf2ff")
    draw = ImageDraw.Draw(img)
    draw.rectangle((45, 60, 805, 360), fill="#12223c")
    lines = ("SAMPLE BUILD LOG", "Traceback (most recent call last):",
             "  File 'sample.py', line 12, in total",
             "    return int(record['amount'])", "ValueError: invalid literal for int(): 'N/A'")
    for i, line in enumerate(lines):
        draw.text((70, 100 + 45 * i), line, fill="#e0f2fe", font_size=22)
    img.save(OUT / "sample-traceback.png")
    graph = Image.new("RGB", (700, 500), "white")
    draw = ImageDraw.Draw(graph)
    draw.line((70, 250, 650, 250), fill="#222222", width=2)
    draw.line((350, 60, 350, 450), fill="#222222", width=2)
    points = [(x, 130 + int(90 * ((x - 350) / 250) ** 2)) for x in range(95, 606) if x != 350]
    draw.line(points, fill="#3656a6", width=5)
    draw.ellipse((343, 123, 357, 137), fill="white", outline="#3656a6", width=3)
    draw.ellipse((344, 285, 356, 297), fill="#3656a6")
    draw.text((65, 38), "Synthetic graph of f(x)", fill="#222222", font_size=24)
    graph.save(OUT / "sample-graph.png")
    memo = canvas.Canvas(str(OUT / "sample-memo.pdf"), invariant=1)
    for page in range(1, 4):
        memo.setFont("Helvetica", 16)
        memo.drawString(72, 720, f"Public synthetic memo - section {page}")
        memo.setFont("Helvetica", 11)
        memo.drawString(72, 675, "The sample inventory uses two monthly review dates and one assigned reviewer.")
        memo.drawString(72, 650, "A review can be reopened when quantities do not match the synthetic ledger.")
        memo.showPage()
    memo.save()
    scan = canvas.Canvas(str(OUT / "sample-scan.pdf"), invariant=1)
    for page in range(1, 41):
        bitmap = Image.new("1", (630, 800), 1)
        drawer = ImageDraw.Draw(bitmap)
        drawer.text((35, 60), f"FICTITIOUS AGREEMENT - Page {page}", fill=0, font_size=22)
        sentence = ("Section 17. The example notice period is fourteen calendar days." if page == 17
                    else "These sample terms are for attachment routing practice.")
        drawer.text((35, 130), sentence, fill=0, font_size=14)
        scan.drawImage(ImageReader(bitmap), 0, 0, width=612, height=792)
        scan.showPage()
    scan.save()


if __name__ == "__main__":
    main()
