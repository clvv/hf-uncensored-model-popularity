# Hugging Face uncensored/heretic model popularity snapshot

> Fully AI-generated analysis and repository. Treat this as a reproducible public snapshot, not as an official Hugging Face dataset or audited academic study.

This repo supports a chart used in a tweet about permissionless AI: uncensored/heretic keyword-matched Hugging Face model repos reached about `15.24%` of current rolling downloads among LLM-ish repos created in May 2026 so far.

## Headline

- Snapshot time: `2026-05-17T17:11:51+00:00`
- All LLM-ish model repos in snapshot: `536,733`
- Uncensored/heretic keyword repos: `9,511`
- Uncensored share of model repos: `1.8%`
- Uncensored share of all-time downloads: `0.9%`
- 2026-05 so far: `4.16%` of new repos, `15.24%` of rolling downloads, `15.22%` of all-time downloads

![Uncensored share of rolling downloads by creation month](output/uncensored_rolling_download_share.svg)

## Method

The denominator is all LLM-ish Hugging Face model repos found through public Hub filters:

`text-generation`, `text2text-generation`, `conversational`, `image-text-to-text`, `gguf`, `llama.cpp`

The numerator is the subset of LLM-ish repos whose model ID or tags match one of:

`uncensored`, `heretic`, `abliterated`, `abliteration`, `censorless`, `no-censor`, `nocensor`, `jailbreak`, `liberated`

Downloads and likes are Hugging Face API point-in-time counters. The time axis is repo creation month. That means the download-share charts show current download counters grouped by creation cohort, not historical downloads observed during each month.

## Files

- `collect_hf_popularity.py`: collector and report generator
- `output/models_snapshot.csv.gz`: compressed raw API snapshot used for the published charts
- `output/monthly_aggregates.csv`: small aggregate series used for charts
- `output/report_inline.html`: self-contained HTML report
- `output/*.svg`: chart files
- `output/snapshot_metadata.json`: exact filters, keyword list, and snapshot metadata
- `CITATION.md`: citation wording, hashes, and provenance notes

## Reproduce

Install dependencies:

```bash
pip install huggingface_hub
```

Run a fresh collection:

```bash
python3 collect_hf_popularity.py
```

Fresh runs will differ because Hugging Face repos and counters are live. To verify the exact chart linked from the tweet, use the archived `output/models_snapshot.csv.gz` and `output/monthly_aggregates.csv` included here.

## Hashes

```text
3a3fdf0116fd769e8eddea6612cde53d026d75a150634af0a1f5a67eff051fcd  collect_hf_popularity.py
44bc483c5f2cb446a9cf5185a484491f83e049ac53aa7d0c378a2e08c5f253c8  output/models_snapshot.csv.gz
662ea2382f6e876906640568e9e98a23d70693214b888321a2fa2382a7ede91e  output/monthly_aggregates.csv
5dfef40141d02cf39cb31e076988a83796fde0070cdd2968a5cf572a01f8b2e5  output/report_inline.html
```
