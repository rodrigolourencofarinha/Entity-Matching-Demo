# Repository Guide

This guide points readers to the main files in the comparison repository.

## Start Here

| Reader goal | Where to look |
| --- | --- |
| Understand the repository | `README.md` |
| See the sample inputs | `data/` |
| See saved outputs | `outputs/` |
| Follow Case 1 | `compustat_tvl_approach*.py` |
| Follow Case 2 | `compustat_mintel_approach*.py` |
| Compare GPT-4o with GPT-4o-mini | `tools/mintel_compustat_compare_gpt4o_vs_mini.py` |

## Case 1: Compustat to TruValue Labs

Case 1 compares three approaches on a firm-matching example:

| Approach | Script | Main output |
| --- | --- | --- |
| Exact identifier matching | `compustat_tvl_approach1_exact_matching.py` | `outputs/compustat_tvl_approach1_matched_exact_by_cusip.csv` |
| Fuzzy name matching | `compustat_tvl_approach2_probabilistic_matching.py` | `outputs/compustat_tvl_approach2_matched_fuzzy_by_name.csv` |
| LLM-assisted matching with OpenAI | `compustat_tvl_approach3_llms_matching.py` | `outputs/compustat_tvl_approach3_match_gpt4o_review.csv` |
| Comparison table | `compustat_tvl_compare_matches_compustat_tvl.py` | `outputs/compustat_tvl_comparison_metrics.csv` |

## Case 2: Compustat to Mintel

Case 2 uses embeddings to retrieve likely candidate pairs and GPT-4o to classify
the matches.

| Step | Script | Main output |
| --- | --- | --- |
| Create embeddings with OpenAI | `compustat_mintel_approach3_1_generate_embeddings.py` | `outputs/mintel_embeddings.parquet`, `outputs/compustat_embeddings.parquet` |
| Retrieve candidates | `compustat_mintel_approach3_2_compare_embeddings_similarity.py` | `outputs/mintel_vs_compustat_topK.csv` |
| Classify pairs with OpenAI | `compustat_mintel_approach3_3_llms_matching.py` | `outputs/mintel_vs_compustat_validated.csv` |

## Additional Notes

- The GPT-4o-mini comparison is stored in `outputs/benchmarking/`.
- The main examples keep their scripts at the repository root so they are easy
  to find from the paper.
- The saved outputs let readers inspect the examples without rerunning every
  step.
- OpenAI-based scripts are included for intentional regeneration of saved
  outputs.
