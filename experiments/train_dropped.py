"""A decision that brings back a line the line-role trees dropped, from glm-ocr's reading of it
(`experiments/dropped_lines.py`'s rows): scored leaving one book out, on the tuning books only
(validation books are scored, never chosen on). No models.

    uv run python experiments/train_dropped.py [--examples] [--save <path>]

`--save` trains on every tuning book and writes the decision the pipeline reads
(ROBO_DROPPED_MODEL). `DROPPED_DATA` names another folder of rows.
"""

import json
import os
from types import SimpleNamespace
import sys
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

from roboscriptorium import bench, dropped
from roboscriptorium.book import Book
from roboscriptorium.layout import Region
from roboscriptorium.lexicon import Lexicon

DATA = Path(os.environ.get("DROPPED_DATA", "work/probes/dropped-lines"))
TUNING = {s.split(":")[0] for s in bench.SETS["tuning"]}
_lexicons: dict[str, Lexicon] = {}


def lexicon(book: str) -> Lexicon:
    lang = Book.load(Path("work") / book).language[:2]
    code = {"nl": "nld", "en": "eng"}.get(lang, "eng")
    if code not in _lexicons:
        _lexicons[code] = Lexicon.load(code)
    return _lexicons[code]


def regions(book: str) -> dict[int, list[Region]]:
    """The spotter's regions per page, as the book's build cached them."""
    held = json.loads((Path("work") / book / "stages" / "layout.json").read_text())
    return {int(n): [Region(**r) for r in rs] for n, rs in held.get("pages", {}).items()}


def features(row: dict, lex: Lexicon, marked: dict[int, list[Region]]) -> list[float]:
    line = SimpleNamespace(**{k: row[k] for k in ("x0", "y0", "x1", "y1")})
    return dropped.features(
        row["reading"], row["layer"], row["p_body"], row["line"], row["lines"],
        row["x0"], row["x1"], row["width"], lex.knows, dropped.place(line, marked.get(row["page"])),
    )  # fmt: skip


def model_of(X, y):
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200, random_state=0).fit(X, y)


def main() -> None:
    books = {}
    for f in sorted(DATA.glob("*.json")):
        rows = json.loads(f.read_text())
        if rows:
            lex, marked = lexicon(f.stem), regions(f.stem)
            books[f.stem] = (np.array([features(r, lex, marked) for r in rows]), np.array([r["label"] for r in rows]), rows)
    tuning = [b for b in books if b in TUNING]
    print(f"books {len(books)} (tuning {len(tuning)}); rows {sum(len(v[1]) for v in books.values())}, "
          f"in the print {sum(int(v[1].sum()) for v in books.values())}")
    total = {"kept right": 0, "kept wrong": 0, "missed": 0}
    for held in books:
        train = [b for b in tuning if b != held]
        if not train:
            continue
        X = np.vstack([books[b][0] for b in train])
        y = np.concatenate([books[b][1] for b in train])
        if y.min() == y.max():
            continue
        model = model_of(X, y)
        Xh, yh, rows = books[held]
        keep = model.predict_proba(Xh)[:, 1] >= 0.5
        # The build keeps a line inside a marked picture out (dropped.rescue).
        keep &= Xh[:, dropped.FEATURES.index("in_figure")] < 0.5
        right, wrong, missed = int((keep & (yh == 1)).sum()), int((keep & (yh == 0)).sum()), int((~keep & (yh == 1)).sum())
        tag = "" if held in TUNING else " (validation)"
        print(f"{held[:40]:40} dropped {len(yh):4} real {int(yh.sum()):3}  kept right {right:3} wrong {wrong:3} missed {missed:3}{tag}")
        if held in TUNING:
            total["kept right"] += right
            total["kept wrong"] += wrong
            total["missed"] += missed
        if "--examples" in sys.argv:
            for r, k, t in zip(rows, keep, yh):
                if k != t:
                    print("   ", "kept" if k else "missed", repr(r["layer"][:40]), "→", repr(r["reading"][:50]))
    print("tuning, each book held out:", total)
    if "--save" in sys.argv:
        X = np.vstack([books[b][0] for b in tuning])
        y = np.concatenate([books[b][1] for b in tuning])
        path = Path(sys.argv[sys.argv.index("--save") + 1])
        dropped.save(dropped.Keeper(model_of(X, y)), path)
        print(f"saved {path}")


if __name__ == "__main__":
    main()
