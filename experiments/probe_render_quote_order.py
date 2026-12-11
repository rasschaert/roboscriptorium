"""Render and compare on a stop and a closing quote in either order ("Rijn’." against
"Rijn.’"): which version fits, and by which of its drawings. On Pieter Daens' places
where Qwen 4 offered the other order (the build's `ocr-check.json`), the print's order
taken from the suspect's version that every line reader has. No models.

    uv run python experiments/probe_render_quote_order.py <book> [--sheets N]

Writes work/probes/render-quote-order/<book>.json, and with --sheets the first N places'
strips beside each version's best drawing (PNG) for checking by eye.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image
from scipy.signal import fftconvolve

from roboscriptorium import rendercheck
from roboscriptorium.book import Book
from roboscriptorium.config import Settings
from roboscriptorium.rendercheck import RENDER_PX, STRETCHES, _BLUR, _picture, _spread

OUT = Path("work/probes/render-quote-order")
QWEN4 = "extra-hf-co-AtomicChat-Qwen4-35B-A3B-Uncensored-GGUF-Q4-K-M"


def swapped(a: str, b: str) -> bool:
    """`b` is `a` with a stop, comma or mark moved from after a closing quote to before it."""
    return bool(re.search(r"’[.,!?]", a)) and re.sub(r"’([.,!?])", r"\1’", a) == b


def ways(face, version: str) -> list[tuple[str, np.ndarray]]:
    """`rendercheck.drawings`, each named: plain, or kerned by how much."""
    out = [("plain", rendercheck._pieces(face, [(version, 1.0, 0.0)]))]
    if m := rendercheck._STOP_QUOTE.search(version):
        for kern in rendercheck.KERNS:
            way = [(version[: m.end(1)], 1.0, 0.0), (version[m.end(1) :], 1.0, kern)]
            out.append((f"kern{kern}", rendercheck._pieces(face, way)))
    return [(n, g) for n, g in out if g is not None]


def fit_each(face, spread, size, ink, version):
    """Per drawing of the version, its fit and the drawing as laid (for the sheets)."""
    strip = np.asarray(_picture(ink).filter(_BLUR), np.float32)
    energy = float((strip * strip).sum())
    out = []
    for name, glyphs in ways(face, version):
        best = (0.0, None)
        high = max(4, round(glyphs.shape[0] * size / RENDER_PX))
        for stretch in STRETCHES:
            wide = max(4, round(glyphs.shape[1] * size / RENDER_PX * stretch))
            sized = _spread(_picture(glyphs).resize((wide, high)), spread)
            mine = np.asarray(sized.filter(_BLUR), np.float32)
            pad_y = max(6, high - strip.shape[0] + 6)
            pad_x = max(6, wide - strip.shape[1] + 6)
            canvas = np.pad(strip, ((pad_y, pad_y), (pad_x, pad_x)))
            over = fftconvolve(canvas, mine[::-1, ::-1], mode="valid")
            score = float(over.max()) / (energy * float((mine * mine).sum())) ** 0.5
            if score > best[0]:
                y, x = np.unravel_index(int(over.argmax()), over.shape)
                laid = np.zeros_like(canvas)
                laid[y : y + high, x : x + wide] = mine
                best = (score, (canvas, laid))
        out.append((name, best[0], best[1]))
    return out


def sheet(path: Path, ink, rows) -> None:
    """The strip, then each version's best drawing laid over it (scan grey, drawing red)."""
    tiles = []
    for canvas, laid in rows:
        rgb = np.stack([255 - canvas] * 3, -1).astype(np.float32)
        rgb[..., 1] -= laid * 0.6
        rgb[..., 2] -= laid * 0.6
        tiles.append(np.clip(rgb, 0, 255).astype(np.uint8))
    width = max(t.shape[1] for t in tiles)
    tiles = [np.pad(t, ((2, 2), (0, width - t.shape[1]), (0, 0)), constant_values=255) for t in tiles]
    Image.fromarray(np.concatenate(tiles)).resize(
        (width * 3, sum(t.shape[0] for t in tiles) * 3), Image.NEAREST
    ).save(path)


def main() -> None:
    name = sys.argv[1]
    sheets = int(sys.argv[sys.argv.index("--sheets") + 1]) if "--sheets" in sys.argv else 0
    book = Book.load(Path("work") / name)
    settings = Settings()
    found = rendercheck.match(
        book.source, [], Path(settings.fonts), book.stages / "typeface.json", book.typeface
    )
    face = rendercheck.Face.from_file(Path(settings.fonts) / found.file, italic=False)
    suspects = json.loads((book.stages / "ocr-check.json").read_text())
    out_dir = OUT / name
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    with pymupdf.open(book.source) as doc:
        for s in suspects:
            opts = [s["ours"], *s["others"]]
            sup = s["support"]
            for i, a in enumerate(opts):
                for j, b in enumerate(opts):
                    if i == j or not swapped(a, b):
                        continue
                    q = sup.get(QWEN4, [])
                    if not (j < len(q) and q[j]):
                        continue
                    # The print's order: the version every line reader in use has.
                    if not all(sup[r][i] for r in ("glm", "qwen") if r in sup):
                        continue
                    ink = rendercheck.place_ink(doc[s["page"] - 1], s["box"])
                    if ink is None:
                        continue
                    fa = fit_each(face, found.spread, found.size, ink, a)
                    fb = fit_each(face, found.spread, found.size, ink, b)
                    best_a, best_b = max(fa, key=lambda t: t[1]), max(fb, key=lambda t: t[1])
                    plain_b = next(t for t in fb if t[0] == "plain")
                    rows.append(
                        {
                            "page": s["page"],
                            "line": s["line"],
                            "print": a,
                            "other": b,
                            "fit_print": best_a[1],
                            "fit_other": best_b[1],
                            "fit_other_plain": plain_b[1],
                            "other_way": best_b[0],
                            "render_vote": s["votes"].get("render"),
                        }
                    )
                    if len(rows) <= sheets:
                        sheet(
                            out_dir / f"p{s['page']}-l{s['line']}.png",
                            ink,
                            [best_a[2], best_b[2], plain_b[2]],
                        )
    (OUT / f"{name}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    n = len(rows)
    right = sum(r["fit_print"] > r["fit_other"] for r in rows)
    right_plain = sum(r["fit_print"] > r["fit_other_plain"] for r in rows)
    print(f"{name}: {n} places; the print's order fits best at {right}")
    print(f"  with the other order drawn plain only: {right_plain}")
    print(f"  the other order's winning drawing: {Counter(r['other_way'] for r in rows)}")
    margins = sorted(r["fit_print"] - r["fit_other"] for r in rows)
    print(f"  margin print − other: median {np.median(margins):+.4f}, "
          f"10% {np.percentile(margins, 10):+.4f}, 90% {np.percentile(margins, 90):+.4f}")
    print(f"  face {found.file}, size {found.size:.1f}, spread {found.spread}")


if __name__ == "__main__":
    main()
