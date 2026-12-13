from pptx import Presentation
from pptx.util import Inches as I, Pt
from pptx.dml.color import RGBColor
from PIL import Image
import json
from pathlib import Path

members = [
    "Shilpa Yelkur Ramakrishnaiah",
    "Venkata Yashwanth Paladugu",
    "Nitish Ratakonda",
]
roles = [
    "Data and modeling",
    "Retrieval and decision evaluation",
    "Operations and deployment",
]


def build():
    p = Presentation()
    p.slide_width = I(13.333)
    p.slide_height = I(7.5)
    script = []
    for i, line in enumerate(Path("video/outline.txt").read_text().splitlines()):
        title, stat, label, img, body = line.split("|")
        idx = i // 5
        slide = p.slides.add_slide(p.slide_layouts[6])
        bg = slide.background.fill
        bg.solid()
        bg.fore_color.rgb = RGBColor.from_string("103735")

        def txt(x, y, w, h, t, size, color="F6FAEF", bold=False):
            f = slide.shapes.add_textbox(I(x), I(y), I(w), I(h)).text_frame
            f.word_wrap = True
            r = f.paragraphs[0].add_run()
            r.text = t
            r.font.name = "Liberation Sans"
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = RGBColor.from_string(color)

        lime = "D6F892"
        txt(
            0.5,
            0.22,
            12,
            0.4,
            f"INKCHECK     /     CMPE 297      •      SJSU                                        {i+1:02}    /    15",
            14,
            lime,
            True,
        )
        txt(0.47, 0.72, 12.5, 0.9, title, 32, bold=True)
        txt(0.48, 2.1, 4.4, 0.9, stat, 34 if len(stat) < 10 else 25, lime, True)
        txt(0.5, 3, 4, 1.3, label, 21)
        txt(0.5, 4.65, 4, 1.1, members[idx] + "\n" + roles[idx], 15)
        W, H = Image.open(img).size
        f = min(7.95 / W, 4.65 / H)
        slide.shapes.add_picture(
            img, I(8.83 - W * f / 2), I(3.93 - H * f / 2), I(W * f), I(H * f)
        )
        foot = (
            "Narration generated with text-to-speech from our team's script."
            if not i
            else (
                "https://inkcheck-297.wavysouffle4.chatgpt.site"
                if i == 14
                else "InkCheck    /    Handwritten digit review"
            )
        )
        txt(0.5, 6.37, 12, 0.43, foot, 14, lime)
        if i == 14:
            txt(0.5, 6.84, 12, 0.43, "Watch on YouTube   https://youtu.be/W-YIShE3mGk", 14, lime)
            slide.shapes[-1].click_action.hyperlink.address = "https://youtu.be/W-YIShE3mGk"
        slide.notes_slide.notes_text_frame.text = body
        script.append(
            dict(
                id=f"{i+1:02}",
                speaker=members[idx],
                role=roles[idx],
                slide_number=i + 1,
                text=body,
                **({"demo_clip": "video/demo.webm"} if i == 13 else {}),
            )
        )
    p.save("deck/presentation.pptx")
    Path("video/script.json").write_text(json.dumps(script, indent=2))


if __name__ == "__main__":
    build()
