# Method Notes

This repository compares three approaches to entity matching.

## 1. Exact Matching

Exact matching is useful when two datasets share the same stable identifier. In
Case 1, Compustat and TruValue Labs both include CUSIP identifiers, so the first
script standardizes those identifiers and joins the two files.

## 2. Fuzzy Name Matching

Fuzzy matching is useful when there is no shared identifier but names are still
similar enough to compare. The Case 1 fuzzy script cleans company names, groups
plausible candidates, scores name similarity, and keeps the best matches above a
fixed threshold.

## 3. Machine-Learning-Assisted Matching

Machine-learning-assisted matching is useful when names are harder to compare
directly, such as when brands, parent companies, abbreviations, or ownership
relationships matter.

The repository shows this in two ways:

- Case 1 asks GPT-4o-mini whether each Compustat and TruValue Labs name pair
  refers to the same economic entity.
- Case 2 first uses embeddings to retrieve likely Compustat candidates for each
  Mintel row, then asks GPT-4o to classify the candidate pairs.

The Case 1 threshold-sensitivity artifact reports the fuzzy-matching threshold
sweep. The LLM output is reported as a binary decision benchmark because the
archived LLM file stores `Answer` and `Explanation`, not calibrated confidence
scores for thresholding.

## Model Outputs

The model-based scripts save both the match decision and a short explanation.
This makes the examples easier to read because readers can inspect not only the
final label but also the reason returned by the model.

## Validation Labels

Case 2 includes an aggregate human-labeled validation file:

```text
data/compustat_mintel_human_matches.xlsx
```

The comparison script uses these labels to summarize how GPT-4o and GPT-4o-mini
perform on the same 800 candidate pairs.

The public workbook is an aggregate label artifact. Detailed RA workbooks,
confidence notes, source citations, reviewer assignments, and adjudication
materials are not included in the public repository because they may contain
private review-process notes and research-assistant work materials beyond the
de-identified replication surface.
