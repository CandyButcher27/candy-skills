# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright>=1.50"]
# ///
"""uv run banner.py <banner.html> <banner.png> [width=1280] [height=400] : a sharp picture of the page"""
import sys
from pathlib import Path

from playwright.sync_api import Error, sync_playwright

if len(sys.argv) < 3:
    sys.exit(__doc__)
source, target = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
width, height = (int(x) for x in (sys.argv[3:5] + ["1280", "400"][len(sys.argv[3:5]):]))
with sync_playwright() as p:
    for options in ({}, {"channel": "chrome"}, {"channel": "msedge"}):
        try:
            browser = p.chromium.launch(**options)
            break
        except Error:
            continue
    else:
        sys.exit("no browser: run  uv run --with playwright playwright install chromium")
    page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=2)
    page.goto(source.as_uri())
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(300)
    over = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.scrollHeight]")
    target.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=target)
    browser.close()
print(f"{target}: {width} x {height}, {target.stat().st_size // 1024} KB")
if over[0] > width or over[1] > height:
    sys.exit(f"the page is {over[0]} x {over[1]}, so part of it is cut off")
