# Post-optimality analysis (report Section 5)

Re-solves the same time-indexed MILP from `Project.ipynb` while changing one input at a time.
Uses SciPy's HiGHS MILP solver (`scipy.optimize.milp`) so it runs without a Gurobi license.
The baseline reproduces the Gurobi result exactly: 156 emails, risk 1,260, weighted delay 23.71 min.

```
pip install pandas numpy scipy matplotlib
python post_optimality/exps.py              # ~2 min, writes results.csv / results.json
python post_optimality/plot_staff_value.py  # writes fig_staff_value.png (Figure 2)
```

| File | What it is |
|---|---|
| `model.py` | Same model as the notebook: feasible set F, one-review and no-overlap constraints, risk objective then delay objective. Also the FIFO / risk-based greedy baselines and the label check. |
| `exps.py` | The 18 scenarios below |
| `results.csv` | One row per scenario |
| `fig_staff_value.png` | Figure 2 in the report |

Scenarios:
- `base`: 5 staff, original inputs
- `drop_X`: staff member X removed (5 runs)
- `ext60_X`: X's shift extended by 60 minutes (5 runs)
- `dl_k`: every deadline multiplied by k (0.5, 0.75, 1.25, 1.5)
- `rt_k`: every base review time multiplied by k (0.8, 1.2)
- `train_juniors`: A and D at multiplier 1.0 instead of 1.3

Columns: `reviewed` emails reviewed, `risk` reviewed risk score, `coverage` % of total risk,
`wdelay` risk-weighted avg completion delay in minutes (only meaningful for base, dl_*, rt_*; the others
skip the second objective to save time), `hi_cov` % of risk 8–10 emails reviewed,
`phish_caught` reviewed emails whose dataset label is spam/phishing (out of 172; labels are not used
by the optimization), `nvar` binary variables, `rt` solve seconds.
