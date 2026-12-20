#!/usr/bin/env python3
"""Fetch live model pricing from https://cornerapi.com/en/pricing."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.request

PRICING_URL = "https://cornerapi.com/en/pricing"


def strip_tags(fragment: str) -> str:
    text = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def parse_rate_cell(cell_html: str) -> dict[str, str]:
    text = strip_tags(cell_html)
    return {"summary": text}


def parse_pricing_html(page_html: str) -> dict:
    note_match = re.search(
        r'<p class="catalog-note">(.*?)</p>', page_html, re.S
    )
    updated_note = strip_tags(note_match.group(1)) if note_match else ""

    models: list[dict[str, str]] = []
    # Match each provider section inside #text
    text_sec_match = re.search(
        r'<section id="text">(.*?)(?:<section id="image"|$)', page_html, re.S
    )
    text_sec = text_sec_match.group(1) if text_sec_match else page_html

    provider_blocks = re.findall(
        r'<section class="catalog-price-section">(.*?)</section>', text_sec, re.S
    )
    for block in provider_blocks:
        h3_match = re.search(r"<h3[^>]*>(.*?)</h3>", block, re.S)
        provider = strip_tags(h3_match.group(1)) if h3_match else "Unknown"

        tbody_match = re.search(r"<tbody>(.*?)</tbody>", block, re.S)
        if not tbody_match:
            continue

        for row_html in re.findall(r"<tr>(.*?)</tr>", tbody_match.group(1), re.S):
            th_match = re.search(r"<th[^>]*>(.*?)</th>", row_html, re.S)
            tds = re.findall(r"<td[^>]*>(.*?)</td>", row_html, re.S)
            if not th_match or len(tds) < 3:
                continue

            th_html = th_match.group(1)
            code_match = re.search(r"<code>(.*?)</code>", th_html, re.S)
            model_id = strip_tags(code_match.group(1)) if code_match else ""

            status_match = re.search(
                r'<span class="catalog-status[^"]*">(.*?)</span>', th_html, re.S
            )
            status = strip_tags(status_match.group(1)) if status_match else ""

            name_only_html = re.sub(r"<small>.*?</small>", "", th_html, flags=re.S)
            name_only_html = re.sub(
                r'<span class="catalog-status[^"]*">.*?</span>',
                "",
                name_only_html,
                flags=re.S,
            )
            display_name = strip_tags(name_only_html)

            models.append(
                {
                    "provider": provider,
                    "name": display_name,
                    "model_id": model_id,
                    "status": status,
                    "input": parse_rate_cell(tds[0])["summary"],
                    "cache_read": parse_rate_cell(tds[1])["summary"],
                    "output": parse_rate_cell(tds[2])["summary"],
                }
            )

    return {
        "source": PRICING_URL,
        "note": updated_note,
        "models": models,
    }


def fetch_pricing(timeout: float = 15.0) -> dict:
    req = urllib.request.Request(
        PRICING_URL,
        headers={"User-Agent": "cornerapi-skills/0.1 (+https://cornerapi.com)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
    return parse_pricing_html(raw)


def print_table(data: dict) -> None:
    print(f"Source: {data['source']}")
    if data["note"]:
        print(f"Note:   {data['note']} (USD per 1M tokens)")
    print()
    headers = ["Provider", "Model ID", "Status", "Input", "Cache Read", "Output"]
    rows = [
        [
            m["provider"],
            m["model_id"],
            m["status"],
            m["input"],
            m["cache_read"],
            m["output"],
        ]
        for m in data["models"]
    ]
    if not rows:
        print("No models matched.")
        return

    print("| " + " | ".join(headers) + " |")
    print("| " + " | ".join("---" for _ in headers) + " |")
    for r in rows:
        print("| " + " | ".join(r) + " |")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fetch live CornerAPI model pricing vs official rates."
    )
    parser.add_argument(
        "--provider",
        help="Filter by provider name (case-insensitive substring, e.g. deepseek, z.ai, moonshot, alibaba).",
    )
    parser.add_argument(
        "--available-only",
        action="store_true",
        help="Show only models currently marked Available.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output JSON instead of Markdown table.",
    )
    args = parser.parse_args()

    try:
        data = fetch_pricing()
    except (urllib.error.URLError, TimeoutError) as exc:
        print(f"Error fetching {PRICING_URL}: {exc}", file=sys.stderr)
        return 1

    models = data["models"]
    if args.provider:
        q = args.provider.lower()
        models = [m for m in models if q in m["provider"].lower() or q in m["model_id"].lower()]
    if args.available_only:
        models = [m for m in models if m["status"].lower() == "available"]
    data["models"] = models

    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print_table(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
