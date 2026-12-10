"""Each judge's blind spots: where, by the kind of difference between a place's versions,
a judge is wrong far more often than it usually is, and sure of it. From the trust data's
labelled two-version places, no models.

A kind is what turns the wrong version into the print ("comma becomes stop": ",→.";
"quote added": "∅→’"), read off the two versions. A blind spot is a judge and a kind
whose error rate is, at the low end of its 95% interval, at least twice the judge's own
rate over all kinds, with `MIN_WRONG` mistakes or more. Each is shown with the books it
sits in: a spot in one book is often that book's scan or typeface, one across books the
judge's method. A place nearly every judge gets wrong, where its kind is common in a book,
is listed apart: the golden text may depart from its print there.

    uv run python experiments/blind_spots.py [trust data folder] [--crops N]

Writes work/probes/blind-spots/<folder name>.md, and with --crops the first N places of
each blind spot as scan crops beside it. Run by experiments/rebuild-trust.sh after the
rebuild.
"""

import difflib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path("work/probes/blind-spots")
MIN_WRONG = 10
# Of a place's judges, this share or more wrong makes it a place nearly every judge misses.
ALL_WRONG = 0.85


def kind(wrong: str, right: str) -> str:
    """What turns `wrong` into `right`, as its edits: "a→b", "∅" for nothing."""
    out = []
    ops = difflib.SequenceMatcher(None, wrong, right, autojunk=False).get_opcodes()
    for op, i1, i2, j1, j2 in ops:
        if op != "equal":
            out.append(f"{wrong[i1:i2] or '∅'}→{right[j1:j2] or '∅'}")
    return " ".join(out)[:32]


def low(wrong: int, n: int) -> float:
    """The low end of the Wilson 95% interval of an error rate."""
    if n == 0:
        return 0.0
    p, z = wrong / n, 1.96
    centre = p + z * z / (2 * n)
    spread = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - spread) / (1 + z * z / n)


def places(folder: Path):
    """(book, suspect, the print, the other version) at each labelled two-version place."""
    for f in sorted(folder.glob("*.json")):
        for row in json.loads(f.read_text()):
            s, right = row["suspect"], row["right"]
            versions = [s["ours"], *s["others"]]
            if len(versions) != 2 or sorted(map(bool, right)) != [False, True]:
                continue
            p = versions[right.index(True)]
            yield f.stem, s, p, versions[1 - right.index(True)]


def crop(source: Path, s: dict, path: Path) -> None:
    import pymupdf

    with pymupdf.open(source) as doc:
        page = doc[s["page"] - 1]
        x0, y0, x1, y1 = s["box"]
        h = y1 - y0
        clip = pymupdf.Rect(x0 - 4 * h, y0 - h, x1 + 4 * h, y1 + h) & page.rect
        page.get_pixmap(dpi=300, clip=clip).save(path)


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    folder = Path(args[0]) if args else Path("work/probes/ocr-trust")
    crops = int(sys.argv[sys.argv.index("--crops") + 1]) if "--crops" in sys.argv else 0
    if crops:
        args = [a for a in args if a != str(crops)]
    # judge -> kind -> [places, wrong, sure and wrong, books Counter, examples]
    table = defaultdict(lambda: defaultdict(lambda: [0, 0, 0, Counter(), []]))
    overall = defaultdict(lambda: [0, 0])
    missed_by_all = defaultdict(list)
    for book, s, p, w in places(folder):
        k = kind(w, p)
        votes = {j: v for j, v in s["votes"].items() if v in (p, w)}
        for judge, vote in votes.items():
            cell = table[judge][k]
            cell[0] += 1
            overall[judge][0] += 1
            if vote == w:
                cell[1] += 1
                overall[judge][1] += 1
                cell[3][book] += 1
                if s["confidence"].get(judge, 0.0) >= 0.8:
                    cell[2] += 1
                if len(cell[4]) < 50:
                    cell[4].append((book, s))
        if len(votes) >= 4 and sum(v == w for v in votes.values()) >= ALL_WRONG * len(votes):
            missed_by_all[(book, k)].append(s)

    OUT.mkdir(parents=True, exist_ok=True)
    report = OUT / f"{folder.name}.md"
    lines = [
        f"# Blind spots in {folder}",
        "",
        "Per judge, the kinds of difference it is wrong on at least twice as often as its own",
        f"rate (the low end of the 95% interval), {MIN_WRONG} mistakes or more. "
        "\"sure\": wrong with confidence 0.8 or more.",
        "",
    ]
    for judge in sorted(table, key=lambda j: -overall[j][1]):
        n, wrong = overall[judge]
        base = wrong / n
        spots = [
            (k, c)
            for k, c in table[judge].items()
            if c[1] >= MIN_WRONG and low(c[1], c[0]) >= 2 * base
        ]
        if not spots:
            continue
        spots.sort(key=lambda kc: -(kc[1][1] - base * kc[1][0]))
        lines += [
            f"## {judge}: wrong {wrong} of {n} ({base:.1%})",
            "",
            "| kind (wrong → print) | places | wrong | rate | sure | above its rate | books |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        for k, (cn, cw, sure, books, examples) in spots:
            where = ", ".join(f"{b.split('--')[0]} {c}" for b, c in books.most_common(3))
            lines.append(
                f"| `{k}` | {cn} | {cw} | {cw / cn:.0%} | {sure} | {cw - base * cn:.0f} | {where} |"
            )
            if crops:
                folder_k = OUT / folder.name / judge.replace("/", "_").replace(":", "_")
                folder_k.mkdir(parents=True, exist_ok=True)
                for i, (b, s) in enumerate(examples[:crops]):
                    name = f"{abs(hash(k)) % 10**6}-{b.split('--')[0][:16]}-p{s['page']}-{i}.png"
                    crop(Path("work") / b / "source.pdf", s, folder_k / name)
        lines.append("")
    lines += [
        "## Places nearly every judge misses, by book and kind",
        "",
        f"{ALL_WRONG:.0%} or more of a place's judges pick the version the golden text lacks. Where a",
        "book has many of one kind, check its golden text against the scan first.",
        "",
        "| book | kind (judges' pick → golden) | places | first pages |",
        "| --- | --- | --- | --- |",
    ]
    for (book, k), ss in sorted(missed_by_all.items(), key=lambda t: -len(t[1]))[:40]:
        if len(ss) < 3:
            continue
        pages = ", ".join(str(s["page"]) for s in ss[:6])
        lines.append(f"| {book.split('--')[0]} | `{k}` | {len(ss)} | {pages} |")
    report.write_text("\n".join(lines) + "\n")
    print(report)


if __name__ == "__main__":
    main()
