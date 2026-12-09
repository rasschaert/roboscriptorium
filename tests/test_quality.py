from roboscriptorium import quality
from roboscriptorium.disagreements import Disagreement
from roboscriptorium.flags import Flag


def _error(page, lines, got="lets", want="Iets"):
    return Disagreement("k", got, want, "", "", page, lines)


def _flag(page, first, last, reason="ocr-doubt"):
    return Flag(f"{page}-{first}", page, first, last, "", "text", [reason])


def test_a_question_catches_errors_on_its_lines_only():
    assert quality.catches(_flag(5, 3, 4), _error(5, (4, 6)))
    assert not quality.catches(_flag(5, 3, 4), _error(5, (5, 6)))
    assert not quality.catches(_flag(6, 3, 4), _error(5, (4, 4)))
    assert not quality.catches(_flag(5, 2, 1), _error(5, (2, 2)))


def test_budgets_ask_the_kinds_of_question_that_caught_errors_elsewhere_first():
    errors = [_error(1, (0, 0)), _error(2, (5, 5), "a b c", "x")]
    flags = [_flag(1, 9, 9, "centred"), _flag(2, 5, 5, "ocr-doubt"), _flag(1, 0, 0, "ocr-doubt")]
    rates = {"ocr-doubt": (8, 10), "centred": (0, 10)}
    assert [quality.reason(f) for f in quality.ranked(flags, rates)][0] == "ocr-doubt"
    out = quality.report([1, 2, 3, 4], errors, flags, rates)
    assert out["wrong words"].mean == (1 + 3) / 4
    assert out["questions"].mean == 3 / 4
    assert out["silent, all questions"].mean == 0
    # One question at 0.25/page: an ocr-doubt, which leaves the other error silent.
    assert out["silent at 0.25/page"].mean in (1 / 4, 3 / 4)
    assert out["silent at 1/page"].mean == 0


def test_bootstrap_interval_holds_the_mean():
    e = quality.bootstrap([0, 0, 1, 5, 0, 2, 0, 0])
    assert e.low <= e.mean <= e.high
    assert e.low < e.high


def test_errors_are_sorted_into_kinds():
    def kind(got, want):
        return quality.category(_error(1, (0, 0), got, want))

    assert kind("lets", "Iets") == "letters"
    assert kind("niet...'", "niet…'") == "punctuation"
    assert kind("“Wat", "‘Wat") == "quotes"
    assert kind("we-bril", "wc-bril") == "letters"
    assert kind("zeize", "ze ize") == "word breaks"
    assert kind("", "geen") == "missing words"
    assert kind("naaije", "je") == "letters"


def test_typesetting_choices_are_no_errors():
    from roboscriptorium.evaluate import normalise

    assert normalise("omdat…’ ‘De sheriff…’") == normalise("omdat...' 'De sheriff...'")


def test_a_region_without_lines_catches_the_words_missing_where_it_sits():
    missing = _flag(5, 5, 4, "missing-text")
    # The words before and after the gap sit on the lines either side of the region.
    assert quality.catches(missing, _error(5, (4, 5), got="", want="Hoofdstuk 1"))
    assert quality.catches(missing, _error(5, (4, 4), got="", want="Hoofdstuk 1"))
    assert not quality.catches(missing, _error(5, (1, 2), got="", want="Hoofdstuk 1"))
    assert not quality.catches(missing, _error(5, (5, 6), got="", want="Hoofdstuk 1"))
    assert not quality.catches(missing, _error(5, (4, 5)))


def test_a_question_catches_the_word_broken_at_its_lines_edge():
    # A word broken at a line end is credited to its first line: "oc-" / "-curred,".
    question = Flag("q", 16, 22, 22, "-curred, I kept from", "text", ["ocr-doubt"])
    assert quality.catches(question, _error(16, (21, 21), "oc—curred,", "occurred,"))
    above = Flag("a", 16, 20, 20, "when a near-fatal problem oc-", "text", ["ocr-doubt"])
    assert quality.catches(above, _error(16, (21, 21), "oc—curred,", "occurred,"))
    # Counterexamples: an error on the line before that the line's first word doesn't
    # end, a short first word, an error two lines away.
    assert not quality.catches(question, _error(16, (21, 21), "lets", "Iets"))
    short = Flag("s", 16, 22, 22, "I kept from", "text", ["ocr-doubt"])
    assert not quality.catches(short, _error(16, (21, 21), "wI", "w"))
    assert not quality.catches(question, _error(16, (20, 20), "oc—curred,", "occurred,"))
    # A whole word at the edge is another word: "in the" ending a line, "the" opening the next.
    the = Flag("t", 16, 22, 22, "the leak was huge", "text", ["ocr-doubt"])
    assert not quality.catches(the, _error(16, (21, 21), "in the", "in de"))
