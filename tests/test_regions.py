import pymupdf

from roboscriptorium import corrections, flags
from roboscriptorium.corrections import Corrections
from roboscriptorium.ir import SourceRef
from roboscriptorium.layout import Region
from roboscriptorium.pdf import Line, PageText
from roboscriptorium.roles import LineRole


def _page(number: int = 1) -> PageText:
    lines = [Line("body text " * 5, 50, 80 + 15 * i, 350, 92 + 15 * i) for i in range(10)]
    lines[5] = Line("G.J. Sorgdrager * 1919", 150, 155, 250, 167)
    return PageText(number, 400, 600, lines)


def test_flags_a_dropped_inscription_and_centred_lines():
    page = _page()
    roles = {SourceRef(1, 5): LineRole("artifact", 0.5, 0.3)}
    found = flags.find([page], roles)
    assert [(f.first, f.treatment) for f in found] == [(5, "dropped")]
    assert set(found[0].reasons) == {"dropped-mid-page", "dropped-unsure"}


def test_answers_apply_and_go_stale_when_the_text_layer_changes(tmp_path):
    page = _page()
    roles = {SourceRef(1, 5): LineRole("artifact", 0.5, 0.3)}
    region = flags.find([page], roles)[0]
    answers = Corrections(tmp_path / "regions.jsonl")
    answers.record(region, "text", "G.J. Sorgdrager * 13.6.1919")

    fixed, fixed_roles, applied = corrections.apply(
        [page], roles, Corrections(tmp_path / "regions.jsonl")
    )
    assert applied == 1
    assert fixed_roles[SourceRef(1, 5)].role == "body"
    assert fixed[0].lines[5].text == "G.J. Sorgdrager * 13.6.1919"
    # The text layer itself is left as it was: the review keys its answers on it.
    assert page.lines[5].text == "G.J. Sorgdrager * 1919"
    assert roles[SourceRef(1, 5)].role == "artifact"
    assert [f.key for f in flags.find([page], roles)] == [region.key]

    changed = _page()
    changed.lines[5] = Line("G.J. Sorgdrager", 150, 155, 250, 167)
    assert corrections.apply([changed], {}, answers)[2] == 0


def test_text_typed_for_a_missing_region_is_inserted_with_its_paragraphs(tmp_path):
    from roboscriptorium.reflow import reflow

    page = _page()
    roles: dict = {}
    region = flags.Flag("p1-x", 1, 3, 2, "", "missing", ["missing-text"], (50, 125, 350, 150))
    answers = Corrections(tmp_path / "regions.jsonl")
    answers.record(region, "text", "First para-\ngraph wraps here.\n\nSecond one.")
    fixed, fixed_roles, applied = corrections.apply([page], roles, answers)
    assert applied == 1
    assert [ln.text for ln in fixed[0].lines[3:5]] == ["First paragraph wraps here.", "Second one."]
    # Lines below the insertion keep pointing at their text-layer lines.
    assert [ln.source for ln in fixed[0].lines[2:7]] == [2, 3, 3, 3, 4]
    blocks = reflow(fixed, fixed_roles)
    texts = [b.text for b in blocks]
    assert any(t.endswith("First paragraph wraps here.") for t in texts)
    assert any(t.startswith("Second one.") for t in texts)
    assert max(s.line for b in blocks for s in b.sources) == len(page.lines) - 1
    assert len(page.lines) == 10


def test_a_retyped_line_keeps_its_text_layer_identity_below_an_insertion(tmp_path):
    page = _page()
    roles = {SourceRef(1, 5): LineRole("artifact", 0.5, 0.3)}
    retyped = flags.find([page], roles)[0]
    missing = flags.Flag("p1-x", 1, 3, 2, "", "missing", ["missing-text"], (50, 125, 350, 150))
    answers = Corrections(tmp_path / "regions.jsonl")
    answers.record(retyped, "text", "G.J. Sorgdrager * 13.6.1919")
    answers.record(missing, "text", "An inserted line.")
    fixed, _, applied = corrections.apply([page], roles, answers)
    assert applied == 2
    line = next(ln for ln in fixed[0].lines if ln.text.startswith("G.J."))
    assert fixed[0].lines.index(line) == 6
    assert line.source == 5


def test_a_drawn_initial_goes_back_in_front_of_its_word(tmp_path):
    from roboscriptorium.epub import _block
    from roboscriptorium.reflow import reflow

    lines = [
        Line("NCE upon a time", 110, 80, 350, 92),
        Line("there was a doctor", 110, 95, 350, 107),
    ]
    lines += [Line("body text " * 5, 50, 110 + 15 * i, 350, 122 + 15 * i) for i in range(8)]
    page = PageText(1, 400, 600, lines)
    picture = flags.Flag("p1-o", 1, 0, -1, "", "missing", ["picture"], (50, 78, 105, 110))
    answers = Corrections(tmp_path / "regions.jsonl")
    answers.record(picture, "initial", "O")
    fixed, fixed_roles, applied = corrections.apply([page], {}, answers)
    assert applied == 1
    first = reflow(fixed, fixed_roles)[0]
    assert first.text.startswith("ONCE upon a time there was")
    assert first.initial
    assert _block(first).startswith('<p class="opening"><span class="initial">O</span>NCE')


def test_sideways_caption_becomes_one_region():
    scraps = ["o", "s", "c", ".6", "<u", "(ft", "o", "I-o"]
    lines = [Line(s, 241, 164 + 14 * i, 245, 173 + 14 * i) for i, s in enumerate(scraps)]
    page = PageText(25, 319, 493, lines)
    found = flags.find([page], {})
    assert [(f.first, f.last, f.reasons) for f in found] == [(0, 7, ["rotated"])]
    assert found[0].box[1] < 164 and found[0].box[3] > 271


def test_turned_caption_is_one_region_and_the_scraps_over_the_picture_are_not_judged():
    from roboscriptorium.layout import Region

    scraps = ["W", "a", "~", "n", "e", "o", "r"]
    lines = [
        Line(s, 20 + 30 * i, 100 + 40 * i, 26 + 30 * i, 109 + 40 * i) for i, s in enumerate(scraps)
    ]
    lines.append(Line("an", 280, 200, 290, 210))
    page = PageText(83, 319, 493, lines)
    layout = {
        83: [
            Region("figure", 0.9, 10, 20, 270, 470),
            Region("figure_caption", 0.8, 275, 30, 300, 460, turned=True),
        ]
    }
    found = flags.find([page], {}, layout)
    assert [(f.first, f.last, f.reasons) for f in found] == [
        (0, 6, ["picture"]),
        (7, 7, ["rotated"]),
    ]


def test_sideways_regions_are_mapped_back_onto_the_upright_page():
    from roboscriptorium.layout import _unturn

    # A 100×200 page: a strip down its right edge is a strip along the bottom turned 90°.
    assert _unturn([10, 80, 190, 100], 90, 100, 200) == (80, 10, 100, 190)
    assert _unturn([10, 0, 190, 20], 270, 100, 200) == (80, 10, 100, 190)


def test_initial_candidates_come_from_the_word_it_begins():
    from roboscriptorium import initials

    vocab = {"once", "nce", "that", "what", "chat"}
    assert initials.candidates(initials.fragment("NCE upon a time"), vocab) == ["O"]
    assert initials.candidates(initials.fragment("HAT Winter"), vocab) == ["C", "T", "W"]


def test_a_caption_stays_out_of_the_text_and_keeps_its_turn(tmp_path):
    page = _page()
    roles: dict = {}
    sideways = flags.Flag("p1-c", 1, 0, -1, "", "missing", ["rotated"], (360, 80, 380, 400))
    answers = Corrections(tmp_path / "regions.jsonl")
    answers.record(sideways, "caption", "“And the voyage began”", turn=270)

    reread = Corrections(tmp_path / "regions.jsonl")
    assert reread.by_key["p1-c"].turn == 270
    fixed, _, applied = corrections.apply([page], roles, reread)
    assert applied == 1
    assert len(fixed[0].lines) == 10


def test_a_dropped_speck_is_not_flagged():
    page = _page()
    page.lines.insert(3, Line("1", 258, 78, 260, 81))
    roles = {SourceRef(1, 3): LineRole("artifact", 0.6, 0.2)}
    assert 3 not in [f.first for f in flags.find([page], roles)]


def test_an_answer_that_matches_no_reading_is_queried_once_then_saved(tmp_path):
    from roboscriptorium import review

    page = _page()
    doubt = flags.Flag(
        "k1", 1, 2, 2, "De sheriff stuurt een patrouillewagen, zei ze.", "text", ["ocr-doubt"],
        readings=[
            {"text": "De sheriff stuurt een patrouillewagen, zei ze.", "votes": []},
            {"text": "De sheriff stuurt een patrouillewagen,’ zei ze.", "votes": ["a"]},
        ],
        span=(22, 39),
    )  # fmt: skip
    answers = Corrections(tmp_path / "review" / "regions.jsonl")
    page_review = review.RegionReview(
        tmp_path / "none.pdf", [page], [doubt], answers, lambda: ([page], [doubt], 0), "nld"
    )
    # A reading chosen as it is saves at once.
    saved = page_review.record({"key": "k1", "action": "text", "text": doubt.readings[1]["text"]})
    assert saved["text"] == doubt.readings[1]["text"]
    # A typed line that matches none of the readings is queried, not saved …
    typed = "De sheriff stuurt een patrouilewagen,’ zei ze."
    out = page_review.record({"key": "k1", "action": "text", "text": typed})
    assert "none of the readings" in out["warning"]
    assert answers.for_flag(doubt).text == doubt.readings[1]["text"]
    assert "patrouilewagen" in (tmp_path / "review" / "warnings.jsonl").read_text()
    # … and saved when the reviewer confirms it.
    out = page_review.record({"key": "k1", "action": "text", "text": typed, "confirm": True})
    assert out["text"] == typed
    # A straight quote in a book set with curly ones is curled, as the pipeline would.
    straight = "De sheriff stuurt een patrouillewagen,' zei ze."
    saved = page_review.record({"key": "k1", "action": "text", "text": straight})
    assert "warning" not in saved and saved["text"] == doubt.readings[1]["text"]
    # Spacing and quote glyphs alone don't make a typed line a stranger.
    spaced = "De sheriff  stuurt een patrouillewagen,’ zei ze. "
    assert "warning" not in page_review.record({"key": "k1", "action": "text", "text": spaced})
    # Dropping the region carries no text to check.
    assert "warning" not in page_review.record({"key": "k1", "action": "drop", "text": None})


def test_a_washed_out_page_is_one_region_and_nothing_on_it_is_asked_apart():
    roles = {SourceRef(n, 5): LineRole("artifact", 0.5, 0.3) for n in (1, 2)}
    found = flags.find([_page(1), _page(2)], roles, faint={1})
    assert [(f.page, f.first, f.last, f.reasons) for f in found] == [
        (1, 0, 9, ["washed-out"]),
        (2, 5, 5, ["dropped-mid-page", "dropped-unsure"]),
    ]
    assert found[0].box == (0.0, 0.0, 400, 600) and found[0].treatment == "text"


def _gapped(above: str, picture: bool = False):
    """Ten running-text lines with a line's worth of white space after line 4."""
    lines = []
    for i in range(10):
        y = 80 + 15 * i + (15 if i >= 5 else 0)
        lines.append(Line(above if i == 4 else "en zo verder in de tekst", 50, y, 350, y + 12))
    regions = {1: [flags.Region("figure", 0.9, 50, 155, 350, 168)]} if picture else None
    return PageText(1, 400, 600, lines), regions


def test_white_space_inside_a_sentence_is_a_lost_line():
    page, _ = _gapped("Haar intonatie geeft de woorden een andere be-")
    found = flags.find([page], {})
    assert [(f.first, f.last, f.reasons) for f in found] == [(5, 4, ["lost-line"])]


def test_white_space_after_a_sentence_or_around_a_picture_is_no_lost_line():
    page, _ = _gapped("en toen was het stil.")
    assert flags.find([page], {}) == []
    page, _ = _gapped("en toen liep hij naar de")
    page.lines[5] = Line("*_Een voetnoot onder de tekst", 50, 170, 350, 182)
    assert flags.find([page], {}) == []
    page, regions = _gapped("en toen liep hij naar de", picture=True)
    assert [f.reasons for f in flags.find([page], {}, regions)] == [["picture"]]


def test_verse_with_white_space_between_its_stanzas_is_no_lost_line():
    # Short lines stopping mid-sentence, white space between them: a song, not a gap.
    verse = ["Ik vertel geen", "herinneringen", "En bij het tellen", "van je ogen",
             "En dat je nu pas", "huilt", "Dat kan ik je", "eindelijk vergeven"]  # fmt: skip
    # Stanzas of two lines 15 apart, a blank line between them.
    ys = [80 + 15 * i + 15 * (i // 2) for i in range(len(verse))]
    lines = [Line(t, 50, y, 50 + 9 * len(t), y + 12) for t, y in zip(verse, ys, strict=True)]
    assert flags.find([PageText(1, 400, 600, lines)], {}) == []
    # A short line inside prose isn't one either: a mid-sentence line there is full.
    page, _ = _gapped("en toen liep hij naar de")
    page.lines[4] = Line("en toen liep hij naar de", 50, 140, 220, 152)
    assert flags.find([page], {}) == []


def test_a_section_opening_in_lower_case_asks_for_its_drawn_initial():
    lines = [
        Line("HOOFDSTUK 9", 150, 60, 250, 75),
        Line("et wolvenschip had duidelijk problemen.", 50, 100, 350, 112),
        Line("het zeil hing slap en de roeiers waren moe.", 50, 115, 350, 127),
        Line("Het water was koud.", 50, 130, 350, 142),
    ]
    page = PageText(79, 400, 600, lines)
    heading = {SourceRef(79, 0): LineRole("chapter_heading", 0.9, 0.05)}

    def lost(roles):
        return [f.first for f in flags.find([page], roles) if "initial-lost" in f.reasons]

    # Lower case mid-section, or text below no heading, is no lost initial.
    assert lost({}) == []
    capital = PageText(79, 400, 600, [lines[0], lines[3], lines[2]])
    assert [f for f in flags.find([capital], heading) if "initial-lost" in f.reasons] == []
    # A dropped speck between the heading and the text doesn't hide it.
    speck = PageText(79, 400, 600, [lines[0], Line("~", 200, 85, 205, 90), *lines[1:]])
    speck_roles = heading | {SourceRef(79, 1): LineRole("artifact", 0.9, 0.01)}
    assert [f.first for f in flags.find([speck], speck_roles) if "initial-lost" in f.reasons] == [2]
    assert lost(heading) == [1]
    # A section opening on a word set in capitals: its first letter may be the drawing.
    caps = PageText(79, 400, 600, [lines[0], Line("HAT was the end of it.", 50, 100, 350, 112)])
    assert [f.first for f in flags.find([caps], heading) if "initial-lost" in f.reasons] == [1]
    # A single capital ("I") or a numeral is no such word.
    for opening in ("I was there.", "1914 was a year."):
        page_i = PageText(79, 400, 600, [lines[0], Line(opening, 50, 100, 350, 112)])
        assert [f for f in flags.find([page_i], heading) if "initial-lost" in f.reasons] == []


def test_an_epigraph_is_not_asked_what_it_is():
    motto = PageText(
        7,
        300,
        500,
        [
            Line("‘It’s closing time’", 104, 100, 172, 112),
            Line("(Leonard Cohen, The Future)", 80, 116, 195, 128),
        ],
    )
    body = {SourceRef(7, i): LineRole("body", 0.98, 0.98) for i in range(2)}
    quoted = {SourceRef(7, 0)}
    assert flags.find([motto], body, quotes=quoted)
    assert flags.find([motto], body, quotes=quoted, epigraph=set(body)) == []


def test_an_epigraph_line_with_another_doubt_is_still_asked():
    lines = [Line("nQthiri£,\\and", 120, 100, 170, 112), Line("De |", 118, 116, 140, 128)]
    noise = PageText(58, 300, 500, lines)
    roles = {SourceRef(58, i): LineRole("body", 0.9, 0.9) for i in range(2)}
    found = flags.find([noise], roles, epigraph=set(roles))
    assert any("garbled" in f.reasons for f in found)


def test_a_garbled_line_the_ocr_check_settled_is_not_asked_one_it_left_garbled_is():
    lines = [
        Line("eNese:", 120, 100, 170, 112),
        Line("She paused for a beat, then made a mark on her sheet.", 40, 116, 260, 128),
        Line("nQthiri£,\\and", 118, 132, 160, 144),
    ]
    page = PageText(168, 300, 500, lines)
    roles = {SourceRef(168, i): LineRole("body", 0.9, 0.9) for i in range(3)}
    # As read, the first and the last are garbled.
    found = flags.find([page], roles)
    assert sorted(f.first for f in found if "garbled" in f.reasons) == [0, 2]
    # The OCR check settled the first as a reader read it; the last it left as it was.
    settled = {SourceRef(168, i): line.text for i, line in enumerate(lines)}
    settled[SourceRef(168, 0)] = "“Yes.”"
    found = flags.find([page], roles, settled=settled)
    assert [f.first for f in found if "garbled" in f.reasons] == [2]


def test_a_number_kept_as_text_bare_or_among_noise_is_still_asked_as_garbled():
    for text in ("214", "1| ~4 ;l"):
        page = PageText(214, 300, 500, [Line(text, 118, 100, 160, 112)])
        found = flags.find([page], {SourceRef(214, 0): LineRole("body", 0.9, 0.9)})
        assert any("garbled" in f.reasons for f in found), text


def test_a_time_a_range_or_a_quoted_number_is_not_asked_as_garbled():
    lines = [Line("rao", 120, 100, 150, 112), Line("1914–1918", 120, 116, 170, 128)]
    page = PageText(133, 300, 500, lines)
    roles = {SourceRef(133, i): LineRole("body", 0.9, 0.9) for i in range(2)}
    settled = {SourceRef(133, 0): "12:30.”", SourceRef(133, 1): "1914–1918"}
    found = flags.find([page], roles, settled=settled)
    assert not [f for f in found if "garbled" in f.reasons]
    settled[SourceRef(133, 0)] = "“42”"
    found = flags.find([page], roles, settled=settled)
    assert not [f for f in found if "garbled" in f.reasons]


def test_a_misprint_keeps_the_answer_as_printed_and_writes_the_edition_line_to_the_errata(
    tmp_path,
):
    from roboscriptorium import errata, review

    page = _page()
    page.lines[2] = Line("‘Ach zo,’ zeI ik, ‘welk soort?’", 50, 110, 350, 122)
    page.lines[7] = Line("en toen zeI hij niets", 50, 185, 350, 197)
    printed = page.lines[2].text
    doubt = flags.Flag(
        "k1", 1, 2, 2, "‘Ach zo,’ zel ik, ‘welk soort?’", "text", ["ocr-doubt"],
        readings=[{"text": "‘Ach zo,’ zel ik, ‘welk soort?’", "votes": []},
                  {"text": printed, "votes": ["glm-ocr"]}],
    )  # fmt: skip
    answers = Corrections(tmp_path / "review" / "regions.jsonl")
    page_review = review.RegionReview(
        tmp_path / "none.pdf",
        [page],
        [doubt],
        answers,
        lambda: ([page], [doubt], 0),
        "nld",
        book_root=tmp_path,
    )
    fix = "‘Ach zo,’ zei ik, ‘welk soort?’"
    saved = page_review.record({"key": "k1", "action": "text", "text": printed, "misprint": fix})
    assert saved["text"] == printed  # the readers are scored on what the page prints
    # "zeI" is printed twice on the page: the erratum takes the word after it too.
    assert errata.load(tmp_path) == [errata.Erratum(1, "zeI ik,", "zei ik,")]
    assert page_review.state()["items"][0]["errata"] == [
        {"page": 1, "printed": "zeI ik,", "reads": "zei ik,", "keep": "edition", "chapter": None}
    ]
    # Answered again with another correction, the erratum is replaced, not added to.
    page_review.record(
        {"key": "k1", "action": "text", "text": printed, "misprint": fix.replace("zei", "zei,")}
    )
    assert errata.load(tmp_path) == [errata.Erratum(1, "zeI ik,", "zei, ik,")]
    # A "misprint" that changes nothing is refused, and so the answer isn't saved either.
    out = page_review.record({"key": "k1", "action": "text", "text": printed, "misprint": printed})
    assert out["refused"]


def test_a_title_set_small_over_two_lines_is_one_question_and_body_lines_stay_apart():
    body = [Line("body text " * 5, 10, 200 + 12.5 * i, 260, 210 + 12.5 * i) for i in range(4)]
    title = [
        Line("COMPUTERS KUNNEN DE POT OP", 10, 278, 140, 284),
        Line("ALS JE NOG DRONKEN BENT VAN DE NACHT TEVOREN", 10, 291, 216, 297),
    ]
    after = [Line("body text " * 5, 10, 312 + 12.5 * i, 260, 322 + 12.5 * i) for i in range(6)]
    page = PageText(1, 300, 500, body + title + after)
    # The layout model boxed the title's first line only; the role model dropped it.
    roles = {SourceRef(1, 4): LineRole("artifact", 0.5, 0.3)}
    (found,) = flags.find([page], roles)
    assert (found.first, found.last) == (4, 5)
    # A body line's question takes no neighbour, however tight.
    quote = flags.find([page], {}, quotes={SourceRef(1, 7)})
    assert [(f.first, f.last) for f in quote if "quotes" in f.reasons] == [(7, 7)]


def test_a_scrap_too_small_for_its_letters_is_a_speck_and_not_asked():
    lines = [Line("body text " * 5, 28, 6 + 12.5 * i, 278, 15 + 12.5 * i) for i in range(8)]
    lines.insert(2, Line("ee s ba a", 300, 28, 305, 31))
    page = PageText(1, 320, 500, lines)
    roles = {SourceRef(1, 2): LineRole("artifact", 0.9, 0.05)}
    assert flags.find([page], roles) == []
    # Six letters as wide as they should be is no speck: dropped mid-page, it is asked.
    page.lines[2] = Line("ee s ba a", 28, 28, 70, 31)
    assert [f.reasons for f in flags.find([page], roles)] == [["dropped-mid-page"]]


def test_a_line_set_like_an_answered_heading_is_asked_and_shouting_in_a_paragraph_is_not():
    def page(number: int, middle: str, gap: float) -> PageText:
        top = [Line("body text " * 5, 10, 20 + 12.5 * i, 260, 29 + 12.5 * i) for i in range(4)]
        y = 20 + 12.5 * 3 + gap
        mid = Line(middle, 10, y, 200, y + 8)
        rest = [
            Line("body text " * 5, 10, y + gap + 12.5 * i, 260, y + gap + 9 + 12.5 * i)
            for i in range(5)
        ]
        return PageText(number, 300, 500, top + [mid] + rest)

    answered = page(1, "DE SCHUIMENDE ANORAKJES", 24)
    title = page(2, "DE STILLE RIJDER, AFLEVERING IV", 24)
    shout = page(3, "OF ZE EEN SCAMPI’TJE WILDE", 12.5)
    found = flags.find([answered, title, shout], {}, headings={SourceRef(1, 4)})
    asked = [(f.page, f.first) for f in found if "like-heading" in f.reasons]
    # The answered line stays asked too, so its answer stays in the review.
    assert asked == [(1, 4), (2, 4)]


def test_a_scrap_wholly_in_the_margin_is_a_speck_but_a_short_line_in_the_column_is_not():
    lines = [Line("body text " * 5, 24, 11 + 12 * i, 274, 20 + 12 * i) for i in range(8)]
    lines.insert(2, Line("ee = 8 a", 292.4, 31.1, 300.9, 35.6))  # 4.5 points: not short
    page = PageText(1, 320, 500, lines)
    roles = {SourceRef(1, 2): LineRole("artifact", 0.9, 0.05)}
    assert flags.find([page], roles) == []
    page.lines[2] = Line("ee = 8 a", 120, 31.1, 128.5, 35.6)  # inside the column: asked
    assert [f.reasons for f in flags.find([page], roles)] == [["dropped-mid-page"]]


def test_a_line_asked_for_is_a_region_whose_answer_applies_without_asking_again(tmp_path):
    page = _page()
    page.lines[3] = Line("Waar zijn de hete zomer van mijn", 50, 125, 350, 137)
    (asked,) = flags.asked([page], "hete zomer")
    assert (asked.page, asked.first, asked.last, asked.treatment) == (1, 3, 3, "text")
    assert asked.key == flags.region_key(1, page.lines[3].text)
    assert flags.asked([page], "koude winter") == []

    answers = Corrections(tmp_path / "regions.jsonl")
    answers.record(asked, "text", "Waar zijn de hete zomers van mijn")
    fixed, _, applied = corrections.apply([page], {}, Corrections(tmp_path / "regions.jsonl"))
    assert applied == 1 and fixed[0].lines[3].text == "Waar zijn de hete zomers van mijn"


def test_lines_in_a_table_the_layout_model_is_sure_of_are_asked_about():
    from roboscriptorium.layout import Region

    lines = [
        Line("This book is dedicated to my wife Michelle,", 105, 146, 273, 157),
        Line("Milton Keynes", 90, 381, 181, 395),
        Line("Askews Aug-2009", 90, 447, 245, 461),
    ]
    page = PageText(11, 378, 624, lines)
    label = Region("table", 0.97, 80, 370, 269, 515)
    found = flags.find([page], {}, {11: [label]})
    assert [(f.first, f.last, f.reasons) for f in found if "table" in f.reasons] == [
        (1, 2, ["table"])
    ]
    # A running head the model half-heartedly calls a table is not asked about.
    unsure = Region("table", 0.52, 80, 370, 269, 515)
    assert not [f for f in flags.find([page], {}, {11: [unsure]}) if "table" in f.reasons]


def _openings(words: list[str], picture: bool = False) -> tuple[list[PageText], dict, dict]:
    from roboscriptorium.roles import LineRole

    pages, roles = [], {}
    for n, word in enumerate(words, start=1):
        lines = [
            Line("CHAPTER", 150, 60, 230, 72),
            Line(f"{word} the rest of it went on", 40, 120, 340, 132),
        ]
        pages.append(PageText(n, 378, 624, lines))
        roles[SourceRef(n, 0)] = LineRole("chapter_heading", 0.9, 0.0, "")
        roles[SourceRef(n, 1)] = LineRole("body", 0.9, 0.9, "")
    # The spotter's mark: beside the opening's first line, or apart in the page's foot.
    at = (4, 110, 38, 170) if picture else (40, 400, 340, 560)
    layout = {p.number: [Region("figure", 0.9, *at)] for p in pages}
    return pages, roles, layout


def test_a_book_opening_its_sections_in_capitals_is_not_asked_about_lost_initials():
    known = {"lying", "that", "while", "almost", "patrons", "back"}.__contains__
    pages, roles, layout = _openings(
        ["LYING", "THAT", "WHILE", "ALMOST", "PATRONS", "BACK", "YING"]
    )
    asked = [
        f.page
        for f in flags.find(pages, roles, layout=layout, known=known)
        if "initial-lost" in f.reasons
    ]
    # The one that isn't a word is still asked; a picture elsewhere on the page changes nothing.
    assert asked == [7]
    # Without the spotter's marks the word list decides alone.
    assert [
        f.page for f in flags.find(pages, roles, known=known) if "initial-lost" in f.reasons
    ] == [7]


def test_lost_initials_leaving_fragments_are_all_asked():
    known = {"hat", "our", "arch"}.__contains__
    pages, roles, _ = _openings(["HAT", "NCE", "UEEN", "OHN", "OUR", "VERYTHING", "ARCH"])
    asked = [f.page for f in flags.find(pages, roles, known=known) if "initial-lost" in f.reasons]
    assert asked == [1, 2, 3, 4, 5, 6, 7]


def test_lost_initials_beside_their_drawings_are_asked_however_many_fragments_are_words():
    # Dolittle: "HAT", "HEN", "ARCH" are words; past 80% of them the word list alone would
    # take the book for one that opens in capitals.
    known = {"hat", "hen", "arch", "ailing", "ight", "ently", "ery", "our", "ving"}.__contains__
    words = ["HAT", "HEN", "ARCH", "AILING", "IGHT", "ENTLY", "ERY", "OUR", "VING", "NCE"]
    pages, roles, layout = _openings(words, picture=True)
    asked = [
        f.page
        for f in flags.find(pages, roles, layout=layout, known=known)
        if "initial-lost" in f.reasons
    ]
    assert asked == list(range(1, 11))


def test_a_reading_that_repeats_a_sentence_is_never_offered():
    from roboscriptorium.golden import scoring

    invented = " ".join(["“Now, what do you think of that?” said the old man."] * 3)
    assert scoring.repeats(invented)
    # Prose that says a short thing twice, or repeats short replies, is prose.
    prose = (
        "“Yes.” “Yes.” “Yes.” She looked at me. “Now, what do you think of that?” "
        "I didn’t answer. “Now, what do you think of that?” she asked again."
    )
    assert not scoring.repeats(prose)


def test_a_washed_out_page_offers_only_its_inked_lines_reading(tmp_path, monkeypatch):
    from roboscriptorium import faint

    doc = pymupdf.open()
    page = doc.new_page(width=300, height=400)
    page.insert_text((60, 80), "PART ONE", fontsize=14)
    doc.save(tmp_path / "source.pdf")
    lines = [Line("PART ONE", 60, 68, 140, 84), Line("ie ; “| — wr", 40, 200, 200, 212)]
    assert faint.inked(tmp_path / "source.pdf", PageText(1, 300, 400, lines)) == {0}


def test_a_typed_answer_takes_the_books_curly_quotes():
    from roboscriptorium import review

    line = "She frowned. “T’'ll call the doctor in Emerg and see what he says.”"
    typed = 'She frowned. "I\'ll call the doctor in Emerg and see what he says."'
    assert review.curled_answer(typed, [line]) == (
        "She frowned. “I’ll call the doctor in Emerg and see what he says.”"
    )
    assert not review.doubtful(line, [], "text", review.curled_answer(typed, [line]))
    # A book set in straight marks keeps the reviewer's.
    assert review.curled_answer(typed, ['She frowned. "T\'ll call."']) == typed


def test_a_quote_card_shows_every_readers_reading_identical_ones_as_one_with_their_votes():
    lines = [Line("‘Ik kom morgen,’ zei hij. notice.” .", 40, 100, 300, 112)]
    page = PageText(120, 400, 600, lines)
    roles = {SourceRef(120, 0): LineRole("body", 0.9, 0.9)}
    ref = SourceRef(120, 0)
    proposed = {
        ref: {
            "scan reading": "‘Ik kom morgen,’ zei hij. notice.”",
            "glm-ocr": "‘Ik kom morgen,’ zei hij. notice.”",
            "tesseract": "‘Ik kom morgen,’ zei hij. notice.” .",
            "Qwen": "‘Ik kom morgen,’ zei hij. notice.”",
        }
    }
    found = flags.find([page], roles, quotes={ref}, proposed=proposed)
    readings = {r["text"]: r["votes"] for r in found[0].readings}
    assert readings["‘Ik kom morgen,’ zei hij. notice.”"] == ["scan reading", "glm-ocr", "Qwen"]
    assert readings["‘Ik kom morgen,’ zei hij. notice.” ."] == ["tesseract"]
