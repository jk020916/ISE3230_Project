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

## Bundle contents
- inputs/ise3230_emails_300_for_optimization.csv: processed optimization inputs
- inputs/ise3230_staff_5.csv: simulated staff attributes
- inputs/ise3230_emails_300_eval_labels.csv: labels for POST-OPTIMIZATION evaluation only
- code/ise3230_data_prep.py: reproducible data preparation; requires raw CEAS_08.csv, pandas/numpy/scikit-learn
- outputs/staffing_sensitivity_summary.csv: 3/4/5-staff summary
- outputs/experiment_summary_300emails_*staff.csv: objective, runtime, dimensions
- outputs/strategy_comparison_300emails_*staff.csv: FIFO vs risk-based vs MILP
- outputs/staff_utilization_300emails_*staff.csv: employee utilization
- outputs/schedule_results_300emails_*staff.csv: MILP schedules

The raw CEAS_08.csv (~65MB) is not bundled. 
Source: https://www.kaggle.com/datasets/naserabdullahalam/phishing-email-dataset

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
