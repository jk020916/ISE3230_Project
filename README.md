Project: Optimizing Phishing Email Review and IT Staff Assignment Using MILP

## Status
- Prepared 300 emails with estimated suspiciousness scores and assumed review durations.
- Simulated five staff members; ran 3/4/5-staff scenarios.
- Built time-indexed MILP in Gurobi; compared results with FIFO and risk-based greedy baselines.
- Checked staff working hours, arrivals, deadlines, non-overlapping reviews, assignments and utilization.

## Results (300 emails)
Staff, MILP reviewed, MILP reviewed risk, MILP coverage, utilization
3, 101, 872, 48.72%, 97.78%
4, 118, 978, 54.64%, 98.68%
5, 156, 1260, 70.39%, 99.00%


## Repository Contents

- `Project.ipynb`: Main Gurobi MILP implementation, optimization results, FIFO and risk-based heuristic comparisons, and staff utilization analysis.
- `ise3230_data_prep.py`: Data preparation and risk score estimation script.
- `Data/`: Processed optimization inputs, simulated staff data, and evaluation labels.
- `results/`: Saved staffing sensitivity summary and FIFO, risk-based, and MILP comparison results.
- `post_optimality/`: SciPy/HiGHS sensitivity analysis code, scenario results, and Figure 2.

## Data Source

The original `CEAS_08.csv` dataset (~65 MB) is not included in this repository.
Source: https://www.kaggle.com/datasets/naserabdullahalam/phishing-email-dataset
To regenerate the processed input files, place `CEAS_08.csv` in the repository's root directory and run:
```bash
python ise3230_data_prep.py --input CEAS_08.csv --output-dir Data
```
The prepared CSV files are already included in `Data/`.

## Methodological caution
- Risk scores are estimated suspiciousness of spam/phishing labels, NOT known phishing severity or prevented losses.
- Review durations, deadlines, staff abilities, shifts, and 5-minute slot rounding are modeling assumptions.
- FIFO and risk-based are offline greedy comparison algorithms; compare under matched capacities.
- Staffing scenarios change composition as well as head count (the additional fifth staff member is Senior).
- Confirm with the instructor that use of a real email corpus plus simulated operational inputs is consistent with the approved proposal if the proposal specified fully simulated data.

## Professor's deliverables (due November 30, 2026, 11:59 PM)
- One PDF report: introduction, full math model, explained code snapshots, results and post-optimality analysis, appendix links for video and GitHub, individual contribution statements.
- A maximum two-minute video with title/team/course/date on the first frame; link on Carmen.
- GitHub repository containing the project code and data.
