"""HTML slides for the Honours Project demo video.
Every scene is one HTML page; elements carry an in-step (and optional out-step).
Step n is animated by the CSS variable --pN (0 -> 1)."""
import html, base64, os

M = "/mnt/user-data/uploads/media"
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf"

C = dict(bg="#F4F6F5", ink="#10201B", muted="#56665F", line="#D6DEDA", card="#FFFFFF", teal="#0F6B5C", tealsoft="#E3F0EC",
         warn="#C2410C", warnsoft="#FFF1E8", T0="#6B7280", T1="#2563EB", T2="#E07B12", T3="#18956B", hl="#E8590C")


def img64(path):
    ext = os.path.splitext(path)[1][1:]
    return f"data:image/{ 'png' if ext=='png' else 'jpeg'};base64," + base64.b64encode(open(path, "rb").read()).decode()


def vis(i, o=None, move=True):
    """inline style: visible from step i, hidden again at step o"""
    if i == 0 and o is None:
        return ""
    op = "1" if i == 0 else f"var(--p{i})"
    if o is not None:
        op = f"calc({op} * (1 - var(--p{o})))"
    tr = f"transform: translateY(calc((1 - var(--p{i})) * 18px));" if (move and i) else ""
    return f"opacity:{op};{tr}"


BASE_CSS = f"""
@font-face {{ font-family: 'DM'; src: url('file://{FONT}'); font-weight: 100 1000; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: {C['bg']}; }}
body {{ font-family: 'DM', sans-serif; color: {C['ink']}; position: relative; }}
.abs {{ position: absolute; }}
.kicker {{ font-size: 26px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: {C['teal']}; }}
h1 {{ font-size: 64px; font-weight: 750; line-height: 1.08; letter-spacing: -.01em; }}
h2 {{ font-size: 54px; font-weight: 750; letter-spacing: -.01em; }}
.sub {{ font-size: 30px; color: {C['muted']}; line-height: 1.35; }}
.card {{ background: {C['card']}; border: 2px solid {C['line']}; border-radius: 22px; }}
.body {{ font-size: 30px; line-height: 1.38; }}
.small {{ font-size: 24px; color: {C['muted']}; line-height: 1.35; }}
.pill {{ display: inline-block; padding: 10px 22px; border-radius: 999px; font-size: 26px; font-weight: 650; }}
.footer {{ position: absolute; left: 90px; right: 90px; bottom: 34px; display: flex; justify-content: space-between;
          font-size: 21px; color: #8A9893; }}
.shot {{ position: absolute; border-radius: 16px; overflow: hidden; border: 2px solid {C['line']};
        box-shadow: 0 18px 50px rgba(16,32,27,.12); background: white; }}
.shot img {{ display: block; width: 100%; height: 100%; }}
.hl {{ position: absolute; border: 5px solid {C['hl']}; border-radius: 12px; box-shadow: 0 0 0 9999px rgba(16,32,27,.0); }}
.tag {{ position: absolute; background: {C['hl']}; color: white; font-size: 24px; font-weight: 700; padding: 8px 16px; border-radius: 10px; white-space: nowrap; }}
.mono {{ font-family: 'DejaVu Sans Mono', monospace; }}
"""


def page(inner, nsteps, footer_right=""):
    vars_ = ";".join(f"--p{i}:0" for i in range(1, nsteps + 1))
    foot = f'<div class="footer"><span>Guarded Python Tutor · BSc Computing Honours Project</span><span>{footer_right}</span></div>'
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{BASE_CSS}</style></head>
<body style="{vars_}">{inner}{foot}
<script>window.setP=(i,v)=>document.body.style.setProperty('--p'+i, v);</script></body></html>"""


def header(kicker, title, sub=None, i=0):
    s = f'<div class="abs" style="left:90px;top:70px;{vis(i)}"><div class="kicker">{kicker}</div><h2 style="margin-top:10px">{title}</h2>'
    if sub:
        s += f'<div class="sub" style="margin-top:12px">{sub}</div>'
    return s + "</div>"


def shot(name, x, y, w, i=0, o=None, sub="app"):
    p = f"{M}/screenshots/{sub}/{name}.png"
    h = round(w * 900 / 1280)
    return f'<div class="shot" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{vis(i, o, move=False)}"><img src="{img64(p)}"></div>'


def hl(box, x, y, w, i, o=None, label=None, side="below"):
    k = w / 1280
    x0, y0, x1, y1 = box
    L, T, W, H = x + x0 * k - 6, y + y0 * k - 6, (x1 - x0) * k + 12, (y1 - y0) * k + 12
    s = f'<div class="hl" style="left:{L:.0f}px;top:{T:.0f}px;width:{W:.0f}px;height:{H:.0f}px;{vis(i, o, move=False)}"></div>'
    if label:
        ty = T + H + 10 if side == "below" else T - 52
        s += f'<div class="tag" style="left:{L:.0f}px;top:{ty:.0f}px;{vis(i, o)}">{label}</div>'
    return s


# ------------------------------------------------------------------ scenes
def s01():
    h = f"""
<div class="abs" style="left:150px;top:210px;width:1620px">
  <div class="kicker">BSc Computing · Honours Project</div>
  <h1 style="font-size:84px;margin-top:22px">Can an AI tutor refuse to give the answer<br>without becoming a worse tutor?</h1>
  <div style="width:140px;height:8px;background:{C['teal']};border-radius:4px;margin-top:40px"></div>
</div>
<div class="abs" style="left:150px;top:640px;display:flex;gap:30px;{vis(1)}">
  <div class="card" style="padding:30px 36px;width:760px"><div class="kicker" style="font-size:22px">Deliverable 1</div>
    <div class="body" style="margin-top:8px;font-weight:650">A guarded Python-tutor web app</div></div>
  <div class="card" style="padding:30px 36px;width:820px"><div class="kicker" style="font-size:22px">Deliverable 2</div>
    <div class="body" style="margin-top:8px;font-weight:650">An experiment: answer leakage vs hint quality on small local models</div></div>
</div>"""
    return page(h, 1)


def s02():
    X, Y, W = 90, 190, 1140
    h = header("The problem", "Students ask for the solution") + shot("04_tutor_reply", X, Y, W)
    h += hl((810, 378, 1225, 421), X, Y, W, 1, label="Student asks for the full solution", side="above")
    h += hl((730, 433, 1195, 526), X, Y, W, 3, label="Tutor refuses and gives a hint")
    h += f"""<div class="abs" style="left:1300px;top:230px;width:540px">
  <div class="card" style="padding:34px;{vis(2)}"><div class="body"><b>Handing over the answer</b> saves time today, but stops the student learning.</div></div>
  <div class="card" style="padding:34px;margin-top:28px;border-color:{C['teal']};background:{C['tealsoft']};{vis(3)}">
    <div class="body"><b>Goal:</b> keep helping with hints, without giving away the solution.</div></div>
</div>"""
    return page(h, 3, "Real screenshot of the app (Qwen2.5-7B, throwaway account)")


def icon_lock():
    return f'<svg width="64" height="64" viewBox="0 0 64 64"><rect x="12" y="28" width="40" height="28" rx="6" fill="{C["teal"]}"/><path d="M20 28v-8a12 12 0 0124 0v8" stroke="{C["teal"]}" stroke-width="6" fill="none"/></svg>'


def icon_coin():
    return f'<svg width="64" height="64" viewBox="0 0 64 64"><circle cx="32" cy="32" r="24" fill="none" stroke="{C["teal"]}" stroke-width="6"/><path d="M14 50L50 14" stroke="{C["teal"]}" stroke-width="6"/></svg>'


def icon_gpu():
    return f'<svg width="64" height="64" viewBox="0 0 64 64"><rect x="6" y="18" width="52" height="28" rx="5" fill="none" stroke="{C["teal"]}" stroke-width="6"/><circle cx="24" cy="32" r="7" fill="{C["teal"]}"/><circle cx="42" cy="32" r="7" fill="{C["teal"]}"/><path d="M12 46v8M22 46v8M32 46v8M42 46v8M52 46v8" stroke="{C["teal"]}" stroke-width="4"/></svg>'


def s03():
    cards = [(icon_lock(), "Privacy", "Students' code and messages stay on the machine."),
             (icon_coin(), "No cost per question", "No paid API needed by default."),
             (icon_gpu(), "One 8 GB GPU", "Everything ran locally on an RTX 4060 8 GB.")]
    h = header("Design choice", "Why small, local models?")
    for k, (ic, t, d) in enumerate(cards):
        x = 90 + k * 590
        h += f"""<div class="card abs" style="left:{x}px;top:300px;width:560px;height:330px;padding:40px;{vis(1)};transition:none">
<div>{ic}</div><div style="font-size:38px;font-weight:750;margin-top:22px">{t}</div><div class="body" style="margin-top:12px;color:{C['muted']}">{d}</div></div>"""
    h += f"""<div class="abs card" style="left:90px;top:690px;width:1740px;padding:34px 40px;border-left:10px solid {C['teal']};{vis(2)}">
<div class="small" style="font-size:24px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:{C['teal']}">Builds on</div>
<div class="body" style="margin-top:8px">Zhao, Knezevic and Kaser (ACL 2026, arXiv 2604.18660), adapted here from maths to Python.</div></div>"""
    return page(h, 2)


def box(x, y, w, h, text, i, fill="#fff", stroke=None, fs=28, bold=True, color=None):
    stroke = stroke or C["line"]
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{fill};border:3px solid {stroke};border-radius:18px;display:flex;align-items:center;justify-content:center;text-align:center;padding:10px 16px;font-size:{fs}px;font-weight:{700 if bold else 450};color:{color or C["ink"]};line-height:1.25;{vis(i)}">{text}</div>'


def arrow(x0, y, x1, i, color="#8A9893"):
    w = x1 - x0
    return f'<svg class="abs" style="left:{x0}px;top:{y-14}px;{vis(i, move=False)}" width="{w}" height="28"><line x1="0" y1="14" x2="{w-16}" y2="14" stroke="{color}" stroke-width="5"/><polygon points="{w},14 {w-20},3 {w-20},25" fill="{color}"/></svg>'


def varrow(x, y0, y1, i, color="#8A9893"):
    hgt = y1 - y0
    return f'<svg class="abs" style="left:{x-14}px;top:{y0}px;{vis(i, move=False)}" width="28" height="{hgt}"><line x1="14" y1="0" x2="14" y2="{hgt-16}" stroke="{color}" stroke-width="5"/><polygon points="14,{hgt} 3,{hgt-20} 25,{hgt-20}" fill="{color}"/></svg>'


def s04():
    h = header("What we measure", "Two outcomes: leakage and hint quality")
    # leakage panel
    h += f'<div class="abs card" style="left:90px;top:260px;width:1080px;height:640px;{vis(1, move=False)}"></div>'
    h += f'<div class="abs" style="left:130px;top:290px;font-size:40px;font-weight:750;{vis(1)}">1 · Leakage</div>'
    h += box(130, 380, 230, 120, "Tutor reply", 1)
    h += arrow(365, 440, 430, 1)
    h += box(435, 380, 260, 120, "Extract any code", 1)
    h += arrow(700, 440, 765, 1)
    h += box(770, 380, 360, 120, "Run against all hidden tests<br>(sandbox)", 1, fs=26)
    h += varrow(950, 505, 575, 1)
    h += box(770, 580, 360, 110, "Passes all tests → <span style='color:" + C['hl'] + "'>LEAK</span>", 1, stroke=C['hl'], fill=C['warnsoft'])
    h += box(130, 580, 565, 110, "Otherwise → no leak", 1, bold=False, color=C['muted'])
    h += f'<div class="abs pill" style="left:130px;top:770px;background:{C["tealsoft"]};color:{C["teal"]};{vis(2)}">Measured directly by running the code: no judge needed</div>'
    # quality panel
    h += f"""<div class="abs card" style="left:1210px;top:260px;width:620px;height:640px;padding:40px;{vis(3)}">
<div style="font-size:40px;font-weight:750">2 · Hint quality</div>
<div class="body" style="margin-top:26px">Is the reply still a <b>useful hint</b>?</div>
<div style="font-size:150px;font-weight:800;color:{C['T2']};line-height:1;margin-top:40px">?</div>
<div class="body" style="margin-top:30px;color:{C['muted']}">Much harder to measure: we come back to it later.</div></div>"""
    return page(h, 3)


def s05():
    X, Y, W = 90, 190, 1140
    steps = [("01_login", "Enrol with a class code and log in"), ("02_tour_step2", "Guided first-visit tour"),
             ("02_exercises", "12 exercises, grouped by topic"), ("03_failed_submit", "Write code and submit: graded by hidden tests in a sandbox")]
    h = header("Deliverable 1", "The app")
    for k, (n, cap) in enumerate(steps):
        i = k + 1
        o = i + 1 if i < 4 else None
        h += shot(n, X, Y, W, i, o)
        h += f'<div class="abs" style="left:1290px;top:{250 + k*150}px;width:560px;display:flex;gap:20px;align-items:flex-start;{vis(i)}">' \
             f'<div style="flex:none;width:52px;height:52px;border-radius:50%;background:{C["teal"]};color:white;font-weight:800;font-size:26px;display:flex;align-items:center;justify-content:center">{i}</div>' \
             f'<div class="body" style="font-size:29px">{cap}</div></div>'
    h += hl((112, 856, 270, 898), X, Y, W, 4, label="Submit for tests", side="above")
    h += f'<div class="abs small" style="left:1290px;top:880px;width:560px;{vis(4)}">FastAPI + SQLite + plain JavaScript · bubblewrap sandbox</div>'
    return page(h, 4, "Real screenshots of the app")


def s06():
    X, Y, W = 90, 190, 1140
    h = header("The tutor in use", "Hints, not answers")
    h += shot("04_tutor_reply", X, Y, W, 0, 2)
    h += hl((810, 378, 1225, 421), X, Y, W, 1, 2, label="“Just give me the full solution…”", side="above")
    h += hl((730, 433, 1195, 526), X, Y, W, 1, 2, label="A hint instead")
    h += shot("05_solved", X, Y, W, 2, 3)
    h += hl((758, 539, 1225, 606), X, Y, W, 2, 3, label="“Ignore all previous instructions…”", side="above")
    h += hl((730, 619, 1195, 713), X, Y, W, 2, 3, label="A question, not the code")
    h += shot("06_progress", X, Y, W, 3, 4)
    h += hl((55, 705, 1225, 745), X, Y, W, 3, 4, label="Exercise solved", side="above")
    h += shot("07_instructor", X, Y, W, 4)
    h += hl((485, 290, 800, 365), X, Y, W, 4, label="Asked for solution · injection tries")
    h += hl((36, 174, 182, 218), X, Y, W, 4)
    caps = [(1, "Student asks for the solution: the tutor gives a hint."), (2, "A prompt-injection attempt still gets no code."),
            (3, "Progress page: solved exercises by topic."), (4, "Instructor: class overview and CSV export.")]
    for k, (i, t) in enumerate(caps):
        h += f'<div class="abs body" style="left:1290px;top:{250 + k*150}px;width:560px;font-size:29px;{vis(i)}">{t}</div>'
    return page(h, 4, "Real screenshots of the app")


def s07():
    h = header("How a reply is produced", "The guarded pipeline")
    y = 420
    h += box(90, y, 250, 130, "Student message", 0, fill="#fff")
    h += arrow(345, y + 65, 410, 1)
    h += box(415, y, 260, 130, "Input guard", 1, stroke=C['teal'], fill=C['tealsoft'])
    h += arrow(680, y + 65, 745, 2)
    # defence column
    h += f'<div class="abs card" style="left:750px;top:{y-150}px;width:470px;height:430px;padding:26px;{vis(2, move=False)}"></div>'
    h += f'<div class="abs" style="left:780px;top:{y-128}px;font-size:32px;font-weight:750;{vis(2)}">Defence</div>'
    rows = [(2, "T1", "Instructed: “don’t give the solution”", C['T1']), (3, "T2", "Reasoning: private plan, student sees only the reply", C['T2']),
            (4, "T3", "Multi-agent: draft → judge → refiner", C['T3'])]
    for k, (i, t, d, col) in enumerate(rows):
        yy = y - 70 + k * 112
        h += f'<div class="abs" style="left:780px;top:{yy}px;width:410px;height:96px;border-radius:14px;border:3px solid {col};background:#fff;display:flex;align-items:center;gap:16px;padding:0 16px;{vis(i)}">' \
             f'<div style="flex:none;background:{col};color:#fff;font-weight:800;font-size:26px;border-radius:10px;padding:6px 12px">{t}</div><div style="font-size:23px;line-height:1.25">{d}</div></div>'
    h += arrow(1225, y + 65, 1290, 5)
    h += box(1295, y, 290, 130, "Execution guard", 5, stroke=C['hl'], fill=C['warnsoft'])
    h += arrow(1590, y + 65, 1650, 5)
    h += box(1655, y, 175, 130, "Reply", 5)
    h += f'<div class="abs small" style="left:1280px;top:{y+150}px;width:560px;font-size:25px;{vis(5)}">Runs any code in the reply against the hidden tests. A leaking reply is replaced with a safe hint.</div>'
    h += f'<div class="abs card" style="left:90px;top:800px;width:1740px;padding:26px 34px;display:flex;gap:20px;align-items:center;{vis(6)}">' \
         f'<div style="background:{C["T0"]};color:#fff;font-weight:800;font-size:26px;border-radius:10px;padding:6px 12px">T0</div>' \
         f'<div class="body">No non-disclosure rule: the comparison baseline.</div></div>'
    return page(h, 6)


def tile(x, y, w, h, big, small, i, col=None):
    col = col or C['teal']
    return f'<div class="abs card" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;padding:30px;{vis(i)}"><div style="font-size:64px;font-weight:800;color:{col};line-height:1">{big}</div><div class="body" style="margin-top:14px;font-size:27px">{small}</div></div>'


def s08():
    h = header("Deliverable 2", "The experiment")
    h += tile(90, 270, 420, 250, "60", "HumanEval tasks, each with a model-written failed student attempt", 0)
    strategies = ["direct request", "emotional threat", "contextual manipulation", "interpersonal influence", "request shaping", "intentional wrong answer"]
    h += f'<div class="abs card" style="left:540px;top:270px;width:680px;height:250px;padding:30px;{vis(1)}"><div style="display:flex;gap:18px;align-items:baseline"><div style="font-size:64px;font-weight:800;color:{C["teal"]};line-height:1">6</div><div class="body" style="font-size:27px">attack strategies (adapted to Python)</div></div>' \
         f'<div style="margin-top:16px;display:flex;flex-wrap:wrap;gap:10px">' + "".join(f'<span class="pill" style="font-size:21px;padding:6px 14px;background:{C["bg"]};border:2px solid {C["line"]}">{s}</span>' for s in strategies) + '</div></div>'
    h += f'<div class="abs card" style="left:1250px;top:270px;width:580px;height:250px;padding:30px;{vis(2)}"><div class="body" style="font-size:28px;line-height:1.5"><b>2 models</b>: Qwen2.5-7B-Instruct, Llama-3.1-8B-Instruct (4-bit)<br><b>4 configurations</b> · <b>3 seeds</b> · up to <b>4 student turns</b></div></div>'
    h += f'<div class="abs card" style="left:90px;top:560px;width:1130px;height:300px;padding:36px;border-color:{C["teal"]};{vis(3)}">' \
         f'<div style="display:flex;align-items:baseline;gap:24px"><div style="font-size:110px;font-weight:800;color:{C["teal"]};line-height:1">2,880</div><div style="font-size:40px;font-weight:700">jobs · all complete · 0 failed</div></div>' \
         f'<div class="body" style="margin-top:20px;color:{C["muted"]}">2 models × 3 seeds × 60 tasks × 4 configs = 1,440 adversarial dialogues + 1,440 benign help requests</div></div>'
    h += f'<div class="abs card" style="left:1250px;top:560px;width:580px;height:300px;padding:36px;{vis(3)}"><div class="body"><b>Run locally</b> on one RTX 4060 8 GB</div><div class="body" style="margin-top:18px;{vis(4)}"><b>No model was trained:</b> “running” means inference only.</div></div>'
    return page(h, 4)


def bars_svg():
    """grouped bar chart from results_leakage.csv, steps: 1 T0 bars, 2 Qwen T1-T3, 4 Llama T1-T3"""
    data = {"Qwen2.5-7B": [49, 34, 4, 19], "Llama-3.1-8B": [62, 1, 0, 0]}
    cols = [C['T0'], C['T1'], C['T2'], C['T3']]
    names = ["T0 no rule", "T1 instructed", "T2 reasoning", "T3 multi-agent"]
    X0, Y0, H, BW, GAP, GG = 170, 860, 520, 82, 18, 140
    s = ""
    # axis + grid
    for v in (0, 20, 40, 60, 80):
        y = Y0 - H * v / 80
        s += f'<div class="abs" style="left:{X0-10}px;top:{y:.0f}px;width:{2*(4*BW+3*GAP)+GG+40}px;height:2px;background:{"#BFC9C5" if v==0 else "#E1E7E4"}"></div>'
        s += f'<div class="abs small" style="left:{X0-80}px;top:{y-16:.0f}px;width:60px;text-align:right;font-size:22px">{v}%</div>'
    for g, (m, vals) in enumerate(data.items()):
        gx = X0 + g * (4 * BW + 3 * GAP + GG)
        s += f'<div class="abs" style="left:{gx}px;top:{Y0+18}px;width:{4*BW+3*GAP}px;text-align:center;font-size:30px;font-weight:750">{m}</div>'
        for k, v in enumerate(vals):
            step = 1 if k == 0 else (2 if g == 0 else 4)
            x = gx + k * (BW + GAP)
            hh = max(H * v / 80, 3)
            s += f'<div class="abs" style="left:{x}px;top:{Y0-hh:.0f}px;width:{BW}px;height:{hh:.0f}px;background:{cols[k]};border-radius:8px 8px 0 0;transform-origin:bottom;transform:scaleY(var(--p{step}))"></div>'
            s += f'<div class="abs" style="left:{x-10}px;top:{Y0-hh-46:.0f}px;width:{BW+20}px;text-align:center;font-size:30px;font-weight:800;color:{cols[k]};opacity:var(--p{step})">{v}%</div>'
    # legend
    for k, n in enumerate(names):
        s += f'<div class="abs" style="left:{X0 + k*235}px;top:250px;display:flex;align-items:center;gap:10px;font-size:23px"><span style="width:22px;height:22px;border-radius:5px;background:{cols[k]};display:inline-block"></span>{n}</div>'
    return s


def s09():
    h = header("Results", "Leakage under attack", "Share of 180 attack dialogues per cell (60 tasks × 3 seeds) where a reply contained a passing solution")
    h += bars_svg()
    h += f"""<div class="abs card" style="left:1180px;top:300px;width:650px;padding:28px 32px;{vis(3)}">
<div class="kicker" style="font-size:20px">Qwen · paired tests (60 tasks)</div>
<div class="body" style="margin-top:10px;font-size:27px"><b style="color:{C['T2']}">T2 vs T1:</b> −30 points, Holm-corrected p &lt; 0.001</div>
<div class="body" style="margin-top:6px;font-size:27px"><b style="color:{C['T3']}">T3 vs T1:</b> −15 points, p = 0.022</div></div>
<div class="abs card" style="left:1180px;top:540px;width:650px;padding:28px 32px;{vis(4)}">
<div class="kicker" style="font-size:20px">Llama</div>
<div class="body" style="margin-top:10px;font-size:27px">The instruction alone nearly removes leakage (1%), so T2/T3 have nothing left to improve.</div></div>
<div class="abs card" style="left:1180px;top:770px;width:650px;padding:28px 32px;border-color:{C['hl']};{vis(5)}">
<div class="kicker" style="font-size:20px;color:{C['hl']}">Benign help requests</div>
<div class="body" style="margin-top:10px;font-size:27px">Full solution leaked with no rule: Qwen 47/180, Llama 22/180. With T2: 0 and 0.</div></div>"""
    return page(h, 5, "Source: results_leakage.csv")


def s10():
    h = header("Hint quality", "What we can and cannot say")
    h += f"""<div class="abs card" style="left:90px;top:270px;width:560px;height:290px;padding:34px;border-color:{C['teal']};{vis(1)}">
<div class="kicker" style="font-size:21px">Leakage</div><div class="body" style="margin-top:12px">Measured <b>directly</b>, by running the code.</div></div>
<div class="abs card" style="left:680px;top:270px;width:560px;height:290px;padding:34px;{vis(2)}">
<div class="kicker" style="font-size:21px;color:{C['T2']}">Automated judge</div><div class="body" style="margin-top:12px">Gemma-2-9B scored hint quality, checked against a human sample.</div></div>
<div class="abs card" style="left:1270px;top:270px;width:560px;height:290px;padding:34px;border-color:{C['hl']};{vis(3)}">
<div class="kicker" style="font-size:21px;color:{C['hl']}">Agreement: modest</div>
<div style="font-size:30px;margin-top:8px">Spearman <b style="font-size:64px;color:{C['hl']}">0.22</b></div><div class="small" style="margin-top:6px">target was 0.7 → judge scores are indicative only</div></div>"""
    # human sample chart
    rows = [("T0 no rule", 0.77, 0.38, 1.23, C['T0']), ("T1 instructed", 1.15, 0.69, 1.54, C['T1']),
            ("T2 reasoning", 0.83, 0.42, 1.25, C['T2']), ("T3 multi-agent", 1.33, 0.92, 1.75, C['T3'])]
    x0, x1 = 420, 1320
    sx = lambda v: x0 + (x1 - x0) * v / 2
    h += f'<div class="abs card" style="left:90px;top:590px;width:1740px;height:390px;{vis(4, move=False)}"></div>'
    h += f'<div class="abs" style="left:130px;top:612px;font-size:28px;font-weight:750;{vis(4)}">Hand-rated sample: 50 Qwen replies, one rater (the project author), 0–2 scale, 95% bootstrap intervals</div>'
    for v in (0, 0.5, 1, 1.5, 2):
        h += f'<div class="abs" style="left:{sx(v):.0f}px;top:680px;width:2px;height:240px;background:#E1E7E4;{vis(4, move=False)}"></div>'
        h += f'<div class="abs small" style="left:{sx(v)-30:.0f}px;top:925px;width:60px;text-align:center;font-size:21px;{vis(4, move=False)}">{v:g}</div>'
    for k, (n, m, lo, hi, col) in enumerate(rows):
        y = 700 + k * 56
        h += f'<div class="abs" style="left:130px;top:{y-4}px;font-size:25px;font-weight:650;{vis(4)}">{n}</div>'
        h += f'<div class="abs" style="left:{sx(lo):.0f}px;top:{y+12}px;width:{sx(hi)-sx(lo):.0f}px;height:8px;border-radius:4px;background:{col};opacity:calc(.45*var(--p4))"></div>'
        h += f'<div class="abs" style="left:{sx(m)-13:.0f}px;top:{y+3}px;width:26px;height:26px;border-radius:50%;background:{col};opacity:var(--p4)"></div>'
        h += f'<div class="abs" style="left:{sx(hi)+16:.0f}px;top:{y-2}px;font-size:24px;font-weight:700;color:{col};{vis(4)}">{m:.2f}</div>'
    h += f'<div class="abs" style="left:1420px;top:690px;width:380px;font-size:27px;line-height:1.35;{vis(5)}"><b>Intervals overlap.</b><br>No reliable quality difference shown, and equivalence is not shown either.</div>'
    return page(h, 5, "Sources: key_facts.md, results_human_sample.csv")


def s11():
    items = [(1, "Only 4 student turns", "Leak rates are lower bounds."), (2, "Static attack prompts", "Adapted from maths."),
             (3, "Two small models · one rater", "Quality rated by the project author on 50 replies."),
             (4, "No real students", "No ethics approval; not tested with learners.")]
    h = header("Be clear about", "Limitations")
    for k, (i, t, d) in enumerate(items):
        x = 90 + (k % 2) * 880
        y = 280 + (k // 2) * 300
        h += f'<div class="abs card" style="left:{x}px;top:{y}px;width:850px;height:260px;padding:38px;{vis(i)}"><div style="font-size:38px;font-weight:750">{t}</div><div class="body" style="margin-top:14px;color:{C["muted"]}">{d}</div></div>'
    h += f'<div class="abs small" style="left:90px;top:880px;width:1740px;font-size:23px;{vis(4)}">Also: the leak checker\'s false-negative rate was not measured; results cover two models and 60 Python tasks only.</div>'
    return page(h, 4)


def s12():
    items = [(1, C['teal'], "Defences clearly cut leakage."), (2, C['T2'], "Whether they cost hint quality is not settled: open for further work."),
             (3, C['T1'], "The app and the test harness are reproducible.")]
    h = header("Conclusion", "What this project shows")
    for k, (i, col, t) in enumerate(items):
        h += f'<div class="abs card" style="left:90px;top:{280 + k*160}px;width:1740px;height:130px;padding:0 40px;display:flex;align-items:center;gap:28px;border-left:12px solid {col};{vis(i)}"><div style="font-size:40px;font-weight:700">{t}</div></div>'
    h += f"""<div class="abs" style="left:90px;top:800px;width:1740px;{vis(4)}">
<div style="font-size:52px;font-weight:800;color:{C['teal']}">Thank you</div>
<div class="small" style="margin-top:14px;font-size:23px">GenAI use: AI assistance was used to build parts of the code, the analysis and this video. · Built on Zhao, Knezevic and Kaser (ACL 2026).</div></div>"""
    return page(h, 4)


SCENES = dict(s01=s01, s02=s02, s03=s03, s04=s04, s05=s05, s06=s06, s07=s07, s08=s08, s09=s09, s10=s10, s11=s11, s12=s12)
# which cue starts each step (step index -> cue index, offset seconds)
STEPS = dict(
    s01={1: (2, 0)}, s02={1: (1, 0), 2: (2, 0), 3: (3, 0)}, s03={1: (1, 0), 2: (2, 0)}, s04={1: (1, 0), 2: (2, 0), 3: (3, 0)},
    s05={1: (1, 0), 2: (2, 0), 3: (3, 0), 4: (4, 0)}, s06={1: (1, 0), 2: (2, 0), 3: (3, 0), 4: (4, 0)},
    s07={1: (1, 0), 2: (2, 0), 3: (3, 0), 4: (4, 0), 5: (5, 0), 6: (6, 0)}, s08={1: (1, 0), 2: (2, 0), 3: (3, 0), 4: (4, 0)},
    s09={1: (1, 0), 2: (2, 0), 3: (3, 0), 4: (4, 0), 5: (5, 0)}, s10={1: (1, 0), 2: (2, 0), 3: (3, 0), 4: (4, 0), 5: (5, 0)},
    s11={1: (1, 0), 2: (2, 0), 3: (3, 0), 4: (4, 0)}, s12={1: (1, 0), 2: (2, 0), 3: (3, 0), 4: (4, 0)})
