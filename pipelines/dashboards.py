import os, time, subprocess, urllib.request
from playwright.sync_api import sync_playwright
from pathlib import Path

servers = []
try:
    for cmd in [
        "tensorboard --logdir reports/tensorboard --port 6006",
        "mlflow server --backend-store-uri sqlite:///work/runs.sqlite --port 5001 --workers 1",
    ]:
        servers.append(subprocess.Popen(cmd.split(), start_new_session=True))
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROME"), args=["--no-sandbox"]
        )
        for name, url in [
            ("tensorboard", "http://127.0.0.1:6006/#scalars"),
            ("mlflow", "http://127.0.0.1:5001/#/experiments/1"),
            ("actions", os.getenv("ACTIONS_URL")),
        ]:
            if not url:
                continue
            page = browser.new_page(viewport={"width": 1440, "height": 950})
            for i in range(100):
                try:
                    page.goto(url, timeout=15000)
                    break
                except Exception:
                    time.sleep(1)
            if name == "mlflow":
                page.get_by_text("Model training", exact=True).first.click(
                    timeout=25000
                )
                page.wait_for_timeout(2000)
                if page.get_by_text("Runs", exact=True).count():
                    page.get_by_text("Runs", exact=True).first.click()
            if name == "mlflow":
                page.get_by_text("selected", exact=True).first.wait_for(timeout=90000)
            page.wait_for_timeout(7000)
            print(name, page.locator("body").inner_text()[:350], flush=True)
            page.screenshot(path="docs/" + name + ".png")
        browser.close()
finally:
    for proc in servers:
        if proc.poll() is None:
            os.killpg(proc.pid, 15)
