"""Which section openings in capitals `flags.capital_openings` finds in a book, and whether it
takes the book for one that opens in capitals, under a given line-role model: built warm on a
copy of the book under work/probes/initials/ (no model is asked: ROBO_OLLAMA_URL is dead).

    ROBO_SORTER_MODEL=<model> uv run python experiments/probe_capital_openings.py <book> <label>
"""

import shutil
import sys
from dataclasses import replace
from pathlib import Path

from roboscriptorium import bench, flags
from roboscriptorium.golden import scoring
from roboscriptorium.config import Settings


def main() -> None:
    book, label = sys.argv[1], sys.argv[2]
    copy = Path("work/probes/initials") / label / book
    if not copy.exists():
        shutil.copytree(Path("work") / book, copy, symlinks=True)
    real = flags.capital_openings

    def logged(pages, roles, known, layout=None):
        out = real(pages, roles, known, layout)
        openings = [
            (page.number, flags._first_word(page.lines[i].text))
            for page in pages
            for i in range(len(page.lines))
            if flags._initial_lost(page, i, roles) and flags._first_word(page.lines[i].text).isupper()
        ]
        knows = [w for _, w in openings if known and known(w.lower())]
        print(f"{label}: {len(openings)} openings in capitals, word list knows {len(knows)}; "
              f"exempted {len(out)}: {openings}", flush=True)
        return out

    flags.capital_openings = logged
    settings = bench.unseen(replace(Settings.from_env()), book)
    print(f"{label}: line roles from {settings.sorter_model}", flush=True)
    scoring.build(str(copy), settings)


if __name__ == "__main__":
    main()
