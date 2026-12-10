"""A decision that brings back a line the line-role trees dropped, from glm-ocr's reading of it
(`experiments/dropped_lines.py`'s rows): scored leaving one book out, on the tuning books only
(validation books are scored, never chosen on). No models.

    uv run python experiments/train_dropped.py
"""

import difflib
import json
import re
import sys
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

from roboscriptorium import bench
from roboscriptorium.book import Book
from roboscriptorium.lexicon import Lexicon

DATA = Path("work/probes/dropped-lines")
TUNING = {s.split(":")[0] for s in bench.SETS["tuning"]}
QUOTES = "\"'‘’“”„«»"
_lexicons: dict[str, Lexicon] = {}


def lexicon(book: str) -> Lexicon:
    lang = Book.load(Path("work") / book).language[:2]
    code = {"nl": "nld", "en": "eng"}.get(lang, "eng")
    if code not in _lexicons:
        _lexicons[code] = Lexicon.load(code)
    return _lexicons[code]


def features(row: dict, lex: Lexicon) -> list[float]:
    reading, layer = row["reading"].strip(), row["layer"].strip()
    words = re.findall(r"[^\W\d_]+", reading)
    letters = sum(c.isalpha() for c in reading)
    known = sum(lex.knows(w) for w in words) / len(words) if words else 0.0
    i, n = row["line"], row["lines"]
    return [
        float(letters),
        float(len(words)),
        known,
        float(any(c in QUOTES for c in reading)),
        float(bool(reading) and (reading[0].isupper() or reading[0] in QUOTES)),
        float(bool(reading) and reading[-1] in ".,!?;:" + QUOTES),
        float(reading.startswith("```") or reading.startswith("---")),
        float(bool(reading) and all(c.isdigit() or c in " .-" for c in reading)),
        float(sum(c.isalpha() for c in layer)),
        difflib.SequenceMatcher(None, layer.lower(), reading.lower()).ratio(),
        row["p_body"],
        float(i == 0),
        float(i == n - 1),
        i / max(1, n - 1),
        row["x0"] / row["width"],
        row["x1"] / row["width"],
    ]


def main() -> None:
    books = {}
    for f in sorted(DATA.glob("*.json")):
        rows = json.loads(f.read_text())
        if rows:
            lex = lexicon(f.stem)
            books[f.stem] = (np.array([features(r, lex) for r in rows]), np.array([r["label"] for r in rows]), rows)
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
        model = HistGradientBoostingClassifier(max_depth=3, max_iter=200, random_state=0).fit(X, y)
        Xh, yh, rows = books[held]
        keep = model.predict_proba(Xh)[:, 1] >= 0.5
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


if __name__ == "__main__":
    main()
