# Running the Code

This page gives the shortest path for inspecting and rerunning the examples.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Use the Saved Outputs

The repository already includes saved outputs in `outputs/`. These two commands
recreate the main comparison files without calling OpenAI:

```bash
python compustat_tvl_compare_matches_compustat_tvl.py
python tools/mintel_compustat_compare_gpt4o_vs_mini.py
```

## Regenerate Case 1: Compustat to TruValue Labs

The exact and fuzzy matching scripts run locally:

```bash
python compustat_tvl_approach1_exact_matching.py
python compustat_tvl_approach2_probabilistic_matching.py
```

The LLM-assisted script calls OpenAI. Run it only when you want to regenerate
that output:

```bash
OPENAI_API_KEY=your_key_here python compustat_tvl_approach3_llms_matching.py
```

Then recreate the comparison table:

```bash
python compustat_tvl_compare_matches_compustat_tvl.py
```

## Regenerate Case 2: Compustat to Mintel

Case 2 retrieves candidate pairs with embeddings and classifies them with
GPT-4o. The first and third commands call OpenAI:

```bash
OPENAI_API_KEY=your_key_here python compustat_mintel_approach3_1_generate_embeddings.py
python compustat_mintel_approach3_2_compare_embeddings_similarity.py
OPENAI_API_KEY=your_key_here python compustat_mintel_approach3_3_llms_matching.py
```

The saved GPT-4o-mini comparison lives in `outputs/benchmarking/`. To compare it
with the saved GPT-4o output, run:

```bash
python tools/mintel_compustat_compare_gpt4o_vs_mini.py
```
