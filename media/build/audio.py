"""Split ElevenLabs batch MP3s at the 3 s scene breaks, then align caption cues to pauses.
python3 audio.py b1|b2   -> build/audio/<sid>.wav + build/audio/timing.json"""
import os, re, sys, json, subprocess
import paths
from narr import SCENES, speech

B = paths.WORK
A = f"{B}/audio"
os.makedirs(A, exist_ok=True)
SR, LEAD, TAIL = 48000, 0.5, 0.9
GROUPS = {"b1": [s[0] for s in SCENES[:7]], "b2": [s[0] for s in SCENES[7:]]}


def silences(path, noise="-38dB", d=0.16):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    return list(zip(st, en))


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def split(batch):
    src = paths.narration(batch); ids = GROUPS[batch]
    br = silences(src, "-40dB", 2.0)
    assert len(br) == len(ids) - 1, (len(br), len(ids))
    D = dur(src)
    starts = [0] + [e - 0.05 for _, e in br]; ends = [s + 0.05 for s, _ in br] + [D]
    for i, a, b in zip(ids, starts, ends):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                        "-ar", str(SR), "-ac", "1", f"{A}/{i}_raw.wav"], check=True)
    return ids


def align(sid, lines):
    raw = f"{A}/{sid}_raw.wav"; D = dur(raw)
    sil = [s for s in silences(raw) if s[0] > 0.2 and s[1] < D - 0.2]
    L = [len(speech(l)) for l in lines]; tot = sum(L)
    exp, c = [], 0
    for l in L[:-1]:
        c += l; exp.append(D * c / tot)
    n, m = len(exp), len(sil)
    INF = 1e9
    best = [[INF] * (m + 1) for _ in range(n + 1)]; ch = [[None] * (m + 1) for _ in range(n + 1)]
    for j in range(m + 1): best[0][j] = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            mid = (sil[j - 1][0] + sil[j - 1][1]) / 2; dd = sil[j - 1][1] - sil[j - 1][0]
            full = lines[i - 1].rstrip()[-1] in ".?!"
            take = best[i - 1][j - 1] + abs(mid - exp[i - 1]) + (12 * max(0.0, 0.42 - dd) if full else 0)
            if take < best[i][j - 1]: best[i][j] = take; ch[i][j] = "t"
            else: best[i][j] = best[i][j - 1]; ch[i][j] = "s"
    bounds = []
    if n and m >= n:
        i, j = n, m
        while i > 0:
            if ch[i][j] == "t": bounds.append(sil[j - 1]); i -= 1; j -= 1
            else: j -= 1
        bounds.reverse()
    else:
        bounds = [(e, e) for e in exp]
    starts = [0.0] + [b[1] for b in bounds]; ends = [b[0] for b in bounds] + [D]
    cues = [[round(LEAD + s, 3), round(LEAD + e, 3), l] for s, e, l in zip(starts, ends, lines)]
    frames = round((LEAD + D + TAIL) * 30); T = frames / 30
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"adelay={int(LEAD*1000)},apad,atrim=0:{T:.4f}",
                    "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", f"{A}/{sid}.wav"], check=True)
    err = max([abs((b[0] + b[1]) / 2 - e) for b, e in zip(bounds, exp)] or [0])
    print(f"{sid} {T:.2f}s lines={len(lines)} pauses={m} max_shift={err:.2f}")
    return dict(frames=frames, cues=cues)


if __name__ == "__main__":
    tf = f"{A}/timing.json"
    timing = json.load(open(tf)) if os.path.exists(tf) else {}
    kept = os.path.join(paths.HERE, "timing.json")          # the finished video's caption timings, incl. a hand correction to scene s05
    orig = json.load(open(kept)) if os.path.exists(kept) else {}
    for batch in sys.argv[1:]:
        ids = split(batch)
        for sid, title, lines in SCENES:
            if sid in ids:
                new, old = align(sid, lines), orig.get(sid)
                same = old and old["frames"] == new["frames"] and [c[2] for c in old["cues"]] == [c[2] for c in new["cues"]]
                timing[sid] = old if same else new          # same recording and words -> keep the checked timings
    json.dump(timing, open(tf, "w"), indent=1)
