from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from pathlib import Path
from xml.sax.saxutils import escape
import re, subprocess

for key, font in [("Body", "DejaVu Sans"), ("Head", "DejaVu Sans:style=Bold")]:
    pdfmetrics.registerFont(
        TTFont(
            key, subprocess.check_output(["fc-match", "-f", "%{file}", font]).decode()
        )
    )
for file in ("report/final_report", "docs/supplementary"):
    c = Canvas(file + ".pdf", pagesize=(612, 792))
    c.setTitle("InkCheck | " + file.split("/")[-1])
    for idx, page in enumerate(Path(file + ".md").read_text().split("\n---\n")):
        c.setFillColorRGB(0.06, 0.22, 0.21)
        c.rect(0, 741, 612, 51, fill=1, stroke=0)
        c.setFillColorRGB(0.86, 0.98, 0.58)
        c.setFont("Head", 10)
        c.drawString(
            44,
            762,
            "INKCHECK    /    CMPE 297                                      "
            + ("SUPPLEMENT" if file.startswith("docs") else "EXPERIMENT REPORT"),
        )
        c.setFont("Body", 9)
        c.setFillColorRGB(0.2, 0.35, 0.34)
        c.drawString(
            44, 26, "SAN JOSÉ STATE UNIVERSITY      •      SOFTWARE ENGINEERING"
        )
        c.drawRightString(565, 26, "%02d" % (idx + 1))
        for scale in [1, 0.95, 0.90, 0.85, 0.80, 0.75]:
            y = 718
            items = []
            for line in page.splitlines():
                if not line.strip() or line.startswith("|---"):
                    continue
                if line.startswith("|"):
                    values = [v.strip() for v in line.strip("|").split("|")]
                    pos = [45, 235, 485] if len(values) == 3 else [45, 222, 340, 455]
                    for x, v in zip(pos, values):
                        items.append(("row", x, y - 10, v))
                    y -= 20 * scale
                    continue
                if line.startswith("!"):
                    caption, path = re.match(r"!\[(.*?)\]\((.*?)\)", line).groups()
                    w, h = ImageReader(path).getSize()
                    f = min(520 / w, 298 / h) * scale
                    y -= h * f
                    items.append(("img", path, (612 - w * f) / 2, y, w * f, h * f))
                    y -= 5
                    line = caption
                    kind = 3
                else:
                    kind = (
                        2 if line.startswith("##") else 1 if line.startswith("#") else 0
                    )
                size = [11.3, 23, 14, 9.4][kind] * scale
                s = escape(line.lstrip("# "))
                s = re.sub(
                    r"(https?://[^ ]+)", r'<a href="\1" color="#04776B">\1</a>', s
                )
                p = Paragraph(
                    s,
                    ParagraphStyle(
                        "p",
                        fontName="Head" if kind in [1, 2] else "Body",
                        fontSize=size,
                        leading=size * 1.45,
                        textColor=["#263e43", "#123935", "#00746c", "#40685f"][kind],
                    ),
                )
                y -= p.wrap(522, 800)[1]
                items.append(("text", p, y))
                y -= 11 * scale
            if y >= 34:
                break
        print(file, idx, scale, y)
        assert y >= 30
        for kind, *data in items:
            if kind == "img":
                c.drawImage(*data)
            elif kind == "text":
                data[0].drawOn(c, 45, data[1])
            else:
                c.setFont("Body", 9)
                c.drawString(*data)
        c.showPage()
    c.save()
