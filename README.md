# Hugging Face uncensored/heretic model popularity snapshot

> Fully AI-generated analysis and repository. Treat this as a reproducible public snapshot, not as an official Hugging Face dataset or audited academic study.

This repo tracks a reproducible snapshot of uncensored/heretic keyword-matched Hugging Face model popularity. In the latest snapshot, these repos account for `13.85%` of current rolling downloads among LLM-ish repos created in August 2026 through the snapshot time.

## Headline

- Snapshot time: `2026-08-28T15:30:11+00:00`
- All LLM-ish model repos in snapshot: `600,527`
- Uncensored/heretic keyword repos: `12,951`
- Uncensored share of model repos: `2.2%`
- Uncensored share of rolling downloads: `4.0%`
- Uncensored share of all-time downloads: `1.4%`
- 2026-08 through the snapshot time: `6.61%` of new repos, `13.85%` of rolling downloads, `13.85%` of all-time downloads

## Rolling download share

### 2025-2026 focus

![Uncensored share of rolling downloads for 2025 and 2026 creation cohorts](output/uncensored_rolling_download_share_2025_2026.svg)

### Full history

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

Fresh runs will differ because Hugging Face repos and counters are live. To verify the exact published snapshot, use the archived `output/models_snapshot.csv.gz` and `output/monthly_aggregates.csv` included here.

## Hashes

```text
b6fb4bcc42e1a0bdde6e0faccc55ce0bd4221fafa40566565c891d21169ac0f7  collect_hf_popularity.py
b762251f2815942fd3a58cce6cbb5858233cb8a377a50ce760a605d57e26c6bf  output/models_snapshot.csv.gz
2c086f5ec410f83a8aa168a6937a881b0199f63e6c774b45c8043ef30daaf2a2  output/monthly_aggregates.csv
37b9ec322b35c1fdb4b2c87e8fbe22b3ac9d636f24873e989029a9aea00ca484  output/uncensored_rolling_download_share_2025_2026.svg
c7ab2aedeffa7d8d186712e253143d672fa907adb1334014d2be7669e546e859  output/report_inline.html
```
