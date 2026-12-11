import numpy as np

from roboscriptorium import dropped
from roboscriptorium.ir import SourceRef
from roboscriptorium.pdf import Line, PageText
from roboscriptorium.roles import LineRole


class _Quoted:
    """Calls a reading print where it holds a quote mark (`dropped.FEATURES`' "quotes")."""

    def predict_proba(self, X):
        p = np.where(X[:, dropped.FEATURES.index("quotes")] > 0, 0.9, 0.1)
        return np.column_stack([1 - p, p])


def _page() -> PageText:
    lines = [
        Line("He waited a minute.", 40, 60, 300, 70),
        Line("Then I said, “Yes.” Re", 40, 80, 300, 90),
        Line("ae nite 4 Betas", 40, 100, 300, 110),
        Line("12", 180, 580, 200, 590),
    ]
    return PageText(5, 400, 600, lines)


def test_a_dropped_line_read_as_print_comes_back_with_its_reading_and_noise_stays_out():
    page = _page()
    roles = {
        SourceRef(5, 0): LineRole("body", 0.9, 0.9),
        SourceRef(5, 1): LineRole("artifact", 0.99, 0.0, "trees"),
        SourceRef(5, 2): LineRole("artifact", 0.99, 0.0, "trees"),
        SourceRef(5, 3): LineRole("artifact", 0.99, 0.0, "trees"),
    }
    # A line with no letter is no candidate; a role a rule set is left to the rule.
    assert dropped.candidates([page], roles) == {SourceRef(5, 1), SourceRef(5, 2)}
    readings = {SourceRef(5, 1): 'Then I said, "Yes."', SourceRef(5, 2): "```markdown"}
    pages, out = dropped.rescue([page], roles, readings, dropped.Keeper(_Quoted()), lambda w: True)
    assert pages[0].lines[1].text == 'Then I said, "Yes."'
    assert out[SourceRef(5, 1)].role == "body" and out[SourceRef(5, 1)].rule == dropped.RULE
    assert out[SourceRef(5, 2)].role == "artifact" and pages[0].lines[2].text == "ae nite 4 Betas"
    # New data: what was given is unchanged.
    assert (
        page.lines[1].text == "Then I said, “Yes.” Re" and roles[SourceRef(5, 1)].role == "artifact"
    )


def test_the_features_tell_a_quoted_sentence_from_the_readers_answer_to_noise():
    def f(reading: str) -> dict[str, float]:
        x = dropped.features(
            reading, "junk", 0.0, 3, 10, 40, 300, 400, lambda w: w.lower() == "yes"
        )
        return dict(zip(dropped.FEATURES, x, strict=True))

    said, fence = f('"Yes."'), f("```markdown")
    assert said["quotes"] == 1 and said["known"] == 1 and said["ends_like_text"] == 1
    assert fence["fence"] == 1 and fence["quotes"] == 0
    assert f("75")["number"] == 1 and f("75")["letters"] == 0


def test_a_line_in_a_figure_is_told_from_a_line_in_the_text():
    from roboscriptorium.layout import Region

    line = Line("Felicia Day @feliciaday - Mar 28", 40, 100, 300, 110)
    shot = Region("figure", 0.9, 30, 80, 320, 300)
    text = Region("plain text", 0.9, 30, 320, 320, 560)
    assert dropped.place(line, [shot, text]) == (1.0, 0.0)
    assert dropped.place(Line("x", 40, 400, 300, 410), [shot, text]) == (0.0, 1.0)
    assert dropped.place(line, None) == (0.0, 0.0)


def test_a_line_inside_a_marked_picture_stays_out_however_clean_it_reads():
    from roboscriptorium.layout import Region

    page = _page()
    roles = {SourceRef(5, i): LineRole("artifact", 0.99, 0.0, "trees") for i in (1, 2)}
    readings = {SourceRef(5, 1): 'Then I said, "Yes."', SourceRef(5, 2): '"Dat Ass." Internet'}
    shot = Region("figure", 0.9, 30, 95, 320, 300)
    pages, out = dropped.rescue(
        [page], roles, readings, dropped.Keeper(_Quoted()), lambda w: True, {5: [shot]}
    )
    # The line above the picture still comes back; the tweet inside it stays dropped.
    assert out[SourceRef(5, 1)].role == "body"
    assert out[SourceRef(5, 2)].role == "artifact" and pages[0].lines[2].text == "ae nite 4 Betas"
