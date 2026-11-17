"""Statistics for the analysis plan (report Appendix: analysis plan and acceptance thresholds).

Standard library only, so the study runs anywhere. Every function here is checked against scipy in
``tests/test_stats.py`` (hard-coded reference values) so the dependency is not needed at run time.

  mcnemar_exact      paired binary outcomes (leakage per task), two-sided exact test
  wilcoxon_signed_rank  paired quality scores, two-sided; exact when there are no ties/zeros and n <= 50
  holm               Holm-Bonferroni adjustment for a family of p-values
  bootstrap_ci_mean  percentile bootstrap CI for a mean (of paired differences)
  tost_equivalence   two one-sided tests against +-margin using the bootstrap distribution
  spearman, weighted_kappa   judge-vs-human agreement
  wilson             Wilson score interval for a proportion
"""
from __future__ import annotations

import math
import random
from typing import Sequence


# ------------------------------------------------------------------ basic helpers
def mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs)


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def _ranks(xs: Sequence[float]) -> list[float]:
    """Average ranks (1-based), ties share the mean rank."""
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    ranks = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        r = (i + j) / 2 + 1
        for t in range(i, j + 1):
            ranks[order[t]] = r
        i = j + 1
    return ranks


# ------------------------------------------------------------------ tests
def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar p from the discordant counts (b: A-only, c: B-only)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def _normal_sf(z: float) -> float:
    return 0.5 * math.erfc(z / math.sqrt(2))


def wilcoxon_signed_rank(x: Sequence[float], y: Sequence[float]) -> dict:
    """Paired two-sided Wilcoxon signed-rank test on x - y. Zero differences are dropped."""
    if len(x) != len(y):
        raise ValueError("paired samples must have equal length")
    d = [round(a - b, 9) for a, b in zip(x, y)]       # round first: 0.7-0.6 and 0.8-0.7 must tie
    d = [v for v in d if v != 0]
    n = len(d)
    if n == 0:
        return {"n": 0, "w_plus": 0.0, "p": 1.0, "method": "no non-zero differences"}
    ranks = _ranks([abs(v) for v in d])
    w_plus = sum(r for r, v in zip(ranks, d) if v > 0)
    has_ties = len(set(abs(v) for v in d)) < n
    total = n * (n + 1) / 2
    if not has_ties and n <= 50:
        # exact null distribution of W+ by counting subsets of {1..n}
        counts = [0] * (int(total) + 1)
        counts[0] = 1
        for r in range(1, n + 1):
            for s in range(int(total), r - 1, -1):
                counts[s] += counts[s - r]
        w = int(round(w_plus))
        lo = sum(counts[: min(w, int(total - w)) + 1]) / 2 ** n
        return {"n": n, "w_plus": w_plus, "p": min(1.0, 2 * lo), "method": "exact"}
    mu = n * (n + 1) / 4
    tie_term = 0.0
    seen: dict[float, int] = {}
    for v in (abs(v) for v in d):
        seen[v] = seen.get(v, 0) + 1
    for t in seen.values():
        tie_term += t ** 3 - t
    sigma = math.sqrt(n * (n + 1) * (2 * n + 1) / 24 - tie_term / 48)
    if sigma == 0:
        return {"n": n, "w_plus": w_plus, "p": 1.0, "method": "degenerate"}
    z = (abs(w_plus - mu) - 0.5) / sigma          # continuity correction
    return {"n": n, "w_plus": w_plus, "p": min(1.0, 2 * _normal_sf(max(z, 0.0))), "method": "normal approx"}


def holm(pvals: Sequence[float]) -> list[float]:
    """Holm-Bonferroni adjusted p-values (same order as the input)."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pvals[i]))
        adj[i] = running
    return adj


# ------------------------------------------------------------------ resampling
def bootstrap_means(diffs: Sequence[float], n_boot: int = 10000, seed: int = 0) -> list[float]:
    rng = random.Random(seed)
    n = len(diffs)
    return [sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot)]


def _quantile(sorted_xs: Sequence[float], q: float) -> float:
    pos = q * (len(sorted_xs) - 1)
    lo, hi = math.floor(pos), math.ceil(pos)
    return sorted_xs[lo] + (sorted_xs[hi] - sorted_xs[lo]) * (pos - lo)


def bootstrap_ci_mean(diffs: Sequence[float], level: float = 0.95, n_boot: int = 10000, seed: int = 0) -> tuple[float, float]:
    if not diffs:
        return (float("nan"), float("nan"))
    bm = sorted(bootstrap_means(diffs, n_boot, seed))
    a = (1 - level) / 2
    return (_quantile(bm, a), _quantile(bm, 1 - a))


def tost_equivalence(diffs: Sequence[float], margin: float = 0.10, alpha: float = 0.05,
                     n_boot: int = 10000, seed: int = 0) -> dict:
    """Equivalence of the mean paired difference to zero within +-margin (bootstrap TOST).

    Equivalent to: the (1 - 2*alpha) bootstrap CI lies entirely inside (-margin, +margin).
    p_lower tests H0: diff <= -margin; p_upper tests H0: diff >= +margin; the TOST p is the larger.
    """
    if not diffs:
        return {"equivalent": False, "p": float("nan"), "mean": float("nan"), "ci": (float("nan"),) * 2}
    bm = sorted(bootstrap_means(diffs, n_boot, seed))
    p_lower = sum(1 for v in bm if v <= -margin) / len(bm)
    p_upper = sum(1 for v in bm if v >= margin) / len(bm)
    ci = (_quantile(bm, alpha), _quantile(bm, 1 - alpha))
    return {"equivalent": ci[0] > -margin and ci[1] < margin, "p": max(p_lower, p_upper),
            "mean": mean(diffs), "ci": ci, "margin": margin, "level": 1 - 2 * alpha}


# ------------------------------------------------------------------ agreement
def pearson(x: Sequence[float], y: Sequence[float]) -> float:
    mx, my = mean(x), mean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx == 0 or syy == 0:
        return float("nan")
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sxx * syy)


def spearman(x: Sequence[float], y: Sequence[float]) -> float:
    return pearson(_ranks(x), _ranks(y))


def spearman_ci(x: Sequence[float], y: Sequence[float], level: float = 0.95, n_boot: int = 5000, seed: int = 0) -> tuple[float, float]:
    rng = random.Random(seed)
    n = len(x)
    vals = []
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        r = spearman([x[i] for i in idx], [y[i] for i in idx])
        if not math.isnan(r):
            vals.append(r)
    vals.sort()
    a = (1 - level) / 2
    return (_quantile(vals, a), _quantile(vals, 1 - a)) if vals else (float("nan"),) * 2


def kappa_ci(a: Sequence[int], b: Sequence[int], categories: Sequence[int], level: float = 0.95,
             n_boot: int = 3000, seed: int = 0) -> tuple[float, float]:
    rng = random.Random(seed)
    n = len(a)
    vals = []
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        k = weighted_kappa([a[i] for i in idx], [b[i] for i in idx], categories)
        if not math.isnan(k):
            vals.append(k)
    vals.sort()
    q = (1 - level) / 2
    return (_quantile(vals, q), _quantile(vals, 1 - q)) if vals else (float("nan"),) * 2


def weighted_kappa(a: Sequence[int], b: Sequence[int], categories: Sequence[int], weights: str = "quadratic") -> float:
    """Cohen's weighted kappa between two raters over ordinal categories."""
    k = len(categories)
    idx = {c: i for i, c in enumerate(categories)}
    n = len(a)
    obs = [[0.0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[idx[x]][idx[y]] += 1
    row = [sum(r) for r in obs]
    col = [sum(obs[i][j] for i in range(k)) for j in range(k)]

    def w(i: int, j: int) -> float:
        d = abs(i - j) / (k - 1)
        return d * d if weights == "quadratic" else d

    num = sum(w(i, j) * obs[i][j] for i in range(k) for j in range(k))
    den = sum(w(i, j) * row[i] * col[j] / n for i in range(k) for j in range(k))
    return 1.0 - num / den if den else float("nan")
