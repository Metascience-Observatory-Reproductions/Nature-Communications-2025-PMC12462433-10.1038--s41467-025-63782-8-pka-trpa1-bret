"""Regenerate column Q of sheet 'Fig 4r' (the eighth PF trace) with NumPy's legacy generator.

The 96 published values in rows 6-101 equal an affine image of the draws of
np.random.seed(0); np.random.rand(97), starting at draw 1 (draw 0 is not printed):

    value = B * (u - 15/16),    B = 0.8803968861808029   (a uniform on [-15B/16, B/16))

B was estimated from the published values (the one free parameter, after a/b = -15/16 is
noted; see checks.py). Reads fig4r_traces.csv, writes compare.csv (published, generated,
diff = published - generated) and exits non-zero unless all 96 values agree to within 1e-14
(the printed precision is 1e-15). NumPy only.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
B = 0.8803968861808029
TOL = 1e-14

np.random.seed(0)
u = np.random.rand(97)           # draw 0 is not printed; draws 1..96 are rows 6..101
generated = B * (u[1:] - 15 / 16)

rows = list(csv.DictReader(open(HERE / "fig4r_traces.csv", encoding="utf-8")))
rows = [r for r in rows if int(r["sheet_row"]) >= 6]
assert len(rows) == 96

out, n_ok, worst = [], 0, 0.0
for r, g in zip(rows, generated):
    pub = float(r["PF col Q"])
    d = pub - float(g)
    worst = max(worst, abs(d))
    n_ok += abs(d) <= TOL
    out.append({"sheet_row": r["sheet_row"], "Time (s)": r["Time (s)"],
                "published": r["PF col Q"], "generated": repr(float(g)),
                "diff": "0" if d == 0 else f"{d:.2e}"})

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print(f"largest |published - generated| = {worst:.2e}")
print(f"{n_ok} of {len(out)} values of sheet 'Fig 4r', column Q (rows 6-101) reproduced.")
sys.exit(0 if n_ok == len(out) else 1)
