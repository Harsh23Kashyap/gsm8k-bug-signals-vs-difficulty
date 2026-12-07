"""Item-validity signals for a binary LLM-by-item response matrix.

Reimplements the statistical path of Truong et al., "Fantastic Bugs and Where to Find
Them in AI Benchmarks" (arXiv 2511.16842v1; code https://github.com/sangttruong/fantastic-bugs
at cf7f9a8, MIT). Lower scores mean more suspicious, as in the paper.
"""
import hashlib
import pickle

import numpy as np
import pandas as pd
from scipy import stats

SIGNALS = ["tetrachoric", "scalability_zij", "item_total_corr"]
BASELINES = ["prediction_variance", "fleiss_kappa"]
SPLIT_SALT = "fb-gsm-split-v1"
ALLOWED_PICKLE_MODULES = ("numpy", "pandas")


class _AllowListUnpickler(pickle.Unpickler):
    """Unpickler that resolves only numpy and pandas classes and builtins.slice."""

    def find_class(self, module, name):
        if module.split(".")[0] in ALLOWED_PICKLE_MODULES or (module, name) == ("builtins", "slice"):
            return super().find_class(module, name)
        raise pickle.UnpicklingError(f"pickle imports {module}.{name}, outside the allowed modules")


def safe_load_pickle(path):
    with open(path, "rb") as f:
        return _AllowListUnpickler(f).load()


def load_matrix(path):
    df = safe_load_pickle(path)
    X = df.values.astype(float)
    keep_rows = ~np.isnan(X).any(axis=1)
    df = df.iloc[keep_rows]
    X = df.values.astype(float)
    keep_cols = np.var(X, axis=0) != 0
    return df.iloc[:, keep_cols]


def tetrachoric_mean(X):
    """Mean over all items (diagonal included) of cos(pi / (1 + sqrt(AD / BC))), the pyrelimri 2.2.3 estimator.

    Pairs with B == 0 or C == 0 are NaN and skipped by the mean; identical columns give 1.0.
    """
    X = X.astype(float)
    n = X.shape[0]
    D = X.T @ X
    B = (1 - X).T @ X
    C = X.T @ (1 - X)
    A = n - D - B - C
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.cos(np.pi / (1 + np.sqrt(A * D / B / C)))
    r[(B == 0) | (C == 0)] = np.nan
    identical = (B == 0) & (C == 0)
    r[identical] = 1.0
    return np.nanmean(r, axis=1)


def scalability(X):
    """Mokken Z coefficients: the code's column mean of Zij, and the item-level Zi the paper defines."""
    X = X.astype(float)
    n, m = X.shape
    S = np.cov(X, rowvar=False)
    var = np.var(X, axis=0, ddof=1)
    Sij = np.outer(var, var)
    Zij = np.divide(S * np.sqrt(n - 1), np.sqrt(Sij), out=np.zeros_like(S), where=Sij != 0)
    np.fill_diagonal(Zij, 0)
    S_off, Sij_off = S.copy(), Sij.copy()
    np.fill_diagonal(S_off, 0)
    np.fill_diagonal(Sij_off, 0)
    den = np.sqrt(Sij_off.sum(axis=1))
    Zi = np.divide(S_off.sum(axis=1) * np.sqrt(n - 1), den, out=np.zeros(m), where=den != 0)
    return Zij.mean(axis=0), Zi


def item_total_corr(X):
    total = X.sum(axis=1)
    Xc = X - X.mean(axis=0)
    Tc = total - total.mean()
    return (Xc * Tc[:, None]).sum(axis=0) / np.sqrt((Xc ** 2).sum(axis=0) * (Tc ** 2).sum())


def fleiss_kappa(X):
    """One value for the whole matrix (items as subjects, LLMs as raters), as statsmodels computes it."""
    n = X.shape[0]
    ones = X.sum(axis=0)
    table = np.stack([n - ones, ones], axis=1)
    p_cat = table.sum(axis=0) / table.sum()
    p_item = ((table ** 2).sum(axis=1) - n) / (n * (n - 1))
    p_bar, p_e = p_item.mean(), (p_cat ** 2).sum()
    return (p_bar - p_e) / (1 - p_e)


def gaussian_rank(values):
    ranks = pd.Series(values).rank(method="first").to_numpy()
    return stats.norm.ppf(ranks / (len(values) + 1))


def compute_scores(df):
    """Label-free scores for every item. Labels are never read here."""
    X = df.values.astype(float)
    zij_mean, zi = scalability(X)
    out = pd.DataFrame({
        "item_id": [item_id(t) for t in df.columns.get_level_values("input.text")],
        "tetrachoric": tetrachoric_mean(X),
        "scalability_zij": zij_mean,
        "scalability_zi": zi,
        "item_total_corr": item_total_corr(X),
        "prediction_variance": np.var(X, axis=0),
        "fleiss_kappa": fleiss_kappa(X),
        "proportion_correct": X.mean(axis=0),
    })
    out["gr_mean"] = np.mean([gaussian_rank(out[m].to_numpy()) for m in SIGNALS], axis=0)
    return out


def item_id(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def split_of(iid):
    """Development slice is about 1 in 5 items, fixed by a salted hash of the question text id."""
    h = int(hashlib.sha256(f"{SPLIT_SALT}:{iid}".encode()).hexdigest()[:8], 16)
    return "dev" if h % 5 == 0 else "eval"


def order_ascending(scores):
    """Stable ascending order, so tied scores (the constant Fleiss' kappa) keep file order."""
    return np.argsort(np.asarray(scores), kind="mergesort")


def sensitivity_at(scores, invalid, fractions):
    invalid = np.asarray(invalid, dtype=bool)
    hits = np.cumsum(invalid[order_ascending(scores)])
    n, r = len(invalid), invalid.sum()
    return {f: float(hits[max(int(round(f * n)), 1) - 1] / r) for f in fractions}


def precision_at(scores, invalid, k):
    invalid = np.asarray(invalid, dtype=bool)
    return float(invalid[order_ascending(scores)[:k]].mean())


def auroc_low(scores, invalid):
    """Probability that a random invalid item scores lower than a random valid item (ties count half)."""
    invalid = np.asarray(invalid, dtype=bool)
    ranks = stats.rankdata(-np.asarray(scores))
    n1, n0 = invalid.sum(), (~invalid).sum()
    return float((ranks[invalid].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def paired_bootstrap(a, b, invalid, n_boot=2000, seed=0):
    """Stratified bootstrap of AUROC(a) - AUROC(b) over items: point, standard error, 95% interval."""
    rng = np.random.default_rng(seed)
    invalid = np.asarray(invalid, dtype=bool)
    pos, neg = np.flatnonzero(invalid), np.flatnonzero(~invalid)
    a, b = np.asarray(a), np.asarray(b)
    diffs = np.empty(n_boot)
    for i in range(n_boot):
        idx = np.concatenate([rng.choice(pos, len(pos)), rng.choice(neg, len(neg))])
        diffs[i] = auroc_low(a[idx], invalid[idx]) - auroc_low(b[idx], invalid[idx])
    point = auroc_low(a, invalid) - auroc_low(b, invalid)
    return {"point": point, "se": float(diffs.std(ddof=1)),
            "ci95": [float(np.quantile(diffs, 0.025)), float(np.quantile(diffs, 0.975))],
            "ci90": [float(np.quantile(diffs, 0.05)), float(np.quantile(diffs, 0.95))]}


def difficulty_residual(gr_mean, proportion_correct, n_takers, degree=3):
    """GRM minus a label-free polynomial fit on logit(proportion correct), fitted over all items."""
    p = np.clip(np.asarray(proportion_correct), 0.5 / n_takers, 1 - 0.5 / n_takers)
    x = np.log(p / (1 - p))
    coef = np.polyfit(x, gr_mean, degree)
    return np.asarray(gr_mean) - np.polyval(coef, x)
