"""Render and compare on a stop or comma and a closing quote in either order, on the tuning
books' own words: which drawings of the two orders let the fit pick the print.

A word of the text layer ending in a stop and a closing quote ("Rijn’." or "Rijn.’")
whose spelling the golden reference has, and whose swapped order it doesn't, is a
labelled place: the reference's word against its swap. Each version is drawn plain and
with its last mark pulled back over the one before by each of `rendercheck.KERNS`;
the configurations compared choose which of those drawings each order may use. No models.

    uv run python experiments/probe_render_quote_kern.py [book …] [--per N]
    uv run python experiments/probe_render_quote_kern.py --report
    uv run python experiments/probe_render_quote_kern.py --offered pieter-daens

`--offered` takes a book's places where Qwen 4 offered the other order instead
(`experiments/probe_render_quote_order.py`), the print's order the one every line reader has.

Writes work/probes/render-quote-kern/<book>.json; a book already written is skipped.
"""

import html
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pymupdf
from scipy.signal import fftconvolve

from roboscriptorium import bench, rendercheck
from roboscriptorium import pdf as pdflayer
from roboscriptorium.book import Book
from roboscriptorium.config import Settings
from roboscriptorium.rendercheck import RENDER_PX, STRETCHES, _BLUR, _picture, _spread

OUT = Path("work/probes/render-quote-kern")
KERNS = (0.0, *rendercheck.KERNS)
CLOSE = "’”'\""
STOPS = ".,"
_END = re.compile(rf"^\w.*?(?:[{CLOSE}][{STOPS}]|[{STOPS}][{CLOSE}])$")
# Which kerned drawings each order may use: (stop then quote, quote then stop).
CONFIGS = {
    "today": (rendercheck.KERNS, ()),
    "plain": ((), ()),
    "stop-quote 0.12": ((-0.12,), ()),
    "both 0.12": ((-0.12,), (-0.12,)),
    "both 0.12, 0.22": ((-0.12, -0.22), (-0.12, -0.22)),
    "both all": (rendercheck.KERNS, rendercheck.KERNS),
    "today, quote-stop 0.12": (rendercheck.KERNS, (-0.12,)),
    "sq .12 .22, qs .12": ((-0.12, -0.22), (-0.12,)),
}


def fold(word: str) -> str:
    return re.sub(r"[‘’']", "'", re.sub(r"[“”\"]", '"', word))


def swap(word: str) -> str:
    return word[:-2] + word[-1] + word[-2]


def stop_first(word: str) -> bool:
    return word[-2] in STOPS


def reference_words(name: str) -> dict[str, str]:
    """The golden reference's words, by their folded spelling."""
    folder = Path("work/golden") / name / "text"
    if not folder.is_dir():
        folder = Path("golden") / name / "text"
    out = {}
    for f in sorted(folder.iterdir()):
        text = html.unescape(re.sub(r"<[^>]+>", " ", f.read_text()))
        for w in text.split():
            out.setdefault(fold(w), w)
    return out


def drawing_fits(face, spread, size, ink, version):
    """The version's fit by each pull-back of its last mark (0 for plain)."""
    strip = np.asarray(_picture(ink).filter(_BLUR), np.float32)
    energy = float((strip * strip).sum())
    out = {}
    for kern in KERNS:
        way = [(version, 1.0, 0.0)] if kern == 0 else [(version[:-1], 1.0, 0.0), (version[-1], 1.0, kern)]
        glyphs = rendercheck._pieces(face, way)
        if glyphs is None or not energy:
            continue
        high = max(4, round(glyphs.shape[0] * size / RENDER_PX))
        best = 0.0
        for stretch in STRETCHES:
            wide = max(4, round(glyphs.shape[1] * size / RENDER_PX * stretch))
            sized = _spread(_picture(glyphs).resize((wide, high)), spread)
            mine = np.asarray(sized.filter(_BLUR), np.float32)
            pad_y = max(6, high - strip.shape[0] + 6)
            pad_x = max(6, wide - strip.shape[1] + 6)
            canvas = np.pad(strip, ((pad_y, pad_y), (pad_x, pad_x)))
            over = fftconvolve(canvas, mine[::-1, ::-1], mode="valid")
            best = max(best, float(over.max()) / (energy * float((mine * mine).sum())) ** 0.5)
        out[kern] = best
    return out


def probe(name: str, per: int) -> None:
    path = OUT / f"{name}.json"
    if path.exists():
        return
    book = Book.load(Path("work") / name)
    settings = Settings()
    found = rendercheck.match(
        book.source, [], Path(settings.fonts), book.stages / "typeface.json", book.typeface
    )
    face = rendercheck.Face.from_file(Path(settings.fonts) / found.file)
    ref = reference_words(name.split("--")[0])
    places = {True: [], False: []}
    with pymupdf.open(book.source) as doc:
        for page in doc:
            for w in pdflayer.page_words(page):
                word = w[4]
                if not _END.match(word):
                    continue
                want = ref.get(fold(word))
                if want is None or fold(swap(want)) in ref or not _END.match(want):
                    continue
                places[stop_first(want)].append((page.number, w[:4], want))
        rng = random.Random(0)
        rows = []
        for order, found_places in places.items():
            for number, box, want in rng.sample(found_places, min(per, len(found_places))):
                ink = rendercheck.place_ink(doc[number], box)
                if ink is None:
                    continue
                rows.append(
                    {
                        "page": number + 1,
                        "print": want,
                        "stop_first": order,
                        "fits": {
                            v: {str(k): f for k, f in drawing_fits(face, found.spread, found.size, ink, v).items()}
                            for v in (want, swap(want))
                        },
                    }
                )
    OUT.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"face": found.file, "rows": rows}, ensure_ascii=False))
    print(f"{name}: {sum(r['stop_first'] for r in rows)} stop first, "
          f"{sum(not r['stop_first'] for r in rows)} quote first", flush=True)


def offered(name: str) -> None:
    """The same fits at a book's places where Qwen 4 offered the other order."""
    from probe_render_quote_order import QWEN4, swapped

    book = Book.load(Path("work") / name)
    settings = Settings()
    found = rendercheck.match(
        book.source, [], Path(settings.fonts), book.stages / "typeface.json", book.typeface
    )
    face = rendercheck.Face.from_file(Path(settings.fonts) / found.file)
    rows = []
    with pymupdf.open(book.source) as doc:
        for s in json.loads((book.stages / "ocr-check.json").read_text()):
            opts, sup = [s["ours"], *s["others"]], s["support"]
            for i, a in enumerate(opts):
                for j, b in enumerate(opts):
                    q = sup.get(QWEN4, [])
                    if i == j or not swapped(a, b) or not (j < len(q) and q[j]):
                        continue
                    if not all(sup[r][i] for r in ("glm", "qwen") if r in sup):
                        continue
                    ink = rendercheck.place_ink(doc[s["page"] - 1], s["box"])
                    if ink is None or not _END.match(a.split()[-1]):
                        continue
                    rows.append(
                        {
                            "page": s["page"],
                            "print": a,
                            "stop_first": stop_first(a),
                            "fits": {
                                v: {str(k): f for k, f in drawing_fits(face, found.spread, found.size, ink, v).items()}
                                for v in (a, b)
                            },
                        }
                    )
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"offered-{name}.json").write_text(json.dumps({"face": found.file, "rows": rows}, ensure_ascii=False))
    print(f"{name}: {len(rows)} offered places")


def score(row, config) -> bool:
    sq, qs = CONFIGS[config]

    def best(version):
        allowed = (0.0, *(sq if stop_first(version) else qs))
        fits = row["fits"][version]
        return max(fits.get(str(k), 0.0) for k in allowed)

    want = row["print"]
    return best(want) > best(swap(want))


def report() -> None:
    per_book = {}
    for f in sorted(OUT.glob("*.json")):
        if f.stem.startswith("offered-") and "--offered-too" not in sys.argv:
            continue
        per_book[f.stem] = json.loads(f.read_text())["rows"]
    print(f"{'book':40} {'n s/q':>9} " + " ".join(f"{c[:15]:>15}" for c in CONFIGS))
    total = defaultdict(lambda: [0, 0])
    for name, rows in per_book.items():
        if not rows:
            continue
        cells = []
        for c in CONFIGS:
            for order in (True, False):
                sub = [r for r in rows if r["stop_first"] == order]
                total[(c, order)][0] += sum(score(r, c) for r in sub)
                total[(c, order)][1] += len(sub)
            right = sum(score(r, c) for r in rows)
            cells.append(f"{right / len(rows):15.1%}")
        ns = sum(r["stop_first"] for r in rows)
        print(f"{name[:40]:40} {ns:>4}/{len(rows) - ns:<4} " + " ".join(cells))
    for order, label in ((True, "print stop first (.’)"), (False, "print quote first (’.)")):
        cells = [f"{total[(c, order)][0]:>7}/{total[(c, order)][1]:<7}" for c in CONFIGS]
        print(f"{label:51} " + " ".join(cells))


def main() -> None:
    if "--offered" in sys.argv:
        offered(sys.argv[sys.argv.index("--offered") + 1])
        return
    if "--report" in sys.argv:
        report()
        return
    per = int(sys.argv[sys.argv.index("--per") + 1]) if "--per" in sys.argv else 100
    args = [a for a in sys.argv[1:] if not a.startswith("--") and not a.isdigit()]
    names = args or sorted({s.split(":")[0] for s in bench.SETS["tuning"]})
    for name in names:
        probe(name, per)


if __name__ == "__main__":
    main()
