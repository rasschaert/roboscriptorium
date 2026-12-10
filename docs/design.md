# Why it is built this way

Each component, what job it does, and the evidence that it earns that job. When
the evidence changes, this file changes with it (AGENTS.md's standing rules). The
dated history behind each line is in [decisions.md](decisions.md).

Numbers marked *trust data* come from the OCR check's labelled suspects
(`experiments/ocr_trust_data.py`, each version labelled from the aligned golden
text, settled ones only): 5,412 over 14 books on 2026-10-09, the three validation books
among them (counted here, never trained on). The relabelling of that evening (ellipsis
style folded, a space beside a quote no longer forgiven) settled more of them, 4,275
training suspects on the tuning books; the judges' figures below are from before it.

## The text layer is one reading, not the truth

A scan's OCR layer is good (Goede dochter: 0.20% CER on body lines) but drops
quote marks, misreads accents and splits contractions. Every other reading exists
to catch what it gets wrong; none replaces it, because each has errors of its own
(bench: `experiments/bench_line_readings.py`, Goede dochter pp. 9–64).

**An image-only scan's first reading is tesseract's.** It gives words with boxes, which
the rest of the pipeline needs as lines, and it is the reader that segments a page on
its own. Against the scan's own OCR layer, on Goede dochter pp. 9–64 with the layer
removed and the images untouched (`experiments/probe_first_reader.py`): CER 0.35%
against 0.20%, bare-word 0.57% against 0.44%, unplaced lines 2.4% against 2.7%. Its
extra errors are mostly quote marks (a `’` dropped 83 times), which qwen3.8 reads best;
whether the OCR check closes the gap is not measured yet.

**A number printed apart from its line is a line of its own** (`pdf._apart`). Some
layers join a page number in the outer margin to the body line at its height ("16
Daarna stapte hij op"), so no stage sees a page number: De eerlijke vinder kept 28 of
them in its text, 28 of its 38 errors no question asked about, six inside a word broken
across the page ("moes- 15 ten"). A bare number more than 1.5 line heights from the
rest of its line is split off in front of it, and the line roles judge it as any other
line; a word space or a heading's own number ("Chapter 3") is far closer. Only beside a
line of at least 0.8 of the page's full width: split off a running head ("Puddleby
… 5"), the title left alone read as a chapter heading on 33 Dolittle pages and its
paragraph breaks went from 0.39 to 0.68 wrong a page. On the bench slices it splits De
eerlijke vinder's 31 page numbers beside full lines (wrong words 0.88 → 0.42 a page,
silent 0.59 → 0.16) and a few specks read as digits; three numbers beside a short
last line stay joined.

## OCR check

**Several readings that fail differently.** A reading only helps where it is
right and the layer is wrong, so readings are chosen for different errors, not
for the best score alone:

| Reading | Why it is there | Its own failure |
| --- | --- | --- |
| glm-ocr, line crop | letters and words (right where the layer is wrong on 114 of Goede dochter's lines) | drops quotes, diaereses; a word now and then |
| tesseract, whole page | its own line segmentation, so it sees marks the layer's boxes cut off; dashes | punctuation, opening quotes |
| qwen3.8, line crop, told the book's style | quote marks (keeps them where glm-ocr loses 31, tesseract 80) | plausible real words (`doodgaan→doorgaan`); its cost: 70–75% of a cold run |

qwen3.8 earns its cost in a build: without it (trust data rebuilt and the arbiter
retrained without its reading), `bench tuning` goes from 1.00 to 1.33 wrong words a
page after review [+0.07, +0.75] and `bench validation` from 0.81 to 1.01 [+0.12,
+0.27]; 11/22/63, Artemis, Vals alarm and De tuin lose most (2026-10-09). Without it 867
of 6,145 suspects are never raised, and the ones that are leave more silent errors.

Every reading in the trust data and the bench is the local build's (2026-10-10), as
Stella's are. Re-read locally where DeepInfra's bf16 had read: tuning 0.56 → 0.56,
validation 0.77 → 0.79, no change; De tuin alone worse (0.77 → 0.85).

No faster reader matches qwen3.8 yet: gemma4 8B reads a line in a quarter of the
time but gets quote marks wrong where Qwen doesn't (Goede dochter pp. 9–20: 4 lines
against 0, CER 0.21% against 0.10%), and the newest open models that might
(DeepSeek V4.1, GLM-5.3, MiMo 2.6, Step 3.7) are 200–760B, too big for this machine.

Its prompt is the book's style and an instruction to transcribe exactly, nothing more.

**Small capitals get an all-capitals version.** The judges pick among the readings of a
span, and a word set in small capitals comes out of every reader in mixed case, with a
digit for a letter, or in lower case ("vTM", "LC1" for "LCI", "ss" for "SS"). Two ways in:

- Where a reading already disputes a span, a short word in it (two to five letters) that
  mixes case inside, or has a 1 or 0 among capitals, gets its all-capitals form (1 → I,
  0 → O) as one more version (`ocrcheck._capitals`). A word of more digits than letters
  is a number and gets none: "11" offered as "II" was taken by the judges on De
  vergelding's pages and Monterosso's room numbers (tuning WORSE, 26 words made); with
  numbers left alone, tuning no change, "SWAT-team" and "USB-stick" fixed (decisions.md,
  2026-11-09).
- Where no reading disputes it, every reader having read the small capitals in lower
  case alike (half the silent small-capital errors on tuning had no suspect at all),
  `ocrcheck.capitals_doubts` raises a doubt of its own (`ROBO_LOWER_CAPITALS`, on; `=0` turns it off): a part of
  one to four lower-case letters joined by a hyphen, apostrophe or slash ("ss-chef",
  "u-bocht"), or a word of two to five letters with no vowel ("ss", "cv"), with its
  capitals as the one other version. Not a contraction's part, nor a part with a vowel
  the book prints three times on its own ("zo-", "foto-"). Text can't decide it: the
  word list holds "ss" and "SS" alike, and Dutch spelling writes "usb-stick" and "cv" in
  lower case, so a publisher's small capitals are seen only on the scan. On the tuning
  slices that is 54 of 57 small capitals and 1,100 lower-case pieces; the vision judges,
  two of three agreeing, call 39 of the 57 capitals and none of 150 lower-case ones
  (`experiments/probe_caps_lower.py`). A long mixed-case name ("McDonald") gets none.
- Where the readings dispute a span and one of them reads such a lower-case piece, the
  print's capitals are still no version: Nervous System's "VCR" is "ver" in the layer
  and "vcr" in the read model, so the judges took "vcr" on one page and the reviewer
  typed "VCR" on another. With the same setting each reading's piece in capitals is one
  more version (`ocrcheck.capitals_versions`); not from a reading that splits the span's
  words, a lone letter before an apostrophe ("z'n") or a stutter ("a-a-a-f"). On the
  tuning books' cached suspects that is 450 of 37,712.

A doubt needs a line the readers read (a washed-out page raises none). An added version
is one more choice for the judges, and a wrong one splits them and turns a right fix
into a question, so none is added where a version already holds a word in capitals
("CSC" beside "CBC"), none from the layer's reading for a piece another version reads
otherwise ("HDNG" beside "hang", "ZN" beside "zijn"), none for a word or token with an
accent (0 of 17 right in the tuning books' trust data), and never more than the judges'
seven options. About one added capitals version in a hundred is the print's, spread
over every shape of piece, so the judges separate them, not a rule. The text judge
keeps its seat on them: it reads no crop, but knows "UV-licht" from the sentence where
the vision judges see a lower-case shape, and without its vote the hard ones go
silent.

Benched 2026-11-11 with the setting on (decisions.md): tuning no change, silent errors
524 → 512 ("SWAT-team", "USB-stick", "RVS", "SD’ers" fixed; "SS", "UV-licht", "CV",
"V-vormig" asked), none made silent, questions 3,356 → 3,410; validation no error place
changed, nine more questions. On Nervous System "tv" twice and "VCR" are asked with all
four judges on the capitals, "SF" fixed. Not reached: a lone small capital with the
lower case's shape ("v-hals", "u-bocht", "o-benen"), on the tight crop or the wide one.
The arbiter retrained with the doubts fixes more of them silently but lets more errors of
other kinds through (silent 545), so production's arbiter decides them.

Five richer prompts on the reader set (hosted, 330 hard lines) each fixed about as many
lines as they broke: "never correct or modernise" 2 against 5, the lines above and
below 5 against 5, both 4 against 3, the layer's own reading 10 against 13 (it copies
the layer's errors). Its misreads are visual, so prompt work there buys nothing
(`experiments/probe_read_prompt.py`, 2026-10-09).

Each crop reaches one em past the line's ends and 3 pt above and below it, but never
into a neighbouring line's box (`crop_span`): where boxes are as tall as the line pitch
(Metro, Dolittle, Crime, most of De tuin) the margin used to take in half the next line,
and glm-ocr read it (Metro pp. 7–30: CER 1.87% on those lines, 0.29% cut short).

glm-ocr and qwen3.8 read crops cut from the layer's boxes, so they share its
segmentation errors; only tesseract doesn't.

**How an ellipsis is set is no difference.** The typography stage sets every ellipsis the
book's way, so a glyph against three dots isn't asked or judged. It was: Reis spent 16 of
its 83 questions on it, and in the trust data 208 suspects whose versions differed only so
were left out as ties, 44 of them hiding a real lost ellipsis (`kra.` for `kra…`) the
arbiter then never saw a label for. Folded (2026-10-09): Reis's questions 1.09 → 0.34 a
page and after review 0.32 → 0.22; the set unchanged by the test.

**A full stop before a lower-case word is no version.** No
sentence ends where the next line opens in lower case, so a reading that only turns the
line's closing comma into a stop there, or only adds one after its last word, is dropped
before judging (`line_end_stop`),
unless the book prints the word as an abbreviation elsewhere ("bijv. de"). In the trust
data every such place (about 40, all books) prints the comma; on the bench the arbiter
took the stop, silent, on 6 places of De vergelding, whose commas the readers see as
stops. The two arbiter features tried for it first ("the next line opens in lower case",
"the span ends the line") made other errors. Taken 2026-10-24: tuning after review 0.290 → 0.286
[−0.007, −0.000], 6 silent words fixed and none made. The added stop (2026-11-04): in the trust
data a stop added to a line's last word before a lower-case line was never the print (11
of 11; before a capital 10 of 21), and the arbiter had taken it silent four times on
tuning ("slaap." over "vallen", "shipped." over "here"). An arbiter feature for a stop
before a lower-case word on the same line moved nothing past noise left out book by book
(silent errors at a question a page 42 → 41), and the bench's four were all at line ends,
past what the arbiter sees. Taken: tuning 4 silent words fixed, none made. Inside a line
(2026-11-05) the same holds where the very next letter is lower case and no reading
disputes that word: a stop added there was never the print in the trust data (30 of 30, a
comma read as a stop 96 of 99). An opening quote right after it ("stem. ‘dat", an author's
stop) keeps it a question, and so does a next word the readers dispute: the layer's "df"
and "h" for "'If" and "It" sank the first try (tuning and validation 1 made each). Taken
2026-11-05 with that guard: tuning 2 silent words fixed, none made; validation 5 fixed (De kerk van de dode meisjes 4, De geruchten 1), none made.

Two more kinds of reading are never the print, by the same test (wrong in every book's
trust data, and true by definition): an accent on one letter of a doubled a, o or u
("doóde", "voór"; stress is marked on both, `half_accent`; e is left out, as French
endings and "Eén" set it so), 27 versions, never right; and a mark prose doesn't
print (`~`, `^`, `|`, `garbled`), on 50 suspects, never right: where the layer was
wrong (11) a kept version always had it right, so dropping them loses no catch. A
capital inside a lower-case word ("aaN") is never the print either, but a reader's
"wA-dienstplicht" for a word set in small capitals was what raised that place's question
(De vergelding), so it stays a version. Nor is an h read as a b ("huis" → "buis", "hij" → "bij", `b_for_h`):
of 91 such versions in the trust data, none was the print, while a b read as h is now and
then (17 of 45, the layer's own "bet" for "het"); the arbiter had taken it silent on
tuning ("buis.", "bij", "bet", "be"). Taken 2026-11-05: 4 silent words fixed, none made.
Nor is one of the layer's "ij"s read as u, ui, y, ii or i (`ij_misread`: "Rijsdijk" →
"Rusdijk", "dijk" → "duik", "bij" → "by"): of 68 such versions in the trust data none was
the print, and the layer never printed "ij" where a bench reference has one of those (40
runs); the other way, the layer's "Hy", "ziin" or "mi" set right, is the print 45 times in
89, so it stays a version. Taken 2026-11-05: tuning 3 silent words fixed (De vergelding's
names "Bijlsma" and "Rijsdijk"), none made; validation none to fix.
Nor is a quote mark a reading adds where the layer has none and print never sets one
(`quote_misread`, a speck read as a mark): one gluing two words, three letters or more
before it and no contraction's end, diminutive or plural after ("keeken" or "keek en" →
"keek’en", but "you’re", "zo’n", "foto’s", "baby’tje", "ma’am" stay versions), 0 of 13
in the trust data; or a closing ’ opening a word that elides nothing ("zet zijn" →
"zet ’zijn", but "op ’t" stays), 0 of 7. Both are needed together: with only the glued
kind dropped, its sibling "zet ’zijn" carried that reader's vote alone and the arbiter
took it (De vergelding, Afscheid; bench 2026-11-06). "de’schaft" (two letters before)
stays a version, as "ma’am" does.

**Every body line is read, short ones too.** A dialogue line ending "keek.’" is
where a closing quote is lost. On Goede dochter pp. 9–64, reading the lines under 12
characters added 18 suspects. About three of them are real layer errors (`weg?` for
`weg?’`, `zin.` for `zijn.’`, `moet—` for `moet –’`). Eight came from glm-ocr
alone, and the layer was right on all eight: on a tiny crop it returns `?`, `‘` or a
markdown fence. clef was right on all 14 settled ones, and trust sees which readings
back a version, so these are left to trust and the bench, with no rule of their own.

**Judges where the readings differ.**

- *clef:27b looks at the crop.* It is the judge that is usually right: 4,846 of
  5,412 alone (90%, trust data of 14 books, 2026-10-09). Told the book's typesetting
  and given options in ⟨ ⟩ rather than “ ”, it picks right more often on typography
  (Goede dochter 92 → 98 of 102).
- *winnow (Winnow-12B) reads the sentence, not the image.* Asked through its answer's
  token probabilities (`tokens:`, `clients/decide.py`), it is right alone on 7,363 of
  9,131 trust-data suspects (81%, clef about 90%) and is kept as **an alarm on clef**:
  where winnow agrees with clef, clef is wrong on 144 of 6,730 (2%); where it
  disagrees, on 851 of 2,401 (35%). The arbiter retrained on its votes: tuning after
  review 0.30 → 0.28 [−0.03, −0.00], validation 0.37 → 0.39 [−0.01, +0.05], no veto
  (2026-10-18). The smaller winnow-ollama:e4b it replaced was right alone on 67% with a
  4% / 22% alarm, and works only through Ollama's systemone, which versions after
  0.40.3 refuse it; asked through tokens it was at chance. On two books winnow beats
  clef (De kerk van de dode meisjes, The Nature of a Crime): their references are more
  standard than their prints. Told the book's style, an
  earlier winnow got worse on Goede dochter (91 → 84 of 200), so it isn't.
  Taken away (an arbiter trained without its votes, the check run without it,
  2026-10-24): tuning after review 0.282 → 0.316 [+0.02, +0.05], 164 wrong words made
  against 79 fixed, questions down on most books: without it the arbiter is surer and
  wrong more often.
- *autotrust-jev 35B and d3 9B, two more vision judges* (`alarm_model`, 2026-11-09), each
  asked clef's question on the crop and given a seat of its own in the arbiter. The
  vision judges share half their mistakes; these were chosen on judge set v2 for the ones
  they don't share (autotrust-jev another model family, d3 the least often sure and
  wrong; models.md). The arbiter retrained on their votes, at the user's 0.9: tuning
  silent errors 640 → 551 places and 823 → 711 words against today's arbiter at 0.8;
  validation BETTER, after review 0.45 → 0.42 wrong words a page, silent 189 → 170
  places and 323 → 283 words. pplx-decider 27B on the wide crop as a third added nothing
  at 0.9 (tuning 551 → 567 places, validation 170 → 176, De kerk's questions doubled:
  vetoed); autotrust-jev 9B as a text judge was benched and not taken (2026-11-09); its retest
  after batch five is in the checklist.
- *Shisa DE-1, a third text judge* (`alarm_model`, `tokens:…@text`, 2026-11-23): Shisa AI's
  decision fine-tune of Gemma 4 26B-A4B, asked the text question through its answer's token
  probabilities. On judge set v2 wrong on 158 of 995 (Winnow 267), and it lifts the panel
  with Winnow +0.012 [+0.005, +0.020]: it gets the places the other judges all miss more
  often than any other candidate. The arbiters retrained with it on 26 books: tuning silent
  errors 490 → 474 and questions 3,309 → 3,286 against production; validation level
  (questions 469 → 461, silent 236 → 239, every interval across zero). On production's 23
  books it changed nothing (silent 498): it earns its seat only with Au pair, De vergelding
  and Glazuur in the training data. Costs: stops and punctuation (54 made against 28 fixed
  on tuning), and on validation letters (17 made against 4, four of them y for ij).
- *imajev-4b, a second vision judge, is not used* (`ROBO_ALARM_MODEL=llama:imajev-4b`, off). Asked clef's
  question on the crop, it is right alone on 85% and a sharper alarm than winnow-ollama:e4b
  where it speaks (clef wrong on 37% of their disagreements against 5% of their
  agreements) but it speaks less (904 disagreements against that winnow's 2,049), and as the arbiter's third
  judge the bench saw no change: tuning 1.02 → 1.01 after review [−0.04, −0.00],
  validation 0.81 → 0.80 [−0.05, +0.02] (2026-10-09). Not worth a second model server and
  a quarter second a suspect. Its votes stay in the trust data; training uses only the
  judges the settings name.
- *The word list is a vote, not a judge.* Where it knows only one version's words
  it is nearly always right, but acting on it added silent errors on two
  validation books (lost compounds, stress accents). It is shown to the reviewer
  and is a trust feature.

**A version the vision judge saw none of is never applied.** Where clef answers "neither",
the readings missed the print: Thief-Taker p. 46 has a crop of the wrong line, read as
whole other sentences, and the arbiter applied winnow's pick of them. Such a suspect is
asked first and otherwise keeps the layer's reading, which was right on 17 of the 23 in
the trust data: too few for the trees to learn it (Thief-Taker 0.82 → 0.55 after review).

**Learned trust decides, not a fixed rule.** The judges' confidences aren't
probabilities of being right, and how much each signal is worth differs by kind of
error and book (the winnow numbers above). Shallow trees over the judges' picks
and confidence, the readings' support, the word list and the kind of difference
learn that from labels: leaving one book out, silent errors at the rule's own
number of questions fell 57 → 15 over seven books.

**The exact substitution is a prior.** A scan's errors are a few signatures: the
top five (layer → print) cover 135 of Vals alarm's 202 layer-wrong suspects, 294 of
Dolittle's 372, 110 of Artemis's 207, and across books they go one way: a lost `’` is
the print 223 of 234 times it is raised, `|`→`I` 59 of 59, `é`→`ë` 28 of 28, while
glm-ocr dropping a `’` is wrong 232 of 235 times. The kind features ("same letters",
"length differs") can't tell `é`→`ë` from `ë`→`e`, so each version carries how often
its exact substitution was the print in the training books (`trust.pair`, Laplace
smoothed, with how often it was seen). A version no reading has (one offered from a measure on
the scan) is counted under its own key (`trust.UNREAD`): 18 of 2,855 offered accents were
the print against 406 of 543 a reader read, and with one count for both the arbiter
asked about 44 accents it had fixed (`experiments/probe_accent_prior.py`, 2026-11-16).
Leaving one book out over nine books
(`experiments/probe_trust_pair_prior.py`), silent errors at 0 / 0.25 / 0.5 / 1
questions a page fell from 153 / 87 / 44 / 23 to 110 / 48 / 25 / 10, stable to one
more training book left out. Two guards, each measured: a pair counts only when seen
in two training books (one book's reference conventions must not teach the rest;
Lady into Fox showed they can), and a training book's suspects get their priors from
the other training books only, as a scored book's do. With its own book counted in
the prior repeats the label and the trees lean on it: 76 / 48 / 28 at 0.25 / 0.5 / 1,
worse than none; with only the suspect's own label left out a signature common in
its book still looks surer than it will on a new one, 117 / 50 / 31 / 11. What the prior can't know is a signature in no other book: Vals
alarm loses the full stop before a closing quote 47 times (`word’` for `word.’`), and
only that book's own answers can teach it: they join its arbiter's table, each counted
three golden suspects' worth (`trust.with_answers`). Ex-minnaar's answers settle "we" →
"wc" and its stress accents that way: of its answered suspects, held out a line at a
time, the arbiter asks 75 → 42 with no more wrong (decisions.md, 2026-10-16). The bench decides whether
the gain carries into a build. It does: the arbiter retrained with an empty pair table (2026-10-11) is worse on both
benches, tuning 0.31 → 0.34 and validation 0.70 → 0.73 wrong words a page after review,
each interval clear of zero. The fixed rule (both judges
agree, clef ≥ 0.3) asks about 35% of suspects because it needs winnow's
agreement; it is only an explicit fallback (`ROBO_OCR_TRUST=0`). A missing or
mismatched model stops the build, because a silent fallback once ran unnoticed.

**The question budget is book-wide.** Questions go where the model is least sure,
which may be several on one bad page; a per-page cap would spend questions on
clean pages.

**A suspect the arbiter is sure of isn't asked, budget or not** (`ocr_ask_below`,
0.9). With the judge panel the user chose 0.9 over 0.85 (2026-11-08): on tuning 0.759
questions a page against 0.627, for 551 silent error places against 622, a trade of
their time for silent errors the bench's test doesn't weigh. Before the panel it was 0.8:
most books filled their budget with suspects the arbiter gave 0.9 or more
(Crime 68 of its 94 questions, De cipier 44 of 84), and nearly all of those it had
right. At 0.8, `bench tuning` 0.50 → 0.48 wrong words a page after review, validation
0.75 → 0.79 (no change by the test), with questions about halved: Goede dochter 1.24 →
0.75 a page (and 0.25 → 0.19 after review), Metro 1.31 → 0.62, De cipier 1.18 → 0.44,
Crime 1.21 → 0.30, De eerlijke vinder 1.88 → 1.15. The loss is You're Never Weird
0.84 → 1.03: text inside a picture (p. 47) the readers read and the arbiter now
applies; picture text is that book's known gap. 0.9 asks more for no gain (tuning 0.49,
validation 0.80). The bench's test counts wrong words, not the reviewer's time, so the
user chose it (2026-10-09).

**The arbiter's sureness is calibrated**, so that line holds through retrains: a map,
fitted on each training book scored by trees trained on the others, from how sure
the trees are of a suspect's likeliest version to how often it was the print
(`trust.sureness`, `trust.calibrate`). The map is a smooth curve (`trust.Curve`, a
logistic over the log odds of the raw sureness), not an isotonic one. An isotonic map is
a staircase, and the asking line sits on one of its steps: over nine trainings on the
same books, each with a random 0.25% of the suspects left out, the suspects under 0.9
ran from 1,197 to 1,859 and the wrong picks left silent from 97 to 163. The curve has
two numbers to fit, so the same nine trainings ask 1,245 to 1,282 and leave 155 to 159
(`experiments/probe_trust_calibration.py`, 2026-11-11). A curve reads the same raw
sureness as another chance than the staircase did, so the asking line is chosen again
with it (decisions.md, 2026-11-11): 0.93, where the curve asks about as much as the
staircase did at the user's 0.9 (at 0.9 it asked 322 questions fewer and left 26 more
errors silent, the trade the user refuses; at 0.95, 283 more questions for 35 fewer).
In production since 2026-11-12, with the trees below, trained on batch five's trust
data: against the staircase arbiter at 0.9 on the same pages, tuning's questions
4,011 → 3,971 and silent errors 585 → 564, validation's 518 → 546 and 170 → 166.

**The arbiter's trees are twenty trainings averaged** (`trust.Trees`, each from its own
seed). One training picks, by its seed, which suspects it stops early on, and a few
suspects more or fewer in the training data shift that: between two retrainings on
data differing in 72 suspects of 30,647, 15 more errors went silent and 36 questions
moved, which is as large as the changes a retraining is benched for. Measured by
leaving 0.25% of the suspects out (`experiments/probe_trust_variance.py`,
`probe_trust_seeds.py`; 29,173 suspects, each tuning book scored by the others' trees):
with one seed 42 suspects change their pick and 926 their place among the asked; with
five 21 and 431; ten 17 and 304; fifteen 16.5 and 247; twenty 15.5 and 221. Accuracy
is the same from five seeds on (wrong picks 481 with one, 474 to 475 after). The gain
falls as one over the root of the number, so twenty is where another five buy little;
each five cost about 2.2 s per arbiter trained, a quarter of an hour on a full
retraining and nothing in a build. Not taken: training without early stopping (926 →
708), ten bags of the suspects (467).

**Doubts are asked per line** (the user, 2026-10-16: "you ask me what the line says …
don't ask me twice"). One question per line, however many places in it are in doubt;
its options are the whole line as the text layer reads it, as each reader and each
judge has it, with each place as most models read it ("likeliest"), and as built
(`ocrdoubts.line_doubts`); the answer is the line. Asked per place before, a line with
two places got two questions, and a line where each place was right in a different
reading had no right option, so the reviewer typed it and added an error: the
"likeliest" line combines them, and "Something else" starts from any option (✎) rather
than from the text layer. A line question catches any error on its line, the whole line
being in front of the reviewer. Benched: tuning 0.29 → 0.29 [−0.01, −0.00], validation
0.51 → 0.49 [−0.03, −0.01], questions 1,106 → 1,082, no book worse.

**A washed-out page is one question, from the scan's contrast** (`faint.py`). Some
scans have pages too faint to read (Afscheid 9, 11/22/63 13, Grand Hotel Europa 9), yet
their text layer is full: short scraps that pass for words, 89% of them in the word list
on Afscheid p. 20, so neither the garbled-line rule nor a word-list share finds them
(11/22/63's normal pages go as low as 68%). The image does: between the paper and the
ink inside the layer's line boxes, every washed-out page measures under 10 grey levels
and every printed one of 18 books 48 or more (2026-10-09); the line is drawn at 30. Such
a page becomes one region of all its lines instead of one OCR doubt per scrap: `bench
tuning` better, after review 1.02 → 1.00 [−0.04, −0.01] (Afscheid 5.07 → 4.94, its
questions 1.58 → 0.55 a page), validation unchanged. No model reads these pages; a
human types them or rescans.

The OCR check leaves such a page out (no readings, suspects or fixes). On Afscheid
p. 20 Qwen read near-blank crops as fluent dialogue ("‘Ik heb het niet gedaan,’ zei
hij." five times), clef picked it, the word list knew every word, and the arbiter
applied it: about 170 invented lines over four pages. Its scraps were also the least
sure suspects, so they took 55 of Afscheid's 62 questions out of sight; the budget
now counts only pages the check reads. The text isn't in the PDF to recover: Internet
Archive's mask layer holds traced blobs, not letters, and its background only smears.

**Where the body starts and ends stays in book.toml.** Asked the page-type question
on the four pages outside each end of the body and three inside (252 pages of 18
books), imajev-4b put 227 on the right side and clef-flash 231 (2026-10-09), and both
missed the same kind of page: a preface or foreword inside the range, a blank or title
page at its first page, an afterword just past it. Those are as much the range's
convention as the models' errors, and one wrong end cuts or pads a book, so a model
would need a human to confirm both ends anyway.

## Crops that stop at the line above's descenders

The scans' hidden text layer sets its words in a placeholder font with no descent, so
every line's box ends on the baseline and the g, j, p and y hang below it. In a book set
tight, the judges' crop (the box and `CROP_PAD` around it) and the render judge's window
(0.3 of a line beyond it) then hold the line above's descenders: Andere levens' "die"
was read and judged "dië", the bottoms of the letters above sitting over its e; "rolden"
went to "rollen", and the render judge preferred "‘loen" to the "Toen" the page prints,
the T's crossbar at its window's edge. With `crop_descent` (`ROBO_CROP_DESCENT`) both
stop at the line above's descent (`readers.own_span`), measured per book on the scan
(`scanstyle.measure_descent`: 0.26–0.30 of a line on seven books) or settled in
book.toml's `descent`. A crop the neighbours cut short is keyed apart, so only those
places are asked again. The readers' crops already stop at a neighbour's box, but not at
its descent; moving them would read most lines of every book again.

## Crops that grow to the ink the layer cut off

Where a scan's own OCR missed a line's first or last letters at the page's edge, its line
box starts or ends short of the print ("d them" for "hind them" on the Bantam scan's p.
15), and every crop made from it hides those letters from the readers and the judges:
the build read "beind". `readers.grown_to_ink` grows each box sideways along the middle
of its line's height, across gaps up to half a line's height, to the ink it cuts through;
only ink more than 0.9 of a line past the box counts (the crop reaches that far already,
and moving every box a pixel would re-key every cached reading). A box with another piece
of its printed line beside it doesn't grow across it, and two boxes tangled across each
other grow on neither side: growing them read a line twice (Vanille's PDF 63). It grows
316 of 5,301 boxes on the Bantam scan, 4 of 3,692 on Harper Perennial, none on most clean
scans. Benched (decisions.md, 2026-11-25): the first-look set fixed 152 wrong words (115
silent) and made 79 (43 silent), nearly all on the Bantam scan where the layer also lost
a page's last lines and the lost-line reader (`missing`) meets the grown boxes
(checklist); tuning fixed 24 (closing quotes after an ellipsis at a line's end, "afwa" →
"afwachten tot") and made 2, none silent; validation no change.

## Render and compare

**A judge that knows no language** (`rendercheck.py`, the user's idea, 2026-11-11; the
judge `render` in `ROBO_ALARM_MODEL`). The vision judges read a crop
and the text judge a sentence; all four lean on what a word should be, so they share
misses where the print is unusual: a speck read as a mark, small capitals, an accent, a
stop against a comma. This judge draws each version of a suspect in the book's
typeface, at the book's size, lays it over the scan's ink and votes for the better fit.
Its confidence is the probability that the pick is the print, a logistic model of how
well the best version fits and its margin over the next (`sureness`,
`experiments/render_confidence.py`): leaving each book out in turn the margin alone
tells right picks from wrong at AUC 0.73, the fit alone 0.69, both 0.80, and a pick
held 95% sure or more is the print 97.6% of the time, one under 60% sure 54%. So a
typeface that suits a book poorly lowers every vote's weight by itself. The typeface is found from the
scan: words of the text layer cut out along their ink, drawn in every font of a library
(`ROBO_FONTS`, licensed files out of git) and ranked by fit. Word shapes tie between
faces that draw a suspect very differently, so the best five text cuts are ranked again
by the judge's own fit: 150 plain words of the layer, each cut as a suspect is and drawn
at the book's size. book.toml's `typeface`, which `init` drafts from the match, overrules
it. A version is drawn the ways a book may set it: as the font spaces it, with a stop or
comma and a closing quote set tight in either order, a closing quote kerned over an ellipsis, with an ellipsis's dots apart, with a run of
capitals as small capitals, with an ordinal's ending as a superscript ("14ᵉ"), and with digits in
the font's old-style figures where it has them at code points of their own (Adobe's do).
Where the versions differ in letters beyond case and in no mark (`italic_tells`), each is
also drawn in the face's italic and its better fit counts: italic "J" read as "7" or "F",
"h" as "b" (tuning 11 fixed, 1 made; validation 1 and 1; no silent error, 2026-11-22).
Drawn in italic everywhere, a stop or quote after an italic word fitted the upright print
as well (8 errors made in De tuin); weighed on case-only differences, it turned Au pair's
italic misprint "lllustrated" into a silent "illustrated".
Without a font folder the build says so and goes on without this judge's vote.

How a place's ink is cut decides more than the drawing does. The strip runs from the
blank before the layer's words there to the blank after them, so a mark the layer
missed beside a word is in it. It runs on through ink no bigger than a dot: one book
sets an ellipsis's dots as far apart as its narrow word spaces, and cut after the
first dot a single stop fitted better than the ellipsis (Het geluid van bananen, 79%
of its places before, 93% after). On a line set too tight for such a blank it ends at
the widest blank before the layer's next word (De tuin 78 → 93%). Where there is no
ink to compare the judge answers "neither", which is no vote: an empty answer read as
a vote for the layer's version. An image-only scan's words are its first reading's.

Its failure: a typeface the library lacks or matches poorly (the fit is the print on
72–97% of a book's labelled places, lowest where the match is weak), and a place the
text layer has no words for, where it has no vote. An old-style zero is an "o" to it
("’70" against "’7o"). The arbiter weighs it like any judge.

The choice among near-ties (`experiments/probe_face_by_places.py`,
`probe_face_by_words.py`, 2026-11-12, up to 400 labelled places a book, 23 books): the
face the word shapes rank first is the print on 90.0% of a book's places on average
(Metro 2033 67%, its three leaders tied at 0.722–0.725); the best of the five on 91.7%;
the one the judge's fit on plain words chooses on 91.1% (Metro 87%, no book more than
half a point down). Choosing by agreement with the model judges where they are of one
mind reaches the 91.7%, but needs their votes first, which `init` doesn't have. The
five faces voting together: 90.5–91.3%, no better than one well chosen. Old-style
figures and the superscript ending, on the 478 labelled places with a digit in a version:
20 fixed, 4 made (the zero).

The measurement (`experiments/probe_render_compare.py`, 2026-11-12, no models): the
print on 87% of 26,309 labelled places over 23 books (punctuation 83%, letters,
accents, spaces and case 89–92%), and on most of what each judge misses (of clef's
misses 1,820 of 2,102, of d3's 976 of 1,177; where every judge is wrong, 89 of 120).
As one more vote in the trust data, each book scored by an arbiter trained without
it, the trees' silent errors fall at every budget: 26 → 19 at the fixed rule's
questions, 480 / 189 / 103 / 31 → 438 / 153 / 83 / 25 at 0 / 0.25 / 0.5 / 1 question
a page. The extra drawings don't favour the version that has them (a closing quote:
right on 82% where the print has more, 89% where it has fewer). Those numbers are the
first version's, before the cut was mended.

On the bench (2026-11-13, against production's arbiter, which has no such vote):
tuning BETTER, after review 0.24 → 0.22 a page [-0.03, -0.01], questions
3,971 → 3,454, wrong words left silent 713 → 678; validation no clear change in
words (0.41 → 0.42 [-0.02, +0.03], questions 546 → 486, silent 272 → 283) and worse
by the rule on italic errors 195 → 197. The same on tuning with a second pair of
arbiters, validation then no change. On by default since 2026-11-13 at the user's word,
with its weak spots (punctuation, books whose typeface the library lacks) still being
worked on.


A stop and a closing quote are tucked together by 0.12 em in either order ("Rijn’." and
"Rijn.’" alike, `TUCK`); only after an ellipsis is the quote kerned further. Kerned 0.22
or 0.32 em, ".’" drew its quote before the stop, the other order's shape: on Pieter Daens'
308 places where Qwen 4 offered ".’" the fit picked the print's "’." at 15, and with the
tuck at 303 (`experiments/probe_render_quote_kern.py`, 2026-12-10). On the tuning books'
own words ending in the two marks, labelled by the golden text (2,913 places): 2,888
right → 2,898 (fixed 22, made 12; ".’" 2,689 → 2,679, "’." 199 → 219). Its cost: a
comma tucked under the quote can pass for ",’" (2 of 1,020). Benched on tuning, then
validation if tuning gains.

The blanks that end a place's strip are sought between its line's own top and baseline:
on a tightly set page the line above's descenders and the line below's ascenders reached
into the strip and bridged them, and the cut ended where it shouldn't (Au pair's "tegen..."
cut after its first dot). An ellipsis is also drawn as stops at their own spacing: a
face's "…" sets its dots wider than many books print them. On the trust data's 401
places a stop or two against an ellipsis: right at 285, 296 with the cut mended, 396 with
both (2026-12-10). Over four tuning books' 7,175 labelled places the mended cut alone
fixed 85 and made 31 (Metro 2033, a control: 55 and 29, spaces and quotes).

A capital no letter touches ("T-shirt", "zag T.") is drawn as a small capital too, as a
run of capitals is (`rendercheck._SMALL`), never one opening a word; the best fit
decides (the user's counter-idea, 2026-11-14: Andere levens' small-capital "T-shirt").
## Accents every reader drops (off)

A Dutch book sets stress with an acute ("zíjn", "één"), and the layer and the readers often
read the word plain alike, so no difference raises a suspect: 105 of the tuning bench's 604
silent errors (2026-11-15) were a dropped mark, 36 where no reading differed at all.
`accentmarks.py` draws each undisputed word with the acute an emphasis would set on each
vowel group and scores the scan on that mark alone (`rendercheck.mark_fit`: both versions
drawn, laid over the strip by the ink they share, the scan's cosine with the mark's shape
in the zone around it). At 0.79 or more the marked word is offered as a second version,
and the judges and the arbiter settle it like any suspect.

Why the mark alone: the whole word's fit finds 5 of 46 dropped marks at one false alarm
in a thousand, the mark's cosine 27; all 30 of the roman marks the build really dropped
score 0.79 or more (the others: italics drawn in the roman, Artemis' "ğ"), and so do
0.24% of plain words, most an i whose dot sits where an acute would
(`experiments/probe_missed_accents.py`). Why it decides nothing: as an overrule of the
arbiter it wrongs 49 right picks to right 22; as arbiter columns it gains little
(`probe_accent_fit_arbiter.py`, `probe_accent_columns.py`). On six pages of Vals alarm it
offers the six known dropped marks and eleven more, 2.8 a page, at 29 ms a word
(`probe_accent_doubts.py`). On by default since 2026-11-19 (`ROBO_ACCENT_DOUBTS`, the
user's call), under the arbiter of its own below.

An arbiter trained with the offers pays for them elsewhere: retrained on the rebuilt
trust data it makes 16 punctuation swaps on tuning that production's does not
(2026-11-16). So the offers have an arbiter of their own (`ROBO_OFFER_TRUST_MODEL`,
`trust.offered`, `trust.merge_offers`, on since 2026-11-19): it decides only the suspects that hold an
accent offer, and production's arbiter decides the rest as before. Benched that way, 15
of tuning's 74 silent stress accents become questions for 37 more questions, no accent
is made silent and no other word changes; validation asks 5 more for none of its 8
(2026-11-17). Its failure: an offer arbiter is trained on few right offers (18 in the
accent run's data), so it asks rather than fixes.

## Extra readers as offers (off)

A reader too weak to vote can still read what the readers in use all miss. On the short
test for silent errors (`experiments/silent_screen.py`, 97 of the tuning bench's) the
reader in use reads 10 as the print has them; olmOCR-2 reads 7 more and PaddleOCR-VL 1.6
ten more, 16 between them, though each was set aside in October on its own score.
`ROBO_EXTRA_READERS` names such readers: each reads every checked line with the book's
prompt, and where its reading differs from the agreed text the difference is a suspect
like any other. The arbiter has no column for the reader, so its version stands or
falls by the judges' votes: an offer, as the accent and nested-quote offers are. Off
until its short test in the build (`experiments/probe_extra_reader.py`: the pages
holding those errors, built without and with) and a bench.

Qwen 4 (the uncensored 35B-A3B GGUF) is on ahead of its bench, on the user's word
(2026-12-08: "let's optimistically put qwen 4 to work"). On the short test it reads 28
of the 97 as printed over two prompts, 13 that neither reader in use reads with any
prompt and 6 no reader screened before did (small capitals, a quotation opening inside
another, a dotless ı); as a third voter beside qwen3.8 and glm-ocr it mends 11 lines of
reader set v3 and breaks 2. Its failure: on lines the layer reads right it misreads 14
of 320 (qwen3.8 1), real-word swaps among them, which only the judges stand between
and the book. The bench of tuning with it against the fresh baseline decides whether
it stays.

Off again in builds (the user, 2026-12-09), kept for its bench: on Pieter Daens it raised
the reading questions 252 → 631. At 314 places it moved a stop inside a closing quote the
print sets before it ("Rijn’." read "Rijn.’"), and its version split the judges where the
arbiter used to mend the line alone. The arbiter weighs each judge as trained, without
an offer that is wrong the same way throughout a book; an arbiter trained with the
reader's own readings is what could bring it back.

## The outer mark of a nested quotation (off)

A print opens a quotation inside a quotation on two marks (‘“Lucy … kind,”’), and the
layer and every reader often read the three ticks as a double mark, so no difference
raises a suspect: 21 of the tuning bench's 460 silent errors (Goede dochter 17, De tuin
4; 2026-11-15). `quotemarks.py` measures the raised ink at a word's edge on the scan, its
width against the line's height, and offers the nested version where an edge the build
sets double is 1.4 times as wide as the book's own double marks (surveyed on the edges
the layer and every reading set double); the judges and the arbiter settle the offer like
any suspect. Which side the single mark goes follows the mark the book sets its
quotations in.

Why within one book: trees trained across books on pictures of the marks were worse than
the text layer and found 2 of 85 nested marks (a mark's picture doesn't carry between
typefaces), and the render judge's fit on the one mark more offered a third of the plain
double marks, the drawing lacking the gap prints set between nested marks. Against its
own book's double marks the width finds 54 of the 74 nested marks the layer lacks and
offers 131 of 5,852 plain double ones, most in Dolittle (69) and De tuin (50), whose
marks touch (`experiments/probe_nested_span.py`). Why the line's height and not the
word's ink: a word without ascenders made every mark look wide (Artemis 63 false offers,
then 2). Off (`ROBO_NESTED_QUOTES`) until the judges are measured on its offers and an
arbiter trained with them is benched.

## A speck read as punctuation (off)

Dirt on the paper beside a word reads as a comma, a dot over a comma as ";", over a
stop as ":", and the layer and every reader read it alike, so no difference raises it:
most of the tuning bench's 52 silent punctuation swaps, in two speckled scans
(decisions.md, 2026-11-16). `speckmarks.py` measures each comma, semicolon and colon a
token ends on against the book's own usual picture of that mark and, where they are
apart, offers the token without the speck's part as one more version for the judges and
the arbiter. Why the book's own marks and not the typeface: the drawn mark's fit
(`rendercheck.mark_fit`) has no level that holds between books (under 0.5 at 153 of
Dolittle's 192 printed semicolons, none of Glazuur's 23), and the whole word's fit
barely moves for a dot. Why the mark's own ink only: with the letter before it in the
picture every "f," and "r," looked odd, and with the strip's full height the line
above's descenders did (Glazuur 340 offers, then 38). Its failure: a speck touching the
word, or one that makes a well-formed mark, is passed over. A book's second form of a
mark (half of De tuin van de avondnevel's semicolons) looked odd against one usual
picture, so a mark must also be unlike all but three of the book's others: 4,037 offers
over the tuning books became 461, with 16 of the bench's named specks among them. A
fleck between two words reads as an apostrophe ("je'vader"); there the word list says
it: two known words joined into no word, in a form the book has fewer than three times
("ma'am" 45 times is its spelling), 77 offers over the tuning books. On by default since 2026-11-19
(`ROBO_SPECK_DOUBTS`), decided with the accent offers by their own arbiter: together, 19
of tuning's silent errors became questions for 38 more (2026-11-18), a count taken with
that arbiter judging tuning books it was trained on; the bench scored again with each
book held out says what holds (decisions.md 2026-11-19).

## A judge of marks alone (off)

Where a suspect's versions are the same letters and differ only by a mark ("zijn" against
"zíjn": 553 places in the trust data), the render judge's whole-word fit is right at
92.4%, the vision judges at 71–83%. `rendercheck.MarkJudge` (`render-mark` in
`ROBO_ALARM_MODEL`) scores those places by the mark instead (`mark_differ`: the scan's
cosine with the marked drawing less its cosine with the plain one, where the two
drawings differ either way) and has no vote anywhere else. Alone it is no better (92.2%),
but it errs elsewhere: both are wrong at 18 places, and a majority of the render judge,
autotrust-jev 35B and this one is right at 516 where clef in its place gives 477
(`experiments/probe_accent_differ_judge.py`, 2026-11-15). Why a judge and not the accent
offers' measure: at finding marks no reading has it loses to the mark's own fit on the
bench books (5 of 46 against 30 at one false offer in 400), its level differing from book
to book; between two given versions its sign decides. Off until an arbiter trained with
its vote is benched.

## Context judge

**A thinking model that settles questions from the text around them** (`contextjudge.py`,
`ROBO_CONTEXT_MODEL`, off until measured). The judges in use see a line's crop (clef) or
its sentence (winnow); many questions the reviewer answered were settled by the
paragraph or the book: Ex-minnaar asked "we"/"wc" 13 times and small capitals read as
"BMw" about 16, where one version is ungrammatical or the book never writes it
(the user, 2026-10-17: "if it cuts down on questions being asked in human review, i'm
for it"). It only settles questions the arbiter would ask, so it can cut questions and
cannot add silent errors to suspects the arbiter decides; its failure is settling a
question wrongly, which costs a wrong word where the question cost about a seventh of
one (the reviewer's slips and time).

The probe (`experiments/probe_context_judge.py`, 2026-10-17, qwen3.8 hosted on DeepInfra
bf16, thinking capped at 1,500 tokens) on 336 suspects the held-out arbiter would ask:
alone it is right on 86% of the golden books' (the arbiter's likeliest 68%) and 76% of
Ex-minnaar's answers (79%), but it overturns one in five of the suspects the arbiter
settles rightly, so it never overrules. Where it picks the arbiter's likeliest version,
220 of the 336 (65%), that version is wrong 17 times (8%), under a question's price:
those are settled, the rest asked. Each version's count in the book, first in the
prompt, made it worse (74% and 64%): "we" 241 times against "wc" 9 outweighed the
sentence. It can't see the scan, so quote marks and accents gain least, and it reads
for sense, so a misprint (the printer's "zeI") is where it errs by design.

**Its agreement is information; the arbiter's sureness says when to take it** (2026-10-19,
the same 336 hosted answers and the local 100, no new model calls). Where the arbiter is
unsure (likeliest under 0.6) it is right on 54% (23 of 38 locally; 45 of 84 hosted); when
the judge agrees, on 86% (18 of 21; 33 of 39); when it disagrees, on 29% (5 of 17; 12 of
45). The wrong settles sit where the arbiter is least sure: hosted, judge agreeing, 6 of 39
below 0.6, 6 of 54 from 0.6 to 0.7, 5 of 127 from 0.7 up (4%, against 8% for every
agreement). So `ROBO_CONTEXT_MIN` (`Settings.context_min`, default 0: every agreement
settles) leaves a suspect asked, unread by the judge, where the arbiter's likeliest is
under that sureness. A threshold is a setting the bench can choose, not a hand-written
rule on text; the sets' benches say whether the questions it keeps cut still pay for the
errors it avoids.

## Page readers

**Two more readers that see the whole page** (`pagereader.py`, `ROBO_PAGE_READERS`,
off until the arbiter is trained with them). glm-ocr and qwen3.8 each read a body page
whole, at 1.6 million pixels. Where both read a place right that the build got wrong,
they point at 60 errors over the tuning books that no question asks, about a quarter of
what is left after review; where they agree against a right build, 68 places
(decisions.md, 2026-10-14). Alone each is wrong far more often than right (glm-ocr four
false places a catch), so neither raises a question by itself: each reading is split
back into the layer's lines and joins the line readers, and the arbiter learns per kind
of error how far to believe it.

The split aligns the reading's words to the layer's page-wide on their letters, then
gives each line the words that align to it. A word the layer breaks over a line end is
cut where the layer cuts it, its hyphen kept, and a word is cut after a dash that runs
into the next one, so a dash one side lost costs one word, not two lines' worth. A run
of more than two words the layer lacks (a running head, a caption, invented text) is
dropped; a page whose reading matches fewer than half the layer's words reads no line
(glm-ocr invents text on near-empty pages).

**What it can't carry.** A line reading only says what a line's words are. A compound
hyphen at a line end ("night-" + "vision") splits back to what the layer has, and a
kept page number has no words to vote with. Of the 40 errors the probe lists, about 9
sit within a line; the rest (line-end hyphens, page numbers, words glued across a join)
need the page reading as evidence in the hyphen and line-role decisions instead.

## Book-wide style

Dash kind and spacing, the ellipsis, and the quote style, are a property of the book,
not of a line: asked line by line they came out mixed. Dashes are measured on the scan;
quote style comes from the layer's own marks. All of it is measured on the whole body,
even when a slice is built: a slice is short of evidence (Dolittle's 23–88 has too few
dashes to measure, Vals alarm's 11–60 none, Goede dochter's 9–64 twelve, which read
thin where sixty read word-spaced), and a style that differs from the whole book's
gives the read model another prompt, so the slice and the book were read twice.

The ellipsis is read in the layer: the glyph, three dots or spaced dots, and whether a
space comes before it. The five English trade books print `word . . .` with a space
before; the Dutch ones `word...` or `word…`. Layers merge spaced dots and drop that
space on a third to half of their reads, but hardly ever invent gaps (Dutch books: at
most 1% of runs read spaced), so a book is spaced when a quarter of its runs read so,
and the space before is voted on by the runs that kept their gaps. This reads every
golden book's space as its reference has it, Crime aside, whose transcription drops
the space its print sets (fixed in derive, `ellipsis_space`). Without it, reflow's
tidying squashed every spaced ellipsis, and the bench counted each as a wrong word:
Metro 4.63 → 0.43 wrong words a page after review, the set 1.53 → 1.00. Models that read or judge
typography are told the style; this halved Qwen's wrong quote proposals on Reis.

A layer can drop every gap, though: The Stranger's Child prints `Ka . . .’`, its layer
reads `Ka...` throughout, and the vote set it tight with no space (4.57 wrong words a page
after review, 370 of its 389 silent errors). So the gaps are measured on the scan too
(`scanstyle.measure_ellipses`): three dots are short runs of ink near the baseline, and
the blank before the first and between them is weighed against the line's word gaps. On
every golden scan the two kinds part widely: before the first dot at most 0.62 of the
word gap where no space is printed, at least 0.86 where one is; dots 0.28–0.63 letters
apart when tight, 0.91–1.21 when spaced. The scan sets the gaps; the layer still chooses
between the glyph and three tight dots, which look alike on paper. Of the 26 golden
books only The Stranger's Child changed.

Two places keep their own spacing against the book's style (2026-11-12). After a
closing quote an ellipsis stands on its own, between two quotations ("ver zijn.’ ...
‘Nee"), and a tightly set book spaces it still: the layer's space stays there (10 of
the 25 such ellipses in the references are spaced, and the layers show a space only in
the two books that print one). And a dash, which takes no space before a closing
quote, takes the book's before an apostrophe that opens a word ("– ’s avonds",
"– ’t gebouw"): a letter right after the mark tells the two apart. Not settled: a dash
before a closing quote that a book sets closed on both sides ("Dud—’") or spaced on
both ("Granny – ’"); the scan tells them apart where the layer can't
(`experiments/probe_dash_before_quote.py`, decisions.md 2026-11-12), and the styling
doesn't look at the scan yet.

A word's full stop and an ellipsis are four evenly spaced dots in a book that spaces its
dots: Dolittle, Artemis and Metro print "in. . . .", where the layer reads "in. ...",
"in. .. ." or "in. …" (`typography._spaced_stops`, 2026-11-19); the scorer folds the
print's form to the references' "in....". A tightly set book keeps the layer's dots, no
scan showing them otherwise. Tuning: 20 wrong words fixed, 10 of them silent, none made
but on a Metro line already wrong. A word's stop and dots read spaced in the layer count
as votes for spaced dots: Dolittle sets nearly every ellipsis after a stop, so without
them its style was unknown and its ellipses went unstyled (14 more words fixed, 10
silent, 2026-11-19).

Straight quotes and apostrophes are the layer's, never the print's: a printed book sets
curly ones. `quotes.curl` curls what is left of them after the answers, by place: opening
after a space, bracket, dash or opening mark, closing elsewhere, `’` inside a word and
where it elides letters (`’s`, `’t`, `’n`, `’em`, `’tis`, `’60s`), a double quote opening
as the book's own (“ or „, by majority). An opening mark is followed by its word, so a
mark after a dash with nothing after it closes the speech the dash broke off (Goede
dochter's `minderjarige –’`). A mark right after a digit (a foot, an inch) or spaced on
both sides says neither way and stays. The layer's opening `‘` before a word Dutch clips
to an apostrophe (`’s`, `’t`, `’n`, Flemish `’m`, `’k`, `’ns`; lower case, no mark after
it, so a quoted letter `‘m’` stays) is the print's apostrophe too: the quote check takes
it for none, and curling sets it `’`. In a single-quoted book the layer's straight `"` opening a speech is the
print's `‘`, mended before curling as a misread `“` is (De kus in de nacht's 16
paragraphs; on the benches 5 quote marks fixed, none made, decisions.md 2026-11-19). Before this, De kus in de nacht asked about 240 of
its 373 unpaired quote marks for nothing ("ik ken ‘m", "kom ‘ns": 252 marks; the golden
books hold 15, decisions.md 2026-11-16). Every golden book had some: Metro 124 in
its slice, Dolittle's layer straight throughout (541 words); the bench saw none of it
until it counted typography apart (2026-10-13), since `normalise` folds quote marks.
Headings are curled too, their parts with their text: the EPUB set Reis's "De gyula's
beraadslagen" and Dolittle's "THE MONKEYS' COUNCIL" with the layer's straight mark, which
neither the bench (it folds quotes in headings too) nor the typography count saw
(2026-11-14).

## Quote questions

A paragraph whose quotes don't pair up is flagged where the mark is missing, and
the question offers Qwen's reading of the line, keeping only its quote marks and
the punctuation beside them on the OCR-checked letters: its letters slip too often
to take (`krimpachtig`, a Cyrillic word), its quote marks rarely do (Reis right on
51 lines where the line is wrong, wrong on none where it is right).

**A quote question offers up to three readings beside the layer's** (`quotes.readings`):
the line as the OCR check left it, its letters fixed and the print's marks kept, which may
be wrong in print too (Goede dochter p. 36 sets `Charlie.’ Waarom`, and so does the
publisher's EPUB); the line with the read model's quote marks and the punctuation beside
them, never its dashes or letters (Qwen read `directeursk-’` for `—’`); and, for a
quotation inside dialogue (`‘“…”’`), the two readings' marks combined, a doubled `““`
read as `‘“` in a single-quoted book. In the slip review the quote questions offered a
right reading on 0 of 4; with these, 3 of 4 (2026-10-09).

**Speech closed on a letter at a paragraph's end is asked too.** De tuin kerns a
paragraph's last full stop under the closing quote (`Frederik.’`), and the layer and the
vision judge both miss it there. Of about 33,000 quote-ending paragraphs in the golden
references 6 end on a letter, half of them a quoted term (`het ‘invoelend’`); in the
tuning books' output 17 did, about 15 of them a lost stop. A quoted term or title, three
words or fewer opening inside a sentence (`quotes.TERM_WORDS`), isn't asked. Bench
(2026-10-11): tuning **better** 0.37 → 0.37 (De tuin 0.46 → 0.41 for 0.08 more
questions a page), validation unchanged.

**A quote left open at a paragraph's end is asked whatever follows.** A quotation that
runs on into a paragraph opening with a quote looks exactly like a closing quote the
layer lost before speech that follows; the golden references run a quote over in 56 of
~58,000 paragraphs, and De tuin alone loses about 40 closing quotes there. Bench
(2026-10-11): tuning 0.37 → 0.36 [−0.02, −0.00] (De tuin's silent 0.24 → 0.16 for 0.35
more questions a page), validation 0.75 → 0.75, no book worse.

**An open mark right after a word is asked where it stands.** "Open at end" points the
question at the paragraph's last lines, which is where speech loses its closing mark; a
speck read as an opening mark mid-sentence ("zich ‘schrap zette") can sit many lines
above, out of view. A mark left open right after a word is asked at the mark instead.
Bench (2026-10-11): tuning **better** 0.33 → 0.32 [−0.03, −0.00] for no more questions
(Afscheid 0.58 → 0.45), validation no change.

**The quote check as a reader of the OCR check** (`quotes.duel_readings`,
`ROBO_QUOTE_READER=1`, off until benched; the user, 2026-11-10: a question is asked to
settle who is right, after everyone's opinion has "duked it out"). A quote question shows
the layer and the read model only, and no judge or arbiter has weighed it. With the
setting on, the layer's paragraphs are reflowed before the OCR check (no models), and
what each unpaired mark says its line prints becomes a reading of that line: a quote
open at the end, the last line closed in the open mark; speech closed on a letter, a stop
before the mark; a closing mark with nothing open, the line without it (reader `quotes`)
and the paragraph's first line opened (reader `quotes-open`). Where another reading of
the last line already ends it paired ("alles.’" for the layer's "alles?"), the quote
check's line ends as that reading does: its own version ("alles?’", the layer's misread
with the mark) is a fourth choice that splits the judges, and on De tuin it turned eleven
right fixes into questions. The judges vote on the crop,
the arbiter fixes, keeps or asks, and the card shows the reading as "quote check" beside
the others. A paragraph whose problems all went this way gets no quote question of its
own; an opening mark inside an open quotation ("no closing") names no line to read
otherwise and is still asked by the quote check. The arbiter doesn't weigh these two
readers' support until its trust data holds them and it is retrained: until then it sees
them through the judges' votes. On the three English books of the user's as built, 72 of
79 unpaired marks are of the three kinds read this way. Benched 2026-11-11: tuning WORSE,
75 error places asked without it go silent with it, because a paragraph whose marks
all became readings loses its quote question whatever the arbiter then decides
(decisions.md); it stays off until a paragraph left unpaired is still asked.


A quote card shows every reader's reading of its lines beside the read model's marks
(`quotes.READER_KINDS`: glm-ocr, tesseract, Qwen, as the OCR check read them), equal ones
as one with their votes, as an OCR doubt's card does (the user, Nervous System PDF 120:
"where are the other model's readings?", 2026-11-14).
## Missing lines

A layout region with no text-layer line in it is read by glm-ocr only when it is about
one line tall (1.8× the book's line height): taller ones are pictures or blocks the
figures stage owns. Above a sunk page's text, where a chapter opens, regions up to five
lines tall are read too: Artemis draws each chapter number in a circle about four lines
high, which DocLayout-YOLO marks and glm-ocr reads right ("1", "2", "3"). Headings 0/3 →
3/3, no other book changed (bench, 2026-10-09). On a page the layer holds nothing of, a
title in display type may be taller still (Pieter Daens' "Onze doden" under "BOEK VIJF",
19 pt, p. 527): regions up to five lines tall are read there too.

Where the spotter boxed nothing on a sunk opening, its usual box there is read: the
place where it boxes something above the text on three sunk openings or more, against
each page's text column, set on the openings it marked nothing at
(`missing.openings`). Het schaduwhuis lost chapters 1 and 4 whole so (PDF 11, 37: no
number in the layer, no box, though six other openings had one). Only where the place
holds ink, fitted to it: dark pixels at least 2% of the box (a blank opening reads 0.0,
the narrowest figure, "1", 0.05) in a run of inked rows at least 0.4 of its height, which
a speck doesn't reach. Over the 39 built books (Een Russische roman, on hold, left out)
it places eleven boxes in six, by eye all chapter numbers. Six the build had lost (Het
schaduwhuis 1 and 4, The Stranger's Child "1" twice, Vuurspel "3" and "7"); five a text
region's strip above its first line had read already (Het geluid van bananen "I" and
"9", Het laatste bevel "3" and "4", Hoe wij verdwijnen "5"), and the box stands in for
the strip, read once. The height test turned away the one speck (Doodskleed PDF 18). The boxes go to the missing-lines stage only; the sorter sees what the spotter saw.
Above a sunk page's text, a layer line of three characters or fewer that reads as no
number is the drawing misread, not a line (`_junk`): Artemis' circled 8, 12 and 16 read
"ae", "/", "a", and the spotter's boxes around them were left to those lines. Over all
books about 90 boxes are read so that weren't; a sample of twelve by eye held eleven
chapter numbers or labels ("EEN", "VIJF", "IV", "13", "41") and a scene break, which reads
with no letter and is dropped (2026-11-05). Where glm-ocr answers with talk instead of a reading
(`missing.talk`), the read model reads the box, and its reading is taken only where it
reads as a number: on Artemis' circled 11 it reads "11" where glm-ocr says "```markdown";
on Doodskleed's corner specks it invents sentences (17 of 35, "‘Ik heb het niet gedaan,’
zei hij." five times), which a whole-reading fallback would have made lines.

A line of nothing but dots between two lines of a text block (a silent reply, "‘...’") is
often lost by both: the layer drops it or reads it as junk ("€"), and the spotter boxes the
block around it. So a slot 1.6 to 2.5 line pitches tall between two layer lines (a line
with no letter or digit counted as none), across the page's text column, is read by
glm-ocr where it holds ink: at least 20 pixels darker than the strip's paper by 60 levels
(its median, as Verminkt prints its dots grey and Het geluid van bananen is on grey paper)
over rows spanning half a line height (`missing.slots`). Only a reading of dots is taken
from a slot: the others lie above footnote rules, page numbers, or among a picture page's
junk. Over the 5,466 pages of both sets 81 slots hold ink
(`experiments/probe_ink_slots.py`, 2026-11-05), on the pages of most lines of dots the
benches lost: Verminkt 9 of 9, Het geluid van bananen 4 of 6, Vanille 5 of 9. glm-ocr
reads both books' "‘...’" as bare dots, "...", leaving out the quote marks. The slot is narrowed to its
ink, a line height either side, so the line's measures and indent are its own; even so the
line-role trees, which have seen a line with no letter only as a speck, call each one an
artifact (0.999 on Het geluid van bananen's four). A line read from a slot is body by what
a slot is, so it keeps that role past the trees (`missing.slot_lines`): read but dropped,
the first bench was no change on both sets (2026-11-06). Kept as glm-ocr reads it, bare
dots ran into the paragraph above ("hoor.’..."), so a slot read as bare dots takes the
quote marks its ink shows (`missing.quoted`): ink in the top half of its rows, left or
right of the dots' middle and within the dots' own width of them, in the book's quote
style. Rows, not columns, part marks from dots: Het geluid van bananen sets each mark
right over an end dot. The width test leaves out a descender of the line above reaching
into the slot (Verminkt PDF 248, bare dots in print); every quoted silent reply on both
books' bench pages shows both marks so.

A slot can hold a whole line of text the layer lost, too (Glazuur PDF 47, "‘Rustig? Je wilt
dat ik rustig doe terwijl jij me gewoon laa-", between "…blik aan." and "ten?’"). glm-ocr
reads such a line right; a picture page's slots read as fragments ("ge beg", "MERRY GOOD
MORNING" on a Dolittle plate). What parts them is length, measured two ways, both from
0.8 (`SLOT_FILL`, `_fills`): against the characters the page's lines hold across the slot
(a lost line 0.95–1.13, a fragment 0.26 or less), and against the page's median line (a
slot is narrowed to its ink, so the first alone took the read model's "19" from a narrow
slot in Vanille's margin; a picture page's lines are as short as its fragments, so the
second alone took "MERRY GOOD MORNING"). On the benches of 2026-11-06, ten such slots,
all lines the build lost (eight asked as questions, two not); the test takes nine
(Dolittle's "up; and all the others", a paragraph's short last line, stays a question).

A whole paragraph can be lost too. Dolittle's PDF 97 kept one layer line, its chapter
label; the spotter boxed four blocks of text (beside a drawn initial, and below), each
several lines tall, too tall for a line candidate, so the page lost about 105 words, 81
of them silent, and its title "THE MONKEYS' COUNCIL" then measured as wide as the page's
few short lines and was run into the text. Such a block, with no layer line in it, is cut
into its lines by the ink's rows (`missing.blocks`; a band under 0.4 of a line's height,
an accent or a descender, joins its neighbour) and each line read like any lost one. Not
where a larger region around it holds a layer line: De stilte van de hel's PDF 94 is junk
the spotter boxed whole and in parts, and cut there the lines were clipped at the nested
boxes' edges and two ran together (14 wrong words made, 8 silent, on its first form).
Over the thirty books these two pages are the only ones with such blocks. Tuning 105
wrong words fixed (81 silent), 1 made (the drawn initial's "HEE-CHEE"), heading errors
23 → 22; validation no change (2026-11-06).

Doodskleed's sentence headings ("... en de man die er naast zat, keek hem aan.") came the
same way: a speck in a page's top corner read "境", kept as the page's first line, then
read by a page reader as a whole sentence the arbiter took. On a speck glm-ocr may answer with talk rather than a reading: "```markdown", or a letter
of another script ("境"). 24 of the 541 readings cached over all books were such (Doodskleed
15, where they became chapter headings; 8 other books, Pieter Daens among them), so a
reading with a code fence or a letter outside the Latin script is no line (`_printed`).
A read line overlapping a layer line down by 0.3 of its height is that line, its box set
too high by the layer (a short "‘Ja.’" read "qa”" seven points up, Hoe wij verdwijnen p.
105): it takes the layer line's place rather than standing beside it, which had read
each reply twice, the crop at the wrong height making a "‘I.’" and running two
paragraphs together. One or two such places in Hoe wij verdwijnen, Goede dochter, Vals
alarm; none in Stella or Pieter Daens;
the project reads Latin scripts only, and accented letters ("Één") stay.

## A quote left open at a paragraph's end

**Closed where the read model's reading adds only that mark** (`quotes.closed_at_end`).
Pieter Daens loses the closing mark after a paragraph's last stop about a hundred
times (p. 50 prints "zingen.’", every reader gives "zingen."). On the tuning books
(`experiments/probe_quote_end.py`, 2026-11-02), 169 quotes were open at a paragraph's
end; in 39 the reading of the last line was the same words with only a closing mark
added, and the reference sets that mark all 39 times; the other 125 close in print only
45 times, so they stay questions. Only the mark is taken, never the reading's letters,
and only one that pairs with a mark opened in the paragraph. A doubt on such a line
between readings that differ only in that mark is settled with it (`Stages.quotes_closed`).
Pieter Daens: 38 paragraphs closed, questions 338 → 309.

## Lost lines

An OCR layer sometimes loses a whole printed line, and when the spotter sees nothing there
either, `missing.py` can't read it. The layer's own boxes still show it: a line's height
of white space below a line that stops mid-word or mid-sentence (Vals alarm p. 33, after
"be-"). Such a gap becomes a question of its own, the reviewer typing the line from a
tesseract draft (`flags.lost-line`); not where a picture fills the gap, nor above a
footnote or a speck at the foot, which made most of a first version's false questions.
13 questions over 15 books caught 2 errors at first; with those left out, `bench` no
change (tuning 0.57 → 0.56, validation 0.80 → 0.77; De eerlijke vinder 1.28 → 1.14).

## Lost drawn initials

A drawn initial is a picture to the text layer, which leaves its word without a first
letter below the chapter heading ("asteel Araluen", "et wolvenschip"; Het ijzige land
opens every chapter so). When a section's first text line opens in lower case below a
heading, the line is flagged (`flags._initial_lost`) and the reviewer types it with its
letter. Lower case mid-section, or below no heading, isn't flagged. Bench (2026-10-11):
Het ijzige land 0.25 → 0.20 after review for 0.05 more questions a page, pooled no
change, no book worse. A first word set in capitals, two letters or more, is flagged the
same way: Dolittle sets a chapter's first word so after its initial and loses the letter
("HAT" for "THAT"); among the built books only Crime's "YOU" opens so with nothing lost.
Bench: Dolittle 0.44 → 0.40 for 0.08 more questions a page, pooled no change.

## Line roles

clef-flash:9b answers the doubtful lines, and rules in `roles.py` override it
where layout settles the question. The rules don't carry over to unseen books
(Villa Toscane headings 0/12). Trees over layout, type, repetition and clef's answer
(`sorter.py`, `ROBO_SORTER=1`) make 152 role errors to the rules' 406 on the tuning
books and 29 to 77 on validation, leaving one book out (five English books now, where
three made them unstable). Three things are enforced in code, being true by definition or
by every label: text repeated at the pages' edges is furniture (346 labelled lines, none
body), except a page's first line set well below where running heads stand
(`page.sunk_first_lines`), which is none: Vals alarm opens 13 chapters on "11 Later",
"12 Eerder", …, alike within the repeat count's edit budget, and all were running heads
(2026-11-05; now headings, no other line changed on the books checked, decisions.md),
and a line repeated at an edge with another repeated line further out at that edge: a page
sets one running head there (`sorter._inner_repeats`; Artemis' "Dear Kelvin," and "Dear
Jazz," under "88 ANDY WEIR", nine letters' salutations, were running heads once the book
was scored whole). Repeated means at the edge of three other pages, or of one where the
line holds the page's own printed number beside words (`page.carries_folio`), which a
heading never does: Dolittle's short chapters run their title atop two or three pages
("The Great Journey 39"), and the trees trained on the grown slices call 55 of them
headings, the rule taking back all 55 and no true heading on the 30 bench books; a number
one digit off the page's counts only where the page prints its number nowhere else (Vals
alarm's "15 Eerder" over a page printing "95"). With production's trees it changes one
line, Dolittle's "The Rarest Animal of All 89" kept as text (2026-11-19, taken); a line is kept as text, flagged, while the trees give it P(body) ≥ 0.25 (a lost
line costs ten words, a stray folio one or two); and a line the role model wasn't asked
about, away from the edges and inside a text block the layout model is sure of, stays
body: the trees dropped such full-width prose (Crime pp. 36, 42 and 98, a whole line
each), and the guard takes the tuning books' lost body lines from 72 to 57. On the new
baseline (2026-10-11), before the guard: no change by the test, tuning 0.50 → 0.48,
validation 0.74 → 0.67; Metro, De cipier, Artemis, 11/22/63 and Villa Toscane clearly
better, Thief-Taker and Crime leaning worse.

**On by default since 2026-10-13.** Two things made them hold. Their labels called a line
of bare marks (a speck, a lone quote) body, so they kept specks as text; fixed in the
aligner. And they had seen one book with pictures: two photo slices joined their training
only (De tunnels' chapter 12, Steve Jobs' photo insert), and a body line now weighs ten
times its class's share, because a body line dropped loses text silently where a speck kept
is asked about (weight 1 dropped 38 of Steve Jobs' caption lines, 10 drops 3). Warm
benches against the rules: tuning no change 0.32 → 0.32 (Goede dochter, Metro, Monterosso
better), validation no change 0.59 → 0.50 [−0.23, +0.00] (Normal People 0.20 → 0.13), no
book worse. Left: Dolittle's text set around its drawings (short lines beside a picture,
their type measured small), which the trees still drop when trained without it; a book
with text wrapped around pictures would teach it.

The trees also take two cases rules once did: a line the role model drops that goes on
with running text (a page's first line called a running head, a short last line an
artifact), and a chapter numeral the layer misreads at a page's top ("l" for 1, "UH" for
11 on Afscheid). Switched off one at a time for the trees' features, each rule cost
more errors than it saved (`experiments/probe_retire_rules.py`: both off, line-role
errors 200 → 180 on tuning and 57 → 55 on validation); the rules left in `roles.py` each
cost errors when switched off.

**A word line called a page number above a heading is its label.** De kus in de nacht
opens on "Deel een" over "Proloog", set right; the sorter called "Deel een" a page number
(at 0.06) and it was dropped. A page number holds a number; a line of words without one,
right above a chapter heading, is the heading's label and joins it (`heading-label`), as
"CHAPTER" over "I." does. Bench (2026-10-11): no change on either set.

**The read model's page roles, tried and not taken (off, `ROBO_PAGE_ROLES`).** Shown a whole
page and its numbered lines, qwen names the heading and furniture lines (`pageroles.py`, a
short answer at ~6 s a page). On 208 tuning pages with certain labels, half holding a
heading, it had 4 roles wrong of 5,967 lines where the pipeline had 22, and found all 126
headings where the pipeline found 110, 3 false (`experiments/probe_page_roles.py --short`,
2026-10-23). Its answer is three more features for the trees (asked, heading, furniture),
not a rule over them, so they learn where to trust it; trees trained with it live at their
own path (`ROBO_SORTER_MODEL`), and a build refuses trees trained on the other features.
On 2026-10-24 they cut role errors by a fifth left one book out, yet `bench tuning` made 60
wrong words for 30 fixed, most on Dolittle's picture pages, where Qwen calls text beside a
drawing furniture (docs/decisions.md).

**A referee between two sets of trees.** Trees trained on other slices call some
lines differently (299 of 198,758 tuning lines for the sets of 2026-11-14; settled right,
line-role errors would go 369 → 195). Shown the whole page with the line framed, the
judge is right on 54 of 70 such places on readable pages, the trees in use on 39, the
second set on 29 (`experiments/sorter_judge_probe.py --page --without=afscheid`). Why
the page: on a band it took headings and page numbers for running text (38 of 92). Why
one judge: d3 and autotrust-jev with it came to 50. Its failure: a washed-out page,
where it calls unreadable lines text; those pages are read apart (`faint.py`). On by
default since 2026-11-17 (`sorter_second`, the trees of 2026-11-14 kept as
`work/models/line-roles-second.pkl`): on tuning 75 wrong words fixed and 18 made (extra
text 59 to 3, missing text 16 to 4; Dolittle's picture pages 42 to 8), heading errors
24 → 18, four silent places fixed and three made; on validation 16 fixed and 6 made,
heading errors 52 → 48 (Vanille's chapter titles found where the trees alone set 'EEE').
What it costs: the judge asked about a handful of lines a book, cold; six books built at
once timed it out, so a cold bench of it runs one book at a time.

## Reflow: where paragraphs start

**The margin was the indent in a run of dialogue.** A line starts a paragraph when it
stands right of the margin, and the margin is the lower quartile of line starts within
five lines either side, which follows skew down the page. In a run of one-line dialogue
paragraphs every line in that window is indented, so none started a paragraph (Artemis
p. 26, Reis p. 77). The page's own margin now takes over where it lies further left:
fitted from the lines that reach the right margin (most are inner lines of paragraphs),
following the skew their right ends show. After a full line the window's margin holds,
so an indented block (You're Never Weird's hanging lists) isn't split line by line.

**White space starts a paragraph too.** Reis sets a blank line before an unindented
paragraph, and Artemis spaces its letters' paragraphs apart. A line further below the
one before it than 1.5 pitches, at its top and its bottom alike (Crime's box tops jitter
by several points), after a line ending in punctuation, starts one. Below a line ending
mid-word (Vals alarm p. 33, "be-") the gap is a line the layer lost.

Measured as paragraph breaks set wrong per page (2026-10-09): tuning 0.46 → 0.33, validation
0.32 → 0.21, words unchanged. Goede dochter 0.31 → 0.02, Vals alarm 0.36 → 0.04, Artemis
1.29 → 0.75. Left: Afscheid's are its EPUB's (it breaks paragraphs where the print runs
on), Artemis's letters set without spacing, and a section break that falls on a page
turn, where nothing on the page shows it.

**In unindented text a short sentence end starts a paragraph, if the text is justified.**
A.W. Bruna sets Vuurspel and De stilte van de hel without indents, so a break shows
only as a line ending a sentence short of the right margin. That only means something
in justified text, which was judged on all eleven lines around the line: dialogue's short
lines made a justified page look ragged, and about half the breaks were lost (De
stilte's recall 0.54). Only lines that stop mid-sentence judge it now: in justified text
they reach the margin whatever the dialogue does, in ragged text they don't (the
counterexample in `tests/test_reflow.py`). A line is short from 2% of the line width (a
justified line ends within 3 pt; lines 7–16 pt short were real ends), and a page that
ends on a short sentence starts a paragraph on the next page's first line, unless that
opens in lower case. Bench (2026-10-11): validation breaks 1.97 → 0.21 a page (Vuurspel
7.91 → 0.44, De stilte 4.90 → 0.36), tuning 0.26 → 0.22 (Artemis 0.75 → 0.46), no book
worse, words unchanged. Left on De stilte, 3.5% of its breaks: sentences that end within
3 pt of the margin, which the print doesn't show either. Since 2026-10-24 any short line
counts, not only a sentence's end: in justified text a line stops short only at a
paragraph's end, so a salutation ("Dear Kelvin,") and a dateline ("Shatila, 15 juli 1982")
before a letter's flush body start one too. Breaks a page, tuning 0.057 → 0.045 (Artemis's
letters 0.34 → 0.18, Het geluid van bananen 0.088 → 0.044), validation 0.202 → 0.196, words
unchanged. A line ending on a dash is full when it stops no more than two and a half of
its own average characters short (`reflow.DASH_WIDTH`): where the layer misses the dash
and another reading restores it, the line's box still ends before it. Dolittle's layer
does so nine times ("he mumbled—" / "underdone roast beef"), 1.9–2.3 characters short
with no indent after; the 24 paragraphs over all golden books that really end on a
dash are followed by an indent or fall 14 characters or more short (2026-11-12).

**A scene break is white space of two lines, or an ornament line.** Over 1.8 pitches
after a sentence (one blank line is two pitches), or a line of three ornament marks or
more ("* * *"; one or two are a speck), puts a break before the next paragraph, set
unindented after an `<hr class="break"/>`. Scored since 2026-10-11 where a reference
records its breaks (ten books, 295 breaks): the white space and ornaments alone found 255.

**A page that opens flush left after a finished paragraph opens a scene**, where the book
indents its paragraphs: a break at the foot of a page leaves no white space to see, and
half the breaks missed fell there (20 of 40). The line must sit on the margin, not left
of it: the layer's box for a page's first line can slip left of an indented line (De
tuin's at −1.8 to −6.6 points; Reis's flush ones from −1.0), so 1.5 points is the slack.
Bench (2026-10-11): breaks found 255 → 272 of 295 (Reis 156 → 168), 2 more set where the
reference has none; words and paragraph breaks unchanged on both sets.

**A dropped sliver doesn't end a run of text.** Indents are measured per run of body
lines, and a run of short dialogue lines alone can't find the page's margin. The layer
sometimes splits a mark off a line onto its row (Artemis p. 47: a word, a closing quote);
the roles drop it, and it used to cut the run, so a page of one-line paragraphs became
one. A dropped line of one or two marks, narrower than 8 points, on a neighbour's row is
passed over; a picture's garbled reading, wide, still ends the run (letting those through
too made Dolittle and 11/22/63 worse). Bench (2026-10-11): Artemis paragraph F1 0.975 →
0.980, tuning breaks 0.22 → 0.21, words unchanged.

**No paragraph starts inside a broken word.** Beside a picture or a drawn initial the
margin moves, and a line continuing "seen her hus-" read as indented: the word was split
over two paragraphs ("hus- band"). A line starting in lower case after one ending in a
letter and a hyphen continues the paragraph, however it is set. Bench (2026-10-11):
tuning **better** 0.32 → 0.31, validation **better** 0.74 → 0.70 (You're never weird
0.94 → 0.77, Monterosso 0.64 → 0.50), paragraph F1 up on every book that moved.

**Where the geometry can't tell, the vision judge does** (`parabreaks.py`). After all the
rules above, the breaks set wrong were of two kinds: starts no geometry shows (Vuurspel's
dialogue at the margin, Artemis's letters set flush and unspaced) and lines set apart
that carry a paragraph on (Dolittle's verse and the lines beside its drawn initials,
Normal People's emails, You're Never Weird's lists). A text table learned from the tuning
books (a quote after a closing quote at the margin starts a paragraph 87 times in 88) did
nothing: the one book that needs it validates. The judge (clef:27b) sees the line between
its neighbours, cropped across the text block, with their text, and says whether it
starts a paragraph; where it is at least 0.7 sure, its answer stands. On 1,488 lines of
tuning pages (every page with a break error and as many without), the reflow had 56
starts wrong; with the judge's sure answers 19, and none it had right made wrong
(`experiments/probe_break_judge.py`, 2026-10-17). A body line that begins in lower case
after a line that doesn't end a sentence carries on, silent: of 3,800 such lines two
started a paragraph, both after a scrap. That leaves about a third of the lines to ask.

**That check stays; the judge is off** (`ROBO_BREAK_JUDGE=1` turns it on). Built with and
without it, every bench slice from its caches (`experiments/probe_break_conditions.py`,
2026-10-17): the check fixed 75 starts and broke none; the judge's sure answers fixed 43
and broke 63. Most of its wrong answers are flush dialogue after narration taken for a
new paragraph in a book that indents (all 9 of Goede dochter's), though it is told how
the book sets them; on the two books that set no indent, where it was meant to help, it
fixed 22 and broke 29. With the check alone, against the judge: tuning breaks 0.16 →
0.15 a page (no change), validation 0.16 → 0.13 (**better**), words unchanged on both;
Goede dochter back to 0.00, De stilte 0.47 → 0.30, Dolittle 0.10 → 0.18 (0.39 before
either).

## Scene breaks lost at a page turn

*What it catches:* a scene break at the top of a page whose page before ends a sentence on
a full line, the white space fallen at the foot: the geometry of a paragraph running on,
so reflow's own test (a flush opening after a short last line) can't see it. Reis om mijn
schedel has 13 such misses. *How:* `scenes.py` asks a decision model at each such turn,
from the text on either side, whether a new scene starts, a letter or other document set
into the story begins, or the scene goes on; where a new scene is at least 0.5 likely the
reviewer is asked, and only their answer sets the break. *Evidence:* the probe
(`experiments/probe_scene_turns.py`, tuning books): 18 missed breaks among 165 such
turns; Shisa DE-1 at 0.5 finds 10 with 4 false; without the letter answer it took letters
and diary entries for scenes (25 false); at 0.7 it finds 2, so nothing is set unasked.
Tuning bench with it (2026-11-24): no word moved, 19 questions, 10 on missed breaks and 2
on chapter openings the build misses too; validation no change, 2 questions. *Failure:*
a page top that goes on in time or voice ("En nu moet ik even pauzeren.") stays unasked;
a garbled page top or a second-person passage is asked wrongly. *On* by default since
2026-11-24 (the user: "switch it on"); `ROBO_SCENE_MODEL=""` turns it off.

## Footnotes

**A footnote leaves the running text.** Printed at a page's foot, a note read as body
became a paragraph in the middle of the story, or ran into the next page's (Reis p. 167).
`footnotes.py` takes the block of lines below the page's last line in body type when
they are small (under 0.78 of body type: Reis sets notes at 0.7, folios at 0.8, text at
1.0) and the first opens on a mark. Two guards came from false notes on the benches:
a picture or smudge read as small type has heavy strokes (Afscheid's 1.6–2.6 against
Reis's notes' 0.7–0.8; limit 1.2), and most of a note's words must be in the word list
(which alone was too lenient: the Dutch list knows "hd" and "vip"). The block's first
line may also open on a quote glyph before a capital: in small type the layer reads a
"*" as "“" (Een Russische roman p. 270, whose note stayed in the running text, spliced
mid-sentence), and the OCR check puts the star back afterwards, so `collect` finds the
mark; the guards above bound the risk (small type, below body text, mostly words). A note keeps its OCR
check, then is set apart and linked to its mark; where the mark wasn't read the note
follows its page's last paragraph. Bench (2026-10-11): Reis 7 of 8 found, all linked
(the eighth's mark read "ie"), paragraph breaks 0.07 → 0.06 (tuning BETTER), no notes
in any other book; Reis's EPUB passes epubcheck.

## Epigraphs

**A motto on a page of its own is set apart.** Ex-minnaar opens on "‘It’s closing time’
(Leonard Cohen, The Future)" alone on p. 7: read as body it became the book's first
paragraph and the sorter dropped the attribution. A page of at most six short lines, all
set at least 0.15 of a full line in from the book's margin (measured on full pages
nearby, as crops move it), with no heading, is a motto; a chapter's last lines start at
the margin. On the benches the first version also took pictures' garbled readings, a
title "11/22/63" and an unrecognised "DEEL EEN" (six books); it now needs three words of
two letters or more, no garbled line and some lower case, and finds none in any bench
slice (both NO CHANGE). The word list isn't asked: mottos are often in another
language, as this one is.

## The text proper's ends: pages under the book's running head

**`init` carries the text on over a page past either end that opens on the book's running
head** (`pagekinds.run_on`). Nervous System's acknowledgements end on a page of two credit
lines under "JAN LARS JENSEN" (PDF 290, printed 278); the page-kind model called it praise
(0.23) and cut the page. Telling the model the kinds either side of an unsure page did not
help (null, decisions.md 2026-11-09). A running head is printed on the book's own pages
only, so a page that opens on one (a short first line, at most eight words, opening ten
pages or more) and holds more than it continues the text. Only page by page outward from
the ends, so a half-title in the head's words ("Artemis") stays out, and never a page with
the head alone. On the 27 labelled books the ends are unchanged (23 first, 22 last right);
Nervous System's last end is right.

**From the back, the model is told each page's ink** (`pagekinds.with_ink`). A blank leaf
showing the other side's print has text in the layer and reads as a page of text: it
padded the end of three of 27 labelled books. Told the page's contrast as a share of the
book's text pages ("faint: 2% as dark"), the model calls them blank: last end right 22 →
24 (`experiments/probe_init_ink.py`, 2026-11-16). Not from the front, where it moved one
start by two pages and fixed none. As a rule the ink was a null: it can't tell
show-through from a washed-out page of text; the model, seeing the page too, can.

**Nor does the text proper start before the title page** (`pagekinds.after_title`). Going
into a Dark House prints its author's blurb before the title page (PDF 3, "about the
author", which goes into a book), so the text started there and took the also-by list,
title and copyright pages with it; Dolittle, Metro and Afscheid started early on a
frontispiece or an inside flap the same way. Pages before the front's last title or
copyright page stay out, where the model is sure of that page (0.5 or more: Een Russische
roman's blank p. 8, called a colophon at 0.38, would cut its dedication). First ends right
on the 27 labelled books 23 → 26, last ends unchanged (22).

## Mottos and dedications: the page-kind model on short pages

**A short page inside the text proper is asked what it is.** Hoe wij verdwijnen's
dedication ("Voor mijn ouders / Bruni en Thomas Eggers", p. 9) came out split, its second
line a chapter heading, and its Camus motto (p. 11) as running text: the motto's lines
are centred and nearly a full line wide, so the epigraph rule's inset (`epigraphs.py`)
doesn't take it, and no rule knows a dedication. `init`'s page-kind model knows both
kinds but answers only the 8 pages at either edge of the book. Asked about Hoe wij
verdwijnen pp. 9–12 and Ex-minnaar p. 7 (2026-11-01): dedication 0.91, motto 0.90 and
0.91, the show-through and blank pages blank. So every page of the text proper with
fewer than 60 words is asked (`pagekinds.set_apart`, cached in `short-pages.json`); a
motto's lines become an epigraph, a dedication's a dedication block, page numbers,
running heads and garbled specks left out. Short test: both set apart, six other short
pages left as text. A page on which most lines (five or more) end in a page number is
asked too, and one the model calls "contents" is left out: Pieter Daens' table of
contents lies inside its text range (PDF 11–12) and was set as headings and paragraphs;
now left out (contents 0.87, 0.77). So is every page before the text's first heading,
whatever its length: Pieter Daens sets four mottos on one page (144 words; motto 0.56). A page called
blank is left out only where the scan is washed out too (show-through): the model calls
real print blank (a chapter's last four lines in Reis om mijn schedel, 0.48), and leaving
those out cost 0.2 wrong words a page there. The inset rule stays beside it until a bench says it adds nothing.

Their italics: a motto or dedication is set in one type, so where all its words but one
measure alike, that one takes their type (`italics.uniform`): "Voor", too round and
diagonal to measure, among italic words; "Zwart", whose Z and w lean 25°, among upright
ones. Tried first and reverted: measuring only words whose stems outnumber their
diagonals; it fixed "Zwart" but lost two printed italics in the running text
("*Zwarte* eeuwigheid", "*wolk*?"), as the scan shows. With `uniform` alone, those two
words are the only change in the book.

Their lines: a line the print wrapped runs on into the next (`reflow._wrapped`: at least
0.85 of the motto's widest line, not closing a quote, and stopping mid-sentence or
followed by lower case); verse and attributions stand alone. Pieter Daens' three prose
mottos became one paragraph each, its song stayed verse; the first version glued "Albert
Camus" onto the Camus quote's widest, last line, caught by the build's comparison with
its last build, hence the sentence end.

## Chapter numbers

**A chapter opening looks like the book's other openings, and numbered chapters run
1, 2, 3.** Hoe wij verdwijnen prints its 52 chapter numbers in old-style figures above
sunk openings: the layer read them "Io", "SE", "#7", and five ("zi", "ee,", "rj",
"zit", "si") were dropped as specks, so no reader saw them and their chapters ran into
the one before. `chapters.openings` makes a short line (three characters or fewer,
holding a letter or digit, centred) set apart atop a sunk page a heading where at least two thirds of the book's set-apart sunk
openings (five or more) carry one; the readers then read all five right ("23" … "45",
clef:27b's vote). `chapters.numbered` sets each short heading of a run (five or more,
half following the one before) to its number: old-style look-alikes folded where they
fit ("Io" → 10, "S2" → 52), an unreadable one only where both neighbours agree on it
("SE" between 50 and 52), and up to three misreads side by side where the run's next
reading leaves exactly room for them (Het schaduwhuis's "54 RENEE", "50 ALEX" between 33
and 36, which an arbiter held out from the book sends to review instead of fixing; a
gap with fewer misreads than missing numbers is a lost heading and stays). The number
is set in the heading's parts as well as its text, also where number and title share a
line ("50 ALEX" as one part): the EPUB sets the parts. Chapters numbered in words run the
same way ("ZES", "ZEVEN", "ACHT", Dutch or English to 99): a one-word heading off the run
takes the word its neighbours leave room for, in the run's case (`chapters._worded`;
Goede dochter's "ZEVEN", which a retrained arbiter took for a reader's "LEVEN",
2026-11-14). Numbering is true by definition, so this is code, not a learned decision. In a book whose headed openings are mostly titles of words, a title set
apart atop a sunk opening is a heading too, even one the trees took for body: Reis om
mijn schedel's "Een gebaar in het vensterglas" (P(body) 0.60) and "Het vonnis wordt
uitgesproken" (0.44), six words, which the trees read as a line of text, where its 21
other titles were headings (2026-11-05; no other line changed on the books checked).
Its two titles long enough to wrap aren't set apart, and stay lost. A heading's second line likewise: a dropped line under a heading,
above the page's running text, of four letters or more, is a heading where the book
sets another heading's second line in the same type (`chapters.title_lines`, after the
trees). Pieter Daens' trees dropped three of its six part subtitles ("Meervoudig
stemrecht", artifact 0.52–0.74) while keeping two set alike; the trees trained without
Dolittle dropped 11 of its 14 chapter titles ("A MESSAGE FROM AFRICA", 0.80–0.83). Now
Daens' five the layer holds and 13 of Dolittle's 14 are headings. Short test: all 52 numbers right (2026-11-01).
A chapter's label works the same way where no heading's second line confirms it: a short
dropped line (four words at most) between a heading and the text, in a type recurring
under three headings or more, is part of the heading, and the same words opening a page
with no heading are one too (`title_lines`, "label-recurs"). Het schaduwhuis prints its
narrator, "ALEX" or "RENEE", under every chapter number; the trees call that line a running
head, page number or artifact (0.56–0.91), so all 34 names were lost, and chapters 1 and 4,
whose numbers the layer lacks, with them. The line under the heading may have any
furniture role: a running head never sits between a chapter heading and its text.
On a part page, a page with no running text, a line of words right under a heading and
set larger than the text is part of that heading (`title_lines`, "part-page"): Het geluid
van bananen sets "Stof", "Jullie" and "Wij" under "Boek 3", "Boek 1" and "Boek 2"; the trees
trained without the book call them artifacts (0.76–0.93), and with three titles, one of
three letters, the other two ways in can't reach them. A motto is set as small as the text,
a page number has no letters, a speck fewer than two. Tuning heading errors 29 → 26, no
word changed on either set (2026-11-06).
A dropped line under a heading of words, above the running text, of at most four words
and set in that heading's own type, larger than the text, is the title running on
(`title_lines`, "title-runs-on"): Vanille breaks "Seksualiteit leren: de context," / "de
theorie" over two lines of the title's size, and the trees drop the second as a stray
mark (artifact, 0.05 body); its other titles' second lines are smaller subtitles, so no
heading's second line confirms it. A motto is set smaller, and under a heading in the
text's own type (a number set as the text) a dropped line stays dropped. On the 30 bench
books warm it changes that one line (`experiments/probe_numbers_over_titles.py`,
2026-11-19).
A bare number on a page's top line, right above a line taken for a heading, is the
chapter's number where it isn't the page's printed number (the book's page offset known)
and the book's such numbers count up, three at least (`chapters.numbers_over_titles`,
before `off_run`): Vanille sets its chapter numbers in small italics flush left over each
title ("I", "2", "3", "4", PDF 11, 18, 31, 48; the "I" an old-style 1) and prints its page
numbers at the foot; the trees call them page numbers, sure (0.0 body), having learned
that a lone number atop a page nearly always is one. The page's own number there, numbers
out of order, or a number over running text (the section-number rule's) stay as they
were. On the 30 bench books warm it changes those four lines alone; benched with
"title-runs-on", tuning moves nothing and validation's heading errors fall 48 → 45, all
Vanille's (2026-11-19).
A number dropped mid-page that fills a gap in the run is a heading too
(`chapters.run_gaps`, after the trees): in reading order it reads past the run so far by
at most three (before the run's first number, within three below it) and short of the
next heading's number, centred, not the page's printed number, and not a page's first or
last line (where page numbers stand) unless it opens a sunk page; the book needs five
numbered headings. A line of three characters or fewer that reads as no number is read
again by glm-ocr where the kept headings leave a number out, and counts by that reading:
Monterosso's last three were in the layer as "Kil", "Ej" and "wi", and glm-ocr reads them
"II" (11 folded), "17" and "19"; three lines read in the book, 18 → 22 of 22 (2026-11-06). Monterosso sets its chapters mid-page
between white lines; the trees trained without it call them specks (artifact 0.65–1.0),
and kept 7 of 22. A feature for the run (does a number line continue one) and the trees
retrained on the grown slices didn't take (decisions.md, 2026-11-05). Short test, built
as the bench builds it: 7 → 18 of 22; not one line
changed on the ten validation books, Stella, Hoe wij verdwijnen or Ex-minnaar.
A heading that reads as a number off the run (not between its neighbours') and stands off
the middle where four in five of the run's headings are centred is a speck, dropped
(`chapters.off_run`, after `run_gaps`): Doodskleed's flecks above a page's first line read
"7" between chapters 3 and 4 and "3" between 8 and 9, which the trees kept as headings.
Monterosso's centred "5" for 15 stays, as do an off-centre number the run expects and every
number of a book that sets them flush left. Tuning heading errors 26 → 24, no word changed
on either set (2026-11-06). A short heading that reads as no number at all goes the same
way where it stands under half the median height of the run's numbers (`SPECK_HEIGHT`):
Thief-Taker's "V", a 6 pt speck on the blank page after a part title, against chapter
numbers 14 pt tall; a part numeral drawn as large as the numbers stays.
A heading that is a bare number at its page's foot, or at its head on a page not sunk,
and reads as the number the book's page offset says is printed there, is that page's
number (`chapters.folios`): Het heft's "88" under a chapter's short last page (PDF 92),
which the trees trained without the book call a heading. A sunk opening's first line
stays, though its chapter number match the page's.
A numbered heading the OCR check would ask about only for its capitals takes the book's
(`chapters.heading_case`): where two or more other lines carry the label, all set alike,
the versions with that label agree on the number, and one of them sets it so. Het ijzige
land draws its "HOOFDSTUK" in display letters the layer misreads ("ELO@EDSEWiKucdid"); the
judges split on "HOOFDSTUK 33" against "Hoofdstuk 33", and six of its headings were
asked, one counted by the bench as a heading lost and one spurious (2026-11-09). Over every
book's cached suspects it changes those six and nothing else.
A heading the line-role trees call at 0.99 or surer by their own call, with nothing else
asked on its lines, isn't asked either (`scoring.sure_headings`, `sure_heading`): at that
sureness the trees were never wrong about a heading on tuning, and its text has been read
by the readers and judges as any line's (Metro's "GRA T ERS" became "CHAPTER 3"); a place
left open on it is still asked as an OCR doubt. 113 fewer questions on tuning, 4 on
validation, no word moved (decisions.md, 2026-11-22).

A heading its run confirms isn't asked in the review (`chapters.settled`): bare numbers
each one more than the one before or after, titles opening on years in order ("1885:
Een ramp" after "1840-1884: …", five or more), parts counted in words in order; nor is
the readers' disagreement on such a number. Asked before: every one of Hoe wij
verdwijnen's 52 chapter numbers and Pieter Daens' 34 year titles and 6 parts.
Labelled numbers ("HOOFDSTUK 11") run the same way, the label set as the book's
commonest spelling of it where a reading is at least half alike ("Hoorpstuk",
"HoOoeEpstvkK"); part labels (boek, deel) count apart. A run is judged on the
neighbours both read, so a lost heading leaves a gap, not a break: Het ijzige land's
slice, lacking four chapter headings, came out with 13 of its 17 corrected (`II`, `I4`,
`IY`, `[3`, `1/7`), all now as printed.
**A heading never runs on into the sentence below it** (`chapters.running_text`, after
the trees): a "heading" as wide as a line of text, or flush with its right edge as beside
a drawn initial, ending mid-sentence over a body line in lower case is body. The trees
trained without a book, as the bench scores it and as any new book meets them, made
Thief-Taker's first lines headings ("1 BERREN The crowd had come… Most of") and two of
Dolittle's ("THE SEVENTH CHAPTER UEEN ERMINTRUDE had"); the full trees, trained on those
books, did not, which hid it from a plain rebuild. Found by reading the
book: no golden pair prints its numbers so, which the bench can't yet see.

## Pages a scan holds twice, lacks or prints too poorly

**A library scan can repeat a page or skip some**, and a reader of the built book would
notice both. Goede dochter's scan holds printed pages 214–215 twice (PDF 216–217 and
218–219) and lacks 286–287; scored whole (2026-11-07) the repeat set ~726 words twice and
the gap lost 636, most of its 0.88% CER. `scanpages.repeats` compares each body page's
text with the twelve before it (`fuzz.ratio` 90 or more, both pages 400 characters or
longer, so part titles and blank pages, alike by design, are no repeats); the pipeline
leaves a repeat out before any other stage reads it. `scanpages.gaps` finds where the
printed page numbers run ahead of the PDF's: the offset drops and three numbered pages
on either side agree on it, the old offset doesn't return in the dozen numbered pages
after, and at most 32 pages are lost (Steve Jobs' layer reads 512–514 as "912"–"914",
which a gap of 400 pages would otherwise be). No build can read pages
the scan lacks, so `build` names them, for a reader to look up in another copy; on a
golden pair a verdict ("edition": the scan prints nothing there) takes their text out
of the reference. Over every book's text layer only Goede dochter has either
(`experiments/scan_defects.py`, 2026-11-07).

**A page printed too poorly to read is named and left out of the score** (the user,
2026-11-07, of De vergelding's PDF 114: "below the threshold of quality that
roboscriptorium supports"). Ink against paper (`faint.py`) doesn't find them: they are
blurred, not pale (De kerk's pages at a contrast of 42 read perfectly, De vergelding's at
36 and 42 don't). The readers' disagreement does: `scanpages.poor` names a page of ten
lines or more with 1.5 OCR-check suspects a line. Over all 25 books' caches (2026-11-08)
De vergelding's nine blurred pages hold 1.54–6.0 a line, the next page anywhere 1.24
(Verminkt's sharp Polish passages, which the readers disagree on for their language).
`build` names them; the bench leaves their pages, errors and questions out, so a pair
isn't scored on print no reader could read. The cut depends on how many readers and
judges raise suspects: a panel that raises more moves it, so it is measured again then.

## The structure check

**A build says what a reader would notice in its structure** (the user, 2026-11-01:
"ideally that detection and the fix is also part of the pipeline itself").
`structure.findings` runs on every built document, with no model: a numbered chapter
that doesn't follow the one before (a part's title with the numbers starting again at 1
is no slip), a heading of words between numbered chapters, and a section of fewer than
20 words not set apart as a motto or dedication. `build` prints the count;
`stages/structure.json` keeps the places. On the 44 books built so far (2026-11-01, the
documents before `chapters.py`): 18 places in 6 books, every one an error by eye: Vals
alarm without chapters 5 and 11–13, Artemis without 8, Het schaduwhuis without 4, Glazuur's
"EO" for 10, Doodskleed's "```markdown" and "境" as headings (a reader's output taken for
a line), Vanille's motto attribution split off. The bench counted most of them, as
headings missing or spurious, but only in its structure lines, outside its verdict,
where no one acted on them; it now also counts headings set letter for letter and prints
the totals over all books (`bench.heading_totals`). Each finding is also a review
question at its first line (`flags.structural`), or a reason added to the question
already there, in the same region review as every other. Not yet: a repair where the
book settles it beyond the chapter numbers.

## A dash read as a hyphen before punctuation

A spaced hyphen before a comma, stop or closing quote is a dash, both where readings are
compared (`ocrcheck._ANY_DASH`: "zag -, wat" and "zag —, wat" are one reading, so a
lost comma isn't hidden by a 3–3 split over the dash's kind) and where the book's dash
style is set (`typography._DASH`). The first without the second left the hyphen in the
book where the hyphen version was kept: 15 dash errors on tuning (2026-11-03).

## Italics: a word's slant against its page and its neighbours

Italic words are found by the slant of their strokes on the scan (`italics.slant`), no
model: roman type stands near 0°, italic leans 10–18°. Three things keep a word read a
few degrees off from becoming italic (the user's spot-check of Hoe wij verdwijnen,
2026-11-03: "het *op* te geven", "*een* van het bejaardentehuis"):

- **A slant counts from its page's upright** (`_upright`, the median of the page's words
  under the cut), so a page scanned askew leans none of its words. Only where most of a
  page's words are under the cut: on Het geluid van bananen's pages set in italic, the
  few under it are italic words read upright, and taking them for the page's upright
  lost 10,000 italic words.
- **A word leaning alone, measured on fewer than three stems, needs 12°** (`LONE_STEMS`,
  `LONE_AT`). Every word set italic by mistake on Hoe wij verdwijnen ("op", "een", "en",
  "goed", "geen", "zeggen", 9–11° from the page) and on Artemis ("good", "of", "faced",
  8–9°) has one or two stems to measure; Artemis' real lone emphasis ("*quite*",
  "*some*", "*anyone*", "*not*") has three or more and leans 8–11°. A cut drawn from the
  book's italic runs (their tenth percentile) lost twenty of Artemis' lone italics, whose
  runs lean further than its single words.
- **A run carried over a line end keeps its words**: the line above's last measured word
  and the line below's first are neighbours too ("boekpublicatie *De* / *laatste drie
  dagen*").

Benched 2026-11-03 warm: false italics 433 → 331 on tuning, 245 → 162 on validation,
missed 2,022 → 1,995 and 166 → 166; no book worse by the veto.

**The learned decision** (`italics.Trees`, on by default since 2026-11-04; `ROBO_ITALIC_TREES=0`
for the cuts) replaces the cuts with gradient-boosted trees over each word's lean, its
neighbours' and the lines' beside it, its line's and its page's share of leaning words,
its page's upright against the book's, and its letters (stems, diagonals, a diagonal
capital first, an acute accent). Labels are the golden pairs' aligned words
(`experiments/italic_words.py`, 1.1 million words on tuning), each book weighing alike;
a tuning book is scored by the copy trained without it. Why: the cuts can't reach two
classes. A lone word opening on a capital Z or W leans ~26° from its page in roman, past
any cut, while real lone italics with those letters lean 8–12° (the cut for them, not
taken, 2026-11-03); and on a page set mostly in italic (Het geluid van bananen) the page's
upright can't be found, so italic words leaning 5° read upright (1,227 missed). Left one
book out at a time on tuning: italic errors 2,123 → 798 (missed 1,889 → 675, false
234 → 123), every book better or level but Dolittle (+1); on validation, trained on all
of tuning, 283 → 162. Counts of measured words are no feature: with them the trees
picked out single pages of other books and set whole upright lines italic. The chance
0.5, not 0.4 (634 errors on tuning but 39 more false italics, which a reader notices).


**Two sets of trees and a judge between them** (the user's idea, 2026-11-14: "can't we
use multiple variants and then have the panel of judges decide?"). The trees retrained on
the grown slices were better on 14 of 19 tuning books but, held out from Het geluid van
bananen, the one book set mostly in italics, lost 1,100 of its italic words; the two sets
disagree on only 1,640 of 1.6 million tuning words. clef:27b, shown each such word's line,
was right on 92 of 100 (the old trees 67, the grown 33). Built (`italics.settle`), with
the grown trees as the second set: italic errors 1,223 → 986 on tuning and 195 → 170 on
validation, nothing else moved.
## A build against the last build

**A book with no reference is checked against its own earlier builds** (the user,
2026-11-02). The bench measures golden books; a book of the user's has only its dated
builds. `build` lines up the new EPUB's headings and paragraphs, as plain text, with the
last dated copy's and prints what was added, removed or changed, the places in
`epubs/<book>-changes.txt`, so a rebuild that changes a book already read says so.
First used on Hoe wij verdwijnen's first and latest builds: 6 headings changed, 5 added,
the dedication and motto moved, one paragraph split where chapter 45 had run into 44,
every one a fix of that night.

## Reflow: line-end hyphens

**Nothing else looks at a line-end hyphen.** The OCR check starts where readings
differ, and every reading agrees a line ends in "-"; whether the word keeps it is
decided in reflow alone, four to six times a page in Dutch. Measured against the
reference on six golden slices (`experiments/probe_hyphen_breaks.py`, 1,574 decidable
breaks, no models), the old rules were wrong 29 times, 0.02–0.17 words a page per
book: more than the OCR check's silent errors at one question a page.

**Evidence in order of its measured reliability**, strongest first, each used only
where the stronger ones are silent:

| Evidence | Why it is there | Its own failure |
| --- | --- | --- |
| the book's own spelling inside lines (`spellings`), counted over the book's whole body (a slice's pages as built, the rest as the layer reads them: `pipeline._book_spellings`) | 12 of 12 right where it spoke; counted over a bench slice only, it was silent on words the book hyphenates elsewhere (3 of 27 compounds closed wrongly, tuning compound hyphens 0.023 → 0.020 once the whole body counts) | silent on a word printed once (24 of those 27 compounds) |
| the word list knows exactly one of the two forms | fixes 7 wrong calls, breaks none where the book is silent | knows a closed form the print hyphenates (`faceplate`, `northernmost`: 3); knows both (`make-up`, `makeup`) |
| a capital after the break (`Noord-Holland`) | right on every true capital | a word set in capitals (`WE-` + `RELDGESCHIEDENIS`), 0 of 3: so it no longer counts as one |
| an abbreviation in capitals before a lowercase word (`DNA-` + `sporen`, `NSB-` + `leden`) | Dutch spelling hyphenates it; tuning 2026-11-08: 5 fixed ("SA-mannen", "CRIS-zoekvraag"), none made | a word in capitals broken in capitals is no abbreviation and goes on in capitals (`VER-` + `HAALEN`) |
| a hyphen already in the word | `Mens-erger-je-niet`, `good-for-nothing` | kept as a rule it was wrong 8 of 10 (`Zuid-Lon-den`, `Majuba-theeplan-tage`): now only where the parts beside the break are both words and don't make one, however short ("second-" / "to-last", "glas-in-" / "loodramen"), or one part said again ("doenk-" / "doenk-doenk"). A floor of three letters on the parts closed 12 of 13 such chains wrongly; without it, of 200 chain breaks over every golden book 9 are wrong where 21 were (2026-11-12; `experiments/probe_chain_breaks.py`), one of them made: "orang-ou-tangs", both halves in the English list |
| in an English book, the judge (clef:27b) asked how the word is spelled in its sentence (`hyphens.Compounds`) | where the rest is silent English compounds keep the hyphen 34 times in 77: the judge is right on 63, joining on 43 | a hyphenated form the reference closes (`timeout`, `bleedthrough`); 13 compounds it still joins |
| in a Dutch book, vowels beside the break that would read as one sound (`hyphens.vowel_clash`: "controle-" / "experiment", "woede-" / "uitbarsting"), where the part after is a word of four letters or more and no diphthong's closing i stands before the break | Dutch spelling puts a hyphen there in a compound; tuning 3 fixed, validation 1 ("mini-jurk"), none made (2026-11-06) | without the last two conditions it broke words before a suffix ("vermoei-ender", "Skandi-ers": 5 made); a word that isn't a compound takes a diaeresis instead, which `join` sets first only where the word list knows it |

After the change 15 of the 1,574 are wrong (Vals alarm 0, De cipier 1, Goede dochter 2,
De tuin 2, Artemis 2, Metro 8). What is left is English compounds the list lacks or
knows closed (`night-vision`, `semi-erased`, `slate-black`), `make-up` with both forms
known, and one Dutch compound (`heen-en-weerbewegingen`, closed in print though both
parts are words). Both parts being words is no rule for them: it fired 13 right against
3 wrong on the English slices and 0 against 44 on the Dutch.

**The OCR check never takes a line's break hyphen off.** Where its versions of a line's last
word differ only by the hyphen ("Oran-" / "Oran"), the judges are shown the word joined
with the next line (`ocrcheck.hyphen_only`) and may well choose the bare stem; but
writing the stem into the line leaves `join` no hyphen to see, and it sets the next line
after a space ("Oran je", "ver plaatsen"). `ocrcheck.fixed_text` keeps the hyphen on such a fix where the
word list knows the joined word ("Oran-" + "je" is "Oranje") and leaves the join to
reflow. Where it doesn't ("is-" + "uitgesproken": a speck the layer read as a hyphen,
print "ze is uitgesproken") the check's fix stands: keeping every hyphen glued it on
validation. Found 2026-10-20 in De vergelding, where its 12 such fixes came out split
(13 over all the books' caches; the other books' readers keep the hyphen); 10 keep the
hyphen now; an unlisted compound ("vlas-" + "fabriek") stays split, and so does "Enge-".

**The judge settles the English ones, not a question.** The scan can't show
whether a broken word keeps its hyphen; that is the language's spelling, which a
reviewer reading the crop knows no better than a model. Over the tuning books 438
breaks are left undecided by the rest with a one-way reference
(`experiments/probe_hyphen_judge.py`): in Dutch 355 of 361 close and the judge is no
better than joining (353 right at 0.5); in English 43 of 77 close, and clef:27b picks
right on 63 (clef-flash 59, winnow 46). So the judge alone asks only in English books.

**A decision learned from four judges and the book's own signs settles the rest; in Dutch
only for plain words, and only when very sure** (`hyphens.Learned`, `experiments/train_hyphens.py`, 2026-11-18). Each of the
four judges (clef 27B, autotrust-jev 35B, d3 9B, autotrust-jev 9B) gives its chance that the
hyphen is the word's own; a logistic model trained on the tuning books' breaks weighs those
with the book's habits (how often it keeps a hyphen, whether either part stands alone in
it, its parts opening or closing other words, the Dutch vowel clash). On the training
breaks with each book left out: Dutch 1,587 breaks, wrong 33 by the judge alone, 31 by the
four's mean, 30 learned; English 87 breaks, 25, 22 and 8. Benched against production:
tuning BETTER, 27 silent errors fixed and 14 made, all compound hyphens (8 fixed in
Doctor Dolittle, 6 in Metro 2033, 5 in Artemis: "tip-toed", "sugar-bowl", "pre-paid");
validation NO CHANGE, 4 fixed and 5 made. The four's mean alone was 16 and 16. Every fix
puts back a hyphen the print has (21 English, 7 Dutch: "café-restaurant", "knock-out").
Its failure is the other way: 12 of the 14 made on tuning and all 5 on validation are
hyphens the print doesn't have, 8 of them in names, foreign words and a web address
("Tisza-plein", "Byelo-russkay", "Bekaa-vallei", "Radikal-lösung", "mar-buta",
"kir-champagne", "brian-storm", "prinses-irenebrigade.nl"); the rest Dutch and English
compounds the print closes ("roet-zwarte", "seks-spelletjes", "clear-headed"); 2 closed
that the print hyphenates ("Baudelaireeditie", "menuicoontjes"). By language
(`bench-diff`'s split): English 21 fixed, 2 made on tuning, 4 and 1 on validation; Dutch
7 and 12, 0 and 4. In Dutch, on the tuning books' 1,587 labelled breaks with each book left out
(`experiments/probe_hyphen_dutch.py`): production (the vowel clash) wrong 28, all hyphens
dropped; the learned decision at its cut of 0.8, 30, adding 7 the print lacks
("Tisza-plein", "mar-buta", "kir-champagne"). Kept only at 0.9 and only where both parts
are in the word list and the word starts in lower case (`Learned.plain`,
`hyphens.DUTCH_CUT`), else the vowel clash: 23 wrong, none added, five restored
("niet-schuldig", "collega-piloten", "knock-out", "tie-wraps", "café-restaurant"). Chosen
among 16 variants on these books, so the bench's validation books were its check
(2026-11-19, `tuning-20261118T234701`, `validation-20261118T234752`): tuning 5 fixed and
none made in Dutch, exactly the five above; validation none fixed and 2 made, both a
closed compound of two listed words given a hyphen ("mede-ouder", "plum-pudding", the
judges split near 0.5 and the book's signs taking it past 0.9); NO CHANGE, so kept.

Four cases aren't a word's hyphen at all and skip the evidence: a Dutch word broken at its
diaeresis ("democratie-" / "en"), which the break drops, is joined with it
("democratieën") where the word list knows that form and not the plain one (true by
definition, so code; it ran ahead of the next case, which took "democratie- en" for a
word left open); a word left open before
a conjunction ("in-" / "en uitvoer", "pre-" / "and post-war") keeps its hyphen and the
space after it. Where the book or the word list knows the closed form too ("vooren",
"kinderen"), it stays open only if the word after the conjunction is a compound of two
words of three letters or more whose end joins the stem ("voor- en achter|bank":
"voorbank"; "kinder- en jeugd|centrum"); else it joins ("Toron-" / "to", "kinder-" / "en
waren", "vij-" / "and tegen", where "te|gen" is no compound). Tuning (2026-11-08): three
such words fixed, none made once the compound test was added; validation prints none;
a line ending in a digit
and a hyphen before a line starting with a digit is a number range broken at the end
("1914-" / "1918"), kept closed for the typography stage's range rule; and whether the
next line starts lowercase is asked of the letter itself (`str.islower`), not of a Latin-1
range that took "ĳ" and "ç" for capitals and kept the hyphen.

## A table on a text page is asked about

**Lines inside a table the layout model is sure of (0.8 or more) are a review question**
(`flags`, reason "table"). A library copy carries the library's label stuck on a page:
Nervous System's dedication page holds Milton Keynes Council's ("Milton Keynes / Council /
Askews Aug-2009"), and the build kept its words as dedication lines; The Loudest Sound and
Nothing carries Blackpool Libraries' on its own. The layout model calls the label a table
(0.97). Over every book's text range there were two tables, this label and a Dolittle
running head called one at 0.52: too few to learn a decision from, so it is asked, not
dropped (handholding first). The reviewer marks the lines as not part of the book.

## A book that opens its sections in capitals has no lost initials to ask about

**A section opening in capitals is asked as a lost drawn initial only where the book
doesn't set its openings so** (`flags.capital_openings`). A drawn initial the layer can't
read leaves its word without a first letter ("NCE upon a time", "UEEN", Dolittle). Nervous
System sets every section's first words in capitals ("LYING IN BED", "THAT WAS MY SECOND
NIGHT"), and all 17 openings were asked. Where a book opens five or more sections in
capitals and the word list knows the first word of 80% of them, those whose first word it
knows aren't asked; one it doesn't know still is. Dolittle's fragments keep it far below
the share. Nervous System's questions 87 → 70.

## Marks on a dedication or motto page

**A line on a page set apart that the book's type couldn't print is left off it**
(`pipeline._kept_apart`). Such a page's lines skip the line roles' judgement, so specks the
layer reads as letters went into the book: Going into a Dark House's dedication read "t ee",
"ua)", "x ih", "i ee" from marks along its edge. A line narrower than four of the book's
letters is a mark where its characters can't fit it, it stands over twice a line's height,
or it holds no word (the word list knows "ee" and "ua", so all three tests are needed);
"For" or "To" alone on a line stays. Reading such pages with the OCR check was tried and
not taken: on a show-through page called a motto, Qwen invented a sentence.

## A washed-out page's card offers only what holds ink

**On a washed-out page the read model reads only the lines whose boxes hold ink, and a
reading that repeats a sentence three times is never offered** (`faint.inked`,
`scoring.repeats`). The washed-out check measures the whole page, so a part page with crisp
print on mottled paper (Nervous System PDF 13) is one too: its layer is guesses over bare
paper. Asked to read each of those 33 line boxes, Qwen invented a page of "Now, what do you
think of that?", offered beside the layer's garbage, and the reviewer had to type "PART ONE
The Singing Marksman" (the user: "what a mess"). Ink is 30 grey levels or more between the
paper and a line's darkest ink, the washed-out check's own line: print measures 50–93,
show-through and faint print under 17. Now the card reads the two inked lines; a blank page
or faint print gets no reading to pick, and the reviewer drops or types it, as designed.

## The review shows what the book will print

A single-quoted book's questions show their readings with its own opening mark
(`scoring._single_quoted`, line by line as `quotes.open_single` works on paragraphs):
the layer reads ‘W as “W, and a reader's right ‘ merges with it, since the kind of an
opening mark is no difference to the OCR check (the style stage sets it). And a word the
reviewer has replaced the same way twice, never otherwise, is offered as an option where
it recurs (`scoring.answered_words`, "your answers"): Hoe wij verdwijnen's small-capital
"DS", which no reader sets in capitals on some lines. Offered, never settled: a skip on
a book's own answers was wrong one time in eight to twelve (2026-10-16).

**A line garbled as read is asked only if it stays garbled once the OCR check has
settled it** (`flags.find`'s `settled`). The garbled-line question tested the layer as
read, so it asked about lines the readers and judges had already read right: of
Nervous System's four, three were "eNese:" for “Yes.”, "tLanan*" for “I am?” and
"ItoldherI had. _" for "I told her I had.", each fixed by the arbiter (2026-11-14). A
place the arbiter is unsure of is asked as an OCR doubt, with every reading and vote on
its card: one path for every doubt.

## An answer keeps the paragraph's shape

**A region retyped in as many lines sets each line's text** (`corrections.apply`); in
another number of lines its text goes into its first line, which ends where the
region's last did. Reflow ends a paragraph on its short last line, so joining a letter's
last two lines into its first, full-width one ran the letter into the next page's
"Hij had ondertekend met ‘Je vriend Maurice’…" (Hoe wij verdwijnen, after the user's
review: four paragraphs run together, three of them a letter's signature). And the
build names any paragraph break the answers lost on a line no answer covers
(`pipeline.lost_breaks`, printed by `build`): an answer should never merge paragraphs.

## The reviewer's answers are checked

**A question isn't free: the reviewer slips.** 8 of 68 checked answers on Stella were
wrong, and 2 of 32 on Goede dochter's questions of today (one choice: the right quote
mark where the print sets the wrong one); the bench pools them, 10 of 100
(`quality.slip_rates`, the user's choice, 2026-10-09), a middle figure over two kinds of
question. On Stella's rate, at one question a page that is about 0.12 wrong
words a page, more than trust leaves silent at that budget and more than the hyphen
breaks. Transcribing the crop and comparing in code caught 9 of 9 slips there with
3 false alarms in 58; the readings every question already carries are the same
comparison without a model call. So before an answer is saved (`review.doubtful`): a
line typed for a question with readings must match one of them, letter for letter
but for quote glyphs and spacing, and an answer with a straight quote where the
book's line or readings set curly ones is a slip no model is needed for. The page
says why once and saves on the second Save; the warned answer is logged beside the
answers (`review/warnings.jsonl`), so the slip-rate review measures slips before and
after the check. Its failure: a line the reviewer rightly retypes at two places
matches no reading and is queried once; and a region with no readings (a heading
typed in, text the layer lacks) gets only the quote check.

## Misprints: errata, not answers

**A misprint is the book's error, not a reader's.** Ex-minnaar p. 94 prints "zeI ik"
(a capital I for l); every reader that read "zeI" is right, so an answer of "zei" would
train the arbiter to distrust them (the user, 2026-10-16: "i don't want to punish them
for being right"). The answer therefore says what the page prints, and the correction
lives apart, in `work/<book>/errata.toml` (`errata.py`), applied after reflow. An
erratum is found by its page and its printed words, never by a paragraph, line or word
number: those are positions, and every change to reflow or to the line list would move
them (positions aren't identities). Its failure is loud, not silent: words its page
holds twice or not at all stop the build, so a pipeline change that moves a word can't
put the correction somewhere else. Only the reviewer adds one (AGENTS.md, Fidelity);
the edition doesn't list its corrections (the user).

## Measuring

- **`bench`, not single runs.** Warm caches replay themselves, so reruns agree;
  the noise is which pages a book happens to have. Rebuilding every cache cold moves
  `bench tuning` by 0.01 a page at most (A/A, 2026-10-15: 0.32 → 0.33 after review
  [+0.00, +0.01], no book apart), so a change upstream of the caches needs no wider
  margin than a warm one. Runs are compared page by
  page, with one primary test ("after review" averaged over the set's books, each
  weighing the same, at the low, mean and high slip rate; pooling pages would let
  the three longest books, 78% of the pages, decide) and a veto when a book alone
  gets worse by ≥ 0.05 wrong words, or paragraph breaks set wrong, per page on the
  mean with its 99% interval above zero (at 95% the eleven tuning books would veto
  about one change in four that leaves them all as they were; at 99%, one in
  nineteen): 24 separate intervals would star about one by chance each run. A change
  clearly worse at any slip rate is worse, whatever the breaks did: a change that adds
  questions can look better at a low slip rate and worse at a high one.
- **"After review" counts the reviewer's slips and time.** 10 of 100 checked answers
  over two reviews were wrong (Beta posterior 0.06–0.18), so a question isn't free;
  and the reviewer's time is worth something too: one wrong word left is worth 20
  questions (the user, 2026-10-13), so each question adds 1/20 of a wrong word
  (`quality.QUESTION_COST`). With slips alone, a question catching an error one time
  in nine paid for itself however many were added. A comparison recomputes the measure
  from each page's silent errors and questions, so runs saved before a price changed
  compare at today's; this morning's tuning run stays better at the new price
  (0.57 → 0.55 [−0.03, −0.01]).
- **Books are scored in parallel** (the user, 2026-11-02): one process a book, one fewer
  than the machine's cores (`ROBO_BENCH_WORKERS` overrides; tests use one), the
  question ranking across books after them. On tuning, every page and score identical
  to the sequential run, 21 → 10 minutes (the longest books set the pace; most of the
  time is the system's, reading caches), memory above 30% free with 15 workers. A cold
  run goes one book at a time (`ROBO_BENCH_WORKERS=1`): books in parallel would ask
  different models at once, and Ollama would swap them in and out.
- **A failed book is built again alone** (2026-11-17): one judge call timing out ended a
  cold bench at 15 of 20 books with nothing saved. Now the others finish, the failed book
  is built again once the pool is done, when no other book's models compete for memory,
  and every answer cached before the failure is reused. One that fails twice is left out,
  named under "failed", the record "incomplete" and `bench` exits 1, so a chain stops.
- **A book whose silent errors double is named** beside the verdict (`bench.doubled`:
  at least twice as many, and 0.1 a page more). A lost page is one place, so its
  interval is wide and no veto fires: Reis om mijn schedel 0.08 → 0.30 went to a BETTER
  verdict (2026-11-02). Over 95 past tuning comparisons the rule fired 8 times. A warning
  to look, not a veto: a doubling on a few pages may be noise.
- **Headings count** (the user, 2026-11-02: "absolutely"). A heading is one word among
  thousands, so a lost chapter number never moved the words; it showed only in a report
  beside the verdict, which no one acted on, while six golden builds lacked chapters.
  Heading errors (a reference heading missing, one not set letter for letter, an extra
  one) are counted on the headings as the EPUB sets them, their parts (until 2026-11-14
  the text, which a repair could set while the parts kept the misread: Het schaduwhuis's
  chapter 30 printed "50 ALEX" and scored right), and summed over the set's books: more is worse, fewer is better, and a book
  gaining any vetoes. Warm builds set the same headings each time, so the counts need
  no interval. A run saved before exact headings were counted is compared on found and
  extra ones only.
  Headings are counted over a book's whole slice, so only a book whose slice both runs
  score alike compares: a grown slice holds more chapters (on 2026-11-03 the grown
  tuning slices expected 482 headings for 379, and the verdict read the new misses as
  heading errors).
- **Italic errors count** (2026-11-03): words set italic where the reference is
  upright, and upright where it is italic, summed over the books whose reference sets
  italics as the print does (`italics_scored`) and whose slice both runs score alike
  (`bench.italic_errors`). More is worse, fewer is better; a book gaining 10 or more,
  and a tenth of its own, vetoes (a cut that mends one book's lone words can cost a few
  in another). Before, a change that lost Het geluid van bananen's italic pages, 10,000
  words, read "no change". A word counts by its place, whatever its letters
  (2026-11-11): counted by matching letters, every misread italic word was an italic
  error, and the count rose and fell with the questions asked. A mark with no letter or
  digit (". . . .", "—") counts on neither side (2026-11-20): its slant can't be seen,
  so a reference that sets it italic and a build that doesn't are both right.
- **Paragraph breaks count.** A break in the wrong place is as visible in an edition as
  a wrong word, and no question asks about it, so the bench counts them per page
  (`disagreements.break_errors`: a reference paragraph starting mid-paragraph in the
  output, or the reverse, where both sides' words align) and a change that clearly moves
  them decides like the words. On the tuning books they ran 0.01–0.42 a page beside
  0.19–0.99 wrong words after review, Artemis 1.29 and Afscheid 1.73 (most of those its
  EPUB's: it breaks paragraphs where the print runs on).
- **Typography counts, apart.** `normalise` folds quote marks, dashes and ellipses so
  that an edition's glyph choices don't count as wrong words, which left the bench
  blind to them. `disagreements.glyph_errors` counts, per page, the words whose quote
  marks, dashes or ellipsis differ from the reference's where the folded words align;
  a kind counts only where the reference sets it in its own glyphs (curly quotes ten to
  one over straight, an en or em dash, spaced dots somewhere: Crime's transcription and
  Artemis's e-book set every ellipsis tight where the print spaces them), and "…" and
  "..." are alike, as on paper. Its first run (2026-10-13, warm tuning) found what no measure could: the output
  keeps the text layer's straight quotes and apostrophes in curly books (Metro 124 `'`
  for `’`, Dolittle 541 words, every book some). A measure of its own, not yet in the
  verdict.
- **A question catches the error at its place.** A question about one place in a line
  catches an error only when they share a word; a question about a whole line (the OCR
  doubts since 2026-10-16) catches any error on it.
- **A typed washed-out page is a question per line.** Counted as one question, its
  three hundred typed words cost one answer's slips: Afscheid 0.25 after review where it
  is 0.64.
- **An error over a page break counts on the page holding most of it.** Counted on
  its first word's page, washed-out Afscheid p. 38 (one region the reviewer types)
  scored as 297 silent words on p. 37, and the scraps of Dolittle's p. 57 plate as
  13 on p. 56: Afscheid read 5.03 wrong words a page after review where it is 0.24.
  A whole page typed by the reviewer still counts as one question's slips, which
  flatters a washed-out book.
- **Validation books are not a test.** Earlier choices were made on their scores
  (`bench.SETS`; You're Never Weird on the Internet the hardest layout, pictures holding
  text). Scans only: a born-digital PDF is out of scope (the user, 2026-10-17). A pair
  that fails (an EPUB of another printing, reference headings the scan lacks) is retired,
  not kept: Grand Hotel Europa was.
- **Every new pair gets a first look.** Validation wears out: every change is benched
  on it, and a choice made on it makes it tuning. So each new pair is scored once, before anything is
  chosen or trained on it, and then joins tuning or validation: the first looks,
  together, say how the build does on books it has never seen (the user, 2026-10-17).
  The CLI refuses to score such a pair without `--first-look`.
- **A reference can stop being one.** When a book's remaining disagreements are
  mostly edition differences, or its verdicts never settle, its score measures
  the edition. The text layer's CER against the reference and the share of body
  lines the aligner can't place say so without verdicts
  (`golden/signals.py`): the bench records both per book over the build's body lines
  and names a book past 3× the set's median layer CER, or with one body line in twenty
  unplaced, as a suspect pair. Over body lines, because page furniture is unplaced by
  design: counted over all lines, seven books pass 5%.
- **Picks not yet measured** (audit of 2026-10-12): each of these was set without a
  measurement behind its value, so treat it as a default to test, not a finding.
  *Slice size* (~90 pages): the rescoring of a bench pair on 20, 45 and 90 pages a book
  is in the checklist. *The veto's size* (0.05 wrong words a page): its 99% level is
  argued above, its size isn't. *The suspect-pair thresholds* (3× the median layer CER,
  one body line in twenty): never checked against the pairs they flagged. *The question
  budget* (1 a page): swept once, to 3 (2026-10-26): it binds only on De vergelding,
  where it caught 8 silent words for 33 questions; NO CHANGE on tuning. *Headings outside the primary test*: the bench reports headings found
  and spurious but no verdict rests on them. *Footnotes outside the score*
  (`golden/notes.py`): left out because the pipeline didn't place notes; it has since
  2026-10-11, so the reason has expired. *Quote and dash glyphs folded in the score*
  (`evaluate.normalise`): right for EPUBs that set them unlike the print, but it leaves
  the bench blind to a wrong quote glyph or dash, which the fidelity goal counts.
- **Tuning books are scored by models trained without them**
  (`*-without-<book>.pkl`).
- **The reference isn't the truth either.** Two groups of suspects lack a clean
  label. 563 of 3,232 (17%) are unsettled (no single version is close enough to
  the aligned reference) and are left out of the trust data; in a build they are
  questions with no right option, where the reviewer types and slips more. 394 of
  the 2,669 settled ones (15%) have no version equal to the truth, and are trained
  on with the closest version marked right: 286 of them one character off, 108
  more. How much of that is alignment noise and how much a wrong label is
  unmeasured. Verdicts (the review's questions on a golden book) settle the reference's side. A
  version is labelled by comparing the line as the score compares it, with what reflow
  sets anyway folded too (spaced dots, a space before punctuation): before that, Crime's
  and Dolittle's faithful `you. . . .` and `listen :` were labelled wrong and the
  sentence judge right, the error that made Lady into Fox's labels favour winnow.
