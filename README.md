# Reproducing data in "Targeting prostaglandin E2 receptor 2 in Schwann cells inhibits inflammatory pain but not inflammation" with a random number generator

**Summary**

- **96 values** in the paper's Source Data file, sheet `Fig 4r`, column Q (rows 6-101), equal the output of NumPy's legacy generator seeded with 0 (`np.random.seed(0)`), draws 1 to 96, scaled as `0.88039688618 * (u - 15/16)`. The largest difference is 6.7e-16; the cells print 15 decimals.
- Column Q is the eighth of the eight columns under the `PF` header: one of the replicate traces behind Fig. 4r, a luminescence assay of PKA/TRPA1 interaction in cultured human Schwann cells. The paper presents it as measured data and says nothing about simulation.
- Q is the only PF trace that does not trend (lag-1 autocorrelation -0.03; the other seven are 0.58 to 0.89). The cumulative AUC the sheet lists for it (7.201) does not follow from the trace (positive area 0.185); the other 39 listed AUCs are at or below the positive area of their traces.
- Separately, PF columns M, N, O are exact copies of J, K, L, so the PF group has five distinct traces, not eight.
- The sheet's Bonferroni comparisons are recomputed from its AUC values and are unchanged if the 7.201 is replaced.

## Paper

Nassini R., Landini L., Marini M., et al. "Targeting prostaglandin E2 receptor 2 in Schwann cells
inhibits inflammatory pain but not inflammation." *Nature Communications* 2025; 16: 8262,
published 25 September 2025.
[doi:10.1038/s41467-025-63782-8](https://doi.org/10.1038/s41467-025-63782-8) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12462433).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The Source Data file (`41467_2025_63782_MOESM7_ESM.xlsx`) holds one sheet per figure panel. Sheet
`Fig 4r` has a block headed `Typical trace` (cell B2): time in column A (rows 5-101, 3.56 s steps)
and 40 value columns in five groups of eight, headed `PGE2` (B-I), `PF` (J-Q), `BGC` (R-Y),
`st-Ht31` (Z-AG) and `CGRP` (AH-AO). Row 5 is 0 in every column. Further right it lists a
"cumulative AUC" per replicate (AR-AV, rows 5-12) and a Bonferroni table (AY-BD).
`fig4r_traces.csv`, `fig4r_auc.csv` and `fig4r_bonferroni.csv` transcribe these blocks.

What the paper says they are. The Fig. 4 legend, panel r: "Catalytic subunit of PKA (CA) and
TRPA1 interaction after PGE2 (100 nM) in the presence of BGC (100 nM) PF(100 nM), st-Ht31 (10 μM)
or CGRP (10 μM) (replicates: PGE2 = 8, BGC = 8, PF = 8, st-Ht31 = 8, CGRP = 8)." The Results
(section "EP2 associates with TRPA1 in SCs to signal pain"): "In hSCs, PGE2, but not CGRP,
increased luminescence. Antagonism of EP2 (PF) but not the EP4 (BGC) blocked this response (Fig.
4r)." The Methods: "Then, hSCs were stimulated with PGE2 (100 nM), CGRP (10 µM) or vehicle." The
Data availability statement: "The data generated in this study are provided in the Supplementary
Information/Source Data file." The statistics: "Statistical analyses were performed on raw data
using GraphPad Prism 8".

## Finding

Column Q of `Fig 4r` is reproduced by this recipe (all **96 of 96** cells):

```python
import numpy as np

np.random.seed(0)
u = np.random.rand(97)                     # draw 0 is not printed
column_Q = 0.8803968861808029 * (u[1:] - 15/16)     # rows 6-101
```

- The values are uniform draws on [-0.8254, 0.0550), scaled and shifted. The map has two
  parameters; the fit gives a/b = -0.9375 = -15/16 to 12 digits, and B = 0.8803968861808029 is
  estimated from the published values themselves. Together with the 96 values, which agree to
  within 7e-16 at 15 printed decimals, this is the whole recipe.
- Stream position: the 96 values are draws 1 to 96, in row order. Draws 0-95, 2-97 and 3-98 do
  not fit (largest residual 0.45 to 0.51). Draw 0 would map to -0.342, while row 5 of column Q
  prints 0, as every other column's row 5 does.
- The other 39 trace columns are not reproduced; see *Not explained*.
- The paper does not say that these values were simulated, or that this replicate is
  illustrative.
- Run `python replay.py` (NumPy only). It writes `compare.csv` and exits non-zero on any
  mismatch:

      largest |published - generated| = 6.66e-16
      96 of 96 values of sheet 'Fig 4r', column Q (rows 6-101) reproduced.

## Published vs generated values

First and last rows; `compare.csv` has all 96 pairs, with the unrounded generated value and the
difference.

| Sheet row | Time (s) | Published | Generated |
|---|---|---|---|
| 6 | 3.56 | -0.195721589610603 | -0.195721589610603 |
| 7 | 7.12 | -0.294701081397199 | -0.294701081397199 |
| 8 | 10.68 | -0.34565862315175 | -0.345658623151750 |
| 9 | 14.24 | -0.452387714640978 | -0.452387714640978 |
| ... | ... | ... | ... |
| 99 | 334.64 | -0.570579857722035 | -0.570579857722035 |
| 100 | 338.20 | -0.664090976108217 | -0.664090976108217 |
| 101 | 341.76 | -0.309007919282941 | -0.309007919282941 |

## Supporting observations (`python checks.py`)

1. **Q does not look like the other PF traces.** The lag-1 autocorrelation of the 96 values is
   -0.03. Over the same rows, the other PF traces are 0.58 (J, M), 0.89 (K, L, N, O) and 0.87 (P).
   Most traces in the sheet are 0.4 to 0.96; only the CGRP group is lower (0.02 to 0.41).
2. **Duplicate traces.** PF columns M, N, O equal J, K, L in all 97 rows. No other pair of the 40
   traces is identical. The listed AUCs for the PF group repeat accordingly (15.63, 0, 0 twice).
3. **The listed AUC of the eighth PF replicate does not follow from column Q.**
   - For each trace, the area of its positive part (trapezoid, unit spacing) is at or above, and for
     the larger areas close to, the AUC the sheet lists. For example, PGE2 column B: 207.66 against 207.50; BGC
     column V: 122.83 against 122.80. The approximation is mine; the sheet does not state the AUC
     settings, and small positive areas differ more.
   - Column Q: positive area 0.185, listed AUC (AS12) 7.201. It is the only one of 40 where the
     listed value exceeds the area, and it does so by a factor of 39.
4. **The Bonferroni table follows from the AUC columns.** Mean differences against PGE2 are
   103.47 (PF; sheet 103.5), 35.42 (BGC), 95.44 (st-Ht31) and 108.16 (CGRP; sheet 108.2), with
   adjusted P of 9.6e-05, 0.4183, 0.0003 and 4.9e-05. They agree with the sheet's `<0,0001`,
   0.4183, 0.0003 and `<0,0001`.
5. **The conclusions do not depend on the discrepancy.** With the positive area 0.185 in place of
   7.201, the PF mean AUC falls from 4.82 to 3.94 and the PGE2-vs-PF difference moves from 103.47
   to 104.35; all four comparisons keep their significance.

## Not explained

- **The other 39 traces.** The screen of every sheet and column of the Source Data file found
  this column only (the screen's run record: 15,997 sequences, 1 hit). A second
  screen of this sheet alone, run with GPU-assisted deep matching, timed out without a result
  and is not used. No other column is therefore claimed or excluded beyond that first screen.
- **Why draw 0 is not printed,** and why the draws are scaled by 0.8804 and shifted by 15/16 of
  the scale. Row 5 prints 0 here and in every column.
- **The AUC of 7.201** for the eighth PF replicate (observation 3). A listed value computed from
  a different trace, or from another version of the data, would give this; nothing in the file
  says which.
- **The plotted time axis.** The sheet's time column ends at 341.76 s; the x-axis of Fig. 4r in the
  PDF runs to 600 s. The Methods report luminescence "measured for 6 min" for the experiments they
  describe. Not investigated further.
- **BGC columns X and Y** have 94 values, not 96 (blank rows).

## Open checks

- Whether the plotted PF mean trace in Fig. 4r includes column Q (the figure shows means with
  error bars, not individual traces).
- The raw plate-reader export for this experiment, which would settle the duplicated columns and
  the AUC of replicate 8.
- No earlier version (preprint, thesis) was found: one web search only.
- The AUC settings used in Prism, to replace the positive-area approximation.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

NumPy's legacy `RandomState(0)` seeds the Mersenne Twister with `init_genrand(0)`. Each double of
`random_sample` combines two 32-bit outputs into a 53-bit value, so draw k uses words 2k and 2k+1
and the skipped draw 0 is words 0 and 1. The stream is the `numpy_legacy:uniform` generator at
stream position 1. `fig4r_traces.csv` keeps the sheet's own numbers (the time column is the
sheet's float text).

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2025_63782_MOESM7_ESM.xlsx [Fig 4r], column '0.0' | `np.random.seed(0)`, then `-0.8253720808 + 0.8803968862 * np.random.random_sample(97)` | — | 1–96 | 96 of 96 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `fig4r_traces.csv` | sheet `Fig 4r`, rows 5-101, time and the 40 trace columns, transcribed |
| `fig4r_auc.csv`, `fig4r_bonferroni.csv` | the sheet's cumulative AUC and Bonferroni blocks |
| `replay.py` | regenerates column Q with NumPy and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated, diff for the 96 cells |
| `checks.py` | the supporting observations above |
| `screen/` | the full-workbook screen's run record and finding summary |
| `requirements.txt`, `.gitignore` | `sources/` (the downloaded Source Data file) is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "Supported by grants from: European Research Council (ERC) under the European Union’s Horizon 2020 research and innovation program (grant agreement No. 835286 SCOPE, P.G. and grant agreement No. 101113466 PAIN-CARE, P.G.); National Institutes of Health (NS102722, DE026806, DK118971, DE029951, N.W.B., B.L.S.; R01 DK073368, R35 CA197622, J.Z.), Department of Defense (W81XWH1810431, W81XWH2210239, N.W.B., B.L.S.), European Union - Next Generation EU, National Recovery and Resilience Plan, Mission 4 Component 2 - Investment 1.4 - National Center for Gene Therapy and Drugs based on RNA Technology - CUP B13C22001010001 (R.N.) and Mission 4 Component 2 - Investment 1.3 - Mnesys A multiscale integrated approach to the study of the nervous system in health and disease – CUP B83C22004910002 (P.G., F.D.L.)."
