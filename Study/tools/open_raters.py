"""Open the scoring sheet twice, as two isolated browser windows (separate profiles, so separate saved progress): rater A and rater B.

    ../Tutor_App/.venv/bin/python tools/open_raters.py            # both windows
    ../Tutor_App/.venv/bin/python tools/open_raters.py B2         # only one, with a fresh profile (start from zero)

Each rater loads their own file in their window: A -> data/pilot_v1/human_scoring/human_A.csv, B -> .../human_B.csv. Progress autosaves per
profile (kept in ~/rater_profiles/A and /B, so closing a window loses nothing); press Export at the end. Do not open human_KEY.csv.
Needs Playwright's Chromium (`python -m playwright install chromium`). Stops when both windows are closed.
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

SHEET = (Path(__file__).resolve().parent / "score_sheet.html").as_uri()
PROFILES = Path.home() / "rater_profiles"
NAMES = sys.argv[1:] or ["A", "B"]          # profile names; the first letter says which rater file to load (A or B)

with sync_playwright() as p:
    pages = []
    for i, name in enumerate(NAMES):
        ctx = p.chromium.launch_persistent_context(str(PROFILES / name), headless=False, no_viewport=True,
                                                   args=[f"--window-position={60 + i * 700},60", "--window-size=680,900"])
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(SHEET)
        page.evaluate("t => { document.title = t }", f"RATER {name[0]} - load human_{name[0]}.csv")
        pages.append(page)
    print("Window(s) open: " + ", ".join(NAMES) + ". Each rater loads human_<A or B>.csv. Close the windows when finished.", flush=True)
    while any(not pg.is_closed() for pg in pages):
        pages[0].context.pages  # keep the connection alive
        try:
            next(pg for pg in pages if not pg.is_closed()).wait_for_timeout(1000)
        except Exception:
            break
