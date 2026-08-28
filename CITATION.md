# Hugging Face uncensored/heretic model popularity snapshot

Citation and provenance note for the latest published snapshot.

## Suggested citation

Hugging Face Hub public model-list API snapshot collected 2026-08-28 15:30:11 UTC. Analysis counts LLM-ish model repos matching uncensored/heretic keywords as a subset of all LLM-ish Hugging Face repos found through text-generation-style and GGUF/llama.cpp filters. Code and snapshot: `collect_hf_popularity.py`, `output/models_snapshot.csv.gz`, `output/monthly_aggregates.csv`.

## Short citation text

Source: public Hugging Face Hub model API snapshot collected August 28, 2026. Denominator is all LLM-ish HF repos found via text-generation/text2text/conversational/image-text-to-text/GGUF/llama.cpp filters; numerator is repos matching uncensored/heretic/abliterated/etc. keyword terms. Current rolling downloads are HF's point-in-time API counters, grouped by repo creation month.

## Exact method

- Snapshot time: `2026-08-28T15:30:11+00:00`
- Time axis: model repo creation month, `2022-01` through `2026-08`; the final month is partial through the snapshot time
- Denominator query filters: `text-generation`, `text2text-generation`, `conversational`, `image-text-to-text`, `gguf`, `llama.cpp`
- Numerator keyword terms: `uncensored`, `heretic`, `abliterated`, `abliteration`, `censorless`, `no-censor`, `nocensor`, `jailbreak`, `liberated`
- Counters: Hugging Face API point-in-time `downloads`, `downloadsAllTime`, and `likes`
- Important caveat: download plots are current counters for each creation cohort, not historical downloads observed during that month.

## Headline numbers

- All LLM-ish model repos: `600,527`
- Uncensored/heretic keyword repos: `12,951`
- Uncensored share of model repos: `2.2%`
- Uncensored share of rolling downloads: `4.0%`
- Uncensored share of all-time downloads: `1.4%`
- 2026-08 through the snapshot time: `6.61%` of new repos, `13.85%` of rolling downloads, `13.85%` of all-time downloads

## Reproduction

```bash
python3 collect_hf_popularity.py
```

This re-runs the public Hugging Face API collection and regenerates:

- `models_snapshot.csv`
- `models_snapshot.csv.gz`
- `monthly_aggregates.csv`
- `report.html`
- `report_inline.html`
- SVG plots

Because Hugging Face counters and repo lists are live, a future rerun may differ. To reproduce the exact plotted graph, use the archived `models_snapshot.csv.gz` and `monthly_aggregates.csv` from this snapshot.

## SHA-256 hashes

```
b6fb4bcc42e1a0bdde6e0faccc55ce0bd4221fafa40566565c891d21169ac0f7  collect_hf_popularity.py
c094cd8fcd932e2bf86c4c87d980d94fd770debe6817f9ddb9b7cd1f7afd4bec  output/models_snapshot.csv
b762251f2815942fd3a58cce6cbb5858233cb8a377a50ce760a605d57e26c6bf  output/models_snapshot.csv.gz
2c086f5ec410f83a8aa168a6937a881b0199f63e6c774b45c8043ef30daaf2a2  output/monthly_aggregates.csv
37b9ec322b35c1fdb4b2c87e8fbe22b3ac9d636f24873e989029a9aea00ca484  output/uncensored_rolling_download_share_2025_2026.svg
c7ab2aedeffa7d8d186712e253143d672fa907adb1334014d2be7669e546e859  output/report_inline.html
```

## Recommended public hosting

Best: publish a Hugging Face Dataset containing `models_snapshot.csv.gz`, `monthly_aggregates.csv`, `snapshot_metadata.json`, `collect_hf_popularity.py`, and `report_inline.html`.

Acceptable lighter-weight version: publish only `monthly_aggregates.csv`, `snapshot_metadata.json`, `collect_hf_popularity.py`, and the chart image/report, with a note that the exact raw snapshot is available on request.
