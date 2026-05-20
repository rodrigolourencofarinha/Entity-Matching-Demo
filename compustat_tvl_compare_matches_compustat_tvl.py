import pandas as pd
from pathlib import Path

# Set relative paths
BASE     = Path(__file__).resolve().parent
OUT_DIR  = BASE / "outputs"
DATA_DIR = BASE / "data"

# Raw data files (to define the universe of candidate pairs)
COMP_FILE = DATA_DIR / "compustat_sample.csv"
TVL_FILE  = DATA_DIR / "tvl_sample.csv"

# File paths
exact_fp = OUT_DIR / "compustat_tvl_approach1_matched_exact_by_cusip.csv"
fuzzy_fp = OUT_DIR / "compustat_tvl_approach2_matched_fuzzy_by_name.csv"
llm_fp   = OUT_DIR / "compustat_tvl_approach3_match_gpt4o_review.csv"

# Load gold standard (exact match) and build a comparable key
exact = pd.read_csv(exact_fp).copy()
exact_key = (
    exact["conm"].str.lower().str.strip()
    + " | "
    + exact["tv_org_name"].str.lower().str.strip()
)

gold_set = set(exact_key)
n_gold   = len(gold_set)

# Define universe of all candidate pairs for confusion-matrix style metrics
comp_univ = pd.read_csv(COMP_FILE).drop_duplicates("conm")
tvl_univ  = (
    pd.read_csv(TVL_FILE)
    .dropna(subset=["tv_org_name"])
    .drop_duplicates("tv_org_name")
)
n_universe = len(comp_univ) * len(tvl_univ)

# Evaluate Probabilistic / Fuzzy
fuzzy = pd.read_csv(fuzzy_fp).copy()
fuzzy_key = (
    fuzzy["COMP_NAME"].str.lower().str.strip()
    + " | "
    + fuzzy["TVL_NAME"].str.lower().str.strip()
)

fuzzy_preds = set(fuzzy_key)
tp_fuzzy    = len(gold_set & fuzzy_preds)
precision_fuzzy = tp_fuzzy / len(fuzzy_preds) if fuzzy_preds else 0
coverage_fuzzy  = tp_fuzzy / n_gold
fp_fuzzy        = len(fuzzy_preds - gold_set)
fn_fuzzy        = n_gold - tp_fuzzy
tn_fuzzy        = n_universe - (tp_fuzzy + fp_fuzzy + fn_fuzzy)
accuracy_fuzzy  = (tp_fuzzy + tn_fuzzy) / n_universe if n_universe else 0
f1_fuzzy        = (
    2 * precision_fuzzy * coverage_fuzzy / (precision_fuzzy + coverage_fuzzy)
    if (precision_fuzzy + coverage_fuzzy)
    else 0
)

# Evaluate LLM (count only rows GPT labelled "Yes")
llm = pd.read_csv(llm_fp)
llm_answer = llm["Answer"].astype(str).str.strip().str.strip('"')
llm = llm[llm_answer.str.lower() == "yes"].copy()
llm_key = (
    llm["conm"].str.lower().str.strip()
    + " | "
    + llm["tv_org_name"].str.lower().str.strip()
)

llm_preds = set(llm_key)
tp_llm    = len(gold_set & llm_preds)
precision_llm = tp_llm / len(llm_preds) if llm_preds else 0
coverage_llm  = tp_llm / n_gold
fp_llm        = len(llm_preds - gold_set)
fn_llm        = n_gold - tp_llm
tn_llm        = n_universe - (tp_llm + fp_llm + fn_llm)
accuracy_llm  = (tp_llm + tn_llm) / n_universe if n_universe else 0
f1_llm        = (
    2 * precision_llm * coverage_llm / (precision_llm + coverage_llm)
    if (precision_llm + coverage_llm)
    else 0
)

# Metrics for the exact gold standard (perfect classifier on this universe)
tn_gold       = 0
fp_gold       = 0
fn_gold       = 0
accuracy_gold = 1.0
f1_gold       = 1.0

# Build comparison table (numeric)
summary = pd.DataFrame({
    "Approach":        ["Exact (Gold)", "Probabilistic / Fuzzy", "LLM"],
    "Predicted Pairs": [n_gold, len(fuzzy_preds), len(llm_preds)],
    "True Positives":  [n_gold, tp_fuzzy, tp_llm],
    "False Positives": [fp_gold, fp_fuzzy, fp_llm],
    "False Negatives": [fn_gold, fn_fuzzy, fn_llm],
    "True Negatives":  [tn_gold, tn_fuzzy, tn_llm],
    "Accuracy":        [accuracy_gold, accuracy_fuzzy, accuracy_llm],
    "Recall":          [1.0, coverage_fuzzy, coverage_llm],
    "Precision":       [1.0, precision_fuzzy, precision_llm],
    "F1-Score":        [f1_gold, f1_fuzzy, f1_llm],
})

# Transpose so approaches are columns and metrics are rows
summary_t = (
    summary
    .set_index("Approach")
    .T
    .reset_index()
    .rename(columns={"index": "Metric"})
)

# Pretty-print: counts as integers, rates as percentages
percent_metrics = {"Accuracy", "Recall", "Precision", "F1-Score"}

def _format_row(row):
    metric = row["Metric"]
    out = {"Metric": metric}
    for col in summary_t.columns[1:]:
        val = row[col]
        if metric in percent_metrics:
            out[col] = f"{val:.2%}"
        else:
            out[col] = f"{int(val)}"
    return pd.Series(out)

summary_print = summary_t.apply(_format_row, axis=1)
summary_out = OUT_DIR / "compustat_tvl_comparison_metrics.csv"
summary_print.to_csv(summary_out, index=False)
print(summary_print.to_string(index=False))
print(f"\nFinished. Comparison table saved to {summary_out}")
