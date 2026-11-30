"""Render slide frames with Playwright.
python3 render_frames.py preview      -> build/preview/<sid>.jpg (all steps shown)
python3 render_frames.py frames [ids] -> build/frames/<sid>/base.jpg and s<n>_<k>.jpg transition frames"""
import os, sys
from playwright.sync_api import sync_playwright
from slides import SCENES

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")
F = 16  # frames per step transition (~0.53 s at 30 fps)


def ease(x):
    return x * x * (3 - 2 * x)


def nsteps(html):
    import re
    return max([int(n) for n in re.findall(r"--p(\d+):0", html)] or [0])


def main():
    mode = sys.argv[1]
    ids = sys.argv[2:] or list(SCENES)
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1920, "height": 1080})
        for sid in ids:
            html = SCENES[sid]()
            path = f"{B}/html/{sid}.html"
            os.makedirs(f"{B}/html", exist_ok=True)
            open(path, "w").write(html)
            pg.goto("file://" + path)
            pg.wait_for_timeout(300)
            n = nsteps(html)
            if mode == "preview":
                for i in range(1, n + 1):
                    pg.evaluate(f"setP({i},1)")
                os.makedirs(f"{B}/preview", exist_ok=True)
                pg.screenshot(path=f"{B}/preview/{sid}.jpg", type="jpeg", quality=88)
                continue
            d = f"{B}/frames/{sid}"
            os.makedirs(d, exist_ok=True)
            pg.screenshot(path=f"{d}/base.jpg", type="jpeg", quality=92)
            for i in range(1, n + 1):
                for k in range(1, F + 1):
                    pg.evaluate(f"setP({i},{ease(k / F):.4f})")
                    pg.screenshot(path=f"{d}/s{i}_{k:02d}.jpg", type="jpeg", quality=92)
            print(sid, n, flush=True)
        br.close()


main()
