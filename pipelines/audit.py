import os, json, shutil, time
from pathlib import Path
from playwright.sync_api import sync_playwright
import matplotlib.pyplot as plt

root = Path("reports")
gold = [
    ("clear", "R1"),
    ("batch queue", "R1"),
    ("approved", "R1"),
    ("ready", "R1"),
    ("low confidence", "R2"),
    ("ambiguous", "R2"),
    ("review", "R2"),
    ("unsure", "R2"),
    ("conflict", "R3"),
    ("different", "R3"),
    ("override", "R3"),
    ("disagrees", "R3"),
    ("blank", "R4"),
    ("missing", "R4"),
    ("rescan", "R4"),
    ("illegible", "R4"),
]
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv("CHROME"), args=["--no-sandbox"])
    page = b.new_page(
        viewport={"width": 1280, "height": 900}, record_video_dir="work/clips"
    )
    page.goto(os.getenv("APP_URL", Path("app/index.html").resolve().as_uri()))
    page.wait_for_selector("#digit:not(:empty)")
    print(page.locator("body").inner_text()[:500])
    delta = page.evaluate(
        "Math.max(...MODEL.examples.flatMap(e=>readDigit(e.x).map(o=>Math.abs(o.p-e.p[o.k]))))"
    )
    assert delta < 1e-10
    rows = []
    for text, label in gold:
        out = page.evaluate("s=>retrieve(s)", text)
        hits = [x for x in out if x["score"]][:2]
        rows.append(
            dict(
                query=text,
                gold=label,
                hits=hits,
                correct=bool(hits and hits[0]["id"] == label),
                recall=any(x["id"] == label for x in hits),
            )
        )
    traces = []
    for i, (btn, expected, route) in enumerate(
        [
            ("Clear sample", "", "accept"),
            ("Ambiguous", "", "review"),
            ("Model error", "", "accept"),
            ("Model error", "9", "conflict"),
            ("Clear & draw", "", "blank"),
        ]
    ):
        page.get_by_text(btn, exact=True).click()
        page.fill("#expected", expected)
        page.fill("#query", "rescan" if i == 1 else "")
        res = page.evaluate("review(x,el('expected').value,el('query').value)")
        assert res["route"] == route
        traces.append(dict(expected=expected, case=btn, result=res))
        page.screenshot(path=f"docs/desk{i}.png")
        page.wait_for_timeout(1900)
    page.close()
    page.video.save_as("video/demo.webm")
    b.close()
scores = {
    "Precision @1": sum(x["correct"] for x in rows) / len(rows),
    "Recall @2": sum(x["recall"] for x in rows) / len(rows),
    "Citation match": sum(
        x["result"]["evidence"]["body"] in x["result"]["answer"] for x in traces
    )
    / len(traces),
}
(root / "agents.json").write_text(
    json.dumps(
        dict(max_delta=delta, scores=scores, queries=rows, traces=traces), indent=2
    )
)
plt.figure(figsize=(8, 4))
bars = plt.bar(list(scores), list(scores.values()), color="#14776d")
plt.bar_label(bars)
plt.ylim(0, 1.15)
plt.title("16 queries • 5 routed examples")
plt.tight_layout()
plt.savefig(root / "figures/agents.png")
print(scores)
