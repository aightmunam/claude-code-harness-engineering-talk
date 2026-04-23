#!/usr/bin/env python3
"""Convert the presenterm deck to a Marp-flavored Markdown file.

Reads  claude-code-talk.md  (presenterm syntax)
Writes build/slides.md       (Marp syntax)

Supported presenterm directives:
  <!-- end_slide -->          -> slide separator
  <!-- jump_to_middle -->     -> Marp _class: lead
  <!-- font_size: N -->       -> Marp _class: bigger (N>=2) or big
  <!-- pause -->              -> dropped (web slides reveal at once)
  <!-- column_layout: [...] --> + column: N + reset_layout -> HTML flex grid
  ![image:width:N%](src)      -> <img src="src" width="N%">
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

SRC = Path("claude-code-talk.md")
OUT = Path("build/slides.md")

MARP_HEADER = """---
marp: true
theme: default
paginate: true
title: "Shipping with Claude Code"
style: |
  section {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 26px;
  }
  section.lead { text-align: center; }
  section.lead h1 { font-size: 2.4em; }
  section.big   { font-size: 34px; }
  section.bigger { font-size: 44px; }
  .columns {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2rem;
    align-items: start;
  }
  img { max-height: 40vh; }
  blockquote { border-left: 4px solid #888; padding-left: 0.8em; color: #444; }
---

"""


def convert_image(line: str) -> str:
    return re.sub(
        r"!\[image:width:(\d+)%\]\(([^)]+)\)",
        r'<img src="\2" width="\1%">',
        line,
    )


def convert_slide(body: str) -> str:
    """Convert one presenterm slide body to Marp-compatible Markdown."""
    lines = body.splitlines()
    directives: list[str] = []
    out: list[str] = []
    columns: list[list[str]] = [[], []]
    col_idx: int | None = None
    in_cols = False

    def flush_columns():
        nonlocal in_cols, col_idx
        if not in_cols:
            return
        out.append("")
        out.append('<div class="columns">')
        out.append("<div>")
        out.append("")
        out.extend(columns[0])
        out.append("")
        out.append("</div>")
        out.append("<div>")
        out.append("")
        out.extend(columns[1])
        out.append("")
        out.append("</div>")
        out.append("</div>")
        out.append("")
        columns[0].clear()
        columns[1].clear()
        in_cols = False
        col_idx = None

    for raw in lines:
        line = raw

        if re.match(r"\s*<!--\s*jump_to_middle\s*-->\s*$", line):
            directives.append("<!-- _class: lead -->")
            continue
        if re.match(r"\s*<!--\s*pause\s*-->\s*$", line):
            continue

        m = re.match(r"\s*<!--\s*font_size:\s*(\d+)\s*-->\s*$", line)
        if m:
            size = int(m.group(1))
            cls = "bigger" if size >= 3 else "big"
            directives.append(f"<!-- _class: {cls} -->")
            continue

        if re.match(r"\s*<!--\s*column_layout:.*-->\s*$", line):
            in_cols = True
            col_idx = None
            continue

        m = re.match(r"\s*<!--\s*column:\s*(\d+)\s*-->\s*$", line)
        if m:
            col_idx = int(m.group(1))
            continue

        if re.match(r"\s*<!--\s*reset_layout\s*-->\s*$", line):
            flush_columns()
            continue

        line = convert_image(line)

        if in_cols and col_idx is not None:
            columns[col_idx].append(line)
        elif in_cols and col_idx is None:
            # content between column_layout and first column: directive — rare,
            # fall through to the main slide body
            out.append(line)
        else:
            out.append(line)

    # Slide ended without reset_layout — flush anyway
    flush_columns()

    parts: list[str] = []
    if directives:
        parts.extend(directives)
        parts.append("")
    parts.extend(out)
    return "\n".join(parts).strip("\n") + "\n"


def main() -> int:
    if not SRC.exists():
        print(f"error: {SRC} not found (run from repo root)", file=sys.stderr)
        return 1

    text = SRC.read_text()

    # Strip presenterm YAML frontmatter
    fm = re.match(r"---\n.*?\n---\n", text, re.DOTALL)
    if fm:
        text = text[fm.end():]

    # Split on slide breaks
    raw_slides = re.split(r"\n?<!--\s*end_slide\s*-->\n?", text)
    slides = [convert_slide(s) for s in raw_slides if s.strip()]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(MARP_HEADER + "\n---\n\n".join(slides))
    print(f"wrote {OUT} ({len(slides)} slides)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
