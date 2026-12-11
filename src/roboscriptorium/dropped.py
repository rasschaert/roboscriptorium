"""Lines the line-role trees drop as print noise, read again and brought back where the reading
says they are print.

On a poor scan the first reader (tesseract) pads a short line with junk from the page's edge
('Then I said, "Yes." Re') and the trees, seeing the junk, drop the line; glm-ocr reads the same
crop clean ('Then I said, "Yes."'). Its answer to real noise has no words ('```markdown', '---',
a lone digit). A decision trained on the golden books' dropped lines, each labelled by whether
its reading stands in the reference (`experiments/dropped_lines.py`, `train_dropped.py`), weighs
the reading's shape against the line's place on the page.
"""

import difflib
import pickle
import re
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

from roboscriptorium.files import write_atomic
from roboscriptorium.ir import SourceRef
from roboscriptorium.pdf import PageText
from roboscriptorium.roles import LineRole

MODEL_VERSION = 1
QUOTES = "\"'‘’“”„«»"
FEATURES = (
    "letters", "words", "known", "quotes", "starts_like_text", "ends_like_text", "fence",
    "number", "layer_letters", "layer_similarity", "p_body", "first", "last", "position",
    "left", "right", "in_figure", "in_text",
)  # fmt: skip
# How sure the decision must be that a line is print before it is brought back.
KEEP_AT = 0.5
RULE = "dropped-read"


@dataclass(frozen=True)
class Keeper:
    model: object


def features(
    reading: str, layer: str, p_body: float, line: int, lines: int, x0: float, x1: float,
    width: float, knows, place: tuple[float, float] = (0.0, 0.0),
) -> list[float]:  # fmt: skip
    """A dropped line as the decision sees it: glm-ocr's `reading`, the first reader's `layer`
    text, the trees' p(body), its place on the page and in the spotter's regions (`place`);
    `knows` says whether the book's word list holds a word."""
    reading, layer = reading.strip(), layer.strip()
    words = re.findall(r"[^\W\d_]+", reading)
    return [
        float(sum(c.isalpha() for c in reading)),
        float(len(words)),
        sum(bool(knows(w)) for w in words) / len(words) if words else 0.0,
        float(any(c in QUOTES for c in reading)),
        float(bool(reading) and (reading[0].isupper() or reading[0] in QUOTES)),
        float(bool(reading) and reading[-1] in ".,!?;:" + QUOTES),
        float(reading.startswith("```") or reading.startswith("---")),
        float(bool(reading) and all(c.isdigit() or c in " .-" for c in reading)),
        float(sum(c.isalpha() for c in layer)),
        difflib.SequenceMatcher(None, layer.lower(), reading.lower()).ratio(),
        p_body,
        float(line == 0),
        float(line == lines - 1),
        line / max(1, lines - 1),
        x0 / width if width else 0.0,
        x1 / width if width else 0.0,
        *place,
    ]


def place(line, regions) -> tuple[float, float]:
    """Whether the middle of a line stands in a figure the spotter marked (a screenshot's or a
    drawing's words, which the book's text doesn't carry), and in a block of plain text."""
    cx, cy = (line.x0 + line.x1) / 2, (line.y0 + line.y1) / 2

    def inside(label: str) -> float:
        return float(
            any(
                r.label == label and not r.turned and r.x0 <= cx <= r.x1 and r.y0 <= cy <= r.y1
                for r in regions or ()
            )
        )

    return inside("figure"), inside("plain text")


def candidates(pages: list[PageText], roles: dict[SourceRef, LineRole]) -> set[SourceRef]:
    """The lines the trees drop that hold a letter: those worth reading again."""
    return {
        ref
        for p in pages
        for i, line in enumerate(p.lines)
        if (role := roles.get(ref := SourceRef(p.number, i))) is not None
        and role.role == "artifact"
        and role.rule in ("trees", "trees-kept")
        and any(c.isalpha() for c in line.text)
    }


def rescue(
    pages: list[PageText],
    roles: dict[SourceRef, LineRole],
    readings: dict[SourceRef, str],
    keeper: Keeper,
    knows,
    regions: dict | None = None,
) -> tuple[list[PageText], dict[SourceRef, LineRole]]:
    """New pages and roles with each dropped line the decision calls print made body, its text
    the reading's. Lines keep their positions, so every role stays keyed where it was."""
    refs = sorted((ref for ref in readings if ref in roles), key=lambda r: (r.page, r.line))
    if not refs:
        return pages, roles
    by_number = {p.number: p for p in pages}
    rows = []
    for ref in refs:
        page = by_number[ref.page]
        line = page.lines[ref.line]
        rows.append(
            features(
                readings[ref],
                line.text,
                roles[ref].p_body,
                ref.line,
                len(page.lines),
                line.x0,
                line.x1,
                page.width,
                knows,
                place(line, (regions or {}).get(ref.page)),
            )  # fmt: skip
        )
    p = keeper.model.predict_proba(np.array(rows))[:, 1]
    # A line inside a marked picture stays out: the tuning books' pictures read as garbage, so the
    # trees can't learn that a screenshot's clean words aren't the book's.
    figure = FEATURES.index("in_figure")
    kept = {
        ref: float(q)
        for ref, q, row in zip(refs, p, rows, strict=True)
        if q >= KEEP_AT and not row[figure]
    }
    if not kept:
        return pages, roles
    out_roles = dict(roles)
    out_pages = []
    for page in pages:
        here = {ref.line: ref for ref in kept if ref.page == page.number}
        if not here:
            out_pages.append(page)
            continue
        lines = list(page.lines)
        for i, ref in here.items():
            lines[i] = replace(lines[i], text=" ".join(readings[ref].split()))
            out_roles[ref] = LineRole("body", kept[ref], kept[ref], RULE)
        out_pages.append(replace(page, lines=lines))
    return out_pages, out_roles


def save(keeper: Keeper, path: Path) -> None:
    blob = {"version": MODEL_VERSION, "features": FEATURES, "model": keeper.model}
    write_atomic(path, pickle.dumps(blob))


def load(path: Path) -> Keeper | None:
    """The saved decision, or None where there is none; one trained on other features
    raises: it has to be retrained."""
    if not path.exists():
        return None
    blob = pickle.loads(path.read_bytes())
    if blob.get("version") != MODEL_VERSION or tuple(blob.get("features", ())) != FEATURES:
        raise ValueError(
            f"The dropped-line decision {path} was trained on other features: retrain it."
        )
    return Keeper(blob["model"])
