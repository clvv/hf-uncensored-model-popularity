# Hugging Face uncensored/heretic model popularity snapshot

Temporary citation/provenance note for Wei's permissionless AI tweet.

## Suggested citation

Hugging Face Hub public model-list API snapshot collected 2026-05-17 17:11:51 UTC. Analysis counts LLM-ish model repos matching uncensored/heretic keywords as a subset of all LLM-ish Hugging Face repos found through text-generation-style and GGUF/llama.cpp filters. Code and snapshot: `collect_hf_popularity.py`, `models_snapshot.csv.gz`, `monthly_aggregates.csv`.

## Tweet-sized citation text

Source: my snapshot of the public Hugging Face Hub model API on May 17, 2026. Denominator is all LLM-ish HF repos found via text-generation/text2text/conversational/image-text-to-text/GGUF/llama.cpp filters; numerator is repos matching uncensored/heretic/abliterated/etc. keyword terms. Current rolling downloads are HF's point-in-time API counters, grouped by repo creation month.

## Exact method

- Snapshot time: `2026-05-17T17:11:51+00:00`
- Time axis: model repo creation month, `2022-01` through `2026-05`
- Denominator query filters: `text-generation`, `text2text-generation`, `conversational`, `image-text-to-text`, `gguf`, `llama.cpp`
- Numerator keyword terms: `uncensored`, `heretic`, `abliterated`, `abliteration`, `censorless`, `no-censor`, `nocensor`, `jailbreak`, `liberated`
- Counters: Hugging Face API point-in-time `downloads`, `downloadsAllTime`, and `likes`
- Important caveat: download plots are current counters for each creation cohort, not historical downloads observed during that month.

## Headline numbers

- All LLM-ish model repos: `536,733`
- Uncensored/heretic keyword repos: `9,511`
- Uncensored share of model repos: `1.8%`
- Uncensored share of all-time downloads: `0.9%`
- 2026-05 so far: `4.16%` of new repos, `15.24%` of rolling downloads, `15.22%` of all-time downloads

## Reproduction

```bash
python3 research/hf-censorship-popularity/collect_hf_popularity.py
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
3a3fdf0116fd769e8eddea6612cde53d026d75a150634af0a1f5a67eff051fcd  collect_hf_popularity.py
a3df3d42301111cc1f6cd9d254c80fc9af6e1a742109fca4f5fcb893fe3c7a11  models_snapshot.csv
44bc483c5f2cb446a9cf5185a484491f83e049ac53aa7d0c378a2e08c5f253c8  models_snapshot.csv.gz
662ea2382f6e876906640568e9e98a23d70693214b888321a2fa2382a7ede91e  monthly_aggregates.csv
5dfef40141d02cf39cb31e076988a83796fde0070cdd2968a5cf572a01f8b2e5  report_inline.html
```

## Recommended public hosting

Best: publish a Hugging Face Dataset containing `models_snapshot.csv.gz`, `monthly_aggregates.csv`, `snapshot_metadata.json`, `collect_hf_popularity.py`, and `report_inline.html`.

Acceptable lighter-weight version: publish only `monthly_aggregates.csv`, `snapshot_metadata.json`, `collect_hf_popularity.py`, and the chart image/report, with a note that the exact raw snapshot is available on request.
