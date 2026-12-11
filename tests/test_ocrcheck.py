import json

import pymupdf
import pytest

from roboscriptorium import corrections, flags, hyphens, ocrcheck, ocrdoubts, pdf, readers
from roboscriptorium.corrections import Corrections
from roboscriptorium.ir import SourceRef
from roboscriptorium.ocrcheck import Suspect, differences
from roboscriptorium.pdf import Line, PageText


def _spans(ours: str, theirs: str) -> list[tuple[str, str]]:
    return [(ours[a0:a1], theirs[b0:b1]) for a0, a1, b0, b1 in differences(ours, theirs)]


def _versions(ours: str, *others: str) -> list[list[str]]:
    return [v for _, _, v in ocrcheck.merged_differences(ours, list(others))]


def test_an_all_capitals_version_is_added_only_for_a_short_word_mixing_case():
    # Nothing to add: a capitalised word, a long mixed-case name, a lowercase word.
    assert _versions("zei Tolly", "zei Polly") == [["Polly"]]
    assert _versions("bij McDonald thuis", "bij McDonalds thuis") == [["McDonalds"]]
    assert _versions("de voc was", "de voe was") == [["voe"]]
    # Numbers stay numbers, with or without a letter after them.
    assert [ocrcheck._small_capitals(w) for w in ("11", "111", "10", "11D", "10F", "A1")] == [
        None
    ] * 6
    assert ocrcheck._small_capitals("LC1") == "LCI"
    # Small capitals read in mixed case or with a digit for a letter.
    assert _versions("bij de vTM nieuws", "bij de VTM nieuws") == [["VTM"]]
    assert _versions("bij de vTM nieuws", "bij de vIM nieuws") == [["vIM", "VTM"]]
    assert _versions("bij LC1 thuis", "bij LC! thuis") == [["LC!", "LCI"]]
    assert _versions("op ocMw af", "op ocmw af") == [["ocmw", "OCMW"]]


def test_lower_case_small_capitals_raise_a_doubt_only_where_no_word_or_contraction_fits():
    from collections import Counter

    words = Counter({"zo": 40, "even": 30, "foto": 9, "album": 3, "wa": 1, "it": 300})

    def doubts(line):
        return [(line[a0:a1], v) for a0, a1, v in ocrcheck.capitals_doubts(line, [], words)]

    # Contractions, words the book uses, long parts, words with a vowel, capitals: none.
    assert doubts("I didn't say it's what you're after, ’s avonds") == []
    assert doubts("zo-even een foto-album van de bijeenkomst") == []
    assert doubts("de Waffen-SS en een U-bocht") == []
    assert doubts("en het was een mooie dag") == []
    assert doubts("met z’n vriend, m'n zĳ en l’eau") == []
    assert doubts("de café-inboedel en één-nul") == []
    # A short joined part, or a short word without a vowel.
    assert doubts("de usb-stick bij de ss-chef") == [
        ("usb-stick", ["USB-stick"]),
        ("ss-chef", ["SS-chef", "ss-CHEF"]),
    ]
    assert doubts("een u-bocht, de ss. En de wa-dienstplicht") == [
        ("u-bocht,", ["U-bocht,"]),
        ("ss.", ["SS."]),
        ("wa-dienstplicht", ["WA-dienstplicht"]),
    ]
    assert doubts("drie sd’ers in een stationcar/suv-hybride") == [
        ("sd’ers", ["SD’ers"]),
        ("stationcar/suv-hybride", ["stationcar/SUV-hybride"]),
    ]
    # A span a reading already disputes is left to that suspect.
    assert ocrcheck.capitals_doubts("de usb-stick lag", [(3, 12)], words) == []


def test_a_disputed_span_gets_capitals_only_for_a_reading_small_capitals_could_be():
    from collections import Counter

    words = Counter({"zo": 40, "even": 30, "ver": 5})

    def more(ours, *versions):
        return ocrcheck.capitals_versions(ours, list(versions), words)

    # Words with a vowel, a contraction, a word the book uses, capitals already read: none.
    assert more("ver.", "var.") == []
    assert more("don't", "dont") == []
    assert more("zo-even", "zo—even") == []
    assert more("tv.", "TV.") == []
    assert more("csc.", "cbc.", "CBC.") == []
    assert more("sr", "sF", "sf", "SF") == []
    # The layer's piece another version reads otherwise: no capitals of the misreading.
    assert more("hdng", "hang") == []
    assert more("zn", "zijn") == []
    assert more("rrr?", "11F?") == []
    assert more("p-day", "d-day") == ["p-DAY", "D-day", "d-DAY"]
    assert more("Tv", "TV", "tv") == []
    assert more("mijn", "míjn", "mýjn") == []
    assert more("gevlucht.", "gevlu cht.") == []
    assert more("I’ll", "I ‘ll") == []
    assert more("a-a-a-f…", "a-a-a-f..") == []
    # A reading without a vowel, or with a short joined part, in capitals.
    assert more("ver.", "vcr.") == ["VCR."]
    assert more("ver. “Her", "“Her", "vcr. “Her") == ["VCR. “Her"]
    assert more("tv,", "tv.") == ["TV,", "TV."]
    assert more("usb-stick", "usb-stiek") == ["USB-stick", "USB-stiek"]
    # No more versions than the judges have options for: seven with the layer's.
    assert more("tv,", "tv.", "tv;", "tv:", "tv!", "tv?") == ["TV,"]
    assert more("tv,", "tv.", "tv;", "tv:", "tv!", "tv?", "tv…") == []


def test_differences_are_whole_words():
    assert _spans("up if they come", "up—if they come") == [("up if", "up—if")]
    assert _spans("say, Tolly wants", "say, ‘Polly wants") == [("Tolly", "‘Polly")]


def test_quote_style_and_an_opening_quotes_kind_are_not_differences():
    assert _spans('"What is it?" he said', "“What is it?” he said") == []
    assert _spans('"Now listen to me', "‘Now listen to me") == []


def test_a_lost_opening_quote_or_apostrophe_is_a_difference():
    assert _spans("Nee, zei hij.", "‘Nee, zei hij.") == [("Nee,", "‘Nee,")]
    assert _spans("s avonds laat", "’s avonds laat") == [("s", "’s")]
    assert _spans("t Is laat", "’t Is laat") == [("t", "’t")]
    assert _spans("fee-fee?' said", "fee-fee?” said") == [("fee-fee?'", "fee-fee?”")]


def test_a_reading_without_the_space_before_an_apostrophe_is_not_a_difference():
    # A possessive or plural stays a difference either way round.
    assert _spans("de foto's hier", "de foto ’s hier") == [("foto's", "foto ’s")]
    assert _spans("Rózsi’s zoontje", "Rózsi zoontje") == [("Rózsi’s", "Rózsi")]
    # The layer joining the article to the word before is a difference.
    assert _spans("zat ik's avonds", "zat ik ’s avonds") == [("ik's", "ik ’s")]
    # OCR models set the narrow space before Dutch ’s tight: no difference.
    assert _spans("zes uur ’s avonds", "zes uur’s avonds") == []
    assert _spans("je 's morgens", "je's morgens") == []


def test_a_dashs_kind_and_spacing_are_no_difference_but_a_lost_dash_is():
    assert _spans("dat irriteert—een beetje", "dat irriteert – een beetje") == []
    assert _spans("dat irriteert - een beetje", "dat irriteert—een beetje") == []
    assert _spans("‘Ik zei toch—’", "‘Ik zei toch –’") == []
    assert _spans("up if they come", "up—if they come") == [("up if", "up—if")]
    # A hyphen inside a word is a letter of it.
    assert _spans("een wc-bril", "een wc—bril") == [("wc-bril", "wc—bril")]


def test_how_an_ellipsis_is_set_is_no_difference_but_a_lost_one_is():
    assert _spans("ik weet het al… Daar", "ik weet het al... Daar") == []
    assert _spans("ik weet het al . . . Daar", "ik weet het al… Daar") == []
    assert _spans("ge kra. ook", "ge kra… ook") == [("kra.", "kra…")]


def test_readings_that_differ_only_in_how_an_ellipsis_is_set_are_one_version():
    found = ocrcheck.merged_differences("ge kra. ook", ["ge kra... ook", "ge kra… ook"])
    assert found == [(3, 7, ["kra..."])]
    assert ocrcheck.supports("ge kra. ook", "ge kra… ook", 3, 7, ["kra.", "kra..."]) == (
        False,
        True,
    )


def test_a_full_stop_for_a_line_end_comma_is_kept_where_a_sentence_can_end():
    line = "Samen holden ze naar huis,"
    a0, a1 = line.index("huis,"), len(line)
    # A capital, a digit or no next line: a sentence may end there.
    for nxt in ("Hand in hand", "1944 was", ""):
        assert not ocrcheck.line_end_stop(line, a0, a1, "huis.", nxt, set())
    # A word the book abbreviates ("bijv. de") may stop mid-sentence.
    assert not ocrcheck.line_end_stop(line, a0, a1, "huis.", "hand in hand", {"huis"})
    # Another change than the comma alone isn't this case.
    assert not ocrcheck.line_end_stop(line, a0, a1, "huís.", "hand", set())


def test_a_full_stop_for_a_line_end_comma_before_lower_case_is_never_the_print():
    line = "van verbijstering in zijn stem,"
    a0, a1 = line.index("stem,"), len(line)
    for nxt in ("kreeg geen lucht", "‘dat kon ik niet", "(en dan"):
        assert ocrcheck.line_end_stop(line, a0, a1, "stem.", nxt, set())


def test_a_full_stop_added_at_a_line_end_is_kept_where_a_sentence_can_end_or_it_isnt_one():
    line = "kon ik elk moment in slaap"
    a0, a1 = line.index("slaap"), len(line)
    # A capital or no next line; a word the book abbreviates; a stop inside the line;
    # an ellipsis growing a dot; another change besides the stop.
    for nxt in ("Vallen deed ik", ""):
        assert not ocrcheck.line_end_stop(line, a0, a1, "slaap.", nxt, set())
    assert not ocrcheck.line_end_stop(line, a0, a1, "slaap.", "vallen", {"slaap"})
    dots = "hij knoeide.."
    assert not ocrcheck.line_end_stop(dots, 4, len(dots), "knoeide...", "zonder", set())
    assert not ocrcheck.line_end_stop(line, a0, a1, "slaap!", "vallen", set())
    assert not ocrcheck.line_end_stop(line, a0, a1, "slaaq.", "vallen", set())


def test_a_full_stop_added_at_a_line_end_before_lower_case_is_never_the_print():
    # The trust data: 11 of 11 never the print ("slaap." / "vallen", "shipped." / "here").
    line = "kon ik elk moment in slaap"
    a0, a1 = line.index("slaap"), len(line)
    for nxt in ("vallen — meer of minder diep", "‘en toen", "(en dan"):
        assert ocrcheck.line_end_stop(line, a0, a1, "slaap.", nxt, set())
    quoted = "zei ze: ‘ik weet het’"
    assert ocrcheck.line_end_stop(quoted, quoted.index("het’"), len(quoted), "het’.", "en", set())


def test_an_accent_on_one_letter_of_a_doubled_vowel_is_never_the_print():
    for version in ("doóde", "làat", "voór", "vandaág", "Uúr"):
        assert ocrcheck.half_accent("dode", version)
    # Both letters accented, one e of a pair (a French ending, "Eén"), or the layer's own.
    for version in ("vóór", "dáár", "fiancée", "née", "Eén", "één"):
        assert not ocrcheck.half_accent("voor", version)
    assert not ocrcheck.half_accent("voór", "voór,")


def test_a_reading_with_marks_prose_doesnt_print_is_no_version():
    for version in ("~de", "hu^is", "|k"):
        assert ocrcheck.garbled("huis", version)
    # A capital inside a word stays a version: a reader's "wA" can be small capitals.
    for version in ("Huis", "wA-dienstplicht", "aaN-knop"):
        assert not ocrcheck.garbled("huis", version)
    assert not ocrcheck.garbled("~de", "~de,")


def test_a_books_abbreviations_are_the_words_it_stops_before_lower_case():
    page = PageText(1, 300, 400, [Line("zie bijv. de kaart op blz. 12. Daarna", 1, 1, 9, 9)])
    assert ocrcheck.abbreviations([page]) == {"bijv"}


def _page() -> PageText:
    lines = [
        Line("he was so tired up if they come", 10, 10, 200, 20),
        Line("other", 10, 30, 50, 40),
    ]
    return PageText(7, 300, 400, lines)


def _suspect(choice: str) -> Suspect:
    chosen = "up—if" if choice == "other" else None
    original = "he was so tired up if they come"
    votes = {"clef:27b": "up if", "winnow-ollama:e4b": "up—if"}
    return Suspect(7, 0, original, 16, 21, "up if", ("up—if",), (0, 0, 1, 1), choice, chosen, votes)


def test_fixes_go_into_a_copy_and_only_onto_unchanged_lines():
    page = _page()
    fixed = ocrcheck.apply([page], [_suspect("other")])
    assert fixed[0].lines[0].text == "he was so tired up—if they come"
    assert page.lines[0].text == "he was so tired up if they come"
    page.lines[0] = Line("typed by a human", 10, 10, 200, 20)
    assert ocrcheck.apply([page], [_suspect("other")])[0].lines[0].text == "typed by a human"


def test_doubted_lines_are_flagged_with_their_other_reading():
    page = _page()
    found = flags.find([page], {}, None, ocrdoubts.doubts([_suspect("review")]))
    assert [(f.first, f.reasons) for f in found] == [(0, ["ocr-doubt"])]
    assert found[0].readings == [
        {"text": "he was so tired up if they come", "votes": ["clef:27b"]},
        {"text": "he was so tired up—if they come", "votes": ["winnow-ollama:e4b"]},
    ]
    assert found[0].span == (16, 21)
    assert ocrdoubts.doubts([_suspect("other")]) == []


def test_a_line_reading_stops_at_the_restart_and_spells_em_dashes(monkeypatch):
    import httpx

    chunks = ['{"response": "course一of the"}', '{"response": " day\\ncourse"}']

    def transport(request):
        return httpx.Response(200, content="\n".join(chunks).encode())

    client = httpx.Client(transport=httpx.MockTransport(transport))
    monkeypatch.setattr(httpx, "stream", client.stream)
    assert readers.read_line(b"png", "glm-ocr:bf16", "http://x") == "course—of the day"


def test_differences_from_several_readings_merge_into_one_span_per_place():
    from roboscriptorium.ocrcheck import merged_differences

    ours = "said Tolly up if they come"
    glm = "said Polly up-if they come"
    tess = "said ‘Polly up—if they come"
    found = ocrcheck.merged_differences(ours, [glm, tess])
    assert [(ours[a0:a1], versions) for a0, a1, versions in found] == [
        ("Tolly", ["Polly", "‘Polly"]),
        ("up if", ["up-if", "up—if"]),
    ]
    # A reading that agrees with the text layer adds no version.
    assert merged_differences(ours, [ours, glm]) == merged_differences(ours, [glm])


def test_quote_style_alone_doesnt_make_another_version():

    ours = "said fee-fee?' in"
    found = ocrcheck.merged_differences(ours, ['said fee-fee?" in', "said fee-fee?” in"])
    assert [versions for _, _, versions in found] == [['fee-fee?"']]


def test_a_mark_each_reading_lost_is_offered_together():

    ours = "‘Ga naar huis’ zei ze"
    found = ocrcheck.merged_differences(ours, ["‘Ga naar huis. zei ze", "'Ga naar huis.' zei ze"])
    assert [versions for _, _, versions in found] == [["huis.", "huis.’"]]
    found = ocrcheck.merged_differences(ours, ["‘Ga naar huis. zei ze"])
    assert [versions for _, _, versions in found] == [["huis.", "huis.’"]]


def test_readings_that_disagree_on_a_mark_arent_combined():

    ours = "‘Ga naar huis’ zei ze"
    found = ocrcheck.merged_differences(ours, ["‘Ga naar huis. zei ze", "‘Ga naar huis: zei ze"])
    assert [versions for _, _, versions in found] == [["huis.", "huis:"]]
    # Other letters, or one reading holding both marks, make no combination.
    found = ocrcheck.merged_differences("‘Ja?’ vroeg", ["‘Ja? vroeg"])
    assert [versions for _, _, versions in found] == [["‘Ja?"]]
    found = ocrcheck.merged_differences("‘Nee’ zei", ["‘Neen. zei"])
    assert [versions for _, _, versions in found] == [["‘Neen."]]


def test_straight_quotes_take_a_curly_layers_style():

    found = ocrcheck.merged_differences("‘Ja’ zei ze", ["'Ja.' zei ze"])
    assert [versions for _, _, versions in found] == [["‘Ja.’"]]
    # A straight-quoted layer keeps the readings as they are.
    found = ocrcheck.merged_differences("'Ja' zei ze", ["'Ja.' zei ze"])
    assert [versions for _, _, versions in found] == [["'Ja.'"]]


def test_typographic_differences_have_the_same_letters():
    from roboscriptorium.ocrcheck import _typographic

    assert _typographic(["year at", "year-at", "year—at"])
    assert not _typographic(["Tolly", "‘Polly"])
    assert not _typographic(["was 3 thing", "was a thing"])
    assert _typographic(["Action ?", "Action?"])
    assert not _typographic(["have never", "havenever"])
    assert not _typographic(["ik's", "ik ’s"])
    assert _typographic(["liggen,’", "liggen,", "‘liggen"])


def test_a_not_sign_line_end_hyphen_is_not_a_difference():
    assert _spans("present to me are both your¬", "present to me are both your-") == []


def test_tesseract_text_where_a_word_table_was_asked_for_is_an_error(monkeypatch):
    import pytest

    monkeypatch.setattr(readers.ocr, "tesseract", lambda png, lang, tsv=False: "LICHAAMSTAAL")
    with pytest.raises(ValueError, match="no word table"):
        readers._tesseract_page(b"png", "nld")


class _WordsPage:
    rotation = 0

    def __init__(self, words):
        self.words = words

    def get_text(self, kind):
        return self.words


def test_words_go_to_the_nearest_of_overlapping_lines():
    # Line boxes from font metrics, twice the height of the printed words.
    lines = [
        Line("are, I suppose,", 20, 188, 270, 223),
        Line("Rome. It is", 20, 209, 270, 238),
    ]
    page = PageText(25, 300, 400, lines)
    words = [
        (20, 203, 50, 218, "are,"),
        (60, 203, 70, 218, "I"),
        (80, 203, 130, 218, "suppose,"),
        (20, 220, 60, 235, "Rome."),
        (70, 219, 80, 235, "It"),
        (90, 221, 100, 235, "is"),
    ]
    assert [[w[4] for w in ws] for ws in pdf.line_words(words, page)] == [
        ["are,", "I", "suppose,"],
        ["Rome.", "It", "is"],
    ]
    assert readers.line_boxes(_WordsPage(words), page) == [
        (20, 203, 130, 218),
        (20, 219, 100, 235),
    ]


def test_a_line_its_words_dont_spell_keeps_its_own_box():
    page = PageText(3, 300, 400, [Line("one two", 20, 100, 120, 114)])
    words = [(20, 101, 60, 114, "one"), (70, 100, 120, 113, "tw")]
    assert readers.line_boxes(_WordsPage(words), page) == [(20, 100, 120, 114)]


def test_a_suspect_at_a_line_end_has_room_for_a_missed_dash():
    words = [(20, 100, 40, 110, "his"), (45, 100, 70, 110, "name"), (75, 100, 110, 110, "Dolittle")]
    line = "his name Dolittle"
    assert ocrcheck._box(words, (20, 100, 110, 110), line, 9, 17) == (75, 100, 120, 110)
    assert ocrcheck._box(words, (20, 100, 110, 110), line, 4, 8) == (45, 100, 70, 110)
    assert ocrcheck._box(words, (20, 100, 110, 110), line, 0, 3) == (10, 100, 40, 110)


def test_tesseract_words_go_to_the_nearest_line_box():
    boxes = [(20, 203, 130, 218), (20, 219, 100, 235)]
    words = [("Rome.", 20, 219, 60, 234), ("suppose,", 80, 203, 130, 217)]
    assert [[w[0] for w in ws] for ws in readers._by_line(boxes, words)] == [
        ["suppose,"],
        ["Rome."],
    ]


def test_the_word_list_votes_but_decides_nothing(monkeypatch):
    from types import SimpleNamespace

    answers = iter([])
    monkeypatch.setattr(ocrcheck, "_ask", lambda *args, **kwargs: next(answers))
    clef, winnow = SimpleNamespace(model="clef"), SimpleNamespace(model="winnow")

    def decide(seen: str, read: str, vouched: int | None):
        nonlocal answers
        answers = iter([{"value": seen, "confidence": 0.9}, {"value": read, "confidence": 0.9}])
        line = "Toen kwam lemand binnen"
        return ocrcheck._decide(
            None, 1, 0, line, 10, 16, ["Iemand"], (0, 0, 1, 1), "nld", clef, winnow, None,
            vouched=vouched,
        )  # fmt: skip

    (choice, chosen, votes), confidence = decide("a", "b", 1)
    assert (choice, chosen) == ("review", None)
    assert votes == {"clef": "lemand", "winnow": "Iemand", "word list": "Iemand"}
    assert confidence == {"clef": 0.9, "winnow": 0.9}
    assert decide("a", "a", 1)[0][:2] == decide("a", "a", None)[0][:2] == ("ours", None)


def test_a_second_vision_judge_is_asked_the_same_question_and_only_votes(monkeypatch):
    from types import SimpleNamespace

    asked = []

    def ask(client, cache, state, questions, image=None):
        asked.append((client.model, state, questions))
        return {
            "value": {"clef": "a", "winnow": "a", "imajev": "b"}[client.model],
            "confidence": 0.7,
        }

    monkeypatch.setattr(ocrcheck, "_ask", ask)
    clef, winnow = SimpleNamespace(model="clef"), SimpleNamespace(model="winnow")
    imajev = SimpleNamespace(model="imajev")
    line = "Toen kwam lemand binnen"
    (choice, chosen, votes), confidence = ocrcheck._decide(
        None, 1, 0, line, 10, 16, ["Iemand"], (0, 0, 1, 1), "nld", clef, winnow, None,
        vouched=1, alarms=[imajev],
    )  # fmt: skip
    (_, s1, q1), _, (_, s3, q3) = asked
    assert (s1, q1) == (s3, q3)
    # The fixed rule goes by clef and winnow alone.
    assert (choice, chosen) == ("ours", None)
    assert list(votes) == ["clef", "winnow", "imajev", "word list"]
    assert votes["imajev"] == "Iemand" and confidence["imajev"] == 0.7


def test_the_second_vision_judge_is_asked_only_where_the_first_is_unsure(monkeypatch):
    from types import SimpleNamespace

    def ask(client, cache, state, questions, image=None):
        asked.append(client.model)
        return {"value": "a", "confidence": sure[client.model]}

    monkeypatch.setattr(ocrcheck, "_ask", ask)
    clef, winnow = SimpleNamespace(model="clef"), SimpleNamespace(model="winnow")
    pplx = SimpleNamespace(model="pplx")
    line = "Toen kwam lemand binnen"
    sure = {"winnow": 0.9, "pplx": 0.8}
    for sure["clef"], wanted in ((0.8, False), (0.3, True)):
        asked = []
        (_, _, votes), confidence = ocrcheck._decide(
            None, 1, 0, line, 10, 16, ["Iemand"], (0, 0, 1, 1), "nld", clef, winnow, None,
            alarms=[pplx], alarm_below=0.5,
        )  # fmt: skip
        assert ("pplx" in asked) == wanted
        assert ("pplx" in votes) == ("pplx" in confidence) == wanted


def test_each_second_vision_judge_votes_and_a_wide_one_sees_the_line_around(monkeypatch):
    from types import SimpleNamespace

    from roboscriptorium.clients import decide

    asked = []

    def ask(client, cache, state, questions, image=None):
        asked.append((client.model, questions["reading"]["instructions"]))
        return {"value": {"pplx@wide": "b"}.get(client.model, "a"), "confidence": 0.6}

    crops = []
    monkeypatch.setattr(ocrcheck, "_ask", ask)
    monkeypatch.setattr(ocrcheck, "_crop", lambda page, box, wide=0: crops.append(wide))
    clef, winnow = SimpleNamespace(model="clef"), SimpleNamespace(model="winnow")
    jev = SimpleNamespace(model="jev")
    wide = decide.Wide(SimpleNamespace(model="pplx"), "pplx@wide", ocrcheck.WIDE)
    line = "Toen kwam lemand binnen"
    (_, _, votes), confidence = ocrcheck._decide(
        None, 1, 0, line, 10, 16, ["Iemand"], (0, 0, 1, 1), "nld", clef, winnow, None,
        alarms=[jev, wide],
    )  # fmt: skip
    assert votes["jev"] == "lemand" and votes["pplx@wide"] == "Iemand"
    assert confidence["jev"] == confidence["pplx@wide"] == 0.6
    told = dict(asked)
    assert told["jev"] == told["clef"] and told["pplx@wide"] == told["clef"] + ocrcheck.WIDE_NOTE


def test_a_text_seat_is_asked_the_text_judges_question_without_the_scan(monkeypatch):
    from types import SimpleNamespace

    from roboscriptorium.clients import decide

    asked = []

    def ask(client, cache, state, questions, image=None):
        asked.append((client.model, state, questions, image))
        return {"value": "a", "confidence": 0.7}

    monkeypatch.setattr(ocrcheck, "_ask", ask)
    clef, winnow = SimpleNamespace(model="clef"), SimpleNamespace(model="winnow")
    jev = decide.Text(SimpleNamespace(model="jev"), "jev@text")
    line = "Toen kwam lemand binnen"
    (_, _, votes), confidence = ocrcheck._decide(
        None, 1, 0, line, 10, 16, ["Iemand"], (0, 0, 1, 1), "nld", clef, winnow, None,
        alarms=[jev],
    )  # fmt: skip
    by = {m: (s, q, img) for m, s, q, img in asked}
    assert by["jev@text"][:2] == by["winnow"][:2] and by["jev@text"][2] is None
    assert votes["jev@text"] == "lemand" and confidence["jev@text"] == 0.7


def test_a_words_only_seat_is_asked_where_the_words_differ_and_not_on_punctuation(monkeypatch):
    from types import SimpleNamespace

    from roboscriptorium.clients import decide

    asked = []

    def ask(client, cache, state, questions, image=None):
        asked.append(client.model)
        return {"value": "a", "confidence": 0.7}

    monkeypatch.setattr(ocrcheck, "_ask", ask)
    clef, winnow = SimpleNamespace(model="clef"), SimpleNamespace(model="winnow")
    groot = decide.Text(SimpleNamespace(model="groot"), "groot@text", words_only=True)
    line = "Toen kwam lemand binnen."
    (_, _, votes), _ = ocrcheck._decide(
        None, 1, 0, line, 10, 16, ["Iemand"], (0, 0, 1, 1), "nld", clef, winnow, None,
        alarms=[groot],
    )  # fmt: skip
    assert asked.count("groot@text") == 1 and votes["groot@text"] == "lemand"
    asked.clear()
    (_, _, votes), _ = ocrcheck._decide(
        None, 1, 0, line, 17, 24, ["binnen,"], (0, 0, 1, 1), "nld", clef, winnow, None,
        alarms=[groot],
    )  # fmt: skip
    assert "groot@text" not in asked and "groot@text" not in votes


def test_a_words_only_seat_shares_the_text_seats_name_and_answers():
    from roboscriptorium import pipeline
    from roboscriptorium.config import Settings

    settings = Settings(alarm_model="d3:9b,tokens:groot@words")
    seat = pipeline._alarm("tokens:groot@words", settings, None, [])
    assert seat.model == "tokens:groot@text" and seat.words_only and seat.text
    # The arbiter's data keeps the votes under the name they go under.
    from roboscriptorium import trustdata

    assert settings.alarm_votes == ("d3:9b", "tokens:groot@text")
    assert "tokens:groot@text" in trustdata.judges(settings)


def test_the_vision_judge_is_told_the_books_style_and_the_text_judge_isnt(monkeypatch):
    from types import SimpleNamespace

    asked = []

    def ask(client, cache, state, questions, image=None):
        asked.append((client.model, questions["reading"]))
        return {"value": "a", "confidence": 0.9}

    monkeypatch.setattr(ocrcheck, "_ask", ask)
    clef, winnow = SimpleNamespace(model="clef"), SimpleNamespace(model="winnow")
    style = "This book is Dutch and set in this style: dialogue in curly quotes ‘ ’."
    line = "“Kom hier, zei hij."
    ocrcheck._decide(
        None, 1, 0, line, 0, 4, ["‘Kom"], (0, 0, 1, 1), "nld", clef, winnow, None, style=style
    )
    (_, seen), (_, read) = asked
    assert style in seen["instructions"] and style not in read["instructions"]
    # The versions are set off by marks that none of them contains.
    assert seen["criteria"]["a"] == "exactly ⟨“Kom⟩" and seen["criteria"]["b"] == "exactly ⟨‘Kom⟩"


def test_each_doubted_place_is_its_own_question_and_answers_combine(tmp_path):
    from roboscriptorium.corrections import Corrections, apply

    line = "zag ik uit, rondhangt, en dan"
    page = PageText(9, 300, 400, [Line(line, 10, 10, 200, 20)])

    def doubt(start, end, other, chosen=None):
        choice = "other" if chosen else "review"
        return Suspect(9, 0, line, start, end, line[start:end], (other,), (start, 0, end, 1),
                       choice, chosen, {"clef": line[start:end], "winnow": other})  # fmt: skip

    first, second = doubt(7, 11, "uit,’"), doubt(12, 22, "rondhangt,’")
    fixed = doubt(26, 29, "dan.", chosen="dan.")
    found = flags.find([page], {}, None, ocrdoubts.doubts([first, second, fixed]))
    assert [(f.span, f.box[0]) for f in found] == [((7, 11), 7), ((12, 22), 12)]
    assert len({f.key for f in found}) == 2
    # Each shows the line's other places: asked ones as most models read them (a tie
    # keeps the text layer's), the machine's fix as made.
    assert found[0].elsewhere == [(12, 22, "rondhangt,", "asked"), (26, 29, "dan.", "fixed")]
    assert found[1].elsewhere == [(7, 11, "uit,", "asked"), (26, 29, "dan.", "fixed")]
    leaning = Suspect(9, 0, line, 7, 11, "uit,", ("uit,’",), (7, 0, 11, 1), "review", None,
                      {"clef": "uit,’", "winnow": "uit,’", "glm": "uit,"})  # fmt: skip
    assert ocrdoubts.doubts([leaning, second])[1].elsewhere == ((7, 11, "uit,’", "asked"),)

    answers = Corrections(tmp_path / "regions.jsonl")
    for f in found:
        answers.record(f, "text", f.readings[1]["text"])
    out, _, applied = apply([page], {}, Corrections(tmp_path / "regions.jsonl"), [fixed])
    # Both answers and the machine's fix elsewhere in the line, none lost.
    assert out[0].lines[0].text == "zag ik uit,’ rondhangt,’ en dan."
    assert applied == 2
    assert page.lines[0].text == line


def test_a_line_retyped_whole_takes_no_fixes_and_answers_its_places(tmp_path):
    from roboscriptorium.corrections import Corrections, apply

    page = _page()
    whole = flags.Flag(flags.region_key(7, page.lines[0].text), 7, 0, 0, page.lines[0].text,
                       "text", ["centred"])  # fmt: skip
    answers = Corrections(tmp_path / "regions.jsonl")
    answers.record(whole, "text", "he was so tired, up—if they come")
    out, _, _ = apply([page], {}, answers, [_suspect("other")])
    assert out[0].lines[0].text == "he was so tired, up—if they come"
    (slot,) = flags.find([page], {}, None, ocrdoubts.doubts([_suspect("review")]))
    assert answers.for_flag(slot) is answers.by_key[whole.key]


def test_a_break_hyphen_is_asked_as_the_word_across_the_break(tmp_path):
    from roboscriptorium.corrections import Corrections, apply

    line, after = "en daar was ik dank", "baar voor, zei ze"
    assert ocrcheck.hyphen_only(line, len(line), ["dank", "dank-"], after) == "baar"
    # Not at the line's end, or differing in more than the hyphen: no.
    assert ocrcheck.hyphen_only(line, 14, ["ik", "ik-"], after) == ""
    assert ocrcheck.hyphen_only(line, len(line), ["dank", "danks-"], after) == ""
    assert ocrcheck.across("dank-", "baar") == "dankbaar"
    assert ocrcheck.across("dank", "baar") == "dank baar"

    page = PageText(9, 300, 400, [Line(line, 10, 10, 200, 20), Line(after, 10, 30, 200, 40)])
    s = Suspect(9, 0, line, 15, 19, "dank", ("dank-",), (150, 10, 200, 20), "review", None,
                {"clef": "dank", "winnow": "dank-"}, joined="baar")  # fmt: skip
    (question,) = flags.find([page], {}, None, ocrdoubts.doubts([s]))
    assert [r["text"] for r in question.readings] == [
        "en daar was ik dank baar",
        "en daar was ik dankbaar",
    ]
    answers = Corrections(tmp_path / "regions.jsonl")
    answers.record(question, "text", "en daar was ik dankbaar")
    out, _, _ = apply([page], {}, answers)
    assert [ln.text for ln in out[0].lines] == ["en daar was ik dank-", after]


def test_identical_lines_each_take_only_their_own_fix():
    lines = [Line("zon", 10, 10, 50, 20), Line("ja", 10, 30, 50, 40), Line("zon", 10, 50, 50, 60)]
    page = PageText(7, 300, 400, lines)
    suspects = [
        Suspect(7, i, "zon", 0, 3, "zon", ("zo'n",), (0, 0, 1, 1), "other", "zo'n") for i in (0, 2)
    ]
    assert [ln.text for ln in ocrcheck.apply([page], suspects)[0].lines] == ["zo'n", "ja", "zo'n"]
    assert [ln.text for ln in ocrcheck.apply([page], suspects[:1])[0].lines] == [
        "zo'n",
        "ja",
        "zon",
    ]


def test_a_build_read_via_is_cached_under_the_models_name_and_marked(monkeypatch, tmp_path):
    doc = pymupdf.open()
    page = doc.new_page(width=400, height=200)
    for i, text in enumerate(["The first line of it", "and the second line"]):
        page.insert_text((40, 60 + 18 * i), text, fontsize=11)
    doc.save(tmp_path / "source.pdf")
    pages = pdf.read_text_layer(tmp_path / "source.pdf")
    checked = {SourceRef(1, k) for k in range(len(pages[0].lines))}
    used = []

    def read(png, model, url, prompt):
        used.append(model)
        return "read"

    monkeypatch.setattr(readers, "transcribe", read)
    cache = tmp_path / "third-reading.json"
    hosted = "openrouter:qwen/qwen3.8-27b@deepinfra/bf16"
    got = readers.line_readings(
        tmp_path / "source.pdf", pages, checked, "qwen3.8:27b-nvfp4", "", cache, "Read.", hosted
    )
    assert set(used) == {hosted} and set(got.values()) == {"read"}
    blob = json.loads(cache.read_text())
    assert blob["model"] == "qwen3.8:27b-nvfp4"
    assert sorted(blob["via"][hosted]) == sorted(blob["lines"])
    used.clear()
    readers.line_readings(
        tmp_path / "source.pdf", pages, checked, "qwen3.8:27b-nvfp4", "", cache, "Read."
    )
    assert used == []  # the local model finds them cached


def _page_of(tmp_path, leading: float) -> tuple[pymupdf.Document, list]:
    """Five lines of synthetic text set `leading` points apart, and their boxes."""
    doc = pymupdf.open()
    page = doc.new_page(width=400, height=300)
    for i in range(5):
        page.insert_text(
            (40, 60 + leading * i), f"Line {i} of a tightly set page goes on", fontsize=12
        )
    doc.save(tmp_path / "source.pdf")
    doc = pymupdf.open(tmp_path / "source.pdf")
    layer = pdf.read_text_layer(tmp_path / "source.pdf")[0]
    return doc, readers.line_boxes(doc[0], layer)


def test_a_crop_on_a_tight_page_stays_out_of_its_neighbours(tmp_path):
    doc, boxes = _page_of(tmp_path, 13)
    assert boxes[2][1] - boxes[1][3] < readers.LINE_PAD  # the pad would reach line 1
    top, bottom = readers.crop_span(boxes, 2)
    # Up to the neighbour's box, or to its own where the two overlap.
    assert top >= min(boxes[1][3], boxes[2][1]) and bottom <= max(boxes[3][1], boxes[2][3])
    assert top <= boxes[2][1] and bottom >= boxes[2][3]  # its own line stays whole


def test_a_crop_with_room_keeps_its_pad(tmp_path):
    doc, boxes = _page_of(tmp_path, 30)
    box = boxes[2]
    assert readers.crop_span(boxes, 2) == (box[1] - readers.LINE_PAD, box[3] + readers.LINE_PAD)


def test_only_a_crop_cut_short_is_read_again(monkeypatch, tmp_path):
    reads = []
    monkeypatch.setattr(readers, "transcribe", lambda png, m, u, p: reads.append(png) or "r")
    for leading, first_line_read_again in ((30, False), (13, True)):
        sub = tmp_path / str(leading)
        sub.mkdir()
        doc, boxes = _page_of(sub, leading)
        pages = pdf.read_text_layer(sub / "source.pdf")
        checked = {SourceRef(1, k) for k in range(len(boxes))}
        cache = sub / "third-reading.json"
        readers.line_readings(sub / "source.pdf", pages, checked, "m", "", cache, "Read.")
        blob = json.loads(cache.read_text())
        cut = [k for k in blob["lines"] if k.count(":") == 3]
        assert bool(cut) == first_line_read_again


def test_a_line_inserted_above_leaves_the_readings_below_in_place(monkeypatch, tmp_path):
    reads = []
    monkeypatch.setattr(readers, "transcribe", lambda png, m, u, p: reads.append(png) or "r")
    doc, boxes = _page_of(tmp_path, 30)
    pages = pdf.read_text_layer(tmp_path / "source.pdf")
    cache = tmp_path / "third-reading.json"
    checked = {SourceRef(1, k) for k in range(len(pages[0].lines))}
    readers.line_readings(tmp_path / "source.pdf", pages, checked, "m", "", cache, "Read.")
    reads.clear()
    # A page number split off in the margin, in front of the first line.
    first = pages[0].lines[0]
    number = Line("16", 2, first.y0, 8, first.y1)
    moved = [PageText(1, pages[0].width, pages[0].height, [number, *pages[0].lines])]
    checked = {SourceRef(1, k) for k in range(1, len(moved[0].lines))}
    readers.line_readings(tmp_path / "source.pdf", moved, checked, "m", "", cache, "Read.")
    assert reads == []


def test_a_cache_keyed_on_line_positions_is_converted_whole(monkeypatch, tmp_path):
    reads = []
    monkeypatch.setattr(readers, "transcribe", lambda png, m, u, p: reads.append(png) or "r")
    doc, boxes = _page_of(tmp_path, 30)
    pages = pdf.read_text_layer(tmp_path / "source.pdf")
    cache = tmp_path / "third-reading.json"
    checked = {SourceRef(1, k) for k in range(len(pages[0].lines))}
    readers.line_readings(tmp_path / "source.pdf", pages, checked, "m", "", cache, "Read.")
    blob = json.loads(cache.read_text())
    old = {}
    for key, text in blob["lines"].items():
        page, rest = key.split(":", 1)
        k = next(
            i
            for i in range(len(pages[0].lines))
            if readers.line_key(
                pages[0],
                readers.grown_to_ink(
                    pymupdf.open(tmp_path / "source.pdf")[0],
                    readers.line_boxes(pymupdf.open(tmp_path / "source.pdf")[0], pages[0]),
                ),
                i,
            )
            == key
        )
        old[f"{page}:{k}:{rest}"] = text
    cache.write_text(json.dumps({**blob, "version": 2, "lines": old}))
    reads.clear()
    got = readers.line_readings(tmp_path / "source.pdf", pages, checked, "m", "", cache, "Read.")
    assert reads == [] and set(got.values()) == {"r"}


def test_readings_by_another_prompt_are_kept_aside_and_come_back(monkeypatch, tmp_path):
    reads = []
    monkeypatch.setattr(readers, "transcribe", lambda png, m, u, p: reads.append(p) or p)
    doc, boxes = _page_of(tmp_path, 30)
    pages = pdf.read_text_layer(tmp_path / "source.pdf")
    checked = {SourceRef(1, k) for k in range(len(boxes))}
    cache = tmp_path / "third-reading.json"

    def read(prompt):
        return readers.line_readings(
            tmp_path / "source.pdf", pages, checked, "m", "", cache, prompt
        )

    assert set(read("A").values()) == {"A"}
    assert set(read("B").values()) == {"B"}
    reads.clear()
    assert set(read("A").values()) == {"A"} and reads == []
    assert set(read("B").values()) == {"B"} and reads == []
    # The cache itself holds the prompt read last, as its readers expect.
    assert json.loads(cache.read_text())["prompt"] == "B"


def test_a_reading_supports_its_version_of_a_span_wider_than_its_own_difference():
    ours = "the cat sat down"
    glm, tess = "the cot sat down", "the cotsat down"
    [(a0, a1, versions)] = ocrcheck.merged_differences(ours, [glm, tess])
    versions = [ours[a0:a1], *versions]
    assert ocrcheck.supports(ours, glm, a0, a1, versions) == (False, True, False)
    assert ocrcheck.supports(ours, tess, a0, a1, versions) == (False, False, True)
    assert ocrcheck.supports(ours, ours, a0, a1, versions) == (True, False, False)


def test_a_lost_opening_quote_before_an_elided_word_is_a_difference():
    assert _spans("’t Is goed,’ zei hij.", "‘’t Is goed,’ zei hij.") == [("’t", "‘’t")]
    assert _spans("’Tis true,” he said.", "“’Tis true,” he said.") == [("’Tis", "“’Tis")]
    # The marks' kinds still don't count.
    assert _spans("'’t Is", "‘’t Is") == []


def test_a_batch_of_readings_is_saved_when_one_reading_fails(tmp_path, monkeypatch):
    import httpx
    import pytest

    pdf_path = tmp_path / "book.pdf"
    doc = pymupdf.open()
    page = doc.new_page(width=300, height=200)
    for k in range(3):
        page.insert_text((20, 40 + 20 * k), f"regel {k} van de tekst", fontsize=11)
    doc.save(pdf_path)
    doc.close()
    pages = pdf.read_text_layer(pdf_path)
    calls = []

    def read(png, model, url):
        calls.append(1)
        if len(calls) == 2:
            raise httpx.HTTPStatusError("500", request=None, response=httpx.Response(500))
        return "gelezen"

    monkeypatch.setattr(readers, "read_line", read)
    monkeypatch.setattr(readers, "READ_WORKERS", 1)
    cache = tmp_path / "second-reading.json"
    with pytest.raises(httpx.HTTPStatusError):
        checked = {SourceRef(1, k) for k in range(3)}
        readers.line_readings(pdf_path, pages, checked, "glm", "http://x", cache)
    saved = json.loads(cache.read_text())
    assert len(saved["lines"]) == 1  # the line read before the failure is kept


def test_the_word_list_judges_a_break_as_its_vote_reads_it():
    from roboscriptorium.lexicon import Lexicon

    words = Lexicon({"dankbaar", "dank", "baar"})
    versions = ["dank-", "dauk-"]
    joined = ocrcheck.hyphen_only("hij was dank-", 13, ["dank-", "dank"], "baar.")
    assert joined == "baar"
    read_as = [ocrcheck.across(v, joined) for v in versions]
    # "dank-" alone is a cut word the list doesn't judge; read across the break it is known.
    assert ocrcheck.known_versions(words, read_as, False) == (True, False)


def test_a_rotated_pages_text_boxes_are_where_the_page_shows_them(tmp_path):
    import numpy as np

    doc = pymupdf.open()
    page = doc.new_page(width=300, height=500)
    page.set_rotation(90)  # a scan stored sideways, shown upright
    page.insert_text(pymupdf.Point(100, 50) * page.derotation_matrix, "Hello world", rotate=90)
    doc.save(tmp_path / "rotated.pdf")
    (layer,) = pdf.read_text_layer(tmp_path / "rotated.pdf")
    (line,) = layer.lines
    assert (layer.width, layer.height) == (500, 300) and line.x1 - line.x0 > line.y1 - line.y0
    with pymupdf.open(tmp_path / "rotated.pdf") as shown:
        crop = shown[0].get_pixmap(clip=pymupdf.Rect(line.x0, line.y0, line.x1, line.y1))
    assert (np.frombuffer(crop.samples, dtype=np.uint8) < 128).sum() > 50


def _start_fix(original: str, ours: str, chosen: str) -> Suspect:
    return Suspect(7, 1, original, 0, len(ours), ours, (chosen,), (0, 0, 1, 1), "other", chosen)


def _dash_page(second: str) -> PageText:
    lines = [
        Line("still ran up and followed him through the town", 25, 10, 276, 20),
        Line(second, 37, 22, 37 + 10 * len(second), 32),
        Line("but he had no money left at all to pay with", 25, 34, 276, 44),
    ]
    return PageText(7, 300, 400, lines)


def test_a_fix_that_replaces_letters_at_a_line_start_keeps_its_box():
    page = _dash_page("Tbe same as they had done")
    fixed = ocrcheck.apply([page], [_start_fix("Tbe same as they had done", "Tbe", "The")])
    assert fixed[0].lines[1].text == "The same as they had done"
    assert fixed[0].lines[1].x0 == 37


def test_a_fix_within_a_line_keeps_its_box():
    fixed = ocrcheck.apply([_page()], [_suspect("other")])
    assert fixed[0].lines[0].x0 == 10


def test_marks_a_fix_puts_before_a_line_widen_its_box_by_their_width():
    page = _dash_page("the same as they had done")
    em = ocrcheck.apply([page], [_start_fix("the same as they had done", "the", "—the")])
    assert em[0].lines[1].text == "—the same as they had done"
    assert em[0].lines[1].x0 == 17  # an em dash is two letters wide; a letter is 10 here
    assert page.lines[1].x0 == 37
    en = ocrcheck.apply([page], [_start_fix("the same as they had done", "the", "‘the")])
    assert en[0].lines[1].x0 == 27


def test_a_dash_the_layer_missed_at_a_line_start_continues_the_paragraph():
    from roboscriptorium.reflow import indented

    page = _dash_page("the same as they had done")
    fixed = ocrcheck.apply([page], [_start_fix("the same as they had done", "the", "—the")])
    assert indented(page.lines)[1]
    assert not indented(fixed[0].lines)[1]


def test_the_answered_copy_widens_a_box_for_a_dash_the_fix_put_before_it(tmp_path):
    from roboscriptorium.corrections import Corrections, apply
    from roboscriptorium.reflow import indented

    page = _dash_page("the same as they had done")
    fix = _start_fix("the same as they had done", "the", "—the")
    out, _, _ = apply([page], {}, Corrections(tmp_path / "regions.jsonl"), [fix])
    assert out[0].lines[1].text == "—the same as they had done"
    assert out[0].lines[1].x0 == 17
    assert not indented(out[0].lines)[1]


def test_a_readers_straight_elision_is_curled_as_an_apostrophe_not_a_quote():
    assert ocrcheck._curled("nog 's opdrachten") == "nog ’s opdrachten"
    assert ocrcheck._curled("'Wil je 'm 's de") == "‘Wil je ’m ’s de"
    assert ocrcheck._curled("zei hij, 'kom hier'") == "zei hij, ‘kom hier’"


def _line_with_two_places() -> tuple[PageText, list[Suspect]]:
    original = "een Citroén xm en een Mazda mx5"
    page = PageText(15, 400, 600, [Line(original, 10, 10, 300, 20)])
    fixed = Suspect(
        15, 0, original, 4, 11, "Citroén", ("Citroën",), (40, 10, 90, 20), "other", "Citroën",
        {"clef:27b": "Citroën"}, support={"glm": (False, True), "qwen": (False, True)},
    )  # fmt: skip
    first = Suspect(
        15, 0, original, 12, 14, "xm", ("xM",), (90, 10, 110, 20), "review", None,
        {"clef:27b": "xM", "winnow-ollama:e4b": "xm"},
        support={"glm": (False, True), "qwen": (True, False)},
    )  # fmt: skip
    second = Suspect(
        15, 0, original, 28, 31, "mx5", ("MX5",), (250, 10, 290, 20), "review", None,
        {"clef:27b": "MX5"}, support={"glm": (True, False), "qwen": (False, True)},
    )  # fmt: skip
    return page, [fixed, first, second]


def test_a_line_with_two_doubtful_places_is_one_question_of_whole_lines():
    page, suspects = _line_with_two_places()
    (question,) = flags.find([page], {}, None, ocrdoubts.line_doubts(suspects))
    assert question.span is None
    texts = {r["text"]: r["votes"] for r in question.readings}
    assert texts["een Citroén xm en een Mazda mx5"] == ["text layer"]
    assert texts["een Citroën xM en een Mazda mx5"] == ["glm-ocr"]
    assert texts["een Citroën xm en een Mazda MX5"] == ["Qwen", "likeliest"]
    assert texts["een Citroën xM en een Mazda MX5"] == ["clef:27b"]
    assert "as built" in texts["een Citroën xm en een Mazda mx5"]


def test_a_line_question_counts_an_answer_given_about_a_place_in_it(tmp_path):
    page, suspects = _line_with_two_places()
    per_place = flags.find([page], {}, None, ocrdoubts.doubts(suspects))[0]
    answers = Corrections(tmp_path / "regions.jsonl")
    answers.record(per_place, "text", "een Citroën XM en een Mazda mx5")
    (question,) = flags.find([page], {}, None, ocrdoubts.line_doubts(suspects))
    assert Corrections(tmp_path / "regions.jsonl").for_flag(question) is not None


def test_choosing_the_text_layers_line_keeps_it_over_the_fixes(tmp_path):
    page, suspects = _line_with_two_places()
    (question,) = flags.find([page], {}, None, ocrdoubts.line_doubts(suspects))
    answers = Corrections(tmp_path / "regions.jsonl")
    answers.record(question, "text", page.lines[0].text)
    out, _, _ = corrections.apply([page], {}, Corrections(tmp_path / "regions.jsonl"), suspects)
    assert out[0].lines[0].text == "een Citroén xm en een Mazda mx5"


def test_a_line_with_a_quote_question_and_doubtful_readings_is_asked_once():
    page, suspects = _line_with_two_places()
    found = flags.find([page], {}, None, ocrdoubts.line_doubts(suspects), quotes={SourceRef(15, 0)})
    (question,) = found
    assert {"quotes", "ocr-doubt"} <= set(question.reasons)
    assert "een Citroën xm en een Mazda MX5" in [r["text"] for r in question.readings]


def test_a_reading_spelt_partly_in_cyrillic_comes_back_in_latin_letters(monkeypatch, tmp_path):
    doc = pymupdf.open()
    page = doc.new_page(width=400, height=200)
    page.insert_text((40, 60), "plooide dubbel en doodgedrukt", fontsize=11)
    doc.save(tmp_path / "source.pdf")
    pages = pdf.read_text_layer(tmp_path / "source.pdf")
    monkeypatch.setattr(
        readers, "transcribe", lambda *_: "plooidе dubbel en doodgeдруkt, onnozельheid"
    )
    got = readers.line_readings(
        tmp_path / "source.pdf", pages, {SourceRef(1, 0)}, "m", "", tmp_path / "c.json", "Read."
    )
    assert got == {SourceRef(1, 0): "plooide dubbel en doodgedrukt, onnozelheid"}


def test_a_judges_answer_on_a_crop_is_cached_with_the_crops_settings(tmp_path, monkeypatch):
    from roboscriptorium.clients.decide import Answer
    from roboscriptorium.roles import DecisionCache

    class Judge:
        model = "clef:27b"
        fingerprint = ""
        asked = 0

        def decide(self, state, questions, image_png=None):
            Judge.asked += 1
            return {"reading": Answer("choice", "b", 0.9, {})}

    cache = DecisionCache(tmp_path / "decisions.jsonl")
    state, question = {"readings": ["we", "wc"]}, {"reading": {"type": "choice"}}
    # An answer cached before the crop joined the key stands for the crop it was made at.
    cache.put(DecisionCache.key("clef:27b", question, state), {"value": "a", "confidence": 1})
    crop = lambda: b"png"  # noqa: E731
    assert ocrcheck._ask(Judge(), cache, state, question, image=crop)["value"] == "a"
    assert Judge.asked == 0
    monkeypatch.setattr(ocrcheck, "CROP_PAD", 6)
    assert ocrcheck._ask(Judge(), cache, state, question, image=crop)["value"] == "b"
    assert Judge.asked == 1
    # Another readout of the same model is another judge.
    monkeypatch.setattr(ocrcheck, "CROP_PAD", 4)
    Judge.fingerprint = "f00"
    assert ocrcheck._ask(Judge(), cache, state, question, image=crop)["value"] == "b"
    assert Judge.asked == 2


def test_a_straight_quote_ending_a_line_closes_it():
    curled = ocrcheck._curled
    # Not at a line's end, a quote before a word opens and a lone one is left to the rule.
    assert curled("zei hij. 'Kom", ends_line=True) == "zei hij. ‘Kom"
    assert curled("there . . . ' Come", ends_line=False) == "there . . . ‘ Come"
    assert curled("up . . . '") == "up . . . ‘"
    assert curled("nog 's", ends_line=True) == "nog ’s"
    # At its end, nothing follows: it closes, against the word or the dots before it.
    assert curled("up . . . '", ends_line=True) == "up . . .’"
    assert curled("there...'", ends_line=True) == "there...’"
    assert curled('said . . . "', ends_line=True) == "said . . .”"


def test_a_readers_line_end_quote_after_spaced_dots_is_a_closing_version():
    ours = "the whole station woke up .. .”"
    found = ocrcheck.merged_differences(ours, ["the whole station woke up . . . '"])
    versions = [v for *_, vs in found for v in vs]
    assert versions[-1].endswith(".’") and not any("‘" in v for v in versions)


def test_a_line_without_quotes_takes_the_books_quote_style():
    ours = "customs and passport controls there. . ."
    reading = ["customs and passport controls there . . . '"]

    def last(curly):
        return [v for *_, vs in ocrcheck.merged_differences(ours, reading, curly) for v in vs][-1]

    # A straight-quoted book keeps the reader's straight quote.
    assert last(False).endswith(" '")
    assert last(True).endswith(".’")


def test_a_book_quotes_curly_when_its_layer_sets_more_curly_marks():
    def pages(*texts):
        return [PageText(1, 400, 600, [Line(t, 0, 0, 10, 10) for t in texts])]

    assert ocrcheck.curly_book(pages("‘Ja,’ zei ze.", "Hij zei: 'nee'", "‘Nooit.’"))
    assert not ocrcheck.curly_book(pages("'Yes,' she said.", "He's ‘gone'"))


def _hyphen_page() -> PageText:
    lines = [
        Line("het Franse equivalent van Radio Oran-", 25, 10, 276, 20),
        Line("je. Dat lied begon met", 25, 22, 160, 32),
    ]
    return PageText(7, 300, 400, lines)


def test_a_fix_that_drops_a_line_ends_break_hyphen_leaves_it_to_the_joiner():
    text = "het Franse equivalent van Radio Oran-"
    start = len(text) - len("Oran-")
    drop = Suspect(
        7,
        0,
        text,
        start,
        len(text),
        "Oran-",
        ("Oran",),
        (0, 0, 1, 1),
        "other",
        "Oran",
        known=(True, True),
        joined="je",
    )
    fixed = ocrcheck.apply([_hyphen_page()], [drop])
    assert fixed[0].lines[0].text == text


def test_a_fix_inside_a_line_still_drops_a_hyphen_it_removes():
    text = "een zo- vreemd woord"
    drop = Suspect(7, 0, text, 4, 7, "zo-", ("zo",), (0, 0, 1, 1), "other", "zo")
    fixed = ocrcheck.apply([PageText(7, 300, 400, [Line(text, 25, 10, 276, 20)])], [drop])
    assert fixed[0].lines[0].text == "een zo vreemd woord"


def test_a_fix_that_changes_a_line_ends_word_and_its_hyphen_is_kept():
    text = "de dankbar-"
    fix = Suspect(7, 0, text, 3, 11, "dankbar-", ("dankbaar-",), (0, 0, 1, 1), "other", "dankbaar-")
    fixed = ocrcheck.apply([PageText(7, 300, 400, [Line(text, 25, 10, 276, 20)])], [fix])
    assert fixed[0].lines[0].text == "de dankbaar-"


def test_a_line_end_word_the_check_fixed_joins_the_next_line_without_a_space():
    text = "het Franse equivalent van Radio Oran-"
    start = len(text) - len("Oran-")
    drop = Suspect(
        7,
        0,
        text,
        start,
        len(text),
        "Oran-",
        ("Oran",),
        (0, 0, 1, 1),
        "other",
        "Oran",
        known=(True, True),
        joined="je",
    )
    first, second = ocrcheck.apply([_hyphen_page()], [drop])[0].lines
    assert (
        hyphens.join(first.text, second.text)
        == "het Franse equivalent van Radio Oranje. Dat lied begon met"
    )


def test_the_text_that_is_built_keeps_a_line_ends_break_hyphen_too(tmp_path):
    text = "het Franse equivalent van Radio Oran-"
    start = len(text) - len("Oran-")
    drop = Suspect(
        7,
        0,
        text,
        start,
        len(text),
        "Oran-",
        ("Oran",),
        (0, 0, 1, 1),
        "other",
        "Oran",
        known=(True, True),
        joined="je",
    )
    pages, _, _ = corrections.apply(
        [_hyphen_page()], {}, Corrections(tmp_path / "regions.jsonl"), [drop]
    )
    assert pages[0].lines[0].text == text


def test_a_hyphen_the_word_list_cant_join_is_dropped_as_the_check_chose():
    text = "Wanneer ze is-"
    page = PageText(
        7,
        300,
        400,
        [Line(text, 25, 10, 276, 20), Line("uitgesproken, knikt Jenny", 25, 22, 160, 32)],
    )
    drop = Suspect(
        7, 0, text, 11, 14, "is-", ("is",), (0, 0, 1, 1), "other", "is",
        known=(False, True), joined="uitgesproken",
    )  # fmt: skip
    first, second = ocrcheck.apply([page], [drop])[0].lines
    assert first.text == "Wanneer ze is"
    assert hyphens.join(first.text, second.text) == "Wanneer ze is uitgesproken, knikt Jenny"


def test_readings_at_another_resolution_are_read_again_and_kept_apart(monkeypatch, tmp_path):
    reads = []
    monkeypatch.setattr(readers, "transcribe", lambda png, m, u, p: reads.append(png) or "r")
    _page_of(tmp_path, 30)
    pages = pdf.read_text_layer(tmp_path / "source.pdf")
    checked = {SourceRef(1, k) for k in range(len(pages[0].lines))}
    cache = tmp_path / "third-reading.json"
    args = (tmp_path / "source.pdf", pages, checked, "m", "", cache, "Read.")
    readers.line_readings(*args)
    first = len(reads)
    monkeypatch.setattr(readers, "DPI", 450)
    readers.line_readings(*args)
    assert len(reads) == 2 * first  # not taken for the 300 dpi readings
    assert json.loads(cache.read_text())["prompt"].endswith("[450 dpi]")
    monkeypatch.setattr(readers, "DPI", 300)
    readers.line_readings(*args)
    assert len(reads) == 2 * first  # the 300 dpi readings come back from their shelf


def test_a_dash_before_a_comma_is_a_dash_whatever_its_kind_a_compound_hyphen_is_not():
    from roboscriptorium.ocrcheck import differences

    assert differences("zag -, wat vond je", "zag —, wat vond je") == []
    assert differences("was het maar -, dan", "was het maar –, dan") == []
    # A lost comma after the dash is still a difference, and so is a hyphen in a word.
    assert differences("zegd — waarin", "zegd —, waarin") != []
    assert differences("Noord- en Zuid-Holland", "Noord en Zuid-Holland") != []


def test_an_h_read_as_b_is_never_the_print_b_read_as_h_or_more_changed_can_be():
    for ours, version in (("huis", "buis"), ("hij", "bij"), ("het", "bet"), ("he!’", "be!’")):
        assert ocrcheck.b_for_h(ours, version)
    # Not: b read as h (the layer's "bet" may be "het"), two letters changed, a capital,
    # or another length.
    for ours, version in (("bet", "het"), ("hoh", "bob"), ("Het", "Bet"), ("hij", "bij.")):
        assert not ocrcheck.b_for_h(ours, version)


def test_a_full_stop_inside_a_line_before_a_lower_case_letter_is_never_the_print():
    # "scherm, en ergens" read "scherm. en", "zich korstjes" read "zich. korstjes".
    line = "tikte op het scherm, en ergens kwam muziek"
    a0, a1 = line.index("scherm,"), line.index("scherm,") + len("scherm,")
    assert ocrcheck.line_end_stop(line, a0, a1, "scherm.", "", set())
    line = "waarop zich korstjes hebben gevormd"
    a0, a1 = line.index("zich"), line.index("zich") + 4
    assert ocrcheck.line_end_stop(line, a0, a1, "zich.", "", set())
    # Not: a quotation opened in lower case after it (an author's stop), a capital after
    # it, a word the book abbreviates, or a stop glued to the next word.
    line = "in zijn stem, ‘dat kon ik niet"
    a0, a1 = line.index("stem,"), line.index("stem,") + 5
    assert not ocrcheck.line_end_stop(line, a0, a1, "stem.", "", set())
    line = "in zijn stem, Dat kon ik niet"
    assert not ocrcheck.line_end_stop(line, a0, a1, "stem.", "", set())
    line = "zoon Hein jr, die alles"
    a0, a1 = line.index("jr,"), line.index("jr,") + 3
    assert not ocrcheck.line_end_stop(line, a0, a1, "jr.", "", {"jr"})
    line = "het eind,en dan"
    a0, a1 = line.index("eind,"), line.index("eind,") + 5
    assert not ocrcheck.line_end_stop(line, a0, a1, "eind.", "", set())


def test_a_full_stop_inside_a_line_is_kept_where_a_reading_disputes_the_next_word():
    # The layer's "df" and "h" are an opening "'If" and "It": the stop may be the print.
    line = "There was a long pause, df that’s what"
    a0, a1 = line.index("pause,"), line.index("pause,") + len("pause,")
    df = line.index("df")
    assert ocrcheck.line_end_stop(line, a0, a1, "pause.", "", set())
    assert not ocrcheck.line_end_stop(line, a0, a1, "pause.", "", set(), [(df, df + 2)])
    # A difference elsewhere on the line doesn't stand in the way.
    assert ocrcheck.line_end_stop(line, a0, a1, "pause.", "", set(), [(0, 5)])


def test_an_ij_read_as_another_letter_is_never_the_print_the_other_way_can_be():
    for ours, version in (
        ("Rijsdijk", "Rusdijk"),
        ("Rijsdijk", "Rijsduk"),
        ("dijk", "duik"),
        ("bij", "by"),
        ("bekijkt.", "bekiikt."),
        ("jij", "ji"),
        ("Bijlsma", "Bulsma"),
    ):
        assert ocrcheck.ij_misread(ours, version)
    # Not: the layer's misreading set right ("Hy" → "Hij", "ziin" → "zijn", "mi" → "mij"),
    # a capital IJ, two changes, or another change beside it.
    for ours, version in (
        ("Hy", "Hij"),
        ("ziin", "zijn"),
        ("mi", "mij"),
        ("IJs", "Us"),
        ("Rijsdijk", "Rusduk"),
        ("bij", "by."),
        ("zijn", "zun,"),
    ):
        assert not ocrcheck.ij_misread(ours, version)


def test_a_quote_mark_gluing_words_or_opening_one_as_a_closing_mark_is_never_the_print():
    for ours, version in (
        ("keeken", "keek’en"),
        ("keek en", "keek'en"),
        ("wood and", "wood’and"),
        ("whenever he", "whenever‘he"),
        ("zet zijn", "zet ’zijn"),
        ("dat alles", "dat ’alles"),
    ):
        assert ocrcheck.quote_misread(ours, version)
    # Not: a contraction's end, a diminutive or plural, a short word before the mark
    # ("ma’am"), an elision, an opening mark before a word, or a mark the layer has too.
    for ours, version in (
        ("you re", "you’re"),
        ("didn t", "didn’t"),
        ("zo n", "zo’n"),
        ("fotos", "foto’s"),
        ("babytje", "baby’tje"),
        ("ma am", "ma’am"),
        ("op t", "op ’t"),
        ("zei hij Kom", "zei hij ‘Kom"),
        ("MOORDENARES .", "MOORDENARES’."),
        ("keek’en", "keek’an"),
    ):
        assert not ocrcheck.quote_misread(ours, version)


def test_the_judges_answer_one_at_a_time_over_the_book_and_decide_as_before(tmp_path):
    from types import SimpleNamespace

    from roboscriptorium.pdf import read_text_layer
    from roboscriptorium.roles import DecisionCache

    pdf = tmp_path / "book.pdf"
    doc = pymupdf.open()
    for opening in ("Toen", "Daar"):
        doc.new_page(width=300, height=400).insert_text(
            (20, 50), f"{opening} kwam lemand binnen", fontsize=11
        )
    doc.save(pdf)
    pages = read_text_layer(pdf)
    readings = {
        "glm": {SourceRef(p.number, 0): p.lines[0].text.replace("lemand", "Iemand") for p in pages}
    }
    calls = []

    class Judge:
        def __init__(self, model, value, sure):
            self.model, self.value, self.sure = model, value, sure

        def decide(self, state, questions, image_png=None):
            calls.append(self.model)
            return {"reading": SimpleNamespace(value=self.value, confidence=self.sure)}

    def run(cache):
        judges = Judge("clef", "b", 0.6), Judge("winnow", "b", 0.9), Judge("jev", "a", 0.7)
        return ocrcheck.check(pdf, pages, readings, "nld", *judges[:2], DecisionCache(cache),
                              alarms=judges[2:], alarm_below=0.9)  # fmt: skip

    phased = run(tmp_path / "a.jsonl")
    assert calls == ["clef", "clef", "winnow", "winnow", "jev", "jev"]
    calls.clear()
    # The same suspects, votes and choices as one pass with every answer already cached.
    assert run(tmp_path / "a.jsonl") == phased and not calls
    assert [(s.page, s.choice, s.chosen) for s in phased] == [
        (1, "other", "Iemand"),
        (2, "other", "Iemand"),
    ]
    assert phased[0].votes == {"clef": "Iemand", "winnow": "Iemand", "jev": "lemand"}


def test_judges_are_asked_anew_only_on_the_given_lines_and_answer_from_the_cache_elsewhere(
    tmp_path,
):
    from types import SimpleNamespace

    from roboscriptorium.pdf import read_text_layer
    from roboscriptorium.roles import DecisionCache

    pdf = tmp_path / "book.pdf"
    doc = pymupdf.open()
    # Two lines that differ, so no question is the other's word for word.
    for line in ("Toen kwam lemand binnen", "Daar liep lemand weg"):
        doc.new_page(width=300, height=400).insert_text((20, 50), line, fontsize=11)
    doc.save(pdf)
    pages = read_text_layer(pdf)
    readings = {
        "glm": {SourceRef(p.number, 0): p.lines[0].text.replace("lemand", "Iemand") for p in pages}
    }
    calls = []

    class Judge:
        def __init__(self, model, value, sure):
            self.model, self.value, self.sure = model, value, sure

        def decide(self, state, questions, image_png=None):
            calls.append((self.model, state.get("page", "?")))
            return {"reading": SimpleNamespace(value=self.value, confidence=self.sure)}

    cache = tmp_path / "a.jsonl"

    def run(alarms, ask_only=None):
        judges = Judge("clef", "b", 0.6), Judge("winnow", "b", 0.9)
        return ocrcheck.check(pdf, pages, readings, "nld", *judges, DecisionCache(cache),
                              alarms=alarms, alarm_below=0.9, ask_only=ask_only)  # fmt: skip

    # The panel in use has answered every line before; the new judge is screened.
    run(())
    calls.clear()
    found = run((Judge("jev", "a", 0.7),), ask_only=frozenset({(2, 0)}))
    assert [model for model, _ in calls] == ["jev"]
    # Page 1 keeps the panel's cached votes and has none of the new judge.
    assert found[0].votes == {"clef": "Iemand", "winnow": "Iemand"}
    assert found[1].votes == {"clef": "Iemand", "winnow": "Iemand", "jev": "lemand"}


def test_a_fix_takes_its_lines_curly_quotes():
    line = "“T thought I'd check in on you before the weekend,” he said."
    s = Suspect(201, 10, line, 0, 2, "“T", ('"I',), (0, 0, 1, 1), "other", '"I', {})
    assert ocrcheck.fixed_text(s, line) == "“I"
    # A closing quote at the line's end closes.
    end = '“Yes,” he said, “so be it."'
    t = Suspect(1, 0, end, 22, 26, 'it."', ('it."',), (0, 0, 1, 1), "other", 'it."', {})
    assert ocrcheck.fixed_text(t, end).endswith("”")
    # A line that sets straight marks keeps them.
    plain = "He said, \"so be it\" and 'went'."
    u = Suspect(1, 0, plain, 0, 2, "He", ('"He',), (0, 0, 1, 1), "other", '"He', {})
    assert ocrcheck.fixed_text(u, plain) == '"He'


def test_a_mixed_case_word_with_an_accent_gets_no_capitals_version():
    assert ocrcheck._capitals("niet", ["níet", "nIét"]) is None
    assert ocrcheck._capitals("ALLEs", ["ALtEs"]) == "ALLES"


def test_a_suspect_whose_other_version_adds_a_word_shows_where_it_is_printed():
    # Nervous System, page 214: a speck before "ill." read as "_", the "I" after it lost;
    # the readers' "ill. I" against "_ ill." needs the gap where the I is printed.
    words = [
        (29, 436, 31, 447, "_"),
        (34, 436, 45, 447, "ill."),
        (57, 436, 75, 447, "was"),
        (80, 436, 120, 447, "mentally"),
    ]
    line = "_ ill. was mentally"
    box = (29, 436, 120, 447)
    # The pitch is 91 / 19 points a letter; "ill. I" adds two letters, "ill. Iam a" six.
    pitch = 91 / 19
    assert ocrcheck._box(words, box, line, 0, 6, ["ill. I"]) == (18, 436, 57, 447)
    assert ocrcheck._box(words, box, line, 0, 6, ["ill. Iam a"]) == (18, 436, 45 + 6 * pitch, 447)
    # Before the suspect too: "was" against "I was" reaches back over the gap.
    assert ocrcheck._box(words, box, line, 7, 10, ["I was"]) == (45, 436, 75, 447)
    # A version of the same words keeps the suspect's own box.
    assert ocrcheck._box(words, box, line, 7, 10, ["wax"]) == (57, 436, 75, 447)
    assert ocrcheck.adds_at("_ ill.", ["ill. I"]) == (0, 2)
    assert ocrcheck.adds_at("was", ["wax", "I was"]) == (2, 0)


def test_blanks_of_any_length_are_one_version():
    # Nervous System, page 116: a printed blank read as four underscores and as eight;
    # the book sets every blank alike, so only whether there is one is in doubt.
    ours = "from the branch of the library"
    found = ocrcheck.merged_differences(
        ours, ["from the ____ branch of the library", "from the ________ branch of the library"]
    )
    assert [v for _, _, v in found] == [["____ branch"]]
    assert ocrcheck.merged_differences("the ___ branch", ["the ________ branch"]) == []


@pytest.mark.parametrize(
    ("line", "d0", "d1", "versions"),
    [
        ("de toestand van ’t werkvolk", 16, 18, ["‘t"]),  # an elision inside a sentence
        ("zei hij: ‘’t Is juist", 9, 12, ["’t"]),  # both marks read already
        ("zei hij: ‘Is juist", 9, 12, ["’Is"]),  # no elided word
        ("de toestand van ’tijd", 16, 21, ["‘tijd"]),  # a word, not an elision
    ],
)
def test_no_elision_offer_where_no_quote_opens_on_one(line, d0, d1, versions):
    assert ocrcheck.elision_versions(line, d0, d1, versions) == []


@pytest.mark.parametrize(
    ("line", "d0", "d1", "versions", "offered"),
    [
        ("tussen: °t Is juist", 8, 10, ["‘t", "’t"], "‘’t"),
        ("werd geroepen °t Is een liberaal", 14, 16, ["‘t"], "‘’t"),  # a glyph no text holds
        ("’t Ging vlug.", 0, 2, ["'t"], "‘’t"),  # the line's start
        ("schat.' 't Ging", 8, 10, ["t"], "''t"),  # straight marks stay straight
        ("stemrecht… ‘s Morgens", 11, 13, ["’s"], "‘’s"),
        ("hij zei: “t Is", 9, 11, ["“’t"], None),  # a double mark read with it already
    ],
)
def test_an_elision_offer_sets_the_quote_and_the_elision_together(line, d0, d1, versions, offered):
    got = ocrcheck.elision_versions(line, d0, d1, versions)
    assert got == ([] if offered is None else [offered])


def test_elision_offers_leave_the_judges_an_option():
    line = "tussen: °t Is juist"
    full = ["a", "b", "c", "d", "e", "f"][: len(ocrcheck.LETTERS) - 1]
    assert ocrcheck.elision_versions(line, 8, 10, full) == []


def test_the_ocr_check_puts_the_quote_and_elision_together_to_the_judges(tmp_path):
    from types import SimpleNamespace

    from roboscriptorium.roles import DecisionCache

    path = tmp_path / "book.pdf"
    doc = pymupdf.open()
    doc.new_page(width=300, height=400).insert_text((20, 50), "hij zei: °t Is juist", fontsize=11)
    doc.save(path)
    pages = pdf.read_text_layer(path)
    readings = {"glm": {SourceRef(1, 0): "hij zei: ’t Is juist"}}
    judge = SimpleNamespace(
        model="clef",
        decide=lambda state, questions, image_png=None: {
            "reading": SimpleNamespace(
                value=sorted(questions["reading"]["criteria"])[-1], confidence=0.9
            )
        },
    )

    def run(offers: bool, name: str, lang: str = "nld"):
        return ocrcheck.check(
            path, pages, readings, lang, judge, judge, DecisionCache(tmp_path / name),
            elision_offers=offers,
        )  # fmt: skip

    for plain in (run(False, "a.jsonl"), run(True, "eng.jsonl", "eng")):
        assert len(plain) == 1 and not any("‘’" in o for o in plain[0].others)
    found = run(True, "b.jsonl")
    # The judges see both marks; no reading has them, so the arbiter decides.
    assert "‘’" in found[0].others[-1]
    assert found[0].votes["clef"] == found[0].others[-1]
