"""The render judge's raw measures at every labelled place of the trust data, for an
arbiter that reads them as numbers rather than as one vote: each version's whole-word fit
(`rendercheck.fits`, as the judge draws it) and, between the best-fitting version and each
rival, the difference-zone score (`rendercheck.mark_differ`: the scan against both drawings
only where they differ). No models.

    uv run python experiments/render_measures.py <book> [<book> …]

Reads the trust data in `work/probes/ocr-trust` (or `ROBO_TRUST_DATA`); writes
`work/probes/render-measures/<book>.json` (or under `ROBO_RENDER_MEASURES`): per place `"page|line|start"`,
`{"fits": [...], "zone": [...]}` (zone per version against the best fit's version, the
best's own against the runner-up; null where the drawings don't differ). A book already
written is skipped; a stop loses the book in flight.
"""

import json
import os
import sys
from pathlib import Path

import pymupdf

from roboscriptorium import pdf as pdflayer
from roboscriptorium import rendercheck
from roboscriptorium.book import Book
from roboscriptorium.config import Settings
from roboscriptorium.files import write_atomic

DATA = Path(os.environ.get("ROBO_TRUST_DATA", "work/probes/ocr-trust"))
OUT = Path(os.environ.get("ROBO_RENDER_MEASURES", "work/probes/render-measures"))


def measure(name: str) -> None:
    out = OUT / f"{name}.json"
    if out.exists():
        print(f"{name}: kept")
        return
    rows = [r for r in json.loads((DATA / f"{name}.json").read_text()) if r["settled"]]
    book = Book.load(Path("work") / name)
    library = Path(Settings.from_env().fonts)
    found = rendercheck.match(book.source, [], library, book.stages / "typeface.json", book.typeface)
    italic = rendercheck.Face.from_file(library / found.file, italic=True)
    upright = rendercheck.Face(italic._load, italic.figures)
    texts = {}
    tl = book.stages / "text-layer.json"
    if tl.exists():
        for p in json.loads(tl.read_text())["pages"]:
            texts[p["number"]] = pdflayer.PageText(
                p["number"], p["width"], p["height"],
                [pdflayer.Line(**{k: v for k, v in ln.items() if k in pdflayer.Line.__dataclass_fields__})
                 for ln in p["lines"]],
            )  # fmt: skip
    measures = {}
    with pymupdf.open(book.source) as doc:
        for r in rows:
            s = r["suspect"]
            versions = [s["ours"], *s["others"]]
            ink = rendercheck.place_ink(doc[s["page"] - 1], s["box"], texts.get(s["page"]), s.get("span"))
            if ink is None:
                continue
            face = italic if rendercheck.italic_tells(versions) else upright
            fits = [float(f) for f in rendercheck.fits(face, found.spread, found.size, ink, versions)]
            order = sorted(range(len(versions)), key=lambda i: -fits[i])
            best, second = order[0], order[1]
            zone = []
            for i, v in enumerate(versions):
                rival = versions[second] if i == best else versions[best]
                z = rendercheck.mark_differ(face, found, ink, v, rival) if v != rival else None
                zone.append(None if z is None else round(float(z), 4))
            measures[f"{s['page']}|{s['line']}|{s['start']}"] = {
                "fits": [round(f, 4) for f in fits],
                "zone": zone,
            }
    OUT.mkdir(parents=True, exist_ok=True)
    write_atomic(out, json.dumps(measures))
    print(f"{name}: {len(measures)} places")


if __name__ == "__main__":
    for name in sys.argv[1:]:
        measure(name)
