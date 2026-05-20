# Data and Outputs

This repository uses reduced sample data for the examples in the paper. The
files are meant for learning, inspection, and comparison.

## Sample Inputs

| File | What it contains |
| --- | --- |
| `data/compustat_sample.csv` | Compustat firm names and identifiers |
| `data/tvl_sample.csv` | TruValue Labs organization names and identifiers |
| `data/mintel_sample.csv` | Mintel company and parent-company names |
| `data/compustat_mintel_human_matches.xlsx` | Aggregate 800-row human validation labels for the Case 2 comparison |

## Case 1 Outputs

| File | What it shows |
| --- | --- |
| `outputs/compustat_tvl_approach1_matched_exact_by_cusip.csv` | Exact CUSIP matches |
| `outputs/compustat_tvl_approach2_matched_fuzzy_by_name.csv` | Fuzzy name matches |
| `outputs/compustat_tvl_approach3_match_gpt4o_review.csv` | LLM match decisions and explanations |
| `outputs/compustat_tvl_comparison_metrics.csv` | Comparison of the three approaches |
| `outputs/case1_threshold_sensitivity.csv` | How the fuzzy threshold changes the results |
| `outputs/case1_representative_pairs.csv` | Example matched and unmatched pairs |
| `outputs/computational_intensity_summary.csv` | Number of pairs scored in each example |

## Case 2 Outputs

| File | What it shows |
| --- | --- |
| `outputs/mintel_embeddings.parquet` | Embeddings for Mintel rows |
| `outputs/compustat_embeddings.parquet` | Embeddings for Compustat rows |
| `outputs/mintel_vs_compustat_topK.csv` | Candidate pairs after embedding retrieval |
| `outputs/mintel_vs_compustat_validated.csv` | GPT-4o match decisions and explanations |
| `outputs/benchmarking/mintel_vs_compustat_validated_gpt4o_mini.csv` | GPT-4o-mini results on the same candidate pairs |

## Reading the Outputs

Most CSV files can be opened directly in a spreadsheet editor. The Parquet files
are easiest to inspect with Python, R, or another data tool that supports
Parquet.

## Public Validation Boundary

The public human-validation workbook is the aggregate label artifact used to
compute the Case 2 benchmark metrics. Detailed RA workbooks, confidence notes,
source citations, reviewer assignments, and adjudication materials are not part
of the public release surface because they can contain private review-process
notes and research-assistant work materials beyond the de-identified sample
data needed to reproduce the paper tables.
