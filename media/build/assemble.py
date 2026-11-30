"""Assemble scene MP4s from rendered frames + timing.  python3 assemble.py s08 s09 ...   (or 'all')"""
import os, sys, json, subprocess
from PIL import Image
from narr import SCENES
from slides import STEPS

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")
TIM = json.load(open(f"{B}/audio/timing.json"))
ORDER = [s[0] for s in SCENES]
FPS, F, XF = 30, 16, 15  # transition frames per step, crossfade frames between scenes


def step_starts(sid):
    """frame index at which each step's transition starts (no overlaps)."""
    cues = TIM[sid]["cues"]
    out, last = [], -10 ** 9
    for n in sorted(STEPS[sid]):
        ci, off = STEPS[sid][n]
        f = round((cues[ci][0] + off) * FPS) - 3      # start just before the sentence
        f = max(f, last + F, 1)
        out.append((n, f)); last = f
    return out


class Scene:
    def __init__(self, sid):
        self.d = f"{B}/frames/{sid}"
        self.starts = step_starts(sid) if sid in TIM else []
        self.cache = {}

    def path(self, i):
        cur = f"{self.d}/base.jpg"
        for n, f in self.starts:
            if i >= f:
                k = min(i - f + 1, F)
                cur = f"{self.d}/s{n}_{k:02d}.jpg"
        return cur

    def img(self, p):
        if p not in self.cache:
            if len(self.cache) > 40: self.cache.clear()
            self.cache[p] = Image.open(p).convert("RGB")
        return self.cache[p]

    def frame(self, i):
        return self.img(self.path(i))


def render(sid):
    k = ORDER.index(sid)
    sc = Scene(sid); n = TIM[sid]["frames"]
    nxt = Image.open(f"{B}/frames/{ORDER[k+1]}/base.jpg").convert("RGB") if k + 1 < len(ORDER) else None
    black = Image.new("RGB", (1920, 1080))
    os.makedirs(f"{B}/scenes", exist_ok=True)
    tmp = f"{B}/scenes/{sid}.part.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-g", "60", tmp], stdin=subprocess.PIPE)
    lastp, lastb = None, None
    for i in range(n):
        im = sc.frame(i)
        special = False
        if k == 0 and i < 20:
            im = Image.blend(black, im, i / 20); special = True
        if i >= n - XF:
            a = (i - (n - XF) + 1) / (XF + 1); a = a * a * (3 - 2 * a)
            im = Image.blend(im, nxt if nxt is not None else black, a); special = True
        if nxt is None and i >= n - 36:
            im = Image.blend(im, black, min(1, (i - (n - 36)) / 34)); special = True
        if not special and sc.path(i) == lastp:
            p.stdin.write(lastb); continue
        b = im.tobytes()
        if not special: lastp, lastb = sc.path(i), b
        p.stdin.write(b)
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"{B}/scenes/{sid}.mp4")
    else: raise SystemExit("ffmpeg failed " + sid)
    print(sid, n / FPS, flush=True)


if __name__ == "__main__":
    ids = ORDER if sys.argv[1:] == ["all"] else sys.argv[1:]
    for s in ids:
        render(s)
