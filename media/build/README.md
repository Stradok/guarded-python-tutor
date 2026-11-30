# media/build - how the demo video is made

Order (run by `build.sh`): `audio.py b1 b2` (split the narration into scenes, time the captions) -> `render_frames.py frames` (HTML slides to frames) ->
`assemble.py all` (scene videos) -> `finalize.py` (join, loudness, captions).

| File | What |
|---|---|
| `slides.py`, `narr.py` | The slides and the spoken words (edit these to change the video) |
| `paths.py` | All input/output locations |
| `narration_part2.mp3`, `../Eleven_Labs/` | AI-voice narration (ElevenLabs "Alice"). New wording needs a new recording: put it in `work/b1.mp3` / `work/b2.mp3`, with a 3 s pause between scenes |
| `timing.json` | Caption timings of the finished video (includes a hand correction to scene s05); reused while a scene's recording and words are unchanged |
| `html/` | Slide pages from the original build; regenerated in `work/` on rebuild |

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m playwright install chromium
PY=.venv/bin/python ./build.sh                     # writes work/output/project_demo.mp4
```
To replace the finished video on purpose: `VIDEO_OUT=../output PY=.venv/bin/python ./build.sh`. The font defaults to DM Sans if installed at the path in `paths.py`
(or set `VIDEO_FONT=/path/to/font.ttf`); otherwise the system sans-serif is used, so line breaks can differ from the original.
