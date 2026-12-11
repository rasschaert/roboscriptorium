# Golden books: notes per pair

What each golden pair is (edition, scan, reference), what makes it hard, and what is
known to deviate between its print and its reference. The numbers (set, pages, layer
CER, unplaced lines) are generated into [golden-books.md](golden-books.md); the rules
for choosing, checking and retiring a pair are in AGENTS.md.

Retired (files deleted, manifests in git history): Boze tongen, De dode
kamer, Sense and Sensibility (all three scans), Goede dochter's eighth printing, and
(2026-10-10) Lady into Fox and Grand Hotel Europa, whose references don't match their
prints; (2026-10-13, the user) 11/22/63 (6.7% of its body lines unplaced), FKA USA (30%,
its footnotes among them) and Koning Wilders (its text layer at 2.45% CER, over three
times the set's median), the suspect pairs whose scores measured their references more
than the pipeline.

## Working with golden pairs

Public-domain or lending-library scans paired with a human-checked reference text, which
is what every change gets measured against. "The pairs", below,
describes every pair; [docs/golden-books.md](docs/golden-books.md) has their numbers.
Each lives in `golden/<name>/` **in git**: `manifest.toml` (the scans with URL and
sha256, page ranges, the source and chapter range), and for a public-domain book the
derived chapters in `text/` with `PROVENANCE.md`, its verdicts and `standard-ebooks/`
(SE's text, see below). A book still in copyright (`eu_copyright_until` in its manifest)
keeps its text and **its verdicts in `work/golden/<name>/`**, out of git: they quote the
book. Those verdicts are human answers that exist nowhere else; only the backup of
`work/` keeps them.

- The reference text is a **Project Gutenberg** transcription (`golden derive`) or the
  publisher's own EPUB of the same edition, taken as it stands. Gutenberg rebuilds its
  EPUBs, so the committed `text/` is the pinned artefact; `PROVENANCE.md` records the
  EPUB's hash and the transcriber's notes.
- **Standard Ebooks is not a fidelity reference.** Its texts are modernised and restyled.
  `golden derive-se` keeps it in `standard-ebooks/` for later style work; the SE manual
  of style is at https://standardebooks.org/manual/1.9.1/single-page.
- Scans are never committed. `golden fetch` downloads them into `work/<name>--<scan>/`
  and writes its `book.toml`. A scan's `[scans.ia]` lists Internet Archive's own files
  for it (`item`, and `files` with their sha256), fetched into its `ia/` folder: the
  page images the PDF was compressed from (`_jp2.zip`), ABBYY's OCR with per-letter
  confidence (`_abbyy.gz`), page types and crop boxes (`_scandata.xml`) and printed page
  numbers (`_page_numbers.json`); a leaf with `addToAccessFormats` true is a PDF page,
  in order. Public on public-domain items (Crime, Dolittle). A lending-library item
  (`access-restricted-item` in its metadata) keeps all but `_scandata.xml` private, and
  its scan has no `url`, so it is placed by hand and then checked by sha256.
- A scan of another edition than the transcription differs in spelling, quote style,
  spaced dashes, "Mrs" vs "Mrs.", and so on, so its scores include edition differences,
  not just pipeline errors.
- **Sets** (`bench.SETS`). Tuning books are chosen on; validation books were
  consulted before, so they only veto. **A new pair waits for its first look**
  (`first-look`): one score, untouched by anything before it (no eval, quality, review
  or bench run, no trust data, no probe; `build` may warm its caches, as it prints no
  score). `eval`, `quality`, `review` and `bench first-look` refuse it without
  `--first-look`. The score goes in decisions.md, then the pair joins tuning or
  validation in `bench.SETS`. A pair held back (no honest first look possible, kept as a
  candidate) sits in `bench.RESERVE`, guarded the same way and in no run. A validation book's sibling (same publisher, translator and e-book house) never trains
  while it validates. Beside them, `bench quick` runs a chapter or two of each tuning
  book (~280 pages, inside their tuning slices): a change's short test, which
  `bench tuning` then confirms. It has a fifth of the power and never sees front matter,
  mottos or picture pages (2026-10-24), so a change to those goes to `bench tuning` at once.
- **Checking a candidate pair** (scan PDF plus the publisher's EPUB) before writing its
  manifest: `uv run python experiments/probe_candidate.py <scan.pdf> <ref.epub> [heading
  prefix …]`, no models, about 10 s per 100 pages. It prints the scan's kind, the EPUB's
  edition and markup, the body page range, the text layer's CER against the EPUB per band
  of pages and the most frequent word differences. A pair fits when the EPUB's colophon
  names the scan's printing and the differences are OCR slips at the layer's own rate
  (0.2–0.5% CER), not real-word swaps or a band that jumps. Prefer IA Scribe scans
  (Stella's format); skip calibre-made PDFs, other printings, DRM and pre-1934 spelling.
  Skip an EPUB that isn't the publisher's own (made through Word or OCR: `MsoNormal`
  classes, an ABBYY generator, a colophon naming only the print): it carries its maker's
  edits. Where the EPUB's markup departs from the print, a `[reference]` key in the
  manifest undoes it ([docs/golden-notes.md](docs/golden-notes.md) lists them).
  `experiments/chapter_pages.py` gives the scan page each derived chapter starts on, to
  end a bench slice on a chapter.
- **Known deviations.** No publisher's EPUB matches its print in every convention. Each
  known deviation of a pair is handled in one of four places, and nowhere else: a gap
  derive can undo is declared in the manifest's `[reference]` (`hyphen_dash`,
  `capital_classes`, `note_mark`) and listed in PROVENANCE.md; a glyph choice the output may make
  differently is folded by `evaluate.normalise` and counted per side, so `eval` prints
  how much it forgave; a word the e-book sets otherwise than its print (its correction, or
  its maker's slip: "wat-kan-mijhet-schelen" for the print's "wat-kan-mij-het-schelen") is
  an erratum in `work/<book>/errata.toml`, so the build reads as the publisher's text while
  the arbiter's training data labels the readers on the print (`trustdata.as_printed`;
  the user, 2026-11-14: "the publisher decided that the print version was wrong and
  corrected it in the epub. that's what our errata system does"); an edition slip the book
  must not copy, a structural one above all (a chapter numbered twice), is an erratum
  with `keep = "print"`: the build keeps the print and the bench scores the reference set
  back to it (the user's idea, 2026-11-14); what none of these covers is settled by a
  verdict. A deviation that lives only in a comment or a note is
  untracked: move it to one of the four.
- **Retiring a book.** A reference can stop being one: when a book's remaining
  disagreements are mostly edition differences, or its verdict backlog never shrinks,
  its score measures the edition, not the pipeline. Two signals need no verdicts: the
  text layer's CER against the reference and the share of its body lines the aligner
  can't place (`golden/signals.py`). `bench` records both per book and names each book
  past a threshold as a suspect pair; docs/golden-books.md has them over all lines
  (regenerate it with `uv run python experiments/golden_overview.py >
  docs/golden-books.md`, about a quarter of an hour (it aligns every book), no models, after adding, slicing or retiring a
  book). Past three times the set's median layer CER, or one body line in twenty
  unplaced, the book is suspect. Judge by the bench's figures, over body lines: the
  overview's unplaced share counts page furniture too, so a book with running heads
  or washed-out pages tops it without being suspect. **Whoever notices says so in the session's report and
  proposes retiring it, without being asked.** A retired book's files are deleted from
  `work/` and its manifest from git, with a dated line in docs/decisions.md.
- **Reviewing the sets** (the user, 2026-10-18: "periodically hunt for new books and
  cull old ones, and re-evaluate what we use each one for"). Whenever pairs are added,
  after each batch of first looks, whenever a bench flags a suspect pair or a doubt about
  a book, and at least weekly (the sets changed dozens of times in the project's first two
  weeks): each pair's job against docs/golden-notes.md ("What each
  pair is for"), the suspect signals, the doubts; propose retiring, slicing or a lesser
  role (line roles only, out of training) where a job is gone; update the gaps to hunt
  for, and ask the user for candidates that fill them. The review's date goes in that
  section and a line in docs/decisions.md.

```sh
uv run roboscriptorium golden derive the-nature-of-a-crime
uv run roboscriptorium golden fetch the-nature-of-a-crime
uv run roboscriptorium eval work/the-nature-of-a-crime--doubleday-1924
# quick loop: a slice of pages and the chapters they hold
uv run roboscriptorium eval work/goede-dochter--ia-scan --pages 9-64 --chapters 1-4
# heuristics only, no models
uv run roboscriptorium eval work/goede-dochter--ia-scan --no-models
# a publisher's EPUB can't be downloaded: pass it to derive
uv run roboscriptorium golden derive goede-dochter --epub work/.cache/publisher/goede-dochter.epub
```

`eval` builds the book, prints the scores and the most frequent differences, and appends
a line to `work/<book>/eval-history.jsonl` with the commit, the settings, which decider
settled the OCR check (`fixed rule` or `trust <model hash>`) and each model's Ollama
digest. Given several books it scores them
one after another and ends with a line per book.

**Disagreements and verdicts.** Gutenberg is a transcription, not the scan, so where the
output disagrees with it a human decides what the scan prints. A golden book's review
asks it, in the same list as its flagged regions (pass the bench's slice):

```sh
uv run roboscriptorium review work/goede-dochter--ia-scan --pages 9-64 --chapters 1-4  # → http://127.0.0.1:8765/
```

Each place is an ordinary question: its line twice, with our text's words and the
reference's, labelled by who claims them (`a`, `b`; `e` to type), and a kind for what
isn't running text. The answer is a verdict, not a correction: it settles the reference,
and the kind of mistake follows from it. Verdicts go to `verdicts/<scan>.jsonl` under the book's data folder
(`golden/<name>/` in git for a public-domain book, else `work/golden/<name>/`), keyed on the reference words and six words of context either side, so they survive
pipeline changes. `eval` patches them into the reference for that scan and reports the
remaining disagreements by mistake category.

## What each pair is for, and what is missing

Reviewed at every set review ("Working with golden pairs", above). A pair keeps its place while it
has a job here no other pair does better; one whose job is gone, or whose score measures
its reference, is proposed for retirement or a lesser role. Last reviewed 2026-11-24.

| Job | Pairs |
| --- | --- |
| Stella's kind, the bulk: what the arbiter learns from and where the bench's power comes from | Goede dochter, Vals alarm, Reis om mijn schedel and Het geluid van bananen (Stella's publisher and scan format), De cipier, Het ijzige land, Doodskleed, De tuin van de avondnevel, De eerlijke vinder, Het schaduwhuis; Au pair, De vergelding, Glazuur |
| Washed-out pages (`faint.py`, their questions) | Afscheid van verspilde tijd (pages), Het heft in eigen hand (lines) |
| Plates, drawn initials, old typography | The Story of Doctor Dolittle |
| The torture test (the user, 2026-12-11: "it is ridiculously hard to read"): busy layout, text set inside pictures (tweets, a handwritten note, a browser screenshot), bracketed section headings. A failure there is the machine's to fix, never a reason to doubt the pair | You're Never Weird on the Internet |
| Old-style figures, small capitals | Monterosso mon amour, De vergelding |
| Footnotes | Het geluid van bananen |
| Unindented paragraphs (Bruna) | Vuurspel, De stilte van de hel |
| Flemish | Verminkt, De geruchten, Het laatste bevel |
| Headings unlike the rest (names mid-page, bare numerals) | De geruchten, Glazuur |
| English, so the machine stays general | Metro 2033, The Thief-Taker's Apprentice, Artemis (tuning); The Stranger's Child, Normal People, You're Never Weird (validation) |
| A clean book where a false fix shows | Normal People, De kerk van de dode meisjes |
| No text layer: tesseract's first reading; a rekeyed reference (DBNL); 1988 spelling | Vanille en andere smaken |
| Public-domain pages a hosted model may see | The Nature of a Crime, Doctor Dolittle |
| Line-role training only, words not scored | Steve Jobs (its photo insert); The Nature of a Crime (the arbiter's too) |

**Doubts at the last review** (2026-11-24, on `tuning-20261124T190822` and
`validation-20261123T234016`): no pair past a suspect threshold. Layer CER tuning
0.19–1.40% against a median 0.68% (Doctor Dolittle highest, as before), validation
0.08–1.34% against 0.88%; no book over 0.82% of body lines unplaced (De geruchten). No
pair added or retired since 2026-11-14; Au pair, De vergelding and Glazuur joined the
arbiter's trust data (26 books). Two doubts, both about what a reference marks:
- **Scene breaks**: ten references mark none where the build sets 6–62. Seven were the
  references' fault, an opening class left undeclared, each checked on the scan and
  declared (Vals alarm `standaard-eerste-alinea`, Het heft in eigen hand `P_plat`, Het
  geluid van bananen `body1rgl`, Het schaduwhuis `ParaOverride-1`, whose e-book sets one
  break the print doesn't, PDF 48; and De geruchten's blank-line paragraphs `wp-witregel` as
  breaks; Het laatste bevel's `calibre21` blocks, 2026-11-25: 152 where the build sets 21; Metro 2033's `tx1` after an empty div, 15 where the build sets 16). You're Never
  Weird's `noindent` follows its section headings: no break. Het ijzige land's e-book
  (converted by calibre) dropped its breaks, plain `para` on both sides of breaks the scan
  shows (pp. 171, 185): nothing to declare, its scene column measures nothing. De stilte van de hel's e-book dropped its breaks as well (`normaal` on both sides of a
  white line on the scan, p. 46), and Vuurspel's, of the same Bruna series, is taken to be
  the same (the build sets none): their scene columns measure nothing.
- **Small capitals written in lower case**: Au pair's e-book writes every one so (nine
  "ss", the user's verdicts, 2026-11-24); the trust data still carries the old labels until
  it is rebuilt.

**Gaps to hunt for**, in order: a book set flush, without paragraph indents, for tuning
(not Bruna's, whose two books validate; 2026-10-24: every flush-book break error is a start
after a full line, which only a learned model can find, and with no flush book in tuning
no such change can be chosen); a second scan without a text layer, of Stella's kind (a
lent IA book with its layer stripped would do); a scan whose text layer is poor all
through (an old Scribe or a low resolution), so the layer is the worst reading rather
than a good one; a non-fiction pair with numbered chapters, sub-heads and a closing notes section (Vanille's 1 of 15 headings, 2026-10-20: no tuning book teaches the sorter such headings); a short-story collection (2026-11-10: a
running head per story, which the line-role trees, trained on novels, keep as text); a
book whose section headings are words without a number (De geruchten's narrator names,
0 of 21; You're Never Weird's bracketed sections, 5 of 16: both validate, so neither can
be chosen on); a book with text wrapped around pictures (Dolittle's case) and one with
old-style chapter numbers over sunk openings (Hoe wij verdwijnen's first build misread
them); then, once prose is done, verse, two columns and tables. Another clean
modern Dutch book adds pages, not information: take one only for a trait above.

## A reference's manifest keys

Where a reference's markup departs from its print, a key in the manifest's
`[reference]` undoes it when the reference is derived:

| Key | When |
| --- | --- |
| `heading_prefixes` | its headings are paragraphs of a class, not `h1`–`h6` (or a heading's second line, a date below it) |
| `italic_classes`, `roman_classes` | it sets italics, or upright text inside them, with a class |
| `blank_classes` | a paragraph of a class stands for a printed blank line |
| `note_classes` | its footnotes are paragraphs of a class (kept apart from the text) |
| `image_heading` | its headings are images: a regex on the alt text whose group 1 is the heading as printed |
| `italics_unlike_print` | its italics aren't the print's (why, in words): its italic words aren't scored |
| `breaks_unlike_print` | its paragraph breaks aren't the print's (why, in words): `bench` doesn't count its breaks set wrong |
| `hyphen_dash = "–"` | the EPUB sets its dashes as spaced hyphens, a spaced `--` or minus signs |
| `capital_classes` | it writes small capitals in lower case with a class |
| `hidden_classes` | it hides text with a class (set in white) that the print doesn't set |
| `note_mark` | it numbers its notes in growing marks (`*`, `**`, …) where the print sets one |
| `break_classes` | its scene breaks are empty paragraphs of a class |
| `opening_classes`, `closing_classes` | it marks scene breaks on the paragraph after or before (check each on the scan: `experiments/probe_break_classes.py`) |
| `initial_images` | its drawn initials are images (the letter from the file name) |
| `leading_text` | it has text before its first heading (an epigraph), or no headings at all |
| `markup_spaces` | its markup leaves a space before punctuation, or a hyphen-joined word part after a styled word ("FBI -agent") |
| `stray_spaces` | it leaves a stray space here and there that the print sets tight: between a stop and its closing quote ("properly. ’"), before a stop ("VDNKh ?"), after the quotes opening a paragraph ("‘ FBI!"); not mid-paragraph after an opening mark, which some EPUBs set for a closing one |
| `doubled_singles` | it writes a double quote mark as two single ones ("‘‘De keizer") where the print sets “ |
| `single_quotes` | its print sets every quotation in single marks, nested ones too, where the EPUB sets some in double ones |
| `heading_lines = true` | its headings run over several heading paragraphs in a row: one heading, the lines joined |
| `capital_words` | it writes small capitals in lower case with no class: words set in capitals wherever they stand in lower case, or a bracketed word inside its context ("naam [bofferding]") where the letters are also an ordinary word |
| `ellipsis_space = true` | a Gutenberg transcription drops the space its print sets before an ellipsis |

## The pairs

| Golden book | Scan | Notes |
| --- | --- | --- |
| in-haar-schoenen | `ia-scan` | **Validation** since 2026-11-25 (added the day before; first look 0.11 silent places a page; pages 9–108: part I and chapters 1–14). Dutch translation (Jennifer Weiner, *In Her Shoes*, by Liesbeth Hensbroek, Catherine Smit and Ron de Heer); IA Scribe scan of Prometheus' second printing (April 2003), 360 ppi MRC, GlyphLessFont layer, 396 pages, lent; reference Meulenhoff Boekerij's own e-book (2016), the same translation reset by ZetSpiegel, its text matching the scan at the layer's slip rate (0.15–0.32% CER a band). Pages 9–391: three parts ("I"–"III" over a title), 60 numbered chapters, "Woord van dank", "Verantwoording van de gedichten". Each chapter's first line in small capitals, which the e-book writes as capitals (`Times-SC`); single quotes, read as doubles by the layer; no scene breaks found (the e-book's `ParaOverride-10`–`12` are spacing overrides, checked on the scan). A 2003 setting and a publisher (Prometheus, also Brusselmans') the sets lack. **Copyrighted**, all text in `work/golden/` |
| heldere-hemel | `ia-scan` | **Tuning** since 2026-11-25 (added the day before; first look 0.23 silent words a page once its ligatures were mended; whole, pages 9–98). Dutch, **Flemish author**: Tom Lanoye's novella, the Boekenweekgeschenk 2012 (CPNB, Prometheus); IA Scribe scan (6.5), 360 ppi MRC, GlyphLessFont layer, 104 pages, lent; reference Prometheus' own e-book (Mat-Zet), 0.42% CER against the layer, OCR slips only. A prologue and seven parts, each headed by an italic line ("Deel 1……(duizend kilometer verderop)") over a heading of three lines ("Aan een parachute, / in het Poolse luchtruim, / en in ongenade"), joined into one heading (`heading_lines`, `P_intro` among the heading classes); Belgian places and politics. Single quotes, read as doubles by the layer; fi and fl ligatures as single characters in the e-book. **Copyrighted**, all text in `work/golden/` |
| vele-hemels-boven-de-zevende | `ia-scan` | **Tuning** since 2026-11-25 (added that day; first look 0.09 silent places a page; pages 9–88: parts 1–3). Dutch, **Flemish author**: Griet Op de Beeck's debut (Prometheus 2013); IA Scribe scan (6.4) of the 37th printing (2015), 360 ppi MRC, 276 pages, lent; reference Prometheus' e-book of 2013 via calibre, 0.36% CER against the layer, OCR slips only. Eleven parts (number over title, joined by `heading_lines`, within a file only), chapters headed by the narrator's name in small capitals ("JOS", read "Jos" by the layer), small capitals in the text ("BMX", "IQ"), the layer's "ij" read as "y". Prometheus, like In haar schoenen and Heldere hemel. **Copyrighted**, all text in `work/golden/` |
| the-illustrated-man | `harper-perennial` (witness `avon-1997`) | **Tuning** since 2026-11-25 (added that day; first look 0.12 silent places a page; pages 7–91: the introduction to "The Man"). English, **a short-story collection**: Bradbury, 1951; Harper Perennial Modern Classics printed from Avon's 1997 plates (Avon's scan, the same line breaks, kept as a witness); reference HarperCollins' own e-book (2013, after the 2011 Harper Perennial edition), 0.2–0.6% CER a band, OCR slips only (the capital I read "|" over 500 times, "bis" for "his"). Introduction, prologue, eighteen stories, epilogue as h2; `spaceBreak` scene breaks; drop caps; small capitals written as capitals. Shares its words with the Bantam pair: **always in the same set**. **Copyrighted**, all text in `work/golden/` |
| the-illustrated-man-bantam | `bantam-pathfinder` (witnesses `bantam-spectra`, `bantam-early`) | **Tuning** since 2026-11-25 (added that day; first look 2.41 silent places a page, the poor scan the plan's improvement theme is chosen on; pages 9–82: the prologue to "The Rocket Man"; to 2026-12-11 the slice ran to page 97, through "The Fire Balloons", which the e-book lacks: its 692 lines taught the line-role trees "other", and its 5,897 words, one row, decided a bench by being asked or not). The same e-book against Bantam's 1954 reset in a browned 1960s Pathfinder copy: **a scan whose text layer is poor all through** (6–11% CER a band), the gap the sets had; the introduction left out, as Bantam doesn't print it. Edition differences expected ("any more" against the e-book's "anymore"), to settle as known deviations after the first look. The Spectra printing (clean paper, 1.4–4%) and an older printing are witnesses of the same setting. **Copyrighted**, all text in `work/golden/` |
| the-nature-of-a-crime | `doubleday-1924` | **Training only since 2026-10-23**: line roles (`sorterdata.EXTRA`) and the arbiter (`trustdata.SPECS`), never scored, its Gutenberg punctuation being the transcriber's; without it the retrained arbiter left more errors silent (decisions.md, 2026-10-23). Manifest and verdicts kept for hosted work. **The scan Gutenberg #75172 was made from**; 94 body pages, short; Times OCR layer; running heads |
| de-tunnels | `ia-scan` | **Line-role training only, never scored.** Dutch, Greg Mitchell's non-fiction, translated by Auke van den Berg and Olaf Brenninkmeijer, De Arbeiderspers 2017; IA Scribe scan, lent. Its EPUB is an OCR of a print (calibre, Sigil: 179 line-end hyphens left in, small capitals as "jfk", "BrD"), not the publisher's, so it can't score words; its role labels hold. The trainer takes chapter 12 (pp. 238–270): twelve photo pages with captions, pictures read as garbled text. Headings are bold spans (`heading_prefixes = ["bold"]`). The user is looking for a pair with a retail EPUB to replace it. **Copyrighted**, all text in `work/golden/` |
| steve-jobs | `ia-scan` | **Line-role training only, never scored** (the user, 2026-10-18): its photo insert, pp. 387–402, chapter 43 "Fotokatern". Its words can't be scored: the scan's fifth printing was revised against the e-book's first ("het meest interesseerde" printed, "het meeste belang in had gesteld" in the e-book; first look 2.59 wrong words a page, layer 1.19% CER on pp. 9–100); the role labels hold. Dutch, Isaacson's biography translated by Rob de Ridder, Spectrum 2011; IA Scribe scan of the fifth printing, lent; the retail EPUB (Elgraphic) of the first printing. Probe: layer CER 0.47%, OCR slips only (ë read é, I read l, z read Z), 89 of 89 headings found. The insert follows chapter 20 in the EPUB but is bound in chapter 23 of the print, so a slice holding both misaligns. `el-witregel` ("==") is spacing around letters and block quotes. **Copyrighted**, all text in `work/golden/` |
| de-tuin-van-de-avondnevel | `ia-scan` | **Tuning** since 2026-10-10 (validation before: Kerk and Vuurspel took its place). Dutch translation (Tan Twan Eng, Xander); IA scan of the 2014 paperback, reference the 2013 retail EPUB of the same translation and typesetter. Many italic foreign words. Pages 11–374, chapters 1–26. Bench slice pages 11–97, chapters 1–6 (grown back 2026-10-17). Lending-library scan; **copyrighted**, all text in `work/golden/`. Small capitals ("CT", "KL", "FMS") written in lower case with the classes `kk` and `kk1` (`capital_classes`, 2026-10-11). Scene breaks: `witregel` paragraphs (`break_classes`) late in the book; and `standaard-eerste` opening a scene (118 in all) |
| goede-dochter | `ia-scan` | Dutch translation (Slaughter, HarperCollins Holland 2017); IA scan of the first printing, reference the retail EPUB of the same translation (typeset by Mat-Zet). The cleanest Dutch reference: **tune on it**. Pages 9–508, 25 chapters (a part title, then titled chapters). Bench slice pages 9–99, sections 1–6. Lending-library scan; **copyrighted**, all text in `work/golden/`. Scene breaks are empty `P_plat` paragraphs (`break_classes`) |
| vals-alarm | `ia-scan` | Dutch, 2011, Boersma (Verbum Crime). IA scan of the 2nd printing of the first edition, reference the retail EPUB. **Tune on it**: 48 chapter headings ("Vandaag", "1 Later", "2", "Epiloog") at the top of a new page. Pages 11–302. Lending-library scan; **copyrighted**, all text in `work/golden/`. Small capitals ("BSO", text messages, "TE KOOP") written in lower case with the classes `kk` and `sanskk` (`capital_classes`, 2026-10-11) |
| the-story-of-doctor-dolittle | `stokes-1920` | Tenth printing, same as Gutenberg #501; full-page plates with captions, drawn initials the text layer drops. Bench slice pages 23–88, chapters 1–7 (20 pages with a plate or a drawn initial) |
| de-eerlijke-vinder | `ia-scan` | Dutch, Spit, CPNB Boekenweekgeschenk 2023; IA Scribe scan in **Stella's format** (360 ppi MRC, GlyphLessFont layer, 104 pages); reference CPNB's own EPUB of the edition (via calibre). Pages 12–95, 4 parts ("I"–"IV", the first a drawn numeral the layer lacks). Design Frank August. **Tuning** since 2026-10-11 (validation 2026-10-08 to 2026-10-11), scored whole, with Monterosso: the most silent errors of any ordinary book, to be studied. Lending-library scan; **copyrighted**, all text in `work/golden/`. Scene breaks: `firstline` opens a scene (35) |
| monterosso-mon-amour | `ia-scan` | **Tuning** since 2026-10-11, with its CPNB sibling De eerlijke vinder (a sibling can't validate while the other trains); trust data built that day. Dutch, Pfeijffer, CPNB Boekenweekgeschenk 2022; IA Scribe scan like Stella's; reference CPNB's EPUB, made after the first printing. Pages 9–96, 22 numbered chapters (the layer lacks the small "1"…). Typography Nico Richter: the same CPNB grid as De eerlijke vinder (13.2 pt pitch, ~57 characters a line) but another, lighter typeface. Lending-library scan; **copyrighted**, all text in `work/golden/` |
| reis-om-mijn-schedel | `ia-scan` | Dutch translation (Karinthy, Frans van Nes), **Van Gennep, Stella's publisher**, first printing 2014; IA Scribe scan in Stella's format, 260 pages; reference Van Gennep's EPUB "naar de eerste druk". Pages 11–255, 27 chapter titles ("kop"); its footnotes are in `notes.txt` and left out of the score; the EPUB numbers them `*` … `********`, the print sets one `*` each (`note_mark`, 2026-10-11). **The best stand-in for Stella**: same leading (15.0 pt), no running heads, folio centred at the foot, what looks like the same serif face; Stella's type is ~6% larger on a narrower measure (258 against 278 pt). Lending-library scan; **copyrighted**, all text in `work/golden/`. Bench slice pages 11–99, the foreword and nine chapters (sections 1–10). Scene breaks: `body1rgl` opens a scene (182) |
| the-thief-takers-apprentice | `ia-scan` | **The first modern English scan**: Deas, Gollancz first edition 2010; reference Gollancz's eBook of the edition (via calibre). An older IA PDF: 300 ppi, LuraDocument, **InvisibleOCR** text layer (`pdf.py` reads it). Pages 11–292; three parts ("PART ONE" / "THE THIEF-TAKER") and 42 chapters (number line, name line), each label and title a heading (90); a large first letter on each chapter. Its layer drops some apostrophes and splits the word (`didn t`, `I m`). Lending-library scan; **copyrighted**, all text in `work/golden/`. Bench slice pages 11–84, sections 1–22 (grown back 2026-10-17) |
| afscheid-van-verspilde-tijd | `ia-scan` | **Tuning**, its words only: its paragraph breaks are its EPUB's (`breaks_unlike_print`, 2026-10-23; 107 of the tuning set's ~190 breaks set wrong were its). Dutch translation (Wijkmark, Elke Schütt), Uitgeverij de Rode Kamer, first printing 2011; IA Scribe scan in Stella's format, 132 pages; reference the publisher's own ebook (via calibre), whose dashes are spaced hyphens (`hyphen_dash`). Pages 9–124, 23 bare-numeral chapter headings, some of which the layer lacks; a Times-like face, spaced en dashes, specks read as characters. Lending-library scan; **copyrighted**, all text in `work/golden/`. Bench slice pages 9–70, chapters 1–11 |
| het-geluid-van-bananen | `ia-scan` | **Tuning** since 2026-10-18 (slice 9–101, chapters 1–14), after its first look (0.47 after review); the test set until 2026-10-17. Dutch translation (Temelkuran, Margreet Dorleijn), **Van Gennep, Stella's publisher**, first printing 2013; IA Scribe scan in Stella's format, 328 pages, a library copy with stamps and a catalogue slip; reference Van Gennep's EPUB "naar de eerste druk", set like Reis's. Pages 9–323: three part pages, 28 numbered chapters, 26 footnotes in `notes.txt`, "* * *" scene breaks. Seen in the text layer alone: ç read as g (Tunç), dotless ı, superscript ordinals as °, single quotes as doubles, small chapter numerals missing or "Io". Lending-library scan; **copyrighted**, all text in `work/golden/`. Scored on pages 9–101, Boek 3 and chapters 1–9 of Boek 1 (sections 1–14) |
| metro-2033 | `ia-scan` | **Tuning**, the second modern English scan: Glukhovsky, transl. Natasha Randall, **Gollancz 2010 like Thief-Taker**; IA Scribe scan (2022) of the trade paperback's fifth impression, 468 pages, 374×629 pt; reference Gollancz's eBook of the same year (one impression earlier). Pages 7–464, 20 chapters, each a label line ("CHAPTER 1", spaced sans capitals) and a title (40 headings); `<i>` italics. Typeset by The Spartan Press: spaced en dashes (the EPUB's spaced hyphens, `hyphen_dash`), spaced ellipses ". . ." in print and EPUB alike (the layer reads them both ways), single quotes read as doubles, "I" read as "|", "1" or "P" (`Pll`). Bench slice pages 7–92, chapters 1–4 (sections 1–8). Lending-library scan; **copyrighted**, all text in `work/golden/` |
| de-cipier | `ia-scan` | **Tuning.** Dutch translation (Delaney, Paul Heijman), Van Holkema & Warendorf first printing 2013; IA Scribe scan (2023), 488 pages, 346×566 pt, Garamond set by ZetSpiegel, a library copy; reference the publisher's e-book "naar de eerste druk" by the same typesetter. **No known deviations**: spaced en dashes, single quotes and the ellipsis glyph in both. Pages 9–482: a Woord vooraf, chapters 1–14, "Drie dagen later", Epiloog (17 h1 headings). The layer agrees at 0.21% CER but lacks the numerals 1–9, reads ë as é (`knieén`), hè as hé, drops stress accents (`háár`), and reads the small-capital police ranks as lower case (`pc` for DC). Bench slice pages 9–92, sections 1–4 (grown back 2026-10-17). Lending-library scan; **copyrighted**, all text in `work/golden/`. Scene breaks: `einde-links-ingesprongen` closes a scene (71) |
| artemis | `ia-scan` | **Tuning**, the third modern English scan: Weir, Del Rey (Ebury) UK paperback 2018, second printing; IA Scribe scan, 322×540 pt, a library copy; reference Penguin Books' 2026 e-book of the same UK text, one reissue later. **Known deviation**: the e-book writes "Vetrov" for the print's "Vetrova" (4, verdicts). Unlike every other scan: a serif body with emails set in a bold sans, running heads with the folio, double quotes, unspaced em dashes, spaced ellipses (the EPUB's glyph; folded), and each chapter opening with its number drawn in a circle, an image in the EPUB too (`image_heading`) and absent from the layer. The layer reads sans "I" as "\|" (213 times) and drops apostrophes (`youre`) and accents (`Palacio`). Pages 13–317, 17 chapters. Bench slice pages 13–80, chapters 1–3 (grown back 2026-10-17). Lending-library scan; **copyrighted**, all text in `work/golden/`. Scene breaks: `space_after` closes a scene (40) |
| youre-never-weird-on-the-internet | `ia-scan` | **Validation**, the only English one and a layout torture test: Day's memoir, Touchstone first hardcover edition (2015), **fifth printing**; an older IA PDF like Thief-Taker's (300 ppi, LuraDocument, Times layer), 280 pages, a library copy; reference Touchstone's ebook of the edition, the same copyright page. The printing gap is accepted on the layer: 0.46% CER in every 20-page band, every frequent difference its own. Pictures with their captions and any text in them baked in (a book cover reading "LEARNING" the layer reads as a line; the reference has no words for them, so leaked picture text scores as errors); chapter numbers "- 1 -", titles, bracketed sections ("[ Jesus Loved Me! ]", brackets read as `j`, `!`, `|`) and a subtitle per chapter; lettered hanging lists; running heads with the folio; spaced ellipses. Pages 13–272, the Foreword to chapter 12. Bench slice pages 13–94, the Foreword, the Introduction and chapters 1–3 (sections 1–16). Lending-library scan; **copyrighted**, all text in `work/golden/` |
| de-kerk-van-de-dode-meisjes | `ia-scan` | **Validation**, never trained on. Dutch translation (Dobyns, Theo Horsten), **Ambo\|Anthos**, fifth printing 2012; IA Scribe scan in Stella's format; reference the publisher's e-book "gemaakt naar de vijfde druk, 2012", the same printing. The cleanest pair: layer 0.15% CER. A Proloog, three parts, 44 numbered chapters the layer misreads (`Io`, `Il`, `4I`); small capitals written in lower case (`capital_classes`). Bench slice pages 11–107, sections 1–13. Lending-library scan; **copyrighted**, all text in `work/golden/`. Scene breaks: `wp-platmetwit` opens a scene (32) |
| vuurspel | `ia-scan` | **Validation**, never trained on. Dutch translation (Robinson, Valérie Janssen), **A.W. Bruna** 2004; IA Scribe scan; reference Bruna's own e-book (2009), its colophon the print's. Dated opening and closing sections, chapter numbers the layer lacks, small capitals, the print's dash a spaced `--` in the e-book (`hyphen_dash`); a space before punctuation after italic and small-capital words (`markup_spaces`, 2026-10-17). Its sibling De stilte van de hel (same publisher and translator) validates beside it. Bench slice pages 9–111, sections 1–6. Lending-library scan; **copyrighted**, all text in `work/golden/` |
| de-stilte-van-de-hel | `ia-scan` | **Validation** (2026-10-11), never trained on: Vuurspel's sibling. Dutch translation (McFadyen, Valérie Janssen), **A.W. Bruna** 2006; IA Scribe scan, 368 pages; reference Bruna's own e-book (2009). Two parts with a title each (`deeltitel`), 58 numbered chapters, an Epiloog; small capitals (`capital_classes`). The layer reads the print's opening ‘ as “ about one time in five. A space after small capitals before punctuation or "-agent" (`markup_spaces`, 2026-10-17). Pages 11–363. Bench slice pages 11–101, the parts' titles and chapters 1–13. Lending-library scan; **copyrighted**, all text in `work/golden/` |
| het-laatste-bevel | `ia-scan` | **Validation** (2026-10-11), never trained on; sourced by the user. Dutch (Flemish), Aspe, **Manteau** thriller, first printing April 2013 (typeset by Ready2Print), a library copy; IA Scribe scan (Scribe 4.5), 328 pages. Reference Manteau's e-book with the first printing's colophon, as calibre converted it from Mobipocket: every paragraph a `blockquote` (derive reads one holding no paragraphs as a paragraph), chapters "1"–"16" in `calibre18`, italics `italic`. Pages 9–312, 16 chapters; bench slice pages 9–100, chapters 1–5. Text layer alone on the slice: 0.31% CER (words run together, quote marks). Lending-library scan; **copyrighted**, all text in `work/golden/` |
| verminkt | `ia-scan` | **Validation** since 2026-10-18, scored on pages 7–100 since 2026-10-23 (its reference has no chapters, so the slice's reference is cut where its first and last lines align: `scoring.cut_to_pages`; page 100 ends a paragraph), after its first look (0.49 after review); in no set before; sourced by the user. Dutch (Flemish), De Bruyn, **Manteau** thriller 2004, 423 pages; IA scan of the first printing (ISBN 90 223 1795 1), a library copy. Reference Manteau's e-book (2010) of the **fifth** printing (2007): one text without headings over four files (`leading_text`), "***" between scenes, italic paragraphs `sgc-1`. Checked for edits between the printings (`experiments/probe_printing.py verminkt --ij`): of 111,022 words, the 275 known-word swaps and 239 words only the e-book has are reading slips ("maat"/"maar", "ual" for "u al") and words split over a page; none an edit, so the printings agree. **Its text layer is an old OCR that writes ij as y** throughout ("hy", "zyn"), 1.63% CER: a test of a systematically wrong layer. Lending-library scan; **copyrighted**, all text in `work/golden/` |
| the-strangers-child | `ia-scan` | **Validation** since 2026-10-12 (slice 121–208, chapters 15–23); sourced by the user. English, Hollinghurst, **Picador** (Pan Macmillan, UK), a house no other pair uses: the paperback reissue ("This edition published 2012", ISBN 978 0 330 48327 8, printer's key 1, typeset by SetSystems); IA Scribe scan (2021), 580 pages; reference Picador's 2011 e-book via calibre. The text layer against it 0.32% CER, steady across the book, the differences OCR slips ('I' read as 'T', ‘ read as "). **British house style no other English pair has**: single quotes, spaced en dashes, spaced ". . .". Five parts, each a label ("ONE"), a title and in three a motto on its own page; verse quotations in parts one, three and four, the prose after them going on in the same paragraph; part four holds an interview transcript. **Bench slice 121–208**, chapters 15–23: part two ("Revel") from its label to the end of its chapter 7, no verse but the motto (Sitwell). |
| normal-people | `ia-scan` | **Validation** since 2026-10-12 (slice 146–232, chapters 23–31); sourced by the user. English (Irish), Rooney, **Faber & Faber**, a house no other pair uses: the first edition (2018, ISBN 978 0 571 33464 3, typeset by Typo•glyphix), a library copy; IA Scribe scan (2021), 296 pages; reference Faber's own 2018 e-book made from that edition. The text layer against it 0.07% CER, the cleanest of any pair: it measures structure and false alarms more than reading. **Dialogue has no quote marks**, a style no other pair has (curly single quotes only around words in the narration). Chapters headed by a time ("Three Weeks Later") over a date line ("(FEBRUARY 2011)"), read as a heading of its own; "*" scene breaks (45); emails set as indented blocks and a numbered questionnaire. The epigraph (p. 9) is the reference's untitled first chapter (`leading_text`). **Bench slice 146–232**, chapters 23–31: four dated chapters (January 2013 to March 2014) with 13 scene breaks, the emails and the questionnaire. Lending-library scan; **copyrighted**, all text in `work/golden/` |
| king-lear | `ia-scan` | **Parked** (2026-10-12; no manifest), for when verse and drama come; sourced by the user. The New Folger Library *King Lear* (Simon & Schuster trade paperback, October 2015, ISBN 978 1 5011 1811 1), IA Scribe scan, 404 pages; reference S&S's e-book (978 1 4516 8239 7) through calibre, fonts encrypted, text readable. The glosses sit on the left-hand page keyed to line numbers in the play on the right, not as footnotes; verse with speaker names, line numbers and stage directions in ⟨ ⟩. The play's pages score 6–8% CER, mostly the EPUB's own conventions (⟨ ⟩, "Q1", "~^" in the textual notes), so a fair reference needs its own work. Files in `work/king-lear--ia-scan/source.pdf` and `work/.cache/publisher/king-lear.epub`. **Copyrighted** (the edition's apparatus) |
| het-heft-in-eigen-hand | `ia-scan` | **Tuning.** Dutch translation (Laurens, Renée Olsthoorn), HarperCollins Holland 2015, typeset by Mat-Zet like Goede dochter; reference the publisher's e-book by the same typesetter. Lost stress accents (`haar` for `háár`), `knieén`, quote marks. Bench slice pages 9–92, sections 1–5 (grown back 2026-10-17). Lending-library scan; **copyrighted**, all text in `work/golden/` |
| doodskleed | `ia-scan` | **Tuning.** Dutch, Hartman, Karakter 2015, typeset by ZetSpiegel like De cipier; reference De Bezige Bij's 2017 e-book, the same text as Karakter's line for line. Chapter numbers the layer misreads (`LO`, `T5`, `$3`); small capitals. Bench slice pages 13–96, sections 1–14 (grown back 2026-10-17). Lending-library scan; **copyrighted**, all text in `work/golden/`. Scene breaks: `einde-links-ingesprongen` closes a scene (32) |
| het-ijzige-land | `ia-scan` | **Tuning.** Dutch translation (Flanagan, Laurent Corneille), **Gottmer**, a youth novel; scan of the thirteenth printing (2011), reference Gottmer's e-book after the sixth (2009), the differences reading slips only. A large page (476×789 pt) with large type, a drawn initial opening each chapter that the layer drops (`et was` for "Het was"), chapter labels it mangles (`HOorpstvkK 3`). The e-book numbers chapter 6 "HOOFDSTUK 5", a slip the print doesn't make: an erratum
kept as printed (`keep = "print"`, `chapter = 6`), so the build sets the print's 6 and the
bench scores it so. Bench slice pages 11–104, chapters 1–11 (grown back 2026-10-17). Lending-library scan; **copyrighted**, all text in `work/golden/` |
| het-schaduwhuis | `ia-scan` | **Tuning** since 2026-10-18 (slice 9–91, chapters 1–19), after its first look (0.17 after review) (the user: its stress accents and "wc" are what the arbiter must learn). Dutch translation (Downes, Kees van Weele), **De Fontein**, a house no other pair uses, first printing May 2022; IA Scribe scan (6.4), 340 pages; reference De Fontein's own e-book of that printing. Layer 0.30% CER, every 20-page band 0.23–0.44%: "Tk" for "Ik" (~100), lost stress accents ("ík", "níét", ~40), "we" for "wc" (3), "é€n" for "één". Chapter number and name set as two headings; names in capitals on the scan, lower case under `text-transform` in the EPUB (`capital_classes`). Italics are span classes (`italic_classes`, declared 2026-11-03: before, the reference held none and every italic word the build set counted false). A map (the EPUB's Section-0005) is front matter. Sourced by the user, 2026-10-17; **copyrighted**, all text in `work/golden/` |
| de-geruchten | `ia-scan` | **Validation** since 2026-10-18 (slice 9–97, sections 2–22), after its first look (0.82 after review, its quotes undone) (the user: closest to their own books, Flemish literary 1990s with small capitals; nothing learns from it). Claus, **De Bezige Bij**, first printing 1996; IA Scribe scan (6.1), 232 pages; reference the publisher's 2010 e-book after the 16th printing, cut by the docs session to the first novel (the bundle holds *Onvoltooid verleden* too; manifest). Layer 0.86% CER: single quotes read as doubles, "ze1" for "zei", "1s" for "is"; a handful of edition differences in ~45k words ("sjieker"/"chiquer"), for verdicts. Sections open with a narrator's name in small capitals (`capital_classes`), often mid-page; only the one at p. 98 opens a page within reach. Sourced by the user, 2026-10-17; **copyrighted**, all text in `work/golden/` |
| au-pair | `ia-scan` | **Tuning** since 2026-10-19 (slice 7–99, chapters 1–24), after its first look (0.37 after review); no trust data yet, so scored with the full model. Tuning, so that De laatste roker (same author and publisher, its e-book revised against its print) can train the line roles. Dutch, Hermans, **De Bezige Bij** (Ulysses), 19th printing August 2006; IA Scribe scan (4.4), 452 pages; reference De Bezige Bij's own e-book after the 21st printing (2010, by Peter Verwey), a Kobo file through calibre. No edits found between the printings (word by word, the 2026-10-18 candidate check). Layer 0.38% CER, every 20-page band 0.18–0.70%: single quotes read as doubles, "Ta" for "Ja" (~30), "Te" for "Je", ç lost ("Frangois"), specks read as hyphens that glue words ("zo-maar"), chapter numbers misread ("IO", "I2", "7" for 17) and chapters 1–9 not opening a page. 96 numbered chapters and the author's Aantekening (p. 449). Six stray quotes hidden in white in the e-book (`hidden_classes`); ~30 small capitals ("FNAC", "EDF") in lower case with no class, for verdicts. The print's double marks written as two single ones ("‘‘De keizer", 8 paragraphs): `doubled_singles` (2026-11-17). Sourced by the user, 2026-10-18; **copyrighted**, all text in `work/golden/` |
| de-vergelding | `ia-scan` | **Tuning since 2026-10-20** (first look scored; slice 9–107: the note and mottos, EEN–VIER; no trust data yet, `bench.NO_TRUST_DATA`). Checked and proposed by the docs session (2026-10-18). Dutch, Brokken, **Atlas Contact**, second printing January 2013 (the first's month and ISBN), typeset by Elgraphic; IA Scribe scan (4.5) in Stella's format, 392 pages, a library copy; reference Atlas Contact's own e-book (Elgraphic) after the first printing, through calibre. Layer 0.30% CER, every 20-page band 0.21–0.40%, no edition differences seen. Non-fiction-like, full of dates and numbers in **old-style figures** the layer misreads ("ro" for 10, "r944") and **small-capital acronyms** read half in lower case ("sp", "NsB", "s1Po"), more of both than any other pair. Chapter titles as words (EEN–VIJFTIEN, "ELF" read "EDE"), an end Verantwoording; the note and two mottos before EEN an untitled chapter (`leading_text`); scene breaks before each unindented paragraph (`opening_classes`, 201). Sourced by the user, 2026-10-18; **copyrighted**, all text in `work/golden/` |
| glazuur | `ia-scan` | **Tuning since 2026-10-20** (first look scored; slice 11–101, chapters 1–9; no trust data yet, `bench.NO_TRUST_DATA`). Checked and proposed by the docs session (2026-10-18). Dutch chick lit, Jonkman, **Luitingh-Sijthoff** (no other pair's publisher), 2012, presumably the first printing (no printing line; the e-book's print ISBN); IA Scribe scan (4.5), 280 pages, a library copy; reference the publisher's own e-book after the first printing. Layer 0.57% CER, nearly all of it single quotes read as doubles; then "Ta" for "Ja" (~15), "ilk" for "ik", "e" for "•". Bare chapter numerals (1–24) the layer mostly misses or misreads ("T2", "I3", "EO" for 10), each chapter opening a page; a Dankwoord (p. 273); the dedication (p. 9) left out. Scene breaks before each unindented `el-00-wit-voor` paragraph (`opening_classes`, 50); text messages or e-mails in indented blocks; bold. Sourced by the user, 2026-10-18; **copyrighted**, all text in `work/golden/` |
| vanille-en-andere-smaken | `dbnl-scan` | **Validation since 2026-10-20** (first look scored; slice 9–79: the motto, chapters 1–4 with their subheads and "Verder lezen", the first interview), not tuning: its reference is a rekeying, which the arbiter shouldn't learn conventions from. Checked and proposed by the docs session (2026-10-18; `work/probes/candidates/meul017vani01_01.txt`). Dutch non-fiction, Meulenbelt, **Contact** 1988, with interviews by Ariane Amsberg. **The first image-only scan** (DBNL's facsimile, one JPEG a page, ~380 ppi, no text layer): the build's first reading is tesseract's, so the bench measures the tesseract-first path and the arbiter meets tesseract's slips as the layer's. **The first DBNL reference**: DBNL's transcription of that edition, a rekeying like Gutenberg's rather than the publisher's file. A DBNL slip shows as a disagreement with the build and a verdict settles it, so after its review the share of verdicts against DBNL is DBNL's measured error rate. Tesseract 0.38% CER against it, every 20-page band 0.15–0.71%, no real-word differences; pre-1995 official spelling. DBNL sets the print's spaced en dash as a hyphen (`hyphen_dash`, scan p. 13) and small capitals in lower case (`capital_classes`, "kleinkap"); white lines between scenes as "empty-line" paragraphs (`break_classes`, scan p. 14; 77 breaks). 41 headings (numbers and titles, subheads, "Verder lezen", three interviews); old-style figures; a pen mark on scan p. 21. Sourced by the user, 2026-10-18; **copyrighted**, all text in `work/golden/` |
| na-die-nacht | `ia-scan` | **Held back since 2026-10-23** (`bench.RESERVE`: guarded like a first look, in no run; the user chose to keep it rather than retire it, as a candidate for training data): a sibling of Goede dochter (author, publisher, typesetter Mat-Zet) and Het heft in eigen hand (publisher, typesetter), so only ever tuning, and its look flattered by its twins. Dutch translation (Slaughter, Ineke Lenting), HarperCollins Holland, first printing June 2023; IA Scribe scan (6.5) of the *speciale editie*, 438 pages, body 13–418 (an interview and a "Will Trent-document" follow). Reference the publisher's e-book of that printing, **buyer-watermarked: never out of work/**. Layer 0.42% CER, bands 0.24–0.58%: doubles read for singles, "patiént", small-cap "APD" read "app"; the e-book sets em dashes where the print sets spaced en dashes. A text message before the prologue (`leading_text`): rederive after the code that reads it is merged. Sourced by the user, 2026-10-17; **copyrighted** |
