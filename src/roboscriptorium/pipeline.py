"""Run the stages for one book, from source PDF to EPUB."""

import functools
import json
import re
import statistics
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

import pymupdf

from roboscriptorium import (
    accentmarks,
    chapters,
    contextjudge,
    corrections,
    dropped,
    epigraphs,
    errata,
    faint,
    figures,
    footnotes,
    hyphens,
    italics,
    layout,
    lists,
    missing,
    ocr,
    ocrcheck,
    pagekinds,
    pagereader,
    pageroles,
    parabreaks,
    quotemarks,
    quotes,
    readers,
    rendercheck,
    scanpages,
    scanstyle,
    scenes,
    sorter,
    speckmarks,
    structure,
    trust,
    typestyle,
    typography,
)
from roboscriptorium.book import Book
from roboscriptorium.clients import decide, llama
from roboscriptorium.clients.ollama import OllamaClient
from roboscriptorium.config import Settings
from roboscriptorium.corrections import Corrections
from roboscriptorium.epub import write_epub
from roboscriptorium.files import check_source, write_atomic
from roboscriptorium.flags import treatment
from roboscriptorium.ir import Document, Paragraph, SourceRef
from roboscriptorium.lexicon import Lexicon
from roboscriptorium.page import garbled
from roboscriptorium.pdf import Line, PageText, cached_text_layer, render_jpeg
from roboscriptorium.reflow import reflow
from roboscriptorium.roles import DecisionCache, LineRole, classify, with_role


@dataclass
class Stages:
    """What a build decided, for review: the body pages, line roles and document.

    `pages` and `model_roles` are the text layer as read, with the printed lines it
    lacks added (`missing.py`), and the model's roles for it; the review and its
    answer keys use those. `corrected` and `roles` have a
    human's answers applied (lines typed in, text replaced) and feed the book.
    """

    pages: list[PageText]
    model_roles: dict[SourceRef, LineRole] | None
    corrected: list[PageText]
    roles: dict[SourceRef, LineRole] | None  # keyed on line positions in `corrected`
    doc: Document
    corrections_applied: int
    suspects: list[ocrcheck.Suspect]  # where a second OCR reading differs
    # Lines of `pages` where a paragraph's quotes don't pair up, found before a
    # human's answers so the review's questions stay put.
    quote_lines: set[SourceRef]
    # Per quote-flagged line, its readings other than the layer's, by kind
    # (`quotes.readings`).
    quote_readings: dict[SourceRef, dict[str, str]] = field(default_factory=dict)
    # What settled the OCR check's suspects: "fixed rule", "trust <model hash>", or ""
    # when there was no check.
    ocr_decider: str = ""
    # Body pages scanned too faint to read (`faint.py`), on scans only.
    faint_pages: set[int] = field(default_factory=set)
    # Lines of `pages` set apart as an epigraph or a dedication (`epigraphs.lines`,
    # `pagekinds.set_apart`): the review asks nothing about what they are.
    epigraph_lines: set[SourceRef] = field(default_factory=set)
    # The read model's prompt for this book's lines (`read_prompt`), "" when nothing was
    # read: the review reads the lines its questions have no readings for with it.
    read_prompt: str = ""
    # Last lines of paragraphs whose open quote the read model's reading closed
    # (`quotes.closed_at_end`): a doubt there about only that mark is settled.
    quotes_closed: set[SourceRef] = field(default_factory=set)
    # Each list item's line with the end of its bullet's token in the layer's text
    # (`lists.Lists.markers`): a doubt within it is about no text, and isn't asked.
    list_markers: dict[SourceRef, int] = field(default_factory=dict)
    # Body pages that repeat an earlier page, left out (each with the page it repeats),
    # and the printed pages the scan lacks (`scanpages`), over the whole body.
    repeated_pages: dict[int, int] = field(default_factory=dict)
    missing_pages: list[scanpages.Gap] = field(default_factory=list)
    # Body pages printed too poorly to read, with their suspects a line (`scanpages.poor`):
    # built, and left out of the bench's score.
    poor_pages: dict[int, float] = field(default_factory=dict)
    # Lines of `pages` opening a page where a scene break may be lost, each with the
    # decision model's probability that a new scene starts there and the last line of the
    # page before (`scenes.asked`): each a question.
    scene_lines: dict[SourceRef, tuple[float, SourceRef]] = field(default_factory=dict)
    # Paragraph starts the build without answers has and the build with them lost, on
    # lines no answer is about (`lost_breaks`): an answer should never merge paragraphs.
    lost_breaks: list[SourceRef] = field(default_factory=list)


def run(
    book: Book,
    pages: tuple[int, int] | None = None,
    use_models: bool = True,
    check_ocr: bool = True,
    settings: Settings | None = None,
) -> Stages:
    """Build the book's EPUB. `pages` narrows the body range for quick experiments;
    `settings` default to the environment's."""
    check_source(book.source, book.stages / "source.json")
    first, last = pages or book.body_pages
    lang = ocr.language(book.language)
    lexicon = Lexicon.load(lang)
    known = lexicon.knows if lexicon is not None else None
    layer = cached_text_layer(book.source, book.stages / "textlayer.json", lang)
    # How the book is set is read on its whole body, so a slice is read and set as the
    # book is, and shares its readings.
    whole = [p for p in layer if book.body_pages[0] <= p.number <= book.body_pages[1]]
    # A page the scan holds twice is read once (`scanpages`).
    repeated = scanpages.repeats(whole)
    whole = [p for p in whole if p.number not in repeated]
    body = [p for p in layer if first <= p.number <= last and p.number not in repeated]

    roles = model_roles = None
    prompt = ""
    applied = 0
    suspects: list[ocrcheck.Suspect] = []
    # The suspects as the arbiter decided them, before answered lines are kept asked:
    # the text the quote check reads.
    decided: list[ocrcheck.Suspect] | None = None
    decider = ""
    regions = None
    if layout.available():
        regions = layout.detect(book.source, [p.number for p in body], book.stages / "layout.json")
    corrected = body
    answers = Corrections(book.corrections_path)
    style = dash_style(book, whole)
    dots = ellipsis_style(book, whole)
    faint_pages = set()
    # Each reader's reading of the body lines the OCR check read, by reader.
    line_reads: dict[str, dict[SourceRef, str]] = {}
    # Lines printing footnotes, by position in `body` (`footnotes.lines`).
    note_lines: set[SourceRef] = set()
    # Lines of a motto set on a page of its own (`epigraphs.lines`), likewise.
    epigraph_lines: set[SourceRef] = set()
    # Lines of a dedication on a page of its own (`pagekinds.set_apart`), likewise.
    dedication_lines: set[SourceRef] = set()
    if ocrcheck.scanned(book.source):
        faint_pages = faint.pages(book.source, body, book.stages / "contrast.json")
    compound = (
        functools.partial(hyphens.vowel_clash, known=known) if book.language[:2] == "nl" else None
    )
    if use_models:
        settings = settings or Settings.from_env()
        found: list = []
        if regions is not None and ocrcheck.scanned(book.source):
            placed = missing.openings(book.source, body, regions)
            inked = missing.slots(book.source, body) + missing.blocks(book.source, body, placed)
            found = missing.candidates(body, placed, _answered(answers), inked)
            readings = missing.read(
                book.source,
                found,
                settings.ocr_model,
                settings.ollama_url,
                book.stages / "missing-lines.json",
            )
            if talked := missing.talk(found, readings):
                # Where glm-ocr talked instead of reading, the read model's reading is taken
                # only as a number: on specks it invents sentences (Doodskleed).
                boxes = [(n, (r.x0, r.y0, r.x1, r.y1)) for n, r in talked]
                again = readers.region_readings(
                    book.source, boxes, settings.read_model, settings.ollama_url,
                    book.stages / "question-readings.json", read_prompt(book, whole, style, dots),
                )  # fmt: skip
                readings |= {
                    missing._key(n, r): again[(n, b)]
                    for (n, r), (_, b) in zip(talked, boxes, strict=True)
                    if chapters.value(again[(n, b)]) is not None
                }
            single = quotes.single_quoted_lines([ln.text for p in whole for ln in p.lines])
            readings = missing.quoted(book.source, found, readings, single)
            body = missing.add(body, found, readings)
        client = decide.for_model(settings.role_model, settings.ollama_url)
        cache = DecisionCache(book.stages / "decisions.jsonl")
        styles = typestyle.measure(book.source, body, book.stages / "type.json")
        model_roles = classify(body, client, cache, styles)
        if settings.sorter:
            trees = sorter.load(Path(settings.sorter_model), settings.page_roles)
            said = None
            if settings.page_roles:
                said = pageroles.page_roles(
                    book.source, body, settings.read_model, settings.ollama_url,
                    book.stages / "page-roles.json", regions,
                )  # fmt: skip
            second = referee = None
            if settings.sorter_second:
                second = sorter.load(Path(settings.sorter_second), settings.page_roles)
                judge = decide.for_model(
                    settings.judge_model, settings.ollama_url, settings.judge_via
                )
                referee = sorter.Referee(book.source, body, judge, settings.judge_model, cache)
            model_roles = sorter.apply(
                trees, body, model_roles, styles, regions, said, second, referee
            )
            if settings.dropped_model and (keeper := dropped.load(Path(settings.dropped_model))):
                refs = dropped.candidates(body, model_roles)
                reread = readers.line_readings(
                    book.source, body, refs, settings.ocr_model, settings.ollama_url,
                    book.stages / "dropped-reading.json",
                )  # fmt: skip
                body, model_roles = dropped.rescue(
                    body, model_roles, reread, keeper, known or (lambda w: False), regions
                )
        model_roles = chapters.openings(body, model_roles)
        model_roles = chapters.title_lines(body, model_roles, styles)
        model_roles = chapters.running_text(body, model_roles)
        model_roles = chapters.run_gaps(
            body,
            model_roles,
            lambda refs: readers.line_readings(
                book.source,
                body,
                refs,
                settings.ocr_model,
                settings.ollama_url,
                book.stages / "run-gaps.json",
            ),  # fmt: skip
        )
        model_roles = chapters.numbers_over_titles(body, model_roles)
        model_roles = chapters.off_run(body, model_roles)
        model_roles = chapters.folios(body, model_roles)
        model_roles |= {
            ref: LineRole("body", 1.0, 1.0, "slot") for ref in missing.slot_lines(body, found)
        }
        note_lines = footnotes.lines(body, model_roles, styles, known)
        epigraph_lines = epigraphs.lines(body, model_roles)
        headed = [r.page for r, role in model_roles.items() if role.role == "chapter_heading"]
        apart = pagekinds.set_apart(
            book.source,
            body,
            len(layer),
            client,
            book.stages / "short-pages.json",
            {p.number for p in body if headed and p.number < min(headed)},
        )
        size = type_size(whole)
        for page in body:
            refs = {
                SourceRef(page.number, i)
                for i in range(len(page.lines))
                if _kept_apart(
                    page.lines[i], model_roles.get(SourceRef(page.number, i)), size, known
                )
            }
            if apart.get(page.number) == "epigraph":
                epigraph_lines |= refs
            elif apart.get(page.number) == "dedication":
                dedication_lines |= refs
        # A table of contents inside the text range is no part of the text; nor is a page
        # called blank that is washed out (show-through), but one in print is kept: Reis
        # om mijn schedel's last four lines of a chapter were called blank.
        model_roles = {
            **model_roles,
            **{
                SourceRef(page.number, i): LineRole("artifact", 1.0, 0.0, OMITTED)
                for page in body
                if apart.get(page.number) == "omit"
                or apart.get(page.number) == "blank"
                and page.number in faint_pages
                for i in range(len(page.lines))
            },
        }
        if check_ocr and ocrcheck.scanned(book.source):
            # A washed-out page is one region for the reviewer to type; on its faint crops
            # the readers invent fluent text and the judges pick it.
            kept = {
                SourceRef(p.number, i)
                for p in body
                if p.number not in faint_pages
                for i in range(len(p.lines))
                if treatment(model_roles.get(SourceRef(p.number, i))) != "dropped"
            }
            reader = (
                decide.for_model(settings.check_model, settings.ollama_url)
                if settings.check_model
                else None
            )
            # glm-ocr (llama.cpp) and tesseract (the CPU) read beside Qwen (MLX): the
            # models fit in memory together, and each reading is independent of the others.
            with ThreadPoolExecutor(1) as side:
                first = side.submit(
                    lambda: {
                        "glm": readers.line_readings(
                            book.source,
                            body,
                            kept,
                            settings.ocr_model,
                            settings.ollama_url,
                            book.stages / "second-reading.json",
                        ),
                        "tess": readers.tesseract_readings(
                            book.source, body, kept, lang, book.stages / "tesseract.json"
                        ),
                    }
                )
                qwen = None
                if settings.read_model:
                    prompt = read_prompt(book, whole, style, dots)
                    qwen = readers.line_readings(
                        book.source,
                        body,
                        kept,
                        settings.read_model,
                        settings.ollama_url,
                        book.stages / "third-reading.json",
                        prompt,
                        settings.read_via,
                    )
                readings = first.result()
            if qwen is not None:
                readings["qwen"] = qwen
            if settings.page_readers:
                for name, model in (
                    ("glm-page", settings.ocr_model),
                    ("qwen-page", settings.read_model),
                ):
                    if model:
                        readings[name] = pagereader.line_readings(
                            book.source, body, kept, model, settings.ollama_url,
                            book.stages / f"page-reading-{name}.json",
                        )  # fmt: skip
            for spec in settings.extra_reader_models:
                # "<model>@x2" shows the model each crop at twice its size.
                model, _, times = spec.partition("@x")
                slug = re.sub(r"[^A-Za-z0-9]+", "-", spec).strip("-")
                readings[f"extra-{slug}"] = readers.line_readings(
                    book.source, body, kept, model, settings.ollama_url,
                    book.stages / f"extra-reading-{slug}.json",
                    read_prompt(book, whole, style, dots),
                    enlarge=int(times or 1),
                )  # fmt: skip
            if settings.quote_reader:
                # The layer's own paragraphs, before any fix: where their quote marks
                # don't pair up, what the pairing says the line prints is one more reading.
                early = reflow(
                    body,
                    _apart(body, model_roles, note_lines, epigraph_lines, dedication_lines),
                    known,
                    compound,
                    _book_spellings(whole, body),
                )
                texts = {
                    SourceRef(p.number, i): ln.text for p in body for i, ln in enumerate(p.lines)
                }
                paired = quotes.duel_readings(
                    [b for b in early if isinstance(b, Paragraph)], texts, readings.values()
                )
                for name, lines in paired.items():
                    readings[name] = {ref: text for ref, text in lines.items() if ref in kept}
            judge = decide.for_model(settings.judge_model, settings.ollama_url, settings.judge_via)
            alarms = [
                alarm
                for spec in settings.alarm_models
                if (alarm := _alarm(spec, settings, book, whole)) is not None
            ]
            line_reads = dict(readings)
            drawer = next((a for a in alarms if isinstance(a, rendercheck.Judge)), None)
            marks = []
            if settings.accent_doubts and drawer and lang[:2] in accentmarks.LANGUAGES:
                marks.append(accentmarks.Marks(drawer, book.stages / "accent-marks.json"))
            if settings.nested_quote_doubts:
                nested = quotemarks.Nested(book.stages / "quote-marks.json")
                nested.survey(book.source, body, readings)
                marks.append(nested)
            if settings.speck_doubts:
                specks = speckmarks.Specks(book.stages / "speck-marks.json", lexicon)
                specks.survey(book.source, body)
                marks.append(specks)
            suspects = ocrcheck.check(
                book.source, body, readings, lang, judge, reader, cache, lexicon,
                book_style(book, whole, style, dots), alarms, settings.alarm_below,
                settings.lower_capitals,
                line_descent(book, whole) if settings.crop_descent else None,
                tuple(marks), settings.judge_lines,
            )  # fmt: skip
            decider = "fixed rule"
            if settings.ocr_trust:
                path = Path(settings.ocr_trust_model)
                model = trust.load(path)
                if model is None:
                    raise trust.Mismatch(
                        f"No trust model at {path}: train one (experiments/train_ocr_trust.py "
                        "--save) or set ROBO_OCR_TRUST=0 for the fixed rule."
                    )
                paged = {r for r in readings if r in trust.PAGE_READINGS}
                if paged != {r for r in model.readings if r in trust.PAGE_READINGS}:
                    raise trust.Mismatch(
                        f"The trust model {path} weighs {', '.join(model.readings)}; this build "
                        f"reads {', '.join(readings)}. Train one with these readers or set "
                        "ROBO_PAGE_READERS to match it."
                    )
                read = len(body) - len(faint_pages)
                budget = round(settings.ocr_questions_per_page * read)
                # The book's own answers join the substitution table it decides with, and
                # a change its readers have been right about in them is taken where it is
                # asked again. A line answered as a question about its readings stays
                # asked, whatever is decided now: its question and answer stay in the
                # review, and the answer sets it.
                labels = corrections.answered(answers, suspects)
                own = trust.rows_from(suspects, labels)
                arbiter = trust.with_answers(model, own)
                decided = trust.decide(suspects, arbiter, budget, settings.ocr_ask_below)
                if settings.offer_trust_model:
                    offer_model = trust.load(Path(settings.offer_trust_model))
                    if offer_model is None:
                        raise trust.Mismatch(f"No trust model at {settings.offer_trust_model}.")
                    decided = trust.merge_offers(
                        decided,
                        trust.decide(
                            suspects,
                            trust.with_answers(offer_model, own),
                            budget,
                            settings.ocr_ask_below,
                        ),
                    )
                taught = trust.by_book(
                    decided,
                    trust.book_buckets(own),
                    settings.ocr_ask_below,
                )
                if settings.context_model:
                    taught = contextjudge.settle(
                        taught, body, book.language,
                        lambda s: int(trust.probabilities(arbiter, s).argmax()),
                        OllamaClient(settings.ollama_url), settings.context_model,
                        book.stages / "context-judge.json",
                        sure=lambda s: float(trust.probabilities(arbiter, s).max()),
                        min_sure=settings.context_min,
                    )  # fmt: skip
                taught = chapters.heading_case(taught, body)
                done = {(page, line) for page, line, _ in labels}
                decided = taught
                suspects = [
                    replace(s, choice="review", chosen=None) if (s.page, s.line) in done else s
                    for s in taught
                ]
                decider = f"trust {trust.fingerprint(path)}"
                if settings.context_model:
                    decider += f", context judge {settings.context_model}"
                if settled := sum(r["settled"] for r in own):
                    decider += f", {settled} of the book's answers"
            ocrcheck.save(suspects, book.stages / "ocr-check.json")
        corrected, roles, applied = corrections.apply(body, model_roles, answers, suspects)
    if not suspects:
        # The suspects of an earlier build with the check would be taken for this one's.
        (book.stages / "ocr-check.json").unlink(missing_ok=True)

    if use_models and hyphens.asked(book.language, bool(settings.hyphen_judges)):
        client = decide.for_model(settings.judge_model, settings.ollama_url, settings.judge_via)
        more = [(decide.for_model(m, settings.ollama_url), m) for m in settings.hyphen_judges]
        learned = (
            hyphens.load_learned(
                Path(settings.hyphen_learned), hyphens.book_signs(whole, book.language), known
            )
            if settings.hyphen_learned
            else None
        )
        compound = hyphens.Compounds(
            client,
            settings.judge_model,
            book.language,
            book.stages / "compounds.json",
            more,
            learned,
        )
    checked = ocrcheck.apply(body, suspects if decided is None else decided)
    break_judge = judge_cache = None
    if use_models and settings.break_judge and ocrcheck.scanned(book.source):
        break_judge = decide.for_model(
            settings.judge_model, settings.ollama_url, settings.judge_via
        )
        judge_cache = DecisionCache(book.stages / "decisions.jsonl")
    indented = parabreaks.indents(whole)
    checked = parabreaks.judged(
        book.source, checked, model_roles, break_judge, judge_cache, indented
    )
    corrected = parabreaks.judged(book.source, corrected, roles, break_judge, judge_cache, indented)
    listed = lists.Lists(book.stages / "lists.json")
    if ocrcheck.scanned(book.source):
        listed.survey(book.source, body)
    checked, corrected = listed.apply(checked), listed.apply(corrected)
    if isinstance(compound, hyphens.Compounds):
        compound.collect(
            lambda: [
                reflow(
                    pages,
                    _apart(pages, line_roles, note_lines, epigraph_lines, dedication_lines),
                    known,
                    compound,
                    _book_spellings(whole, pages),
                )
                for pages, line_roles in ((checked, model_roles), (corrected, roles))
            ]
        )
    unanswered = reflow(
        checked,
        _apart(checked, model_roles, note_lines, epigraph_lines, dedication_lines),
        known,
        compound,
        _book_spellings(whole, checked),
    )
    scene_lines: dict[SourceRef, tuple[float, SourceRef]] = {}
    if use_models and settings.scene_model and ocrcheck.scanned(book.source):
        scene_lines = scenes.asked(
            body,
            unanswered,
            indented,
            book.language,
            decide.for_model(settings.scene_model, settings.ollama_url),
            DecisionCache(book.stages / "decisions.jsonl"),
        )
    built = chapters.numbered(
        reflow(
            corrected,
            _apart(corrected, roles, note_lines, epigraph_lines, dedication_lines),
            known,
            compound,
            _book_spellings(whole, corrected),
        )
    )
    # A place is asked while its paragraph's quotes still don't pair up once the answers
    # are in (an answer elsewhere in the paragraph may have settled it), or while one of
    # its own lines is answered, so the reviewer sees the answer.
    still = {
        ref
        for b in built
        if isinstance(b, Paragraph) and quotes.problems(b.text)
        for ref in b.sources
    } | {SourceRef(c.page, i) for c in answers.by_key.values() for i in range(c.first, c.last + 1)}
    # A paragraph whose unpaired marks went through the OCR check as readings
    # (`quotes.duel_readings`) and are asked there has no question of its own. One the
    # OCR check decided and left unpaired is still asked here.
    dueled = {
        SourceRef(s.page, s.line)
        for s in suspects
        if s.choice == "review"
        and any(any(s.support.get(name, ())[1:]) for name in (quotes.READER, quotes.OPENED))
    }
    quote_lines = {
        ref
        for place in quotes.unbalanced(
            [b for b in unanswered if isinstance(b, Paragraph) and not _dueled(b, dueled)]
        )
        if any(ref in still for ref in place.sources)
        for ref in place.sources
        if ref.page not in faint_pages
    }
    quote_readings = {}
    closed: set[SourceRef] = set()
    if use_models and quote_lines and ocrcheck.scanned(book.source) and settings.read_model:
        quote_readings = proposals(book, body, whole, suspects, quote_lines, style, dots, settings)
        # A closing mark the read model sees after the paragraph's last word is the print's.
        last_lines = {
            SourceRef(p.number, i): ln.text for p in checked for i, ln in enumerate(p.lines)
        }
        built, closed = quotes.closed_at_end(built, quote_readings, last_lines)
        quote_lines = (
            {
                ref
                for place in quotes.unbalanced([b for b in built if isinstance(b, Paragraph)])
                for ref in place.sources
                if ref.page not in faint_pages
            }
            & quote_lines
            if closed
            else quote_lines
        )
    # A quote card shows every reader's reading of its lines, as an OCR doubt's does.
    for ref in quote_lines:
        for name, kind in quotes.READER_KINDS.items():
            if text := line_reads.get(name, {}).get(ref):
                quote_readings.setdefault(ref, {})[kind] = text
    notes = footnotes.collect(corrected, note_lines)
    # Running text and notes together, so an erratum's words are unique across both.
    fixed = errata.apply(
        errata.load(book.root),
        built + [n.paragraph for n in notes],
        {p.number for p in body},
        missing_ok=book.golden is not None,
    )
    built, note_paragraphs = fixed[: len(built)], fixed[len(built) :]
    shape = settings or Settings.from_env()
    paneled = bool(use_models and shape.italic_trees and shape.italic_second and shape.italic_judge)
    blocks = italics.uniform(
        italics.mark(
            built,
            body,
            italics.detect(
                book.source,
                body,
                book.stages / "italics.json",
                italics.load(Path(shape.italic_model)) if shape.italic_trees else None,
                italics.load(Path(shape.italic_second)) if paneled else None,
                decide.for_model(shape.italic_judge, shape.ollama_url) if paneled else None,
                DecisionCache(book.stages / "decisions.jsonl") if paneled else None,
            ),
        )
    )
    if isinstance(compound, hyphens.Compounds):
        compound.save()
    blocks = typography.apply(quotes.curl(blocks), style, dots, book.blank)
    for note, typeset in zip(
        notes,
        typography.apply(quotes.curl(note_paragraphs), style, dots, book.blank),
        strict=True,
    ):
        note.paragraph = typeset
    doc = Document(book.title, book.author, book.language, blocks, notes, book.translator)
    images = {}
    if regions is not None:
        with pymupdf.open(book.source) as pdf:
            pictures = figures.select(pdf, body, regions, answers, lang)
            images = {p.name: figures.render(pdf, p) for p in pictures}
        doc.blocks = figures.place(doc.blocks, pictures, body)
    doc.blocks = footnotes.link(doc.blocks, doc.notes)
    write_atomic(
        book.stages / "document.json", json.dumps(asdict(doc), ensure_ascii=False, indent=1)
    )

    cover = render_jpeg(book.source, book.cover_page) if book.cover_page else None
    write_epub(doc, book.epub_path, cover, images)
    found = structure.findings(doc)
    write_atomic(
        book.stages / "structure.json",
        json.dumps([asdict(f) for f in found], ensure_ascii=False, indent=1),
    )
    return Stages(
        body,
        model_roles,
        corrected,
        roles,
        doc,
        applied,
        suspects,
        quote_lines,
        quote_readings,
        decider,
        faint_pages,
        epigraph_lines | dedication_lines,
        prompt,
        quotes_closed=closed,
        list_markers=listed.markers(),
        lost_breaks=lost_breaks(unanswered, built, answers),
        repeated_pages=repeated,
        missing_pages=scanpages.gaps(whole),
        poor_pages=scanpages.poor(body, [s.page for s in suspects]),
        scene_lines=scene_lines,
    )


def _alarm(spec: str, settings: Settings, book: Book, pages: list[PageText]):
    """A second vision judge's client from its name in `alarm_model`: `llama:<name>` on
    llama.cpp, `render` the fit of each version drawn in `book`'s typeface (matched on
    `pages`, its whole body, or book.toml's), `render-mark` the same drawing judging marks
    alone, else a
    decision model on Ollama; `@wide` views the suspect with its line, `@text` reads the
    sentence as the text judge does, `@words` the same only where the versions' words
    differ. None for `render` without a font folder: the build
    goes on without its vote."""
    name, _, view = spec.partition("@")
    if spec in (rendercheck.MODEL, rendercheck.MARK_MODEL):
        library = Path(settings.fonts)
        if not library.is_dir():
            print(
                f"No font folder {library}: built without the judge {spec!r}, "
                "which draws each reading in the book's typeface. Put book typefaces "
                "(.otf, .ttf) there, or set ROBO_FONTS.",
                file=sys.stderr,
            )
            return None
        drawing = rendercheck.judge(
            book.source, pages, library, book.stages / "typeface.json", book.typeface
        )
        return drawing if spec == rendercheck.MODEL else rendercheck.MarkJudge(drawing)
    if name.startswith("llama:"):
        client = llama.ReadoutClient(name.removeprefix("llama:"), settings.llama_url)
    else:
        client = decide.for_model(name, settings.ollama_url)
    if view == "wide":
        return decide.Wide(client, spec, ocrcheck.WIDE)
    if view == "text":
        return decide.Text(client, spec)
    if view == "words":
        return decide.Text(client, f"{name}@text", words_only=True)
    if view:
        raise ValueError(f"ROBO_ALARM_MODEL: {spec!r}, a view other than @wide, @text or @words")
    return client


def _apart(
    pages: list[PageText],
    roles: dict[SourceRef, LineRole] | None,
    note_lines: set[SourceRef],
    epigraph_lines: set[SourceRef],
    dedication_lines: set[SourceRef],
) -> dict[SourceRef, LineRole] | None:
    """`roles` for reflow, keyed on positions in `pages`: footnotes, epigraphs and
    dedications set apart from the running text."""
    roles = with_role(pages, roles, note_lines, footnotes.ROLE)
    roles = with_role(pages, roles, epigraph_lines, epigraphs.ROLE)
    return with_role(pages, roles, dedication_lines, epigraphs.DEDICATION)


def _dueled(p: Paragraph, dueled: set[SourceRef]) -> bool:
    """Whether every unpaired quote mark of the paragraph is asked by the OCR check: one
    of its lines has a suspect with the quote check's reading that goes to review
    (`dueled`), and each of its problems is of a kind those readings answer."""
    return bool(dueled.intersection(p.sources)) and all(
        why in quotes.DUELED for _, why in quotes.problems(p.text)
    )


# The rule of a line on a page left out of the book (`pagekinds.set_apart`): the review
# asks nothing about it.
OMITTED = "omitted-page"


def lost_breaks(unanswered: list, built: list, answers: Corrections) -> list[SourceRef]:
    """The paragraph starts in `unanswered` that `built` lacks, on lines no answer covers."""

    def starts(blocks: list) -> set[SourceRef]:
        return {
            SourceRef(b.sources[0].page, b.sources[0].line)
            for b in blocks
            if isinstance(b, Paragraph) and b.sources
        }

    answered = {(c.page, i) for c in answers.by_key.values() for i in range(c.first, c.last + 1)}
    return sorted(
        (r for r in starts(unanswered) - starts(built) if (r.page, r.line) not in answered),
        key=lambda r: (r.page, r.line),
    )


# A line on a page set apart narrower than this many of the book's letters is a mark, not
# print, where its characters can't fit it (under `SPECK_DENSE` of a letter each), it
# stands over `SPECK_TALL` of the book's lines high, or it holds no word: Going into a
# Dark House's dedication page reads "t ee", "x ih", "ua)" and "i ee" (36 points tall)
# from marks along its edge, 4 to 17 points wide.
SPECK_LETTERS = 4
SPECK_DENSE = 0.6
SPECK_TALL = 2.0


def type_size(pages: list[PageText]) -> tuple[float, float]:
    """The book's width of a letter and height of a line, in points, over its lines of
    more than 30 letters."""
    long = [ln for p in pages for ln in p.lines if len(ln.text) > 30]
    letters = sum(len(ln.text) for ln in long)
    if not letters:
        return 0.0, 0.0
    return sum(ln.x1 - ln.x0 for ln in long) / letters, statistics.median(
        ln.y1 - ln.y0 for ln in long
    )


def _kept_apart(
    line: Line, role: LineRole | None, size: tuple[float, float] = (0.0, 0.0), known=None
) -> bool:
    """Whether a line of a motto's or dedication's page belongs to it: not a page number,
    running head, garbled speck, nor a narrow mark the book's type couldn't print
    (`SPECK_LETTERS`). The sorter may call an attribution an artifact."""
    furniture = role is not None and role.role in ("page_number", "running_head")
    if furniture or garbled(line):
        return False
    letter, height = size
    width = line.x1 - line.x0
    if known is None or not letter or width >= SPECK_LETTERS * letter:
        return True
    chars = len(line.text.replace(" ", ""))
    dense = width < SPECK_DENSE * letter * chars
    tall = line.y1 - line.y0 > SPECK_TALL * height
    wordless = not any(known(w.lower()) for w in re.findall(r"[^\W\d_]{2,}", line.text))
    return not (dense or tall or wordless)


def proposals(
    book: Book,
    body: list[PageText],
    whole: list[PageText],
    suspects: list[ocrcheck.Suspect],
    lines: set[SourceRef],
    style: typography.DashStyle | None,
    dots: typography.EllipsisStyle | None,
    settings: Settings,
) -> dict[SourceRef, dict[str, str]]:
    """Each quote-flagged line's other readings, by kind (`quotes.readings`): as the OCR
    check left it, with the marks the read model sees on the scan, and those combined.
    Short lines are read too: "‘Nee." is where a closing quote is most often lost."""
    read = readers.line_readings(
        book.source,
        body,
        lines,
        settings.read_model,
        settings.ollama_url,
        book.stages / "third-reading.json",
        read_prompt(book, whole, style, dots),
        settings.read_via,
    )
    texts = [ln.text for p in whole for ln in p.lines]
    ellipsis = quotes.ellipsis(" ".join(texts), dots)
    single = quotes.single_quoted_lines(texts)
    layer = {p.number: p for p in body}
    checked = {p.number: p for p in ocrcheck.apply(body, suspects)}
    out = {}
    for ref, reading in read.items():
        line = checked[ref.page].lines[ref.line].text
        found = quotes.readings(
            layer[ref.page].lines[ref.line].text, line, reading, ellipsis, single
        )
        if found:
            out[ref] = found
    return out


def _style(
    book: Book,
    body: list[PageText],
    dash: typography.DashStyle | None,
    dots: typography.EllipsisStyle | None,
) -> tuple:
    lines = [ln.text for p in body for ln in p.lines]
    return (
        book.language,
        quotes.single_quoted_lines(lines),
        quotes.ellipsis(" ".join(lines), dots),
        dash.dash if dash else None,
    )


def read_prompt(
    book: Book,
    body: list[PageText],
    dash: typography.DashStyle | None,
    dots: typography.EllipsisStyle | None = None,
) -> str:
    """The read model's prompt for a line of this book, telling it how the book is set."""
    return quotes.style_prompt(*_style(book, body, dash, dots))


def _book_spellings(whole: list[PageText], pages: list[PageText]) -> Counter:
    """How the book spells its words, over its whole body: the pages being built as they
    are now, the rest as the text layer reads them, so a slice weighs a hyphenated
    compound by the book's other pages as a build of the whole book does."""
    built = {p.number: p for p in pages}
    return hyphens.spellings([built.get(p.number, p) for p in whole])


def book_style(
    book: Book,
    body: list[PageText],
    dash: typography.DashStyle | None,
    dots: typography.EllipsisStyle | None = None,
) -> str:
    """How the book is set, as the OCR layer's lines show it, for a model to be told."""
    return quotes.style_note(*_style(book, body, dash, dots))


def ellipsis_style(book: Book, body: list[PageText]) -> typography.EllipsisStyle | None:
    """The book's ellipsis style: as book.toml sets it, else its gaps as measured on a scan
    and the glyph or dots as its layer reads them (said aloud). A born-digital PDF's
    ellipses are exact, so they are left as they are.
    """
    if book.ellipsis and book.ellipsis_space is not None:
        return typography.EllipsisStyle(book.ellipsis, book.ellipsis_space)
    if not ocrcheck.scanned(book.source):
        return None
    lines = [ln.text for p in body for ln in p.lines]
    layer = typography.guess_ellipsis(lines)
    scan = scanstyle.measure_ellipses(
        book.source, [p.number for p in body], book.stages / "ellipsis.json"
    )
    guess = scanstyle.scanned_style(layer, scan)
    if guess is None:
        return None
    space = "true" if guess.space_before else "false"
    found = f"measured on the scan: {scan.describe()}" if scan else "read in the text layer"
    print(
        f"Ellipsis style {found}: {guess.dots!r}, "
        f"{'a' if guess.space_before else 'no'} space before. To settle it, put "
        f'ellipsis = "{guess.dots}" and ellipsis_space = {space} in book.toml.',
        file=sys.stderr,
    )
    return guess


def line_descent(book: Book, body: list[PageText]) -> float | None:
    """How far the book's descenders hang below its line boxes: as book.toml sets it, else
    as measured on a scan (said aloud). A born-digital PDF's boxes hold their descenders."""
    if book.descent is not None:
        return book.descent
    if not ocrcheck.scanned(book.source):
        return None
    found = scanstyle.measure_descent(book.source, body, book.stages / "descent.json")
    if found is not None:
        print(
            f"Line descent measured on the scan: {found} of a line below its box. To settle "
            f"it, put descent = {found} in book.toml.",
            file=sys.stderr,
        )
    return found


def dash_style(book: Book, body: list[PageText]) -> typography.DashStyle | None:
    """The book's dash style: as book.toml sets it, else as measured on a scan (said aloud).

    A born-digital PDF's dashes are exact, so they are left as they are.
    """
    if book.dash and book.dash_spacing:
        return typography.DashStyle(book.dash, book.dash_spacing)
    if not ocrcheck.scanned(book.source):
        return None
    guess = scanstyle.guess(
        book.source, [p.number for p in body], book.stages / "typography.json", body
    )
    if guess is None:
        return None
    name = {"–": "en", "—": "em"}[guess.style.dash]
    print(
        f"Dash style measured on the scan: {guess.describe()}. To settle it, put "
        f'dash = "{guess.style.dash}" ({name}) and dash_spacing = "{guess.style.spacing}" '
        "in book.toml.",
        file=sys.stderr,
    )
    return guess.style


def _answered(answers: Corrections) -> dict[int, list[tuple[float, float, float, float]]]:
    """Per page, the boxes of regions the text layer lacked that a human typed text for."""
    out: dict[int, list[tuple[float, float, float, float]]] = {}
    for c in answers.by_key.values():
        if c.last < c.first and c.box and c.text:
            out.setdefault(c.page, []).append(c.box)
    return out


def build(
    book: Book,
    pages: tuple[int, int] | None = None,
    use_models: bool = True,
    check_ocr: bool = True,
) -> Document:
    return run(book, pages, use_models, check_ocr).doc
