"""Paint a yellow background under the revision text of main_highlighted.pdf.

main_highlighted.tex sets revised text in the marker color RGB (2,0,0), which prints
as black. This script finds every glyph span in that color and draws a filled yellow
box beneath it (in the page content, not as an annotation, so it prints and shows in
every viewer). Needs PyMuPDF, which is not a project dependency:
    pip install pymupdf
    python make_highlighted.py main_highlighted.pdf main_highlighted.pdf
"""

from __future__ import annotations

import sys

import pymupdf

MARKER = 0x020000
YELLOW = (1.0, 0.95, 0.35)


def line_boxes(page: pymupdf.Page) -> list[pymupdf.Rect]:
    """One box per run of marker-colored spans on the same text line."""
    boxes: list[pymupdf.Rect] = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            current: pymupdf.Rect | None = None
            for span in line["spans"]:
                if span["color"] == MARKER and span["text"].strip():
                    rect = pymupdf.Rect(span["bbox"])
                    current = rect if current is None else current | rect
                elif span["text"].strip() and current is not None:
                    boxes.append(current)
                    current = None
            if current is not None:
                boxes.append(current)
    return boxes


def main(src: str, dst: str) -> int:
    doc = pymupdf.open(src)
    total = 0
    for page in doc:
        for box in line_boxes(page):
            page.draw_rect(
                box + (-0.6, -0.3, 0.6, 0.3), color=None, fill=YELLOW, overlay=False
            )
            total += 1
    doc.save(dst, incremental=src == dst, encryption=pymupdf.PDF_ENCRYPT_KEEP)
    print(f"{dst}: {total} highlighted line segments")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], sys.argv[2]))
