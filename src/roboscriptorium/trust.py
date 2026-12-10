"""Learned trust for the OCR check: how likely each version of a suspect is what the scan prints.

A model trained on golden books' suspects (each version labelled from the aligned
printed truth) scores each version from what the judges picked and how sure they
were, which second readings read it, whether the word list knows it, what kind
of difference it is, and a prior for the exact substitution it makes (`pair`: a
scan's errors are a few signatures, '|' for 'I' or a lost '’', nearly deterministic
across books). A book's suspects are then ranked by how sure the model is of
its best version: the least sure are asked, up to a budget of questions, and the
rest take their best version.
"""

import difflib
import hashlib
import math
import pickle
import unicodedata
from collections import defaultdict
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import numpy as np
from rapidfuzz.distance import Levenshtein

from roboscriptorium.evaluate import normalise
from roboscriptorium.files import write_atomic
from roboscriptorium.ocrcheck import Suspect, _typographic
from roboscriptorium.reflow import _SPACE_BEFORE_PUNCTUATION

MODEL_VERSION = 7
# A substitution's prior counts only when the training books that show it number this
# many: one book's reference conventions must not teach every other book.
MIN_BOOKS = 2
# How many golden suspects one of a book's own answered suspects counts as in its
# substitution table (`with_answers`).
ANSWER_WEIGHT = 3
# How many of a book's answers a kind of change, read by the same readers, needs before
# they settle its other places (`by_book`).
BUCKET_MIN = 5
# The kinds of change whose answers settle other places: each one change of one sort.
# "letters" holds every other change, too unlike each other to stand for one another.
SETTLING = ("accent", "space", "case", "quote")
READINGS = ("glm", "tess", "qwen")
# The page readers' readings (`pagereader.py`), when a build makes them.
PAGE_READINGS = ("glm-page", "qwen-page")


# Judge seats the arbiter reads by default: the vision judge, the text judge and one
# second vision judge. A panel of more second vision judges takes more seats.
SEATS = 3


def width(readings: tuple[str, ...] = READINGS, seats: int = SEATS) -> int:
    """The length of `features` over these readings and judge seats; a saved model of
    another width can't score them."""
    return 23 + len(readings) + 3 * (seats - SEATS) + 3 * seats


FEATURES = width()
QUOTES = "'\"‘’“”"
_NO_QUOTES = str.maketrans("", "", QUOTES + "„")

# Per substitution (`pair`): how often the version making it was the print, and how
# often it was seen, over the training suspects.
Pairs = dict[str, tuple[int, int]]
# A table holding this key counts a version no reading has (one offered from a measure
# on the scan, `ocrcheck`'s doubts) under its substitution with this added: 18 of 2,855
# accents offered were the print against 406 of 543 a reader read, and one count for
# both had the arbiter asking about the readers' (docs/decisions.md, 2026-11-16).
UNREAD = "|unread"
# A substitution table's keys for a judge's record: how often a version was the print
# where this judge picked it (or didn't), by the version's change, exact and by family.
JUDGE = "judge|"


@dataclass
class Trust:
    """The trees, the substitution priors they were trained with, and the calibration of
    their sureness: how often a suspect's likeliest version was right, by how sure the
    trees were, on books they weren't trained on (`calibrate`; None leaves it raw)."""

    model: object
    pairs: Pairs
    calibration: object | None = None
    # The readings whose support it was trained on, in feature order.
    readings: tuple[str, ...] = READINGS
    # The judge seats it reads (`SEATS` and up).
    seats: int = SEATS


# One seed's trees change their picks and their sureness with a quarter of a percent of
# the training suspects; twenty averaged move a third as much in picks and a quarter as
# much in what is asked, and more seeds add little (docs/design.md).
SEEDS = 20


class Trees:
    """Boosted trees of several seeds, their probabilities averaged."""

    def __init__(self, seeds: int = SEEDS) -> None:
        self.seeds = seeds
        self.models: list = []
        self.n_features_in_ = 0

    def fit(self, X: np.ndarray, y: np.ndarray) -> "Trees":
        from sklearn.ensemble import HistGradientBoostingClassifier

        self.models = [
            HistGradientBoostingClassifier(
                max_depth=4,
                max_iter=300,
                min_samples_leaf=20,
                l2_regularization=5.0,
                max_features=0.8,
                random_state=seed,
            ).fit(X, y)
            for seed in range(self.seeds)
        ]
        self.n_features_in_ = X.shape[1]
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return np.mean([m.predict_proba(X) for m in self.models], axis=0)


def _log_odds(sure: np.ndarray) -> np.ndarray:
    s = np.clip(np.asarray(sure, dtype=float), 1e-6, 1 - 1e-6)
    return np.log(s / (1 - s))


@dataclass
class Curve:
    """A logistic curve from the trees' sureness (its log odds) to the chance of being
    right."""

    slope: float
    offset: float

    def predict(self, sure) -> np.ndarray:
        return 1 / (1 + np.exp(-(self.slope * _log_odds(sure) + self.offset)))


def sureness(trust: Trust, p: np.ndarray) -> float:
    """The chance that the likeliest of these version probabilities is the print."""
    if trust.calibration is None:
        return float(p.max())
    return float(trust.calibration.predict([p.max()])[0])


def calibrate(sure: list[float], right: list[bool]) -> Curve:
    """A smooth map from the trees' sureness to how often they were right. A smooth one
    because the asking threshold sits on it: an isotonic map's steps put the threshold
    elsewhere with each retraining (docs/design.md)."""
    from sklearn.linear_model import LogisticRegression

    hit = np.array(right, dtype=int)
    if hit.min() == hit.max():
        # Every pick right, or every pick wrong: no curve to fit.
        return Curve(0.0, 20.0 if hit.max() else -20.0)
    model = LogisticRegression(C=1e6, max_iter=1000)
    model.fit(_log_odds(np.array(sure))[:, None], hit)
    return Curve(float(model.coef_[0][0]), float(model.intercept_[0]))


def _letters(text: str) -> str:
    return "".join(c for c in text if c.isalnum())


def pair(ours: str, other: str) -> str:
    """The substitution between the layer's version and another: each differing stretch,
    from → to ("'|'→'I'", "''→'’'"); "=" when they are the same."""
    sm = difflib.SequenceMatcher(None, ours, other, autojunk=False)
    parts = [
        f"{ours[i1:i2]!r}→{other[j1:j2]!r}"
        for tag, i1, i2, j1, j2 in sm.get_opcodes()
        if tag != "equal"
    ]
    return "|".join(parts) or "="


def fold(text: str) -> str:
    """Text compared as the score compares it (`evaluate.normalise`: quote and dash
    glyphs, ellipses, spaced dots), with what reflow sets anyway folded too: a break
    hyphen, spaces before punctuation. A space beside a quote mark stays: no stage
    removes it, so the score counts it ("geweest. ‘" is not "geweest.’")."""
    return _SPACE_BEFORE_PUNCTUATION.sub(r"\1", normalise(text.replace("¬", "-")))


def rows_from(suspects: list, truths: dict[tuple, str]) -> list[dict]:
    """Each suspect with a true line, its versions labelled by which comes closest to it."""
    rows = []
    for s in suspects:
        if (truth := truths.get((s.page, s.line, s.start))) is None:
            continue
        versions = [s.ours, *s.others]
        lines = [s.original[: s.start] + v + s.original[s.end :] for v in versions]
        distance = [Levenshtein.distance(fold(line), fold(truth)) for line in lines]
        best = min(distance)
        right = [d == best for d in distance]
        rows.append(
            {
                "suspect": asdict(s),
                "truth": truth,
                "right": right,
                "settled": right.count(True) == 1 and best <= max(2, len(s.ours) // 3),
            }
        )
    return rows


def with_answers(trust: Trust, rows: list[dict], weight: int = ANSWER_WEIGHT) -> Trust:
    """The arbiter with a book's answered suspects (`rows_from`, settled ones) counted
    `weight` times each in its substitution table: a book repeats its own substitutions
    ("we" → "wc", a stress accent), and its reviewer's answers say how they go there."""
    pairs = dict(trust.pairs)
    for r in rows:
        if not r["settled"]:
            continue
        ours = r["suspect"]["ours"]
        for k, v in enumerate(r["suspect"]["others"], 1):
            key = pair(ours, v)
            if UNREAD in pairs and not any(has[k] for has in r["suspect"]["support"].values()):
                key += UNREAD
            a, n = pairs.get(key, (0, 0))
            pairs[key] = (a + weight * int(r["right"][k]), n + weight)
    return replace(trust, pairs=pairs)


def kind(ours: str, other: str) -> str:
    """What a version changes in the layer's: "accent", "space", "case", "quote" (marks
    only) or "letters"."""
    if _plain(ours) == _plain(other):
        return "accent"
    if ours.replace(" ", "") == other.replace(" ", ""):
        return "space"
    if ours.lower() == other.lower():
        return "case"
    if ours.translate(_NO_QUOTES) == other.translate(_NO_QUOTES):
        return "quote"
    return "letters"


def _bucket(s: dict, k: int) -> tuple[str, tuple[str, ...]]:
    """Version k of a suspect (as `asdict` has it) by kind of change and its readers."""
    support = s["support"]
    readers = tuple(r for r in sorted(support) if support[r] and support[r][k])
    return kind(s["ours"], ([s["ours"], *s["others"]])[k]), readers


def book_buckets(rows: list[dict]) -> dict[tuple, tuple[int, int]]:
    """Per kind of change and the readers reading it, how often a book's answers said the
    version was the print: (right, seen), over its settled answered suspects."""
    out: dict[tuple, list[int]] = defaultdict(lambda: [0, 0])
    for r in rows:
        if not r["settled"]:
            continue
        for k in range(1, 1 + len(r["suspect"]["others"])):
            b = out[_bucket(r["suspect"], k)]
            b[0] += r["right"][k]
            b[1] += 1
    return {key: (a, n) for key, (a, n) in out.items()}


def by_book(
    suspects: list[Suspect], buckets: dict[tuple, tuple[int, int]], below: float
) -> list[Suspect]:
    """Copies of the suspects with the asked ones the book's answers settle decided: a
    version whose kind of change, read by the same readers, the book's reviewer found
    the print in `BUCKET_MIN` answers or more, with a chance of `below` or more
    (Laplace-smoothed), for the kinds in `SETTLING`. The rest are as they came."""
    out = []
    for s in suspects:
        if s.choice != "review":
            out.append(s)
            continue
        d = asdict(s)
        chance = {}
        for k in range(1, 1 + len(s.others)):
            key = _bucket(d, k)
            a, n = buckets.get(key, (0, 0))
            if key[0] in SETTLING and n >= BUCKET_MIN and (a + 1) / (n + 2) >= below:
                chance[k] = (a + 1) / (n + 2)
        if not chance or unseen(s):
            out.append(s)
        else:
            best = max(chance, key=chance.get)
            out.append(replace(s, choice="other", chosen=s.others[best - 1]))
    return out


def _unread(s: Suspect, k: int) -> bool:
    """Whether no reading has version k of a suspect."""
    return not any(k < len(has) and has[k] for has in s.support.values())


def _key(s: Suspect, k: int, apart: bool) -> str:
    """Version k's key in a substitution table, one that counts unread versions `apart`
    or not."""
    return pair(s.ours, s.others[k - 1]) + (UNREAD if apart and _unread(s, k) else "")


def _change(s: Suspect, k: int) -> tuple[str, str]:
    """Version k's change from the layer's, exact and by family; the layer's own version
    (k 0) as its first rival's change undone."""
    other = s.others[0] if k == 0 else s.others[k - 1]
    turn = "~" if k == 0 else ""
    family = kind(s.ours, other)
    if family == "letters" and _letters(s.ours) == _letters(other):
        family = "marks"  # punctuation only: a stop for a comma, a dash for a hyphen
    return turn + pair(s.ours, other), turn + family


def _judge_keys(s: Suspect, k: int, judge: str) -> tuple[str, str]:
    """Version k's keys in a judge's record (exact change, family), by whether it picked k."""
    picked = int(s.votes.get(judge) == [s.ours, *s.others][k])
    exact, family = _change(s, k)
    return (f"{JUDGE}{judge}|{picked}|{exact}", f"{JUDGE}{judge}|{picked}|*{family}")


def pairs_table(suspects: list[Suspect], right: list[list[bool]], books: list[str]) -> Pairs:
    """The substitution priors from labelled suspects (`books` names each one's book),
    pairs seen in fewer than `MIN_BOOKS` books left out, the versions no reading has
    counted apart (`UNREAD`)."""
    counts: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    seen_in: dict[str, set[str]] = defaultdict(set)
    for s, ok, book in zip(suspects, right, books, strict=True):
        for k in range(1, 1 + len(s.others)):
            key = _key(s, k, True)
            counts[key][0] += ok[k]
            counts[key][1] += 1
            seen_in[key].add(book)
        for k in range(1 + len(s.others)):
            for judge in s.votes:
                for key in _judge_keys(s, k, judge):
                    counts[key][0] += ok[k]
                    counts[key][1] += 1
                    seen_in[key].add(book)
    table = {k: (a, n) for k, (a, n) in counts.items() if len(seen_in[k]) >= MIN_BOOKS}
    table[UNREAD] = (0, 0)
    return table


def prior(s: Suspect, k: int, pairs: Pairs) -> list[float]:
    """Version k's prior: how often its substitution was the print (Laplace-smoothed,
    0.5 unseen) and log(1 + times seen). The layer's own version gets its strongest
    rival's prior, inverted."""

    def look(key: str) -> tuple[float, float]:
        a, n = pairs.get(key, (0, 0))
        return (a + 1) / (n + 2), math.log1p(n)

    apart = UNREAD in pairs
    if k == 0:
        rivals = [look(_key(s, j, apart)) for j in range(1, 1 + len(s.others))]
        p, n = max(rivals, key=lambda t: t[0]) if rivals else (0.5, 0.0)
        return [1 - p, n]
    return list(look(_key(s, k, apart)))


def features(
    s: Suspect,
    k: int,
    pairs: Pairs | None = None,
    readings: tuple[str, ...] = READINGS,
    seats: int = SEATS,
) -> list[float]:
    """Version k of a suspect (0 is the text layer's), as the model sees it."""
    versions = [s.ours, *s.others]
    v, ours = versions[k], s.ours
    strip = str.maketrans("", "", QUOTES)
    known = s.known[k] if s.known else None
    others_known = [x for i, x in enumerate(s.known) if i != k]
    f = [
        float(k == 0),
        float(len(versions)),
        float(_typographic(versions)),
        *(float(s.support.get(r, ())[k]) if s.support.get(r) else 0.0 for r in readings),
        {True: 1.0, False: 0.0, None: 0.5}[known],
        float(known is True and bool(others_known) and all(x is False for x in others_known)),
        float(v.replace(" ", "") == ours.replace(" ", "") and v != ours),
        float(v.translate(strip) == ours.translate(strip) and v != ours),
        float(_letters(v) == _letters(ours) and v != ours),
        float(_plain(v) == _plain(ours) and v != ours),
        float(v.lower() == ours.lower() and v != ours),
        float(len(v) - len(ours)),
    ]
    picks = []
    judges = s.judged_by[:seats]
    f += records(s, k, judges, seats, pairs or {})
    for model in judges + [""] * (seats - len(judges)):
        picked = s.votes.get(model) == v
        c = s.confidence.get(model, 0.0)
        f += [float(picked), c if picked else -c, float(s.votes.get(model) == "")]
        picks.append(picked)
    # Whether the vision and the text judge both pick it.
    f.append(float(all(picks[:2])))
    return f + prior(s, k, pairs or {})


def records(s: Suspect, k: int, judges: list[str], seats: int, pairs: Pairs) -> list[float]:
    """Per judge seat, how often a version was the print where its judge picked it the way
    it picked this one, for this change: the exact change's rate where the training books
    show it, else its family's (Laplace-smoothed, 0.5 unseen), log(1 + times the exact
    change was seen), and the family's rate."""
    out = []
    for model in judges + [""] * (seats - len(judges)):
        if not model or model not in s.votes:
            out += [0.5, 0.0, 0.5]
            continue
        exact, family = _judge_keys(s, k, model)
        a, n = pairs.get(exact, (0, 0))
        fa, fn = pairs.get(family, (0, 0))
        rate = (a + 1) / (n + 2) if n else (fa + 1) / (fn + 2)
        out += [rate, math.log1p(n), (fa + 1) / (fn + 2)]
    return out


def probabilities(trust: Trust, s: Suspect) -> np.ndarray:
    """Each version's probability of being what the scan prints, summing to one."""
    return all_probabilities(trust, [s])[0]


def all_probabilities(trust: Trust, suspects: list[Suspect]) -> list[np.ndarray]:
    """`probabilities` for each suspect, the model asked once for all their versions:
    asked suspect by suspect it spent 8 s a book starting threads (Dolittle, 740)."""
    sizes = [1 + len(s.others) for s in suspects]
    rows = [
        features(s, k, trust.pairs, trust.readings, trust.seats)
        for s, n in zip(suspects, sizes, strict=True)
        for k in range(n)
    ]
    if not rows:
        return []
    p = trust.model.predict_proba(np.array(rows))[:, 1]
    out, at = [], 0
    for n in sizes:
        part = p[at : at + n]
        out.append(part / max(part.sum(), 1e-9))
        at += n
    return out


def training_matrix(
    suspects: list[Suspect],
    right: list[list[bool]],
    books: list[str],
    readings: tuple[str, ...] = READINGS,
    seats: int = SEATS,
) -> tuple[np.ndarray, np.ndarray]:
    """Feature rows and labels for every version of the training suspects. Each book's
    suspects get their priors from the other training books only, as a scored book's
    come from books it isn't in: with its own book's suspects counted in (or only its
    own label left out), a signature common in that book looked surer in training
    than it is on a new book."""
    X, y = [], []
    for book in dict.fromkeys(books):
        others = [i for i, b in enumerate(books) if b != book]
        table = pairs_table(
            [suspects[i] for i in others], [right[i] for i in others], [books[i] for i in others]
        )
        for s, ok, b in zip(suspects, right, books, strict=True):
            if b != book:
                continue
            for k, hit in enumerate(ok):
                X.append(features(s, k, table, readings, seats))
                y.append(int(hit))
    return np.array(X), np.array(y)


def train(
    suspects: list[Suspect],
    right: list[list[bool]],
    books: list[str] | None = None,
    readings: tuple[str, ...] = READINGS,
    seats: int = SEATS,
) -> Trust:
    """Trees over the labelled suspects, with the substitution priors from the same
    (`books` names each suspect's book; without it no pair reaches `MIN_BOOKS`), weighing
    the support of these `readings`."""
    books = books or [""] * len(suspects)
    X, y = training_matrix(suspects, right, books, readings, seats)
    pairs = pairs_table(suspects, right, books)
    return Trust(Trees().fit(X, y), pairs, readings=readings, seats=seats)


def save(trust: Trust, path: Path) -> None:
    blob = {
        "version": MODEL_VERSION,
        "model": trust.model,
        "pairs": trust.pairs,
        "calibration": trust.calibration,
        "readings": trust.readings,
        "seats": trust.seats,
    }
    write_atomic(path, pickle.dumps(blob))


class Mismatch(RuntimeError):
    """The saved model was trained on other features than these."""


def load(path: Path) -> Trust | None:
    """The saved model, or None when there is no file. A model of another version or
    feature width raises `Mismatch`: it has to be retrained, not silently skipped."""
    if not path.exists():
        return None
    blob = pickle.loads(path.read_bytes())
    model = blob["model"]
    readings = tuple(blob.get("readings", READINGS))
    seats = blob.get("seats", SEATS)
    if blob.get("version") != MODEL_VERSION or model.n_features_in_ != width(readings, seats):
        raise Mismatch(
            f"The trust model {path} is version {blob.get('version')} with "
            f"{model.n_features_in_} features; this code needs version {MODEL_VERSION} with "
            f"{width(readings, seats)}. Retrain it (experiments/train_ocr_trust.py --save) or set "
            "ROBO_OCR_TRUST=0 for the fixed rule."
        )
    return Trust(model, blob.get("pairs", {}), blob.get("calibration"), readings, seats)


def without(path: Path, book: str) -> Path:
    """Where the model trained without `book`'s suspects is kept, beside `path`."""
    return path.with_name(f"{path.stem}-without-{book}{path.suffix}")


def fingerprint(path: Path) -> str:
    """A short hash of the saved model's file, to record which model decided."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def unseen(s: Suspect) -> bool:
    """Whether the vision judge saw none of the versions: the
    readings missed the print (a crop of another line, a misread line). The layer was
    right on 17 of 23 such suspects in the trust data, too few for the trees to learn."""
    judges = s.judged_by
    return bool(judges) and s.votes.get(judges[0]) == ""


def _plain(text: str) -> str:
    """`text` without its accents."""
    return "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))


def offered(s: Suspect) -> bool:
    """Whether a suspect holds an offer measured on the scan: a version no reading has
    that is ours but for its accents (`accentmarks`) or its marks (`speckmarks`: a comma
    lost, "je'vader" as two words). The other unread versions (a small capital in lower
    case) stay with the first arbiter, which was trained with them."""
    return any(
        _unread(s, k)
        and other != s.ours
        and (_plain(other) == _plain(s.ours) or _letters(other) == _letters(s.ours))
        for k, other in enumerate(s.others, 1)
    )


def merge_offers(base: list[Suspect], offers: list[Suspect]) -> list[Suspect]:
    """`base`'s decisions, with `offers`' (the same suspects decided by another arbiter)
    where a suspect holds an offered version."""
    return [o if offered(b) else b for b, o in zip(base, offers, strict=True)]


def decide(
    suspects: list[Suspect], trust: Trust, questions: int, below: float = 1.0
) -> list[Suspect]:
    """Copies of the suspects with the model's choices: the `questions` it is least sure
    of go to review, unless their likeliest version is right with a chance of `below` or
    more (`sureness`); the others
    take their most likely version. A suspect whose versions the vision judge saw none of
    (`unseen`) is asked first and never takes another reading's version."""
    scored = list(zip(all_probabilities(trust, suspects), suspects, strict=True))
    sure = [sureness(trust, p) for p, _ in scored]
    # The raw sureness orders suspects a calibration maps to the same chance.
    order = sorted(
        range(len(scored)),
        key=lambda i: (not unseen(scored[i][1]), sure[i], scored[i][0].max()),
    )
    # A calibrated sureness can be exactly 1.0, which `below` = 1.0 must still ask.
    asked = {i for i in order[:questions] if unseen(scored[i][1]) or sure[i] < below or below >= 1}
    out = []
    for i, (p, s) in enumerate(scored):
        best = int(p.argmax())
        if i in asked:
            out.append(replace(s, choice="review", chosen=None))
        elif best == 0 or unseen(s):
            out.append(replace(s, choice="ours", chosen=None))
        else:
            out.append(replace(s, choice="other", chosen=s.others[best - 1]))
    return out
