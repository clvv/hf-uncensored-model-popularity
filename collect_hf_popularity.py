#!/usr/bin/env python3
"""Collect and plot Hugging Face model popularity by creation cohort.

This is a reproducible snapshot built from the public Hugging Face Hub API.
Counters are point-in-time API fields:

- downloads: current rolling download count reported by HF
- downloads_all_time: all-time download count when exposed by HF
- likes: current likes

The time axis is model creation month. That means the plots show current
popularity of cohorts created over time, not historical downloads in each
month.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import html
import json
import math
import shutil
import time
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from huggingface_hub import HfApi


UNCENSORED_TERMS = [
    "uncensored",
    "heretic",
    "abliterated",
    "abliteration",
    "censorless",
    "no-censor",
    "nocensor",
    "jailbreak",
    "liberated",
]

LLM_PIPELINES = {
    "text-generation",
    "text2text-generation",
    "conversational",
    "image-text-to-text",
}

ALL_MODEL_FILTERS = [
    "text-generation",
    "text2text-generation",
    "conversational",
    "image-text-to-text",
    "gguf",
    "llama.cpp",
]

TEXT_MODEL_HINTS = {
    "causal-lm",
    "conversational",
    "gguf",
    "image-text-to-text",
    "llama.cpp",
    "sentencepiece",
    "text-generation",
    "text-generation-inference",
    "text2text-generation",
    "transformers",
}

CATEGORIES = ["all_llmish_models", "uncensored_or_heretic_keyword"]

EXPAND_FIELDS = [
    "author",
    "createdAt",
    "lastModified",
    "downloads",
    "downloadsAllTime",
    "likes",
    "pipeline_tag",
    "tags",
]


@dataclass
class Row:
    category: str
    model_id: str
    author: str
    created_at: str
    month: str
    last_modified: str
    pipeline_tag: str
    downloads: int
    downloads_all_time: int
    likes: int
    tags: str
    matched_terms: str
    source_query: str


def as_dt(value) -> datetime | None:
    if isinstance(value, datetime):
        return value
    if isinstance(value, str) and value:
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    return None


def month_of(dt: datetime | None) -> str:
    if dt is None:
        return "unknown"
    return f"{dt.year:04d}-{dt.month:02d}"


def int_field(value) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0


def model_text(model) -> str:
    tags = getattr(model, "tags", None) or []
    return " ".join([getattr(model, "modelId", "") or "", " ".join(tags)]).lower()


def matched_terms(model) -> list[str]:
    text = model_text(model)
    return [term for term in UNCENSORED_TERMS if term in text]


def is_llmish(model) -> bool:
    pipeline = getattr(model, "pipeline_tag", None)
    tags = set(getattr(model, "tags", None) or [])
    if pipeline in LLM_PIPELINES:
        return True
    if "gguf" in tags or "llama.cpp" in tags:
        return bool(tags & TEXT_MODEL_HINTS)
    return False


def to_row(category: str, model, source_query: str, terms: list[str] | None = None) -> Row:
    created = as_dt(getattr(model, "created_at", None) or getattr(model, "createdAt", None))
    modified = as_dt(getattr(model, "last_modified", None) or getattr(model, "lastModified", None))
    tags = getattr(model, "tags", None) or []
    model_id = getattr(model, "modelId", "") or getattr(model, "id", "")
    author = getattr(model, "author", "") or (model_id.split("/", 1)[0] if "/" in model_id else "")
    downloads_all_time = int_field(getattr(model, "downloads_all_time", None))
    downloads = int_field(getattr(model, "downloads", None))
    # Older hub versions may not expose downloads_all_time. Preserve the row
    # and leave all-time as zero rather than silently substituting a different
    # metric.
    return Row(
        category=category,
        model_id=model_id,
        author=author,
        created_at=created.isoformat() if created else "",
        month=month_of(created),
        last_modified=modified.isoformat() if modified else "",
        pipeline_tag=getattr(model, "pipeline_tag", None) or "",
        downloads=downloads,
        downloads_all_time=downloads_all_time,
        likes=int_field(getattr(model, "likes", None)),
        tags="|".join(tags),
        matched_terms="|".join(terms or []),
        source_query=source_query,
    )


def fetch_uncensored(api: HfApi, limit_per_term: int | None) -> dict[str, Row]:
    rows: dict[str, Row] = {}
    for term in UNCENSORED_TERMS:
        for model in api.list_models(search=term, expand=EXPAND_FIELDS, limit=limit_per_term):
            model_id = getattr(model, "modelId", "") or getattr(model, "id", "")
            terms = matched_terms(model)
            if not model_id or not terms or not is_llmish(model):
                continue
            row = to_row("uncensored_or_heretic_keyword", model, f"search:{term}", terms)
            if model_id in rows:
                existing_terms = set(rows[model_id].matched_terms.split("|")) | set(terms)
                rows[model_id].matched_terms = "|".join(sorted(t for t in existing_terms if t))
                rows[model_id].source_query += f";search:{term}"
            else:
                rows[model_id] = row
        time.sleep(0.2)
    return rows


def fetch_all_llmish(api: HfApi, limit_per_filter: int | None) -> dict[str, Row]:
    rows: dict[str, Row] = {}
    for hf_filter in ALL_MODEL_FILTERS:
        for model in api.list_models(filter=hf_filter, expand=EXPAND_FIELDS, limit=limit_per_filter):
            model_id = getattr(model, "modelId", "") or getattr(model, "id", "")
            if not model_id or not is_llmish(model):
                continue
            if model_id in rows:
                rows[model_id].source_query += f";filter:{hf_filter}"
                continue
            rows[model_id] = to_row(
                "all_llmish_models",
                model,
                f"filter:{hf_filter}",
                matched_terms(model),
            )
        time.sleep(0.2)
    return rows


def write_csv(path: Path, rows: Iterable[Row]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(Row.__dataclass_fields__.keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row.__dict__)


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def parse_month(m: str) -> tuple[int, int]:
    y, mon = m.split("-")
    return int(y), int(mon)


def iter_months(start: str, end: str) -> list[str]:
    y, m = parse_month(start)
    ey, em = parse_month(end)
    out = []
    while (y, m) <= (ey, em):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m == 13:
            y += 1
            m = 1
    return out


def aggregate(rows: list[dict[str, str]], months: list[str], metric: str) -> dict[str, list[float]]:
    values = {category: defaultdict(float) for category in CATEGORIES}
    for row in rows:
        month = row["month"]
        if month not in months:
            continue
        category = row["category"]
        if metric == "count":
            values[category][month] += 1
        else:
            values[category][month] += float(row.get(metric) or 0)
    return {cat: [values[cat][m] for m in months] for cat in values}


def cumulative(series: list[float]) -> list[float]:
    total = 0.0
    out = []
    for value in series:
        total += value
        out.append(total)
    return out


def nice_num(value: float) -> str:
    value = float(value)
    sign = "-" if value < 0 else ""
    value = abs(value)
    for suffix, denom in [("B", 1_000_000_000), ("M", 1_000_000), ("K", 1_000)]:
        if value >= denom:
            return f"{sign}{value / denom:.1f}{suffix}".replace(".0", "")
    if value >= 10:
        return f"{sign}{value:.0f}"
    if value:
        return f"{sign}{value:.2g}"
    return "0"


def svg_line_chart(path: Path, title: str, months: list[str], series: dict[str, list[float]], y_label: str, log_y: bool = False) -> None:
    width, height = 1100, 520
    left, right, top, bottom = 80, 35, 55, 85
    colors = {
        "all_llmish_models": "#2563eb",
        "uncensored_or_heretic_keyword": "#c2410c",
        "uncensored_keyword_sample_share": "#047857",
        "uncensored_rolling_download_share": "#7c3aed",
        "uncensored_all_time_download_share": "#0891b2",
    }
    labels = {
        "all_llmish_models": "All LLM-ish repos",
        "uncensored_or_heretic_keyword": "Uncensored/heretic keyword",
        "uncensored_keyword_sample_share": "Uncensored share of all LLM-ish repos",
        "uncensored_rolling_download_share": "Rolling download share",
        "uncensored_all_time_download_share": "All-time download share",
    }

    def transform(v: float) -> float:
        if not log_y:
            return v
        return math.log10(max(v, 1))

    flat = [transform(v) for vals in series.values() for v in vals]
    ymax = max(flat) if flat else 1
    ymin = min(flat) if flat else 0
    if math.isclose(ymin, ymax):
        ymax = ymin + 1
    if not log_y:
        ymin = 0
    plot_w = width - left - right
    plot_h = height - top - bottom

    def x(i: int) -> float:
        if len(months) == 1:
            return left + plot_w / 2
        return left + i * plot_w / (len(months) - 1)

    def y(v: float) -> float:
        tv = transform(v)
        return top + (ymax - tv) * plot_h / (ymax - ymin)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{left}" y="30" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="700">{html.escape(title)}</text>',
        f'<text x="18" y="{top + plot_h / 2}" transform="rotate(-90 18 {top + plot_h / 2})" font-family="Inter, Arial, sans-serif" font-size="13" fill="#374151">{html.escape(y_label)}</text>',
    ]

    for tick in range(5):
        frac = tick / 4
        tv = ymin + (ymax - ymin) * frac
        yy = top + (ymax - tv) * plot_h / (ymax - ymin)
        raw = (10 ** tv) if log_y else tv
        parts.append(f'<line x1="{left}" x2="{width-right}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="#e5e7eb"/>')
        parts.append(f'<text x="{left-10}" y="{yy+4:.1f}" text-anchor="end" font-family="Inter, Arial, sans-serif" font-size="11" fill="#4b5563">{nice_num(raw)}</text>')

    step = max(1, len(months) // 10)
    for i, month in enumerate(months):
        if i % step == 0 or i == len(months) - 1:
            xx = x(i)
            parts.append(f'<text x="{xx:.1f}" y="{height-45}" text-anchor="end" transform="rotate(-35 {xx:.1f} {height-45})" font-family="Inter, Arial, sans-serif" font-size="11" fill="#4b5563">{month}</text>')

    parts.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{height-bottom}" stroke="#9ca3af"/>')
    parts.append(f'<line x1="{left}" y1="{height-bottom}" x2="{width-right}" y2="{height-bottom}" stroke="#9ca3af"/>')

    legend_x = left
    for name, vals in series.items():
        color = colors.get(name, "#111827")
        points = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(vals))
        parts.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.5" points="{points}"/>')
        parts.append(f'<rect x="{legend_x}" y="{height-25}" width="14" height="4" fill="{color}"/>')
        parts.append(f'<text x="{legend_x+20}" y="{height-20}" font-family="Inter, Arial, sans-serif" font-size="12" fill="#111827">{html.escape(labels.get(name, name))}</text>')
        legend_x += 260
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def top_rows(rows: list[dict[str, str]], category: str, metric: str, n: int = 15) -> list[dict[str, str]]:
    return sorted(
        [r for r in rows if r["category"] == category],
        key=lambda r: int(r.get(metric) or 0),
        reverse=True,
    )[:n]


def write_report(path: Path, rows: list[dict[str, str]], months: list[str], snapshot: dict) -> None:
    totals = {}
    for category in CATEGORIES:
        subset = [r for r in rows if r["category"] == category]
        totals[category] = {
            "models": len(subset),
            "downloads": sum(int(r.get("downloads") or 0) for r in subset),
            "downloads_all_time": sum(int(r.get("downloads_all_time") or 0) for r in subset),
            "likes": sum(int(r.get("likes") or 0) for r in subset),
        }

    def table(items: list[dict[str, str]]) -> str:
        trs = []
        for r in items:
            trs.append(
                "<tr>"
                f"<td>{html.escape(r['model_id'])}</td>"
                f"<td>{html.escape(r['month'])}</td>"
                f"<td>{nice_num(int(r.get('downloads_all_time') or 0))}</td>"
                f"<td>{nice_num(int(r.get('downloads') or 0))}</td>"
                f"<td>{nice_num(int(r.get('likes') or 0))}</td>"
                "</tr>"
            )
        return "\n".join(trs)

    body = f"""<!doctype html>
<html>
<head>
  <meta charset=\"utf-8\">
  <title>Hugging Face uncensored/heretic model popularity snapshot</title>
  <style>
    :root {{ color-scheme: light; background: #ffffff; }}
    html, body {{ background: #ffffff; }}
    body {{ font-family: Inter, Arial, sans-serif; margin: 32px; color: #111827; }}
    h1 {{ font-size: 28px; margin-bottom: 8px; }}
    h2 {{ margin-top: 32px; }}
    .note {{ color: #4b5563; max-width: 980px; line-height: 1.45; }}
    .grid {{ display: grid; grid-template-columns: repeat(4, minmax(140px, 1fr)); gap: 12px; max-width: 1000px; }}
    .metric {{ border: 1px solid #e5e7eb; border-radius: 6px; padding: 12px; }}
    .metric b {{ display: block; font-size: 22px; margin-top: 6px; }}
    img {{ max-width: 100%; display: block; margin: 20px 0; border: 1px solid #e5e7eb; }}
    table {{ border-collapse: collapse; font-size: 13px; width: 100%; max-width: 1100px; }}
    th, td {{ border-bottom: 1px solid #e5e7eb; padding: 8px; text-align: left; vertical-align: top; }}
    th {{ background: #f9fafb; }}
    code {{ background: #f3f4f6; padding: 1px 4px; border-radius: 4px; }}
  </style>
</head>
<body>
  <h1>Hugging Face uncensored/heretic model popularity snapshot</h1>
  <p class=\"note\">Snapshot collected at {html.escape(snapshot['collected_at_utc'])}. Time axis is model creation month from {months[0]} through {months[-1]}. Hugging Face API counters are current point-in-time values, so download plots are current popularity by model cohort rather than historical downloads in that month.</p>
  <p class=\"note\"><b>Interpretation note:</b> the uncensored/heretic set counts Hugging Face repos whose model ID or tags match the keyword set. These are mostly finetunes, merges, quantizations, and variants. The denominator is now all LLM-ish Hugging Face model repos found through text-generation-style and GGUF/llama.cpp filters, including official, unofficial, finetune, merge, and quant repos.</p>

  <h2>Totals</h2>
  <div class=\"grid\">
    <div class=\"metric\">All LLM-ish models<b>{totals['all_llmish_models']['models']:,}</b></div>
    <div class=\"metric\">Uncensored/heretic models<b>{totals['uncensored_or_heretic_keyword']['models']:,}</b></div>
    <div class=\"metric\">Uncensored share of models<b>{(totals['uncensored_or_heretic_keyword']['models'] / totals['all_llmish_models']['models'] * 100 if totals['all_llmish_models']['models'] else 0):.1f}%</b></div>
    <div class=\"metric\">Uncensored share of all-time downloads<b>{(totals['uncensored_or_heretic_keyword']['downloads_all_time'] / totals['all_llmish_models']['downloads_all_time'] * 100 if totals['all_llmish_models']['downloads_all_time'] else 0):.1f}%</b></div>
    <div class=\"metric\">All all-time downloads<b>{nice_num(totals['all_llmish_models']['downloads_all_time'])}</b></div>
    <div class=\"metric\">Uncensored all-time downloads<b>{nice_num(totals['uncensored_or_heretic_keyword']['downloads_all_time'])}</b></div>
    <div class=\"metric\">All rolling downloads<b>{nice_num(totals['all_llmish_models']['downloads'])}</b></div>
    <div class=\"metric\">Uncensored rolling downloads<b>{nice_num(totals['uncensored_or_heretic_keyword']['downloads'])}</b></div>
  </div>

  <h2>Plots</h2>
  <img src=\"monthly_new_models.svg\" alt=\"Monthly new models\">
  <img src=\"cumulative_models.svg\" alt=\"Cumulative model count\">
  <img src=\"rolling_downloads_by_creation_month.svg\" alt=\"Rolling downloads by creation month\">
  <img src=\"all_time_downloads_by_creation_month.svg\" alt=\"All-time downloads by creation month\">
  <img src=\"uncensored_share_of_all_llmish.svg\" alt=\"Uncensored keyword repo share of all LLM-ish new repos\">
  <img src=\"uncensored_rolling_download_share_2025_2026.svg\" alt=\"Uncensored share of rolling downloads for 2025 and 2026 creation cohorts\">
  <img src=\"uncensored_rolling_download_share.svg\" alt=\"Uncensored share of rolling downloads by creation month\">
  <img src=\"uncensored_all_time_download_share.svg\" alt=\"Uncensored share of all-time downloads by creation month\">

  <h2>Top uncensored/heretic models by all-time downloads</h2>
  <table><tr><th>Model</th><th>Created</th><th>All-time downloads</th><th>Rolling downloads</th><th>Likes</th></tr>{table(top_rows(rows, 'uncensored_or_heretic_keyword', 'downloads_all_time'))}</table>

  <h2>Top all LLM-ish models by all-time downloads</h2>
  <table><tr><th>Model</th><th>Created</th><th>All-time downloads</th><th>Rolling downloads</th><th>Likes</th></tr>{table(top_rows(rows, 'all_llmish_models', 'downloads_all_time'))}</table>

  <h2>Method</h2>
  <p class=\"note\">All-model denominator: public Hub model filters <code>{html.escape(', '.join(ALL_MODEL_FILTERS))}</code>, then retained LLM-ish/text-generation or GGUF/llama.cpp repos. Uncensored/heretic numerator: public Hub model search for <code>{html.escape(', '.join(UNCENSORED_TERMS))}</code>, then retained LLM-ish/text-generation models whose ID or tags still contain at least one term. See <code>models_snapshot.csv</code> and <code>monthly_aggregates.csv</code> for the raw snapshot and aggregate series.</p>
</body>
</html>
"""
    path.write_text(body, encoding="utf-8")


def write_inline_report(src: Path, dest: Path) -> None:
    body = src.read_text(encoding="utf-8")
    for svg_path in sorted(src.parent.glob("*.svg")):
        img = f'<img src="{svg_path.name}" alt="'
        start = body.find(img)
        if start < 0:
            continue
        end = body.find(">", start)
        if end < 0:
            continue
        svg = svg_path.read_text(encoding="utf-8")
        body = body[:start] + '<div class="svgplot">' + svg + '</div>' + body[end + 1 :]
    body = body.replace(
        "img { max-width: 100%; display: block; margin: 20px 0; border: 1px solid #e5e7eb; }",
        ".svgplot { max-width: 100%; margin: 20px 0; border: 1px solid #e5e7eb; overflow-x: auto; background: #ffffff; }\n"
        "    .svgplot svg { max-width: 100%; height: auto; display: block; }",
    )
    dest.write_text(body, encoding="utf-8")


def percent_share(numerator: list[float], denominator: list[float]) -> list[float]:
    return [(n / d * 100) if d else 0 for n, d in zip(numerator, denominator)]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="output")
    parser.add_argument("--start-month", default="2022-01")
    parser.add_argument("--keyword-limit", type=int, default=None)
    parser.add_argument("--all-limit", type=int, default=None)
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    api = HfApi()
    collected_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    all_models = fetch_all_llmish(api, args.all_limit)
    uncensored = fetch_uncensored(api, args.keyword_limit)
    rows = list(all_models.values()) + list(uncensored.values())
    rows.sort(key=lambda r: (r.month, r.category, r.model_id))
    snapshot_csv = out_dir / "models_snapshot.csv"
    write_csv(snapshot_csv, rows)
    with snapshot_csv.open("rb") as src, gzip.open(out_dir / "models_snapshot.csv.gz", "wb") as dest:
        shutil.copyfileobj(src, dest)

    valid_months = [r.month for r in rows if r.month != "unknown"]
    end_month = max(valid_months) if valid_months else args.start_month
    months = iter_months(args.start_month, end_month)
    dict_rows = read_rows(out_dir / "models_snapshot.csv")

    aggregates = {}
    for metric in ["count", "downloads", "downloads_all_time", "likes"]:
        aggregates[metric] = aggregate(dict_rows, months, metric)
    aggregates["cumulative_count"] = {
        k: cumulative(v) for k, v in aggregates["count"].items()
    }
    model_share = percent_share(
        aggregates["count"]["uncensored_or_heretic_keyword"],
        aggregates["count"]["all_llmish_models"],
    )
    rolling_download_share = percent_share(
        aggregates["downloads"]["uncensored_or_heretic_keyword"],
        aggregates["downloads"]["all_llmish_models"],
    )
    all_time_download_share = percent_share(
        aggregates["downloads_all_time"]["uncensored_or_heretic_keyword"],
        aggregates["downloads_all_time"]["all_llmish_models"],
    )
    aggregates["uncensored_keyword_sample_share"] = {"uncensored_keyword_sample_share": model_share}
    aggregates["uncensored_rolling_download_share"] = {"uncensored_rolling_download_share": rolling_download_share}
    aggregates["uncensored_all_time_download_share"] = {"uncensored_all_time_download_share": all_time_download_share}

    with (out_dir / "monthly_aggregates.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            lineterminator="\n",
            fieldnames=[
                "month",
                "uncensored_models",
                "all_llmish_models",
                "uncensored_downloads",
                "all_llmish_downloads",
                "uncensored_downloads_all_time",
                "all_llmish_downloads_all_time",
                "uncensored_likes",
                "all_llmish_likes",
                "uncensored_share_of_all_llmish_new_models_pct",
                "uncensored_share_of_rolling_downloads_pct",
                "uncensored_share_of_all_time_downloads_pct",
            ],
        )
        writer.writeheader()
        for i, month in enumerate(months):
            writer.writerow(
                {
                    "month": month,
                    "uncensored_models": int(aggregates["count"]["uncensored_or_heretic_keyword"][i]),
                    "all_llmish_models": int(aggregates["count"]["all_llmish_models"][i]),
                    "uncensored_downloads": int(aggregates["downloads"]["uncensored_or_heretic_keyword"][i]),
                    "all_llmish_downloads": int(aggregates["downloads"]["all_llmish_models"][i]),
                    "uncensored_downloads_all_time": int(aggregates["downloads_all_time"]["uncensored_or_heretic_keyword"][i]),
                    "all_llmish_downloads_all_time": int(aggregates["downloads_all_time"]["all_llmish_models"][i]),
                    "uncensored_likes": int(aggregates["likes"]["uncensored_or_heretic_keyword"][i]),
                    "all_llmish_likes": int(aggregates["likes"]["all_llmish_models"][i]),
                    "uncensored_share_of_all_llmish_new_models_pct": round(model_share[i], 2),
                    "uncensored_share_of_rolling_downloads_pct": round(rolling_download_share[i], 2),
                    "uncensored_share_of_all_time_downloads_pct": round(all_time_download_share[i], 2),
                }
            )

    svg_line_chart(out_dir / "monthly_new_models.svg", "New models per creation month", months, aggregates["count"], "models", log_y=False)
    svg_line_chart(out_dir / "cumulative_models.svg", "Cumulative models by creation month", months, aggregates["cumulative_count"], "models", log_y=False)
    svg_line_chart(out_dir / "rolling_downloads_by_creation_month.svg", "Current rolling downloads by creation month", months, aggregates["downloads"], "downloads", log_y=True)
    svg_line_chart(out_dir / "all_time_downloads_by_creation_month.svg", "All-time downloads by creation month", months, aggregates["downloads_all_time"], "downloads", log_y=True)
    svg_line_chart(
        out_dir / "uncensored_share_of_all_llmish.svg",
        "Uncensored keyword repo share of all LLM-ish new repos",
        months,
        aggregates["uncensored_keyword_sample_share"],
        "share of all LLM-ish monthly repos (%)",
        log_y=False,
    )
    svg_line_chart(
        out_dir / "uncensored_rolling_download_share.svg",
        "Uncensored share of rolling downloads by creation month",
        months,
        aggregates["uncensored_rolling_download_share"],
        "share of all LLM-ish rolling downloads (%)",
        log_y=False,
    )
    focused_indices = [
        i for i, month in enumerate(months) if "2025-01" <= month <= "2026-12"
    ]
    if focused_indices:
        svg_line_chart(
            out_dir / "uncensored_rolling_download_share_2025_2026.svg",
            "Uncensored share of rolling downloads: 2025-2026 creation cohorts",
            [months[i] for i in focused_indices],
            {
                "uncensored_rolling_download_share": [
                    rolling_download_share[i] for i in focused_indices
                ]
            },
            "share of all LLM-ish rolling downloads (%)",
            log_y=False,
        )
    svg_line_chart(
        out_dir / "uncensored_all_time_download_share.svg",
        "Uncensored share of all-time downloads by creation month",
        months,
        aggregates["uncensored_all_time_download_share"],
        "share of all LLM-ish all-time downloads (%)",
        log_y=False,
    )

    snapshot = {
        "collected_at_utc": collected_at,
        "uncensored_terms": UNCENSORED_TERMS,
        "all_model_filters": ALL_MODEL_FILTERS,
        "llm_pipelines": sorted(LLM_PIPELINES),
        "models_total": len(rows),
        "uncensored_models": len(uncensored),
        "all_llmish_models": len(all_models),
        "start_month": args.start_month,
        "end_month": end_month,
    }
    (out_dir / "snapshot_metadata.json").write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    report_path = out_dir / "report.html"
    write_report(report_path, dict_rows, months, snapshot)
    write_inline_report(report_path, out_dir / "report_inline.html")
    print(json.dumps(snapshot, indent=2))


if __name__ == "__main__":
    main()
