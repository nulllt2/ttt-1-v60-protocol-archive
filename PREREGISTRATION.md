# Public preregistration for the OpenBookQA transfer experiment

Version V60 freezes this protocol before any OpenBookQA test result is read.
The primary transfer experiment uses the cached `allenai/openbookqa` main
configuration. The full validation split is calibration and the full test split
is evaluation. No training examples, test labels, or test logits are used to
choose any rule.

## Model and data

Use the frozen local Qwen2.5-1.5B-Instruct snapshot recorded in the V59
experiment scripts. Use 500 validation questions for calibration and 500 test
questions for evaluation. Keep all eligible rows. Map `answerKey` to its
provided four-choice order. Do not remove difficult, empty, or duplicated
looking rows after the split is frozen.

## Branch construction

For each question stem, replace newlines with spaces and split the final 48
whitespace words into three contiguous pieces with NumPy `array_split`. Pad
short stems with the literal `<pad>` token before splitting. Randomly permute
the three pieces with NumPy seed 60061. The root branch exposes only the four
answer choices. A selected branch concatenates the selected pieces before the
answer choices. The seven legal masks are 0, 1, 2, 3, 4, 5 and 6. The state
capacity is two pieces. At arrival 0, 1 or 2, add the new piece when there is a
free slot and replace one selected old piece when full.

## Deployment and audit

Use the same prompt template and leading-space answer-letter tokens as V59.
Score a legal edge by `margin(new) - 0.5 * margin(old)`. The global rule uses
one threshold. The path rule uses one threshold for each of the three arrival
indices. Threshold candidates are the 0, 1/8, ..., 1 empirical quantiles of
legal calibration edge scores, with one value just below and just above the
range. Search all 11^3 stage triples. Select the candidate with maximum
calibration accuracy subject to a one-sided 95% beta upper bound at or below
0.05 for the all-walk correct-to-incorrect event. Break ties by lower event
rate, then lower accepted state size. The test split is read exactly once after
selection.

Primary endpoint is test accuracy of the stage rule. Secondary endpoints are
empty, best fixed two-piece branch, global 5% rule, stage event rate, global
event rate, all-branch oracle accuracy and the paired accuracy gain over the
empty branch. The full event audit enumerates all reachable authorized walks.

## Failure handling

There is no post-hoc row exclusion, prompt change, model change, threshold
change, or alternative task substitution. If no stage threshold satisfies the
calibration bound, report the highest-threshold no-write fallback and mark the
primary endpoint as a protocol failure. This document is hashed and copied to
the result directory before running `openbook_inputs.py`.

## Status

This is a repository-level public preregistration. It was created before the
OpenBookQA test logits and labels were read in the V60 run. It is not an
external registry entry.
