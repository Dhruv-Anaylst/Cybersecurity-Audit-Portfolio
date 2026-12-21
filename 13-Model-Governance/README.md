# 13 / Model governance for an audit queue

**Deployment decision · Hold the candidate at the proposed cutoff of 50.** It raises accuracy from 75.0% to 91.7% while missing two of eight urgent exceptions. The review team should retain the current policy during a prospective shadow test.

Northline · 31 August 2026 · Synthetic model outputs and labels · [Interactive experiment](experiment.html) · [Paired extract](input/shadow.csv) · [Review code](model_review.py)

![Candidate threshold experiment with missed urgent cases and daily review capacity](preview.png)

## What the score means

Each record is an evidence submission for a control review. A higher integer score indicates greater concern about the submission. At or above the threshold, an analyst reviews it. A label of 1 means an independent reviewer confirmed a deficiency. Priority is assigned before scoring. The two scorers see the same submission. These scores are fictional ranking values rather than calibrated probabilities.

The policy owner requires **zero missed urgent deficiencies** and **no more than six referrals on any day**. Average workload cannot demonstrate compliance with the daily limit.

## Reconcile the evaluation population

The extract has 52 paired records. Allow seven full calendar days for verification. Exclude all four [immature submissions](results/exclusions.csv), including M50, which already has a label. Selecting fast labels would condition the population on review speed. The evaluator rejects missing mature labels, duplicated IDs, future verification dates and scores outside 0–100.

| Metric on the 48 mature pairs | Current | Candidate |
|---|---:|---:|
| Correct decisions | 36 | 44 |
| True positives / false positives | 11 / 11 | 10 / 2 |
| True negatives / false negatives | 25 / 1 | 34 / 2 |
| Urgent exceptions referred | 8 of 8 | 6 of 8 |
| Standard exceptions referred | 3 of 4 | 4 of 4 |
| Peak analyst queue per day | 6 | 4 |

[Confusion matrices](results/metrics.csv) · [All 12 disagreements](results/disagreements.csv)

The candidate corrects nine unnecessary referrals and one standard miss. It introduces two urgent misses, M02 and M26. The net gain of eight correct decisions hides a worse outcome in the priority group. The change in volume is 22 to 12 referrals across the four mature event days.

## Challenge the policy

The [integer sweep](results/thresholds.csv) evaluates 101 thresholds. At 25, peak volume is seven. At 26 it falls to six. At 42 the candidate catches the last urgent positive. Raising the cutoff to 43 loses M26. **26 through 42** meet the two conditions on these rows. The experiment below is an exploration of the same evaluation data.

1. Download and open [experiment.html](experiment.html) in a browser. Set the cutoff to 42. Check the count of referrals and which cases change.
2. Lower daily capacity to four. Identify whether any cutoff still catches every urgent deficiency while respecting capacity.
3. Review M02 and M26 in the extract before proposing a threshold. Both urgent misses arrived through the same channel. The fixture correlates priority, channel and case order, so it cannot attribute a cause.

**Check your analysis.** At 42, the queue receives 17 referrals. The five newly referred submissions are M02, M04, M26, M28 and M33. They include two urgent deficiencies and three false positives. The lowest attainable daily peak while catching every urgent positive is five. With a limit of four there is no feasible cutoff.

## Independent retest plan

Select and document a candidate cutoff **before** collecting fresh submissions. Retain an untouched evaluation period spanning normal and peak days. Verify labels for referred and unflagged submissions, preserve model version and score timestamp, and reconcile each channel to source totals. Report urgent misses and day-level queue peaks alongside any aggregate metric. Escalate any confirmed urgent omission and retain a rollback owner.

These four event days and eight urgent positives are too few to establish future performance. This exercise evaluates paired decisions and labels. It does not test training data provenance, feature leakage, fairness or a live model.

~~~sh
python 13-Model-Governance/run.py --check
python -m unittest discover -s 13-Model-Governance
~~~
