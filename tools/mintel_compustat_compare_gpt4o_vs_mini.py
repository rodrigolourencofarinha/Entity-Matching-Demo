from pathlib import Path

import numpy as np
import pandas as pd

try:
    from docx import Document
    from docx.shared import Pt
except ImportError as exc:  # pragma: no cover - dependency guard
    raise SystemExit(
        "Missing dependency: python-docx. Install with `pip install python-docx`."
    ) from exc


BASE = Path(__file__).resolve().parents[1]
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "outputs"
BENCHMARK_DIR = OUT_DIR / "benchmarking"
BENCHMARK_DIR.mkdir(parents=True, exist_ok=True)
PAPER_SAMPLE_SIZE = 800

GPT4O_FILE = OUT_DIR / "mintel_vs_compustat_validated.csv"
GPT4O_MINI_FILE = BENCHMARK_DIR / "mintel_vs_compustat_validated_gpt4o_mini.csv"
HUMAN_FILE = DATA_DIR / "compustat_mintel_human_matches.xlsx"

OUT_DOCX = BENCHMARK_DIR / "mintel_vs_compustat_gpt4o_vs_mini_comparison.docx"


def _to_bool(series: pd.Series, label: str) -> pd.Series:
    mapping = {
        "yes": True,
        "y": True,
        "true": True,
        "1": True,
        "no": False,
        "n": False,
        "false": False,
        "0": False,
        "": False,
        "nan": False,
        "none": False,
    }
    normalized = (
        series.fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
        .map(mapping)
    )
    if normalized.isna().any():
        bad_vals = series[normalized.isna()].unique()
        raise ValueError(f"{label} has unexpected values: {bad_vals}")
    return normalized.astype(bool)


def _compute_metrics(pred: pd.Series, truth: pd.Series) -> dict:
    pred = pred.astype(bool).to_numpy()
    truth = truth.astype(bool).to_numpy()
    tp = int(((pred == 1) & (truth == 1)).sum())
    tn = int(((pred == 0) & (truth == 0)).sum())
    fp = int(((pred == 1) & (truth == 0)).sum())
    fn = int(((pred == 0) & (truth == 1)).sum())
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall)
        else 0.0
    )
    return {
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "Precision": precision,
        "Recall": recall,
        "F1-Score": f1,
    }


def _wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    p = k / n
    denom = 1 + (z**2) / n
    center = (p + (z**2) / (2 * n)) / denom
    margin = z * ((p * (1 - p) + (z**2) / (4 * n)) / n) ** 0.5 / denom
    return max(0.0, center - margin), min(1.0, center + margin)


def _bootstrap_f1_ci(pred: pd.Series, truth: pd.Series, n_boot: int = 2000, seed: int = 42):
    rng = np.random.default_rng(seed)
    pred_arr = pred.astype(bool).to_numpy()
    truth_arr = truth.astype(bool).to_numpy()
    n = len(truth_arr)
    f1s = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        p = pred_arr[idx]
        t = truth_arr[idx]
        tp = int(((p == 1) & (t == 1)).sum())
        fp = int(((p == 1) & (t == 0)).sum())
        fn = int(((p == 0) & (t == 1)).sum())
        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
        f1s.append(f1)
    lo, hi = np.quantile(f1s, [0.025, 0.975])
    return float(lo), float(hi)


def _format_metric(value, ci=None, decimals: int = 4, percent: bool = False):
    if ci is None:
        return f"{int(value)}"
    lo, hi = ci
    if percent:
        return f"{value:.{decimals}%} [{lo:.{decimals}%}, {hi:.{decimals}%}]"
    return f"{value:.{decimals}f} [{lo:.{decimals}f}, {hi:.{decimals}f}]"


def _set_table_font(table, font_name="Times New Roman", font_size=11):
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.name = font_name
                    run.font.size = Pt(font_size)


def _set_paragraph_font(paragraph, font_name="Times New Roman", font_size=11, bold=False):
    for run in paragraph.runs:
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.bold = bold


def _add_df_table(doc: Document, df: pd.DataFrame, title: str):
    title_paragraph = doc.add_paragraph(title)
    _set_paragraph_font(title_paragraph, bold=True)

    table = doc.add_table(rows=1, cols=len(df.columns))
    table.style = "Table Grid"
    header_cells = table.rows[0].cells
    for idx, col in enumerate(df.columns):
        header_cells[idx].text = str(col)

    for _, row in df.iterrows():
        row_cells = table.add_row().cells
        for idx, val in enumerate(row):
            row_cells[idx].text = str(val)

    _set_table_font(table)
    doc.add_paragraph("")


def main():
    if not GPT4O_FILE.exists():
        raise FileNotFoundError(f"Missing GPT-4o file: {GPT4O_FILE}")
    if not GPT4O_MINI_FILE.exists():
        raise FileNotFoundError(f"Missing GPT-4o mini file: {GPT4O_MINI_FILE}")
    if not HUMAN_FILE.exists():
        raise FileNotFoundError(f"Missing human matches file: {HUMAN_FILE}")

    gpt4o = pd.read_csv(GPT4O_FILE).copy()
    gpt4o_mini = pd.read_csv(GPT4O_MINI_FILE).copy()
    human = pd.read_excel(HUMAN_FILE).copy()

    for label, df in {
        "GPT-4o output": gpt4o,
        "GPT-4o mini output": gpt4o_mini,
        "human validation file": human,
    }.items():
        if len(df) != PAPER_SAMPLE_SIZE:
            raise ValueError(
                f"{label} must contain exactly {PAPER_SAMPLE_SIZE} paper-sample rows; "
                f"found {len(df)}."
            )

    gpt4o = gpt4o[["mintel_index", "Answer"]].rename(
        columns={"Answer": "gpt4o_answer"}
    ).copy()
    gpt4o_mini = gpt4o_mini[["mintel_index", "Answer"]].rename(
        columns={"Answer": "gpt4o_mini_answer"}
    ).copy()
    human = human[["index", "HUMAN_MATCH"]].rename(
        columns={"index": "mintel_index", "HUMAN_MATCH": "human_answer"}
    ).copy()

    gpt4o = pd.DataFrame(
        {
            "mintel_index": pd.to_numeric(gpt4o["mintel_index"], errors="raise"),
            "gpt4o_answer": gpt4o["gpt4o_answer"],
        }
    )
    gpt4o_mini = pd.DataFrame(
        {
            "mintel_index": pd.to_numeric(
                gpt4o_mini["mintel_index"], errors="raise"
            ),
            "gpt4o_mini_answer": gpt4o_mini["gpt4o_mini_answer"],
        }
    )
    human = pd.DataFrame(
        {
            "mintel_index": pd.to_numeric(human["mintel_index"], errors="raise"),
            "human_answer": human["human_answer"],
        }
    )

    expected_index = list(range(PAPER_SAMPLE_SIZE))
    for label, df in {
        "GPT-4o output": gpt4o,
        "GPT-4o mini output": gpt4o_mini,
        "human validation file": human,
    }.items():
        actual_index = df["mintel_index"].tolist()
        if actual_index != expected_index:
            raise ValueError(
                f"{label} must use mintel_index values 0..{PAPER_SAMPLE_SIZE - 1} "
                "in paper-sample order."
            )

    merged = (
        gpt4o.merge(gpt4o_mini, on="mintel_index", how="inner", validate="one_to_one")
        .merge(human, on="mintel_index", how="inner", validate="one_to_one")
        .sort_values("mintel_index")
        .reset_index(drop=True)
    )

    gpt4o_match = _to_bool(merged["gpt4o_answer"], "GPT-4o Answer")
    gpt4o_mini_match = _to_bool(merged["gpt4o_mini_answer"], "GPT-4o mini Answer")
    human_match = _to_bool(merged["human_answer"], "Human Match")

    comparison_counts = pd.crosstab(
        gpt4o_match.map({True: "Match", False: "No Match"}),
        gpt4o_mini_match.map({True: "Match", False: "No Match"}),
    ).reindex(index=["Match", "No Match"], columns=["Match", "No Match"], fill_value=0)

    n_total = len(merged)
    comparison_display = comparison_counts.astype(object)
    for row_label in comparison_counts.index:
        for col_label in comparison_counts.columns:
            count = int(comparison_counts.loc[row_label, col_label])
            share = count / n_total if n_total else 0.0
            ci_lo, ci_hi = _wilson_ci(count, n_total)
            comparison_display.loc[row_label, col_label] = (
                f"{count} ({share:.2%} [{ci_lo:.2%}, {ci_hi:.2%}])"
            )

    comparison_table = (
        comparison_display.rename_axis("GPT-4o", axis=0)
        .rename_axis("GPT-4o Mini", axis=1)
        .reset_index()
    )

    metrics_gpt4o = _compute_metrics(gpt4o_match, human_match)
    metrics_gpt4o_mini = _compute_metrics(gpt4o_mini_match, human_match)
    precision_ci_gpt4o = _wilson_ci(metrics_gpt4o["TP"], metrics_gpt4o["TP"] + metrics_gpt4o["FP"])
    recall_ci_gpt4o = _wilson_ci(metrics_gpt4o["TP"], metrics_gpt4o["TP"] + metrics_gpt4o["FN"])
    accuracy_ci_gpt4o = _wilson_ci(metrics_gpt4o["TP"] + metrics_gpt4o["TN"], len(merged))
    f1_ci_gpt4o = _bootstrap_f1_ci(gpt4o_match, human_match)

    precision_ci_mini = _wilson_ci(metrics_gpt4o_mini["TP"], metrics_gpt4o_mini["TP"] + metrics_gpt4o_mini["FP"])
    recall_ci_mini = _wilson_ci(metrics_gpt4o_mini["TP"], metrics_gpt4o_mini["TP"] + metrics_gpt4o_mini["FN"])
    accuracy_ci_mini = _wilson_ci(metrics_gpt4o_mini["TP"] + metrics_gpt4o_mini["TN"], len(merged))
    f1_ci_mini = _bootstrap_f1_ci(gpt4o_mini_match, human_match, seed=43)

    metrics_order = ["TP", "TN", "FP", "FN", "Accuracy", "Precision", "Recall", "F1-Score"]
    metrics_table = pd.DataFrame(
        {
            "Metric": metrics_order,
            "GPT-4o": [
                _format_metric(metrics_gpt4o[m])
                if m in {"TP", "TN", "FP", "FN"}
                else _format_metric(
                    (metrics_gpt4o["TP"] + metrics_gpt4o["TN"]) / len(merged)
                    if m == "Accuracy"
                    else metrics_gpt4o[m],
                    accuracy_ci_gpt4o
                    if m == "Accuracy"
                    else precision_ci_gpt4o
                    if m == "Precision"
                    else recall_ci_gpt4o
                    if m == "Recall"
                    else f1_ci_gpt4o,
                    decimals=2,
                    percent=True,
                )
                for m in metrics_order
            ],
            "GPT-4o Mini": [
                _format_metric(metrics_gpt4o_mini[m])
                if m in {"TP", "TN", "FP", "FN"}
                else _format_metric(
                    (metrics_gpt4o_mini["TP"] + metrics_gpt4o_mini["TN"]) / len(merged)
                    if m == "Accuracy"
                    else metrics_gpt4o_mini[m],
                    accuracy_ci_mini
                    if m == "Accuracy"
                    else precision_ci_mini
                    if m == "Precision"
                    else recall_ci_mini
                    if m == "Recall"
                    else f1_ci_mini,
                    decimals=2,
                    percent=True,
                )
                for m in metrics_order
            ],
        }
    )

    doc = Document()
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(11)

    _add_df_table(doc, comparison_table, "Comparison matches GPT-4o vs GPT-4o Mini")
    _add_df_table(
        doc,
        metrics_table,
        "Performance metrics (GPT-4o vs GPT-4o Mini)",
    )

    try:
        doc.save(OUT_DOCX)
        print(f"Saved comparison tables to {OUT_DOCX}")
    except PermissionError:
        alt_path = OUT_DOCX.with_name(f"{OUT_DOCX.stem}_v2{OUT_DOCX.suffix}")
        doc.save(alt_path)
        print(
            f"Could not overwrite {OUT_DOCX} (file open). "
            f"Saved to {alt_path} instead."
        )


if __name__ == "__main__":
    main()
