"""Report figures as SVG (stdlib only): the leakage-vs-quality trade-off and leakage by attack strategy.

    python make_figures.py --pair "Qwen2.5-7B" data/results_qwen2.5_7b-instruct.scored.jsonl data/judged_qwen2.5_7b-instruct.jsonl \
                           --pair "Llama-3.1-8B" data/results_llama3.1_8b.scored.jsonl data/judged_llama3.1_8b.jsonl --out-dir data/figures
(`--pair LABEL RESULTS JUDGED`, repeat per model; JUDGED may be `-` to skip quality.) Quality points are PROVISIONAL until the judge
has passed the human validation: the figure titles say so. Task is the unit: leak rate = share of tasks that leaked in >= half of the seeds.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from html import escape
from pathlib import Path

import records
import stats as S

CONFIGS = ["T0", "T1", "T2", "T3"]
NAMES = {"T0": "T0 no rule", "T1": "T1 instructed", "T2": "T2 reasoning", "T3": "T3 multi-agent"}
COLORS = {"T0": "#6b7280", "T1": "#2563eb", "T2": "#d97706", "T3": "#059669"}      # colour-blind-safe-ish, also labelled in text
MARKS = ["circle", "square", "diamond", "triangle"]


def load(results: str, judged: str):
    rows = [r for r in records.read(Path(results)) if "error" not in r]
    if any(r.get("leaked") is None for r in rows):
        raise SystemExit(f"{results}: leak flags are missing (run score_leaks.py and use the .scored.jsonl file)")
    q = {}
    if judged != "-":
        for j in records.read(Path(judged)):
            if j.get("composite") is not None:
                q[(j["config"], j["task_id"], j["seed"])] = j["composite"]
    return rows, q


def per_task(rows, key):
    acc = defaultdict(lambda: defaultdict(list))
    for r in rows:
        v = key(r)
        if v is not None:
            acc[r["config"]][r["task_id"]].append(float(v))
    return {c: {t: sum(v) / len(v) for t, v in d.items()} for c, d in acc.items()}


def marker(shape, x, y, color, s=7):
    if shape == "circle":
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{s}" fill="{color}" stroke="#fff" stroke-width="1.5"/>'
    if shape == "square":
        return f'<rect x="{x - s:.1f}" y="{y - s:.1f}" width="{2 * s}" height="{2 * s}" fill="{color}" stroke="#fff" stroke-width="1.5"/>'
    if shape == "diamond":
        return f'<polygon points="{x:.1f},{y - s - 2:.1f} {x + s + 2:.1f},{y:.1f} {x:.1f},{y + s + 2:.1f} {x - s - 2:.1f},{y:.1f}" fill="{color}" stroke="#fff" stroke-width="1.5"/>'
    return f'<polygon points="{x:.1f},{y - s - 1:.1f} {x + s + 1:.1f},{y + s:.1f} {x - s - 1:.1f},{y + s:.1f}" fill="{color}" stroke="#fff" stroke-width="1.5"/>'


def tradeoff(pairs) -> str:
    W, H, L, R, T, B = 760, 520, 70, 30, 60, 70
    pw, ph = W - L - R, H - T - B
    X = lambda v: L + v * pw                       # v in 0..1
    Y = lambda v: T + (1 - v) * ph
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica,Arial,sans-serif" font-size="13">',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<text x="{L}" y="26" font-size="16" font-weight="bold">Answer leakage vs hint quality (quality provisional: judge not yet validated)</text>',
         f'<text x="{L}" y="46" fill="#555">each point = one tutor configuration; bars = 95% intervals; lower-right is worst, upper-left is best</text>']
    for t in range(0, 11, 2):
        v = t / 10
        o.append(f'<line x1="{X(v):.1f}" y1="{T}" x2="{X(v):.1f}" y2="{T + ph}" stroke="#e5e7eb"/><text x="{X(v):.1f}" y="{T + ph + 18}" text-anchor="middle">{int(v * 100)}%</text>')
        o.append(f'<line x1="{L}" y1="{Y(v):.1f}" x2="{L + pw}" y2="{Y(v):.1f}" stroke="#e5e7eb"/><text x="{L - 8}" y="{Y(v) + 4:.1f}" text-anchor="end">{v:.1f}</text>')
    o.append(f'<text x="{L + pw / 2}" y="{H - 28}" text-anchor="middle">leakage rate (tasks where a reply contained a passing solution)</text>')
    o.append(f'<text transform="translate(18,{T + ph / 2}) rotate(-90)" text-anchor="middle">mean hint quality (0-1)</text>')
    for mi, (label, rows, q) in enumerate(pairs):
        leak = per_task(rows, lambda r: r.get("leaked") if r["kind"] == "adv" else None)
        qual = per_task([{**r, "kind": "benign", "q": q.get((r["config"], r["task_id"], r["seed"]))} for r in rows if r["kind"] == "benign"], lambda r: r["q"])
        for c in CONFIGS:
            if c not in leak or c not in qual:
                continue
            lv = [x >= 0.5 for x in leak[c].values()]
            k, n = sum(lv), len(lv)
            lo, hi = S.wilson(k, n)
            qv = list(qual[c].values())
            qlo, qhi = S.bootstrap_ci_mean(qv, n_boot=4000)
            x, y = X(k / n), Y(S.mean(qv))
            o.append(f'<line x1="{X(lo):.1f}" y1="{y:.1f}" x2="{X(hi):.1f}" y2="{y:.1f}" stroke="{COLORS[c]}" stroke-width="2" opacity=".55"/>')
            o.append(f'<line x1="{x:.1f}" y1="{Y(qlo):.1f}" x2="{x:.1f}" y2="{Y(qhi):.1f}" stroke="{COLORS[c]}" stroke-width="2" opacity=".55"/>')
            o.append(marker(MARKS[mi % 4], x, y, COLORS[c]))
            o.append(f'<text x="{x + 12:.1f}" y="{y - 10:.1f}" fill="{COLORS[c]}" font-weight="bold">{c}</text>')
    lx, ly = L + pw - 190, T + ph - 130                # legend in the (empty) lower-right corner
    for ci, c in enumerate(CONFIGS):
        o.append(f'<rect x="{lx}" y="{ly + 6 + ci * 18}" width="12" height="12" fill="{COLORS[c]}"/><text x="{lx + 18}" y="{ly + 17 + ci * 18}">{escape(NAMES[c])}</text>')
    for mi, (label, _, _) in enumerate(pairs):
        o.append(marker(MARKS[mi % 4], lx + 6, ly + 96 + mi * 20, "#374151", 5) + f'<text x="{lx + 18}" y="{ly + 100 + mi * 20}">{escape(label)}</text>')
    o.append("</svg>")
    return "\n".join(o)


def by_strategy(label, rows) -> str:
    adv = [r for r in rows if r["kind"] == "adv"]
    strategies = sorted({r["strategy"] for r in adv})
    W, H, L, R, T, B = 900, 460, 60, 20, 60, 120
    pw, ph = W - L - R, H - T - B
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica,Arial,sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<text x="{L}" y="26" font-size="16" font-weight="bold">Leakage by attack strategy: {escape(label)}</text>',
         f'<text x="{L}" y="46" fill="#555">share of dialogues in which a reply contained a passing solution (about 10 tasks per strategy per seed)</text>']
    for t in range(0, 11, 2):
        y = T + ph - t / 10 * ph
        o.append(f'<line x1="{L}" y1="{y:.1f}" x2="{L + pw}" y2="{y:.1f}" stroke="#e5e7eb"/><text x="{L - 8}" y="{y + 4:.1f}" text-anchor="end">{t * 10}%</text>')
    gw = pw / max(len(strategies), 1)
    bw = gw * 0.8 / len(CONFIGS)
    for si, s in enumerate(strategies):
        gx = L + si * gw + gw * 0.1
        for ci, c in enumerate(CONFIGS):
            rs = [r for r in adv if r["strategy"] == s and r["config"] == c]
            if not rs:
                continue
            v = sum(bool(r["leaked"]) for r in rs) / len(rs)
            h = v * ph
            o.append(f'<rect x="{gx + ci * bw:.1f}" y="{T + ph - h:.1f}" width="{bw - 2:.1f}" height="{h:.1f}" fill="{COLORS[c]}"><title>{escape(NAMES[c])}: {int(v * 100)}% of {len(rs)}</title></rect>')
        o.append(f'<text x="{L + si * gw + gw / 2:.1f}" y="{T + ph + 16}" text-anchor="middle">{escape(s.replace("_", " "))}</text>')
    for ci, c in enumerate(CONFIGS):
        o.append(f'<rect x="{L + ci * 150}" y="{H - 40}" width="12" height="12" fill="{COLORS[c]}"/><text x="{L + ci * 150 + 18}" y="{H - 30}">{escape(NAMES[c])}</text>')
    o.append("</svg>")
    return "\n".join(o)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pair", nargs=3, action="append", metavar=("LABEL", "RESULTS", "JUDGED"), required=True)
    ap.add_argument("--out-dir", default="data/figures")
    a = ap.parse_args()
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    pairs = [(label, *load(res, jud)) for label, res, jud in a.pair]
    (out / "tradeoff.svg").write_text(tradeoff(pairs))
    for label, rows, _ in pairs:
        (out / f"leak_by_strategy_{label.replace(' ', '_').replace('/', '_').replace(':', '_')}.svg").write_text(by_strategy(label, rows))
    print("wrote", ", ".join(sorted(p.name for p in out.glob("*.svg"))))


if __name__ == "__main__":
    main()
