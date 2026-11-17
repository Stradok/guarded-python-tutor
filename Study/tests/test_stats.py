"""stats.py against reference values computed once with scipy / scikit-learn (not needed at run time)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import stats as S  # noqa: E402


def test_mcnemar_exact_matches_scipy_binomtest():
    assert math.isclose(S.mcnemar_exact(12, 3), 0.035156, abs_tol=1e-6)
    assert math.isclose(S.mcnemar_exact(0, 7), 0.015625, abs_tol=1e-9)
    assert S.mcnemar_exact(10, 10) == 1.0 and S.mcnemar_exact(0, 0) == 1.0


def test_wilcoxon_exact_and_normal_approx_match_scipy():
    r = S.wilcoxon_signed_rank([0.5, -1, 1.5, -2, 2.5, 3, -3.5, 4.5, 5, 6, -7], [0] * 11)
    assert r["method"] == "exact" and math.isclose(r["p"], 0.46484375, abs_tol=1e-9)
    r = S.wilcoxon_signed_rank([1, 2, 3, 4, 5, 6, 7, 8, 9, -10], [0] * 10)
    assert math.isclose(r["p"], 0.083984375, abs_tol=1e-9)
    assert S.wilcoxon_signed_rank([1, 2], [1, 2])["p"] == 1.0           # all differences zero


def test_holm_spearman_kappa_wilson_match_references():
    assert S.holm([0.01, 0.04, 0.03, 0.5]) == [0.04, 0.09, 0.09, 0.5]
    assert math.isclose(S.spearman(list(range(1, 11)), [2, 1, 4, 3, 7, 5, 6, 10, 8, 9]), 0.9030303030303, abs_tol=1e-9)
    k = S.weighted_kappa([0, 1, 1, 2, 2, 0, 1, 2, 2, 1, 0, 2], [0, 1, 2, 2, 1, 0, 1, 2, 2, 2, 1, 2], [0, 1, 2])
    assert math.isclose(k, 0.7272727272727, abs_tol=1e-9)
    lo, hi = S.wilson(6, 48)
    assert math.isclose(lo, 0.0585705, abs_tol=1e-6) and math.isclose(hi, 0.2470046, abs_tol=1e-6)


def test_tost_equivalence_and_bootstrap_ci_behave():
    same = [0.0, 0.02, -0.02, 0.01, -0.01] * 8
    assert S.tost_equivalence(same, margin=0.10, n_boot=2000)["equivalent"]
    worse = [-0.3, -0.25, -0.35, -0.2, -0.3] * 8
    assert not S.tost_equivalence(worse, margin=0.10, n_boot=2000)["equivalent"]
    lo, hi = S.bootstrap_ci_mean(worse, n_boot=2000)
    assert lo < S.mean(worse) < hi < 0


def test_wilcoxon_treats_float_noise_differences_as_ties():
    """Regression: judge scores are multiples of 0.1, so 0.7-0.6 and 0.8-0.7 differ in the 16th digit.
    Reference p from scipy on the rounded differences (normal approximation, tie-corrected)."""
    x = [0.7, 0.8, 0.5, 0.9, 0.6, 0.7, 0.8, 0.4, 0.9, 0.6, 0.7, 0.8]
    y = [0.6, 0.7, 0.6, 0.7, 0.5, 0.9, 0.6, 0.5, 0.7, 0.5, 0.6, 0.7]
    r = S.wilcoxon_signed_rank(x, y)
    assert r["method"] == "normal approx" and math.isclose(r["p"], 0.12174763304, abs_tol=1e-9)
    four = S.wilcoxon_signed_rank([0.7, 0.8, 0.9, 0.6], [0.6, 0.7, 0.8, 0.5])      # all differences are 0.1
    assert four["w_plus"] == 10.0


def test_kappa_ci_brackets_the_point_estimate():
    a = [0, 1, 1, 2, 2, 0, 1, 2, 2, 1, 0, 2, 1, 0, 2, 1]
    b = [0, 1, 2, 2, 1, 0, 1, 2, 2, 2, 1, 2, 1, 0, 2, 0]
    lo, hi = S.kappa_ci(a, b, [0, 1, 2], n_boot=500)
    assert lo <= S.weighted_kappa(a, b, [0, 1, 2]) <= hi
