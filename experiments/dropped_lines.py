"""The lines the line-role trees drop, read again: labelled data for a decision that brings a
real line back. On a poor scan tesseract pads short dialogue lines with junk from the page's
edge ('Then I said, "Yes." Re') and the trees drop them as print noise; glm-ocr reads them
clean (the Bantam scan, decisions.md 2026-12-10).

For each golden slice (tuning and validation, never a first look): a warm build (Ollama's
address dead, so nothing but cached answers), every line the trees mark artifact that holds a
letter read by glm-ocr (cached in the book's `stages/dropped-reading.json`), and labelled 1 where
that reading stands in the reference between the neighbouring kept lines' reference words: exactly,
or for a reading of NEAR_LETTERS letters or more, a passage there scoring NEAR or more (a misread
letter or a run of repeated letters counted differently still leaves a real line).

    uv run python experiments/dropped_lines.py [<book> …]

Writes `work/probes/dropped-lines/<book>.json` (`DROPPED_OUT` names another folder), one row per
dropped line, with the reference window it was labelled against. DROPPED_BOOKS names
another folder holding the books (a copy, where a run in flight reads the books' caches).
# resumes: a book's rows are written when it ends, its readings saved every few lines; a stop loses the book's build (minutes, warm)
# models: glm-ocr:bf16
"""

import json
import os
import re
import sys
from pathlib import Path

from rapidfuzz import fuzz

from roboscriptorium import bench, errata, pipeline, readers
from roboscriptorium.book import Book
from roboscriptorium.config import Settings
from roboscriptorium.disagreements import patch
from roboscriptorium.files import write_atomic
from roboscriptorium.golden import scoring
from roboscriptorium.golden.align import align
from roboscriptorium.golden.manifest import Golden
from roboscriptorium.golden.reference import load_chapters
from roboscriptorium.ir import SourceRef

OUT = Path(os.environ.get("DROPPED_OUT", "work/probes/dropped-lines"))
LIVE = os.environ.get("PROBE_OLLAMA", "http://127.0.0.1:11434")
# Reference characters searched past either neighbour: the aligner's words can sit a little off.
# Between two neighbours both found, only the gap between them and a few characters either side:
# where the neighbours sit side by side in the reference, nothing belongs between them, and a
# short read ("the", "to") or a caption quoting a nearby sentence must not match by chance.
SLACK = 300
TIGHT = 8
# How much of a line's length the gap must hold (the aligner's words can sit a little off).
ROOM = 0.6
# A reading this long that matches a passage of its window this closely (rapidfuzz's partial
# ratio, 0–100) is the print's line read with a slip.
NEAR_LETTERS = 8
NEAR = 88


def norm(text: str) -> str:
    text = text.lower().replace("’", "").replace("'", "")
    return re.sub(r"\s+", " ", re.sub(r"[^\w ]", " ", text)).strip()


def fits(said: str, lo: int, hi: int, pinned: bool) -> bool:
    """Whether the gap between two found neighbours has room for the line: where they sit side
    by side in the reference, nothing belongs between them, however well a short read ("to")
    matches the words around."""
    return not pinned or (hi - lo - 2 * TIGHT) >= ROOM * len(said)


def in_print(said: str, window: str, pinned: bool = True) -> bool:
    """Whether a normalised reading stands in its window of the normalised reference. A close
    match counts only in a window pinned between two kept lines: an open one reaches the
    book's first or last pages, where a contents line matches the heading it lists."""
    letters = len(said.replace(" ", ""))
    if letters < 2:
        return False
    if said in window:
        return True
    return pinned and letters >= NEAR_LETTERS and fuzz.partial_ratio(said, window) >= NEAR


def book_rows(spec: str) -> list[dict]:
    name, pages, chapters = (spec.split(":") + ["", ""])[:3]
    book = Book.load(Path(os.environ.get("DROPPED_BOOKS", "work")) / name)
    settings = Settings.from_env()
    stages = pipeline.run(book, pages=scoring.page_range(pages or None), settings=settings)
    roles = stages.model_roles or {}
    dropped = {
        SourceRef(p.number, i)
        for p in stages.pages
        for i, ln in enumerate(p.lines)
        if (r := roles.get(SourceRef(p.number, i))) is not None
        and r.role == "artifact"
        and any(c.isalpha() for c in ln.text)
    }
    if not dropped:
        return []
    read = readers.line_readings(
        book.source, stages.pages, dropped, settings.ocr_model, LIVE,
        book.stages / "dropped-reading.json",
    )  # fmt: skip
    reference = errata.as_printed(
        load_chapters(Golden.load(book.golden).text_dir),
        errata.printed_only(errata.load(book.root)),
    )
    if span := scoring.page_range(chapters or None):
        reference = reference[span[0] - 1 : span[1]]
    reference, _ = patch(reference, scoring.verdicts(book))
    truth = align(stages.pages, reference)
    # The reference in reading order, and the same with its headings masked: a dropped line
    # counts as print only where the paragraphs hold it, so a heading or a running head the
    # trees dropped stays out (it is no body line to bring back).
    pieces = []
    for c in reference:
        pieces += [(norm(c.heading), True), (norm(" ".join(c.paragraphs)), False)]
    pieces = [(s, h) for s, h in pieces if s]
    text = " ".join(s for s, _ in pieces)
    body = " ".join("#" * len(s) if h else s for s, h in pieces)
    order = [SourceRef(p.number, i) for p in stages.pages for i in range(len(p.lines))]
    kept = [
        k for k, ref in enumerate(order)
        if ref not in dropped and (t := truth.get(ref)) is not None and t.truth.strip()
    ]  # fmt: skip
    # Each kept line's place in the reference, sought in reading order from the last one found,
    # so a short line ("Yes.") is not taken for its first appearance in the book.
    found: dict[int, tuple[int, int]] = {}
    cursor = 0
    for j in kept:
        want = norm(truth[order[j]].truth)
        at = text.find(want, cursor) if want else -1
        if at >= 0:
            found[j] = (at, at + len(want))
            cursor = at
    rows = []
    for k, ref in enumerate(order):
        if ref not in dropped:
            continue
        before = next((j for j in reversed(kept) if j < k and j in found), None)
        after = next((j for j in kept if j > k and j in found), None)
        pinned = before is not None and after is not None and found[before][1] <= found[after][0]
        if pinned:
            lo = max(0, found[before][1] - TIGHT)
            hi = min(len(text), found[after][0] + TIGHT)
        else:
            lo = max(0, found[before][0] - SLACK) if before is not None else 0
            hi = min(len(text), found[after][1] + SLACK) if after is not None else len(text)
        reading = read.get(ref, "")
        said = norm(reading)
        page = next(p for p in stages.pages if p.number == ref.page)
        line = page.lines[ref.line]
        role = roles[ref]
        rows.append({
            "page": ref.page, "line": ref.line, "lines": len(page.lines),
            "x0": line.x0, "x1": line.x1, "y0": line.y0, "y1": line.y1,
            "width": page.width, "height": page.height,
            "layer": line.text, "reading": reading, "p_body": role.p_body, "rule": role.rule,
            "window": [lo, hi], "pinned": pinned,
            "label": int(in_print(said, body[lo:hi], pinned) and fits(said, lo, hi, pinned)),
        })  # fmt: skip
    return rows


if __name__ == "__main__":
    specs = [*bench.SETS["tuning"], *bench.SETS["validation"]]
    wanted = set(sys.argv[1:])
    OUT.mkdir(parents=True, exist_ok=True)
    for spec in specs:
        name = spec.split(":")[0]
        out = OUT / f"{name}.json"
        if (wanted and name not in wanted) or out.exists():
            continue
        rows = book_rows(spec)
        write_atomic(out, json.dumps(rows, ensure_ascii=False))
        print(
            f"{name}: {len(rows)} dropped, {sum(r['label'] for r in rows)} in the print", flush=True
        )
