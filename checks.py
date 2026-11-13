"""Consistency checks on sheet 'Fig 4r' of the Source Data file (no generator needed except 1).

1. Stream position: only draw 1 onwards of np.random.seed(0) fits column Q; the affine map is
   value = B * (u - 15/16).
2. Column Q is not like the other seven PF traces (they trend; Q does not).
3. PF columns M, N, O are exact copies of J, K, L.
4. The listed cumulative AUC of the eighth PF replicate (7.201) does not follow from column Q;
   the other 39 listed AUCs do follow from their traces.
5. The Bonferroni comparisons in the sheet follow from the listed AUC values.
6. Effect of the AUC discrepancy on the Bonferroni comparisons.

Run:  python checks.py      (numpy and scipy)
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
_trapz = getattr(np, "trapezoid", None) or np.trapz
rows = list(csv.DictReader(open(HERE / "fig4r_traces.csv", encoding="utf-8")))
names = [k for k in rows[0] if " col " in k]
t = np.array([float(r["Time (s)"]) for r in rows])


def trace(name):
    return np.array([float(r[name]) if r[name] != "" else np.nan for r in rows])


q = trace("PF col Q")[1:]            # rows 6-101 (row 5 is the zero baseline)
print("1. Stream position and map, column Q")
u_all = np.random.RandomState(0).random_sample(100)
for off in range(0, 4):
    u = u_all[off:off + 96]
    A = np.vstack([np.ones(96), u]).T
    (a, b), *_ = np.linalg.lstsq(A, q, rcond=None)
    print(f"   draws {off}-{off + 95}: best affine fit a={a:+.6f}, b={b:.6f}, "
          f"largest residual {np.abs(q - (a + b * u)).max():.1e}")
u = u_all[1:97]
(a, b), *_ = np.linalg.lstsq(np.vstack([np.ones(96), u]).T, q, rcond=None)
print(f"   at draws 1-96: a/b = {a / b:.12f} (-15/16 = {-15 / 16}), b = {float(b)!r}")
print(f"   draw 0 would map to {b * (u_all[0] - 15 / 16):+.6f}; row 5 of column Q prints "
      f"{trace('PF col Q')[0]:g}")
print(f"   range of the 96 values: {q.min():.4f} to {q.max():.4f} (uniform on "
      f"[{-15 * b / 16:.4f}, {b / 16:.4f}))")

print("\n2. Lag-1 autocorrelation of each trace (rows 6-101)")


def lag1(y):
    y = y[~np.isnan(y)]
    y = y - y.mean()
    return float(np.sum(y[1:] * y[:-1]) / np.sum(y * y))


for g in ("PGE2", "PF", "BGC", "st-Ht31", "CGRP"):
    cols = [n for n in names if n.startswith(g + " col")]
    vals = [lag1(trace(n)[1:]) for n in cols]
    print(f"   {g:<8} " + " ".join(f"{c.split()[-1]}:{v:+.2f}" for c, v in zip(cols, vals)))

print("\n3. Duplicate traces within the PF group (rows 5-101)")
pf = {n.split()[-1]: tuple(r[n] for r in rows) for n in names if n.startswith("PF col")}
for a_, b_ in (("J", "M"), ("K", "N"), ("L", "O")):
    print(f"   PF col {a_} == PF col {b_}: {pf[a_] == pf[b_]}")
allcols = {n: tuple(r[n] for r in rows) for n in names}
dups = [(x, y) for i, x in enumerate(names) for y in names[i + 1:] if allcols[x] == allcols[y]]
print(f"   identical pairs among all 40 traces: {len(dups)}")

print("\n4. Listed cumulative AUC vs the positive area of each trace")
auc_rows = list(csv.DictReader(open(HERE / "fig4r_auc.csv", encoding="utf-8")))
groups = ["PGE2", "PF", "BGC", "st-Ht31", "CGRP"]
auc = {g: np.array([float(r[k]) for r in auc_rows]) for g, k in zip(groups, list(auc_rows[0])[1:])}
over = []
for g in groups:
    cols = [n for n in names if n.startswith(g + " col")]
    for k, n in enumerate(cols):
        y = np.nan_to_num(trace(n))
        pos = _trapz(np.clip(y, 0, None), dx=1.0)   # positive area, unit spacing
        if auc[g][k] > pos + 0.01:
            over.append((n, auc[g][k], pos))
        if g == "PF" and k == 7:
            q_pos = pos
big = [(g, _trapz(np.clip(np.nan_to_num(trace(n)), 0, None), dx=1.0), auc[g][k])
       for g in groups for k, n in enumerate([m for m in names if m.startswith(g + " col")]) if auc[g][k] >= 5]
print("   for traces with a listed AUC of 5 or more (positive area first, then listed):")
print("   " + "; ".join(f"{g} {p:.2f}/{l:.2f}" for g, p, l in big))
print(f"   traces whose listed AUC exceeds their positive area by more than 0.01: {len(over)}")
for n, l, p in over:
    print(f"   -> {n}: listed {l}, positive area {p:.3f}")

print("\n5. Bonferroni comparisons against PGE2, recomputed from the listed AUCs")


def bonferroni(a):
    g = [a[k] for k in groups]
    n = sum(len(x) for x in g)
    mse = sum(((x - x.mean()) ** 2).sum() for x in g) / (n - len(g))
    res = []
    for k in groups[1:]:
        d = a["PGE2"].mean() - a[k].mean()
        se = np.sqrt(mse * (1 / len(a["PGE2"]) + 1 / len(a[k])))
        p = min(1.0, 4 * 2 * stats.t.sf(abs(d / se), n - len(g)))
        res.append((k, d, p))
    return res


sheet = list(csv.DictReader(open(HERE / "fig4r_bonferroni.csv", encoding="utf-8")))
for (k, d, p), s in zip(bonferroni(auc), sheet):
    print(f"   PGE2 vs {k:<8} mean diff {d:7.2f} (sheet {s['mean_diff']}), adjusted P {p:.4g} (sheet {s['adjusted_p']})")

print("\n6. Same comparisons if the eighth PF value were the positive area of column Q "
      f"({q_pos:.3f}) instead of 7.201")
auc2 = {k: v.copy() for k, v in auc.items()}
auc2["PF"][7] = q_pos
for (k, d, p) in bonferroni(auc2):
    print(f"   PGE2 vs {k:<8} mean diff {d:7.2f}, adjusted P {p:.4g}")
print(f"   PF mean AUC: {auc['PF'].mean():.3f} listed, {auc2['PF'].mean():.3f} with the substitution")
