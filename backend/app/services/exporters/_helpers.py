"""Helpers shared by exporters."""
from __future__ import annotations

import io
import os
import re
from typing import Any, Iterable

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ...models.business_plan import BPSection, SECTION_LABELS


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def _md_to_html(md: str) -> str:
    """Lightweight Markdown -> HTML conversion (headings, bullets, paragraphs)."""
    lines = md.splitlines()
    html: list[str] = []
    in_list = False

    def close_list():
        nonlocal in_list
        if in_list:
            html.append("</ul>")
            in_list = False

    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            close_list()
            html.append("")
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            close_list()
            level = len(m.group(1))
            html.append(f"<h{level}>{_escape(m.group(2).strip())}</h{level}>")
            continue
        if re.match(r"^\s*[-*]\s+", line):
            if not in_list:
                html.append("<ul>")
                in_list = True
            text = re.sub(r"^\s*[-*]\s+", "", line)
            html.append(f"<li>{_inline_md(text)}</li>")
            continue
        close_list()
        html.append(f"<p>{_inline_md(line)}</p>")
    close_list()
    return "\n".join(html)


def _inline_md(text: str) -> str:
    text = _escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", text)
    return text


def _escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def build_chart_png(years: list[dict[str, Any]], metric: str, color: str) -> bytes:
    labels = [y["year_label"] for y in years]
    values = [y.get(metric, 0) or 0 for y in years]
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.bar(labels, values, color=color)
    ax.set_title(metric.replace("_", " ").capitalize())
    ax.set_ylabel("€")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=140)
    plt.close(fig)
    return buf.getvalue()


def sections_in_order(sections: dict[str, Any]) -> Iterable[tuple[str, str]]:
    for s in [b.value for b in BPSection]:
        sec = sections.get(s) or {}
        yield SECTION_LABELS.get(s, s), sec.get("content", "")
