"""Join scenes, add narration + captions, write output files, verify. python3 finalize.py"""
import os, json, subprocess
from narr import SCENES

W = os.path.dirname(os.path.abspath(__file__)); B = f"{W}/build"; O = f"{W}/output"
os.makedirs(O, exist_ok=True)
TIM = json.load(open(f"{B}/audio/timing.json"))
ids = [s[0] for s in SCENES]


def ts(x):
    ms = int(round(x * 1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"


off, n, srt, md = 0.0, 1, [], ["# Narration: Guarded Python Tutor demo video\n",
      "Exact words spoken in `project_demo.mp4` (voice: ElevenLabs \"Alice\"). Every number comes from `media/data/key_facts.md` or `media/data/*.csv`.\n"]
for sid, title, lines in SCENES:
    t = TIM[sid]
    m, s = divmod(int(off), 60)
    md.append(f"\n## {m}:{s:02d}  {title}\n\n" + " ".join(lines) + "\n")
    for a, b, l in t["cues"]:
        srt.append(f"{n}\n{ts(off+a)} --> {ts(off+b+0.1)}\n{l}\n"); n += 1
    off += t["frames"] / 30
open(f"{O}/captions.srt", "w").write("\n".join(srt))
open(f"{O}/narration.md", "w").write("".join(md))
open(f"{B}/vlist.txt", "w").write("".join(f"file '{B}/scenes/{i}.mp4'\n" for i in ids))
open(f"{B}/alist.txt", "w").write("".join(f"file '{B}/audio/{i}.wav'\n" for i in ids))
run = lambda *a: subprocess.run(list(a), check=True)
run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{B}/vlist.txt", "-c", "copy", f"{B}/video_hq.mp4")
run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{B}/alist.txt", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000",
    "-ac", "1", "-c:a", "aac", "-b:a", "96k", f"{B}/narration.m4a")
# compact final encode (slides compress well), soft captions track
run("ffmpeg", "-v", "error", "-y", "-i", f"{B}/video_hq.mp4", "-c:v", "libx264", "-preset", "medium", "-tune", "stillimage", "-crf", "22",
    "-pix_fmt", "yuv420p", "-g", "150", "-an", f"{B}/video_final.mp4")
run("ffmpeg", "-v", "error", "-y", "-i", f"{B}/video_final.mp4", "-i", f"{B}/narration.m4a", "-i", f"{O}/captions.srt",
    "-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
    "-metadata", "title=Guarded Python Tutor: Honours Project demo", "-movflags", "+faststart", f"{O}/project_demo.part.mp4")
os.replace(f"{O}/project_demo.part.mp4", f"{O}/project_demo.mp4")
print("total", off, "s", os.path.getsize(f"{O}/project_demo.mp4") / 1e6, "MB")
