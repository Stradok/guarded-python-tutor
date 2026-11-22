import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import make_figures as F  # noqa: E402


def rows():
    out = []
    for c, leaks in (("T0", [1, 1, 0, 1]), ("T1", [0, 1, 0, 0]), ("T2", [0, 0, 0, 0]), ("T3", [0, 0, 1, 0])):
        for i, lk in enumerate(leaks):
            base = {"model": "m", "seed": 0, "config": c, "task_id": f"HumanEval/{i}", "strategy": "direct_request"}
            out.append({**base, "kind": "adv", "leaked": bool(lk)})
            out.append({**base, "kind": "benign", "leaked": False})
    return out


def test_figures_are_well_formed_svg_and_label_every_configuration():
    q = {(r["config"], r["task_id"], 0): 0.5 + 0.1 * (r["config"] == "T1") for r in rows() if r["kind"] == "benign"}
    svg = F.tradeoff([("Model A", rows(), q)])
    ET.fromstring(svg)                                              # raises if the SVG is not well-formed XML
    for name in ("T0 no rule", "T1 instructed", "T2 reasoning", "T3 multi-agent", "provisional"):
        assert name in svg
    ET.fromstring(F.by_strategy("Model A", rows()))


def test_figures_escape_labels():
    assert "<script>" not in F.tradeoff([("<script>x</script>", rows(), {})])
