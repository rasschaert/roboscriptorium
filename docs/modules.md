# The code, module by module

What each module in `src/roboscriptorium/` does, as the code stands now; the one-line map
is in AGENTS.md, why each part is there in [design.md](design.md), the walk through a build
in [how-it-works.md](how-it-works.md). Keep this file true when a module changes.

- `cli.py`: typer app, the entry point; `build` and `review` take a PDF or a folder and run
  `init` first where book.toml is missing (`_book_dir`).
- `config.py`: `Settings`, overridable via `ROBO_OLLAMA_URL`,
  `ROBO_ROLE_MODEL` and the others it lists (`ROBO_READ_MODEL`
  reads quote questions' lines, "" for none).
- `clients/decide.py`: decision models on Ollama's `/v1/systemone` (`for_model`), or
  through token probabilities (`TokenClient`, a model named `tokens:<model>`): the
  question rendered in the layout winnow's makers trained on, sent raw to
  `/api/generate`, and the next token's log-probabilities over the option labels;
  needs no decision capability, so a plain GGUF (Winnow-12B) serves. A `tokens:` model
  named `shisa-de…` is asked in its own makers' layout instead (`ShisaTokenClient`: their
  system line, one JSON object, the options in the question's order, their temperature).
  One named `qwen4…` is asked in Qwen 4's chat layout with reasoning off
  (`Qwen4TokenClient`), an image placed first in the question.
- `clients/llama.py`: imajev, a vision decision model whose trained readout a GGUF
  lacks, on llama-server (`ROBO_LLAMA_URL`); as `ROBO_ALARM_MODEL=llama:imajev-4b` it is the
  OCR check's second vision judge, asked clef's question, a vote for the arbiter only.
  `ROBO_ALARM_MODEL` takes decision models on Ollama too, several comma-separated (a
  panel), `<model>@wide` one asked on the suspect with 40 pt of its line either side
  (`clients/decide.Wide`, `ocrcheck.WIDE`); `ROBO_ALARM_BELOW` asks them only where clef
  is less sure than that.
- `clients/ollama.py`: a thin httpx client for Ollama's own API (`doctor` lists the
  models with it). Decision models answer through `clients/decide.py` (or
  `clients/llama.py`), hosted models through `clients/openrouter.py`; the line readers
  (`readers.read_line`, `readers.transcribe`) post to Ollama's `/api/generate`
  themselves.
- `clients/retry.py`: `patiently`, a local model call tried again after a timeout
  (three tries), so one slow answer from a queued Ollama doesn't end a long run.
- `files.py`: `write_atomic`, how every per-book cache is written (whole or not at all);
  `read_cache` and `write_cache`, a versioned JSON cache with the identity it was made
  with (model, prompt, language, the code that measured it), keeping the `KEPT` latest
  makings of other identities beside it (`kept`), so main and a branch each find their
  own; `load_json`, a cache file a
  crash left empty or cut short read as missing; `code_stamp`, a hash of a module's source
  and the project functions and modules it imports by name, one level deep, which keys the
  measures made on the scan without a model (dash, ellipsis, descent, type, contrast,
  italics, quote and speck marks) so a changed or reverted method never serves another's
  answer; not the text layer (its remake reruns tesseract on an image-only scan, and every
  later stage keys on its lines) nor model answers (hours to remake); the append-only logs; `check_source`, which refuses a source PDF other than the one a
  book's `stages/` were built from (`stages/source.json`).
- `progress.py`: how far a slow stage is. `Progress(what, total, unit)` counts what the
  stage has done and prints the count and the time left at its pace so far to stderr,
  every three minutes, once the stage has run that long: the line, page and tesseract
  readings (`readers`, `pagereader`), the OCR check's pass per judge, each hyphen judge.
- `priority.py`: the user's builds come first. `first(what)` wraps a `build` or a review's
  build the user starts (outside the agent's `robo-*` screen sessions, `STY`): every
  process of those sessions is stopped (SIGSTOP) for its length and continued after, and
  `work/runs/user-active` names it, so `experiments/battery_gate.sh` holds a run that
  starts meanwhile. A request to Ollama paused mid-way gets its answer when it continues.
  `guard()` (`experiments/battery_guard.sh`, in its own screen `robo-battery-guard`) stops
  the same runs mid-flight while the battery is under 30% or the disk has under 5 GB free,
  and continues them once it is back at 50% and 15 GB, checking every 30 seconds; `work/runs/battery-held` keeps the hold across a restart, and a guard started while an older one runs ends it (`work/runs/battery-guard.pid`): quitting a guard's screen can leave its process running, stopping what the new one continues. Under 35% of memory free (`memory_free`, macOS's `memory_pressure`) it unloads Ollama's models (`relieve`): the runs are frozen, their requests in flight get a minute to end, the models are unloaded, the runs continue and reload them; at most once in three minutes (qwen3.8 regrows from 27 to 77 GB in eight). Both leave
  each window's own process (screen's child) running: screen continues a window whose own
  process stops, and the whole window with it.
- `clients/openrouter.py`: a hosted model, named `openrouter:<model>@<provider tag>`
  read by `readers.transcribe`; the key is `OPENROUTER_API_KEY`. As `ROBO_READ_MODEL`
  its readings cache under its own name; as `ROBO_READ_VIA`
  (`openrouter:qwen/qwen3.8-27b@deepinfra/bf16`) it reads in place of the local
  `read_model`, its readings cached under the local name and each listed under `via`
  in the cache, so a later local run reuses them and a reader can tell them apart. A
  decision model's hosted build answers through `decide.HostedClient` (`ROBO_JUDGE_VIA`
  for the judge), its answers cached under the local name with `via`. `experiments/probe_line_reader.py`
  compares it with the local readings of a book.
- `book.py`: a book directory (`work/<book>/`) and its `book.toml`.
- `pdf.py`: reads the PDF text layer as visual lines with boxes; renders pages. An
  image-only PDF, given the book's language, is read by tesseract instead
  (`first_reading`), its words grouped into lines as an OCR layer's are, and kept on
  the page (`PageText.words`): `page_words` serves them where the PDF has none, so
  italics, type styles and the judges' crops measure an image-only scan as they do a
  layered one. The scan's dash and ellipsis style is measured on the PDF's own words only:
  tesseract glues most dashes to their neighbours. A bare
  number far from the rest of its line becomes a line of its own (`_apart`).
- `scanpages.py`: pages a scan holds twice (`repeats`, left out of the body before any
  other stage) or lacks (`gaps`, from a lasting jump in the printed page numbers),
  without a model, or prints too poorly to read (`poor`, 1.5 or more OCR-check suspects a
  line); `Stages.repeated_pages`, `missing_pages` and `poor_pages` hold them and `build`
  prints them (`summary`). The bench leaves a poor page out of its score.
- `page.py`: what a page's layout says without a model, shared by roles,
  flags and reflow: geometry, edge lines, text repeated across pages, sunk
  pages, printed page numbers (and a line holding its page's, `carries_folio`), heading
  labels and numerals, garbled lines.
  "Centred" has two meanings, named apart: `centred_on_page` (loose, chooses
  what to ask the model) and `centred_in_text` (strict, for flagging).
- `roles.py`: line roles via a decision model. A gate picks the doubtful lines
  (page edges, short centred lines), features include cross-page repetition,
  and answers are cached in `stages/decisions.jsonl`. Rules in code then
  override the model where layout settles it; `LineRole.rule` names the rule
  that set a role ("" for the model's own answer).
- `sorter.py`: line roles from trees over layout, type, repetition and the role
  model's answer, in place of `roles.py`'s rules (`ROBO_SORTER=1`, on by default). Its
  copies without each tuning book are scored by `bench`. With a second set of trees
  (`sorter_second`, `work/models/line-roles-second.pkl`, on by default; `ROBO_SORTER_SECOND=` turns it off) a `Referee` settles the lines the two sets call
  differently: the judge, shown the page with the line framed. Text repeated at the edges
  of three other pages, or of one where it holds its page's printed number, is a running head.
- `sorterdata.py`: the trees' labelled lines (golden alignment on the bench's slices and
  a few training-only ones, cached in `work/probes/sorter/`) and the models to save;
  scored and saved by `experiments/train_sorter.py [--save]`; with `ROBO_PAGE_ROLES=1`
  the lines carry the page roles too, cached in `work/probes/sorter-pages/`.
- `pageroles.py`: the read model names each body page's heading and furniture lines from
  the page image and its numbered lines (a line inside one of the spotter's picture
  regions marked so), cached per page in `stages/page-roles.json` under the lines it was
  shown; an input to the trees (`ROBO_PAGE_ROLES=1`, off).
- `lists.py`: bulleted lists found on the scan (`Lists.survey`: a line's first token short, its ink a solid blob at the letters' middle, `bullet`; the lines at its text's indent continue it; cached in `stages/lists.json`), applied to the pages before reflow (`apply`: the bullet's token out, the item opening a paragraph with `Line.item`, the line after a list opening one); `markers` for the review, which leaves a doubt about the bullet alone unasked (`scoring._only_bullet`). `epub._listed` sets runs of items as `<ul class="square|disc">`.
- `scenes.py`: scene breaks lost at a page turn. At each turn where a sentence ends and the next page opens on the margin of a book that indents, with no break or chapter there (`turns`), a decision model (`ROBO_SCENE_MODEL`, Shisa DE-1 by default) reads six lines either side and says new scene, a letter or document set in, or the same scene; at `ASK_AT` (0.5) or more the line is a review question (`Stages.scene_lines`, reason "scene", `Flag.across` the page before's last line, shown above the crop). The answer "scene" sets `Line.scene`, which `reflow` honours as a break; nothing is set without an answer. Answers cached in `stages/decisions.jsonl`.
- `reflow.py`: lines → blocks (headings, paragraphs; indents, punctuation spacing),
  lines joined by `hyphens.join`, a single-quoted book's misread openings and an old
  layer's closings mended by `quotes`. Without roles it falls back to a footer heuristic.
- `scanstyle.py`: the book's dash and ellipsis as measured on the scan (`guess`,
  `measure_ellipses`, cached); a dash found through the PDF's words or, on an image-only
  scan, its first reading's, each stroke measured across its line's height; `typography.py`
  sets the text in the style found. `measure_descent`: how far ink hangs below
  the text layer's baseline-ending line boxes, as a share of a line, cached in
  `stages/descent.json`.
- `ink.py`: `threshold`, the grey level between ink and paper (Otsu), for the italics,
  type and scan measurements.
- `hyphens.py`: lines joined across their ends (`join`). A line-end hyphen stays or goes
  by evidence in order: the book's own spelling (`spellings`, over the whole body: `pipeline._book_spellings`), the word list, a capital
  after the break, the parts beside an inner hyphen, then `Compounds`, the judge
  (`judge_model`) and the panel (`hyphen_judge`) asked whether a hyphen nothing else
  decides is the word's own, and `Learned` (`hyphen_learned`, trained by
  `experiments/train_hyphens.py`, a copy without each tuning book for the bench) deciding
  from their chances and the book's signs (`features`), its answers cached by the hyphenated word in `stages/compounds.json` (the pipeline collects a book's undecided words first, `Compounds.collect`, and each judge answers them all in turn, one book at a time on the machine, its answers saved as they come, each judge's under its name, so a cache serves any panel that includes it and a panel asks only the judges it lacks; the judge alone
  asks only in English books, the panel in Dutch ones too, about plain words only
  (`Learned.plain`, kept at `DUTCH_CUT`, else `vowel_clash`), `asked`;
  docs/design.md; without `hyphen_learned` the judges' chances are averaged); in a Dutch
  book asked by no judge the fallback is `vowel_clash`, the hyphen kept where the vowels beside the break would read as one
  sound joined ("controle-" / "experiment"). A break that dropped a Dutch
  diaeresis ("democratie-" / "en") is joined with it when the word list knows only
  that form (`_diaeresis`).
- `ir.py`: the IR (`Document`; `Paragraph` and `Heading` with `SourceRef`s back
  to page lines, a heading's `shown` being its parts as the EPUB sets them, a paragraph marking a scene break before it; `Figure` with its image file, page box and caption).
- `figures.py`: the pictures in the book. The layout model's figures on body
  pages (≥ 0.5) unless a human answered them as something else; trimmed
  where a caption overlaps; sideways plates turned upright (the human's turn,
  else the quarter turn in which the caption reads); captions from the
  human, else a sideways caption's reading. Each goes after the last block
  that starts above it; JPEG at 300 dpi, at most 1600 px.
- `epub.py`: IR → EPUB 3, hand-written with zipfile (no ebooklib). `keep_dated` keeps each
  build's EPUB in `work/<book>/epubs/` (`<book>-YYYY-MM-DD.epub`, the time added for a
  second that day) unless it holds the same book as the latest copy (`build` and the
  review's rebuild call it), so an earlier build stays to compare against.
- `pipeline.py`: runs the stages for one book and caches artefacts under `stages/`:
  the text layer in `textlayer.json`, the finished IR in `document.json`, and each
  stage's own cache named under its module.
- `docs/pipeline.d2`: the diagram of the stages and the model behind
  each; kept current under the standing rules.
- `experiments/`: probes for comparing models and settings, the trainers of the trust
  and line-role models (`train_ocr_trust.py`, `train_sorter.py`), the bench's tools
  (`golden_overview.py`, `chapter_pages.py`) and the run helpers (`detached.sh`,
  `timed.sh`). They use `golden.scoring`, never the CLI's private helpers.
- `experiments/tryout.py`: a candidate model tried for a role (reader, judge) on a frozen,
  versioned set (`tryouts/<role>-v<N>.json` in git, crops in `work/tryout/`), against
  the model playing the role; results in `tryouts/results.jsonl`. The screen before a
  trust-data rebuild and `bench`.
- `golden/`: golden books. `manifest.py` (scans, fetch with sha256 check),
  `gutenberg.py` (derives the reference text from a Project Gutenberg EPUB),
  `epub.py` (from a publisher's EPUB: headings by tag or class prefix),
  `se.py` (derives Standard Ebooks' text, kept for later style work),
  `reference.py` (reads the reference chapters, with their italic words),
  `signals.py` (whether a pair still measures the pipeline: layer CER and unplaced
  lines against the reference, printed by `bench`), `notes.py` (a reference's footnotes, `notes.txt` from the manifest's
  `note_classes`: the scan's footnote lines are left out of every score),
  `align.py` (labels a golden scan's text-layer lines with the reference words they
  hold, and their role: heading, body or furniture), `scoring.py` (a golden spec
  `work/<book>[:pages[:chapters]]` built and scored: `build` gives the build, the
  reference with verdicts applied, the remaining differences and the review's
  questions, those with no readings given the read model's reading of their lines or
  region; `scored`, `verdicts`, `reference`, `questions`, `page_range`; a page slice that
  names no chapters is scored on the whole paragraphs its pages hold, the reference cut
  where its lines align (`cut_to_pages`); what `eval`,
  `quality`, `review`, `bench` and the experiments share).
- `evaluate.py`: CER, WER, paragraph F1 and scene breaks (found where the reference has
  one, and set elsewhere) against a golden reference. Typography
  the EPUB may set differently (quote and dash glyphs, an ellipsis glyph or spaced
  dots, joiners) is folded on both sides and counted per side (`folded_*`, printed
  by `eval`), so a pair's convention gap is visible, not silent. Headings are scored as
  the EPUB sets them (`Heading.shown`).
- `disagreements.py`: where output and reference differ, located on the scan;
  clearly garbled output and whitespace-only differences are auto-resolved; the pages
  of paragraph breaks set wrong (`break_errors`) and of words whose quote marks, dashes
  or ellipsis are set wrong (`glyph_errors`, the kinds a reference can speak for from
  `glyph_kinds`). `only` keeps the places a list of error rows names, auto-resolved ones
  too (`review --only`).
  Verdicts (what the scan prints, plus a mistake category) are stored per scan
  and patched into the reference by `eval`.
- `errorlog.py`: a bench run's errors, one row each, written beside its record
  (`work/bench/<run>.errors.jsonl`, as they quote the books): book, page and lines,
  kind, size, both sides with context, whether a question catches it, and two hints at
  its origin (did the text layer already read it so: kept, made, lost, unclear; the OCR
  check's decision on its lines). Rows are keyed by the reference words with their
  context, like verdicts, so `diff` sorts two runs into fixed, made and kept, and
  `roboscriptorium bench-diff <old> <new>` prints them by cause, book and origin with
  examples; `bench` prints the one-line sum after its comparison. Each row has a `cause`
  (`errorlog.cause`, from its two sides alone: stress accent, diaeresis, glued or split
  words, compound hyphen, quote missing or extra, quote glyph, punctuation swapped,
  letters misread, missing or extra text, …), the record keeps each book's wrong words
  by cause, and `bench` and `bench-diff` print each cause before → after over the pages
  both runs scored, with its interval (`bench.by_cause`).
- `bench.py` (`roboscriptorium bench [tuning|validation|quick|first-look]`): **the** measure for a
  change. Its books are built and scored in parallel processes (`workers`, one fewer than
  the cores, `ROBO_BENCH_WORKERS`); a book whose build fails is built again alone after
  the others, and one failing twice is left out of an "incomplete" record that names it. Pinned golden slices per set (`FIRST_LOOK` guards the first-look set and
  `RESERVE`, pairs held back), scored with `evaluate` and `quality`,
  saved whole to `work/bench/` (commit, settings, decider, model versions,
  per-page counts, paragraph breaks set wrong among them) and compared with the
  previous run page by page (or `--against` a named one), naming any setting the two
  were made with differently (`bench.settings_changed`): an experiment's run with
  other settings is the next run's default baseline. One test decides: "after review", each book of the set
  weighing the same, must improve at the low, mean and high slip rate, or the
  paragraph breaks set wrong must fall, with neither clearly worse at any slip rate,
  and no book may get worse by ≥ 0.05 wrong words or breaks per page on the mean with
  its 99% interval above zero (a veto); the per-book intervals are diagnostics, and so are the paragraph-F1 changes it prints beside the test (`bench.structure`); heading and italic errors over all books (`heading_errors`, `italic_errors`) are in the verdict, which the word counts can't see. A tuning book is
  scored with the trust model trained without it
  (`ocr-trust-without-<book>.pkl`, written by `train_ocr_trust.py --save`). "After review"
  adds, per question asked, the reviewer's own slips (`quality.slip_rates`, a Beta
  posterior from 10 wrong of 100 checked answers, Stella's and Goede dochter's reviews
  pooled) and the reviewer's time (`quality.QUESTION_COST`, 1/20 of a wrong word),
  recomputed from the saved counts when two runs are compared (`bench.after_review`). Run it before and after a change; cite its
  starred lines, not single CER figures.
- `quality.py` (`roboscriptorium quality book[:pages[:chapters]] …`): what a
  reviewer is left with. Wrong words per page before review and left silent,
  with every question and at budgets of 0.25, 0.5 and 1 question per page
  (questions ranked by how often their kind caught an error in the *other*
  books given), each with a 95% bootstrap interval over pages; the silent
  errors by kind (punctuation, quotes, letters, word breaks, missing words…). An error
  counts as asked when a question covers its lines and, for a question about one place,
  shares a word with it; a question also catches the word broken at its line's edge
  (`catches`, `_across_break`).
- `pagekinds.py`: what kind of page each page of a scan is, for `init`: cover, blank, title,
  colophon, foreword, text, afterword, ads … Signals first (a page's words, number-only lines,
  centred lines, the name its first lines carry), a decision model (`role_model`, asked
  `QUESTION` with the page image) for the `EDGE` pages at either edge and on inward until
  `RUN` pages in a row go into the EPUB (at most `WALK`), cached by page; walking in from
  the back it is told how dark each page's ink is beside the book's text (`with_ink`,
  `ink_shares`: a blank leaf showing the other side's print reads as text to the layer); `after_title` keeps out
  what comes before the front's last title or copyright page the model is sure of; `run_on` carries
  the text past either end over pages that open on one of the book's running heads
  (`running_heads`) and hold more than it. `ends`
  is the first and last page whose kind goes into the EPUB (`fate`); `page_label` names a page by
  both numbers, "PDF page 9 (the page prints 7)", the PDF's own (what `body_pages` and `--pages`
  take) and the printed one, or says the page prints none.
- `bookinit.py`: a book's setup drafted from its PDF alone (`roboscriptorium init <pdf>`): the
  language (the word list that knows more of the text's words), the cover, the title page's lines
  and the two ends of the text proper; writes `book.toml` (or `init/book.toml.draft`),
  `init/report.md` and `init/ends.png`, the pages around both ends with both their numbers. The read
  model also reads the title, author and translator off the title and copyright pages
  (`read_front`); they go in the draft marked to confirm, and both ends are always shown for
  confirmation. Where there is a font folder the typeface is matched (`rendercheck.match`) and
  drafted as `typeface`, with the faces it was chosen among in a comment and in the report.
- `flags.py`: regions a human should check, i.e. what isn't plain running
  text: headings, lines dropped mid-page or without the model being sure,
  garbled text, centred or set-apart lines. Page furniture (repeated running
  heads, printed page numbers) isn't flagged. With layout regions it also
  flags pictures, captions, titles that aren't headings, and text the text
  layer lacks (one region per page, as an area rather than lines), and a line's height
  of white space inside a sentence, where the layer lost a line (`lost-line`).
  `asked` makes the lines holding given words regions too (`review --find`).
- `faint.py`: body pages scanned too faint to read (Afscheid's and 11/22/63's
  washed-out pages): the grey levels between the paper and the ink inside the text
  layer's line boxes, at 60 dpi, cached in `stages/contrast.json`; a page with words and
  under 30 levels (printed pages measure 50 or more, washed-out ones under 10). On scans
  only (`Stages.faint_pages`); `flags.find` makes such a page one `washed-out` region,
  and the OCR check leaves it out (its readers invent fluent text on faint crops).
- `quotes.py`: in a single-quoted book (`single_quoted`) a “ no ” closes is a misread ‘
  (`open_single`); an old layer's `'` closing a `"` is mended (`close_quotes`). `curl`, the straight quotes and apostrophes left from the text layer
  curled by their place after the answers (feet, inches and marks spaced on both sides
  stay); places where a paragraph's curly quotes don't pair up (a lost
  opening ‘, a lost closing ’, also at a paragraph's end before one that opens with a
  quote), apostrophes, Dutch `’s`, plural possessives and nested quotes aside; and
  speech closed on a letter at a paragraph's end (a lost stop); a mark left open right
  after a word is placed where it stands, not at the end. Found on the
  text before a human's answers (`Stages.quote_lines`) and flagged as `quotes`.
  `duel_readings` turns those places, found on the layer's own paragraphs, into readings
  of their lines for the OCR check (readers `quotes`, `quotes-open`; `ROBO_QUOTE_READER=1`,
  off); a paragraph judged so is left out of `quote_lines` (`pipeline._dueled`).
  Each such line (short ones too) is read by `read_model` (qwen3.8) with the book's
  typesetting in the prompt (`style_prompt`: quote marks, ellipsis, dashes); its
  marks on the OCR-checked line's letters (`proposed`) become the question's second
  reading (`Stages.quote_readings`, `pipeline.proposals`). The readings are cached with
  the OCR check's third readings in `stages/third-reading.json`, under the same model
  and prompt.
- `layout.py`: DocLayout-YOLO regions per page from the page image, cached in
  `stages/layout.json`; run on every build when the `layout` group is installed
  (`layout.available`). Picture-only pages are also run turned a
  quarter, to find captions printed sideways.
- `typestyle.py`: each line's type relative to the body text, measured on the
  page image (no model): size (tallest letters to baseline), stroke width, ink
  width per letter, capitals; cached in `stages/type.json`. `groups` gathers
  display lines (larger or capitals) set alike in one place on their pages;
  `roles.py` lets such a group share the role most of it got.
- `italics.py`: italic words, from each text-layer word's stroke slant on
  the page image (no model; scans and born-digital PDFs alike), marked on paragraphs by aligning their
  words with their source lines'; cached in `stages/italics.json`. The EPUB
  sets them in `<i>`; `eval` scores italic words. A slant counts from the page's
  upright (`_upright`); a word leaning alone on few stems needs `LONE_AT`, a run's
  neighbours reach over line ends (`_italic`). `uniform` sets a motto's or
  dedication's lines in one type where all but one word agree. The trees in
  `work/models/italics.pkl` decide instead of the cuts (`ROBO_ITALIC_TREES=0` for the cuts) (`Trees`, `features`, `decide`; trained by
  `experiments/italic_words.py --save`, a copy without each tuning book for `bench`).
  With a second set (`work/models/italics-second.pkl`, `ROBO_ITALIC_SECOND`) and a judge
  (`ROBO_ITALIC_JUDGE`, clef:27b), the words the two disagree on are the judge's to
  settle on the line's crop (`settle`), its answers in `stages/decisions.jsonl`.
- `missing.py`: printed lines the OCR layer lacks (bare chapter numbers,
  page numbers, short lines of dialogue). A layout region about one line tall
  (up to five above a sunk page's text, where Artemis draws its chapter numbers in a
  circle) with no text-layer line in it is read by glm-ocr and added to a copy of the
  page in reading order, before the line roles; on a sunk opening the spotter boxed
  nothing on, its usual box over openings, where that place holds ink (`openings`);
  above a sunk page's text the layer's short junk in a drawing counts as no line (`_junk`);
  a slot about a line tall between two layer lines that holds ink (`slots`), from which
  a line of dots is taken ("‘...’", a silent reply both layer and spotter lose) or words
  as long as a line of the page (`SLOT_FILL`),
  with the quote marks its ink shows where glm-ocr reads bare dots (`quoted`), and kept
  as body past the line roles (`slot_lines`); the lines of a text region several lines
  tall that holds no layer line, and lies in no larger region that does, found by its
  ink's rows (`blocks`);
  where glm-ocr talks instead of reading (`talk`), the read model's reading of the box
  is taken if it reads as a number; figures, captions and regions
  a human answered are left alone. Scans only; cached in
  `stages/missing-lines.json`. Review answers find their lines again by text
  when lines are added above them.
- `readers.py`: the readings of a page's lines besides the text layer: each line's crop
  (`line_boxes`, `crop_span`; `grown_to_ink` widens a box to ink the layer cut off at a
  line's ends), read by glm-ocr (`read_line`), the read model told the
  book's style (`transcribe`) and tesseract (`tesseract_readings`), each cached per book
  keyed on a line's page, text and box (`line_key`); a region without lines (a line the
  layer lacks) read as one line (`region_readings`, `stages/question-readings.json`);
  Cyrillic transliterated (`ocr.latin`). `own_span`: a crop of a line that stops at the
  line above's descenders and the box below, for the judges and the render judge
  (`crop_descent`).
- `ocrdoubts.py`: the OCR check's suspects as review questions, one place (`doubts`) or a
  whole line with every source's version (`line_doubts`).
- `ocrcheck.py`: checks a scan's OCR layer (born-digital PDFs are skipped)
  against glm-ocr's reading of each body line's crop (short lines too) (`ROBO_OCR_MODEL`),
  cached in `stages/second-reading.json`, tesseract's of the page (both on a side thread
  while Qwen reads), and
  `read_model`'s (qwen3.8) of the crop, told the book's typesetting
  (`stages/third-reading.json`; readings by another model or prompt are kept aside
  in `third-reading.<hash>.json` and come back when asked for). A version that only turns
  the line's closing comma into a stop, or only adds one after its last word, before a
  lower-case line, or adds one inside the line right before a lower-case word no reading
  disputes, is dropped (`line_end_stop`), unless the book abbreviates the word
  (`abbreviations`); so is one that accents one letter of a doubled a, o or u
  (`half_accent`) or brings in `~`, `^` or `|` (`garbled`), or only reads one of the
  layer's h's as a b (`b_for_h`), one of its "ij"s as u, ui, y, ii or i (`ij_misread`), or a
  quote mark where print never sets one, gluing two words or a closing ’ opening one
  (`quote_misread`). Where a
  line's readings differ, clef picks from
  the crop and winnow (`ROBO_CHECK_MODEL`) from the sentence. The judges answer one at a
  time over the whole book (each other judge a `_Later`, answering from the cache or with an
  uncached nothing), then a last pass decides from the cache: four judges don't fit in the
  GPU's memory at once. The learned trust
  (`quote_misread`). A span's versions gain an all-capitals one for a short word mixing
  case (`_capitals`: "vTM" → "VTM", "LC1" → "LCI"; a number stays one). With
  `ROBO_LOWER_CAPITALS` (on) a short lower-case piece no reading disputes ("ss", "usb-stick",
  "u-bocht") is a suspect of its own, its capitals the other version (`capitals_doubts`,
  `capital_pieces`, the book's word counts from `book_words`), and a disputed span's
  reading with such a piece gets it in capitals as one more version (`capitals_versions`:
  "ver" against "vcr" gains "VCR"). With `ROBO_ELISION_OFFERS` (on, Dutch books) a disputed
  span's reading that opens a word on one mark and an elision ("’t", "‘t", "°t") after
  punctuation or at the line's start gains the quote's mark and the elision's together
  ("‘’t Is"; `elision_versions`), which no reader reads. Where a line's readings
  differ, clef picks from
  the crop and winnow (`ROBO_CHECK_MODEL`) from the sentence. The learned trust
  (`trust.py`, on by default) then fixes, keeps or asks, its substitution table
  extended with the book's own answers (`corrections.answered`, `trust.with_answers`);
  an asked place whose kind of change its readers were reliably right about in those
  answers is decided (`trust.book_buckets`, `by_book`). The fixed rule
  (`ROBO_OCR_TRUST=0`, `_choose`) applies a version when both judges pick it with clef
  ≥ 0.3 (`SURE`), or clef alone picks it with ≥ 0.5 (`SURE_ALONE`) where the versions
  differ only in punctuation, dashes or spacing; anything else becomes an `ocr-doubt`
  review region. Fixes go into a copy of the pages before reflow. Tesseract's page
  readings are cached in `stages/tesseract.json`.
  The judge is `judge_model` (clef:27b, `ROBO_JUDGE_MODEL`), not the role
  model; it is told the book's typesetting (`quotes.style_note`) and sees the
  versions set off by ⟨ ⟩. Its answers are cached in `stages/decisions.jsonl`, keyed on
  the crop's zoom and padding too (and a readout model's readout). Suspects are saved to
  `stages/ocr-check.json`; `eval --no-check-ocr` skips the stage.
- `pagereader.py`: glm-ocr (`ocr_model`) and Qwen (`read_model`) read each body page
  whole (`read_page`, glm-ocr streamed and cut where it starts over), cached per page in
  `stages/page-reading-<reader>.json` under the model, prompt and size. `split_lines`
  aligns a reading's words to the layer's page-wide and gives each line its words, a word
  broken over a line end cut where the layer cuts it. With `ROBO_PAGE_READERS=1` the
  OCR check gets them as the readings `glm-page` and `qwen-page`; the arbiter must be
  trained with them (`trust.Trust.readings`), or the build stops.
- `lexicon.py`: a language's word list, unpacked from tesseract's own model
  (`<lang>.traineddata`'s LSTM word DAWG: Dutch 478k words, English 338k) into
  `work/lexicon/`, and which one of several readings it knows all the words
  of. Word breaks, line-end fragments, stress accents and words without a
  vowel get no verdict. The OCR check records its pick as a vote ("word list",
  shown in the review) but doesn't act on it.
- `trustdata.py`: the arbiter's training data and saved models. `SPECS` are the golden
  books and slices it is built from (a tuning book left out is in `bench.NO_TRUST_DATA`,
  which a test keeps in step); `load` builds or reads a book's rows, each suspect's
  versions labelled by the aligned reference, set back as printed where the book's
  errata correct it (`as_printed`; Stella's by the user's answers);
  `usable`, `rows_of` and `trainable` pick what trains, the validation books and first looks
  never; `models_to_save` trains the model the pipeline uses and a copy without each
  tuning book, each kept in a staging folder (`stage`) as it finishes, or a `shard` of
  them beside other processes (`train_ocr_trust.py`'s `ROBO_TRAIN_SIDE_BY_SIDE`). Run by `experiments/ocr_trust_data.py` and
  `experiments/train_ocr_trust.py`, which also scores the model leaving each book out.
- `trust.py`: learned trust for the OCR check. A model (shallow gradient-boosted
  trees) scores each version of a suspect from the judges' picks and confidence,
  which second readings read it, the word list, the kind of difference and a prior
  for its exact substitution (`pair`: how often `|`→`I` was the print in the training
  books, pairs seen in two books or more, saved with the model);
  the least sure suspects are asked up to `ROBO_OCR_QUESTIONS` per page, except
  one whose best version is right with a chance of `ROBO_OCR_ASK_BELOW` (0.93) or more
  (its sureness calibrated on books it wasn't trained on, `trust.sureness`); the rest take
  their best version. The budget is book-wide (questions per page ×
  pages), so a bad page can take more than one. On by default (`ROBO_OCR_TRUST=0`
  for the fixed rule); a missing model, or one saved for another version or
  feature width (`MODEL_VERSION`, `FEATURES`), stops the build. It reads the judges by
  seat (vision, text, then each second vision judge); a panel of more second judges
  gets more seats (`trust.SEATS`, 3, and up; `trustdata.seats`), recorded with the model. The model lives
  in `work/models/ocr-trust.pkl`, trained by `experiments/train_ocr_trust.py
  --save` on the tuning books' suspects, never the validation ones (it refuses while a
  tuning book's data is missing or built before the current readings)
  (`experiments/ocr_trust_data.py`). Training uses only the votes of the judges the
  settings name. An ablation (another reader set, say) keeps its data and models apart:
  `ROBO_TRUST_DATA` for the data folder, `ROBO_OCR_TRUST_MODEL` for the model, whose
  leave-one-out copies sit beside it.
- `trust.offered`, `trust.merge_offers` (`ROBO_OFFER_TRUST_MODEL`, `work/models/ocr-trust-offers.pkl`): a second arbiter's
  decisions for the suspects that hold an accent offer (a version no reading has that is
  ours but for its accents), the first arbiter's for all others (docs/design.md).
- `accentmarks.py`: accents every reader drops (`ROBO_ACCENT_DOUBTS`, on). For each word of a
  Dutch book's line no reading disputes, the word with an acute on each vowel group
  (`stressed`) scored on the scan by that mark alone (`rendercheck.mark_fit`, through the
  judge `render`'s typeface); at `CUT` or more the marked word is one more version for
  the OCR check (`Marks.doubts`, beside `ocrcheck.capitals_doubts`). Fits kept in
  `stages/accent-marks.json` by typeface.
- `speckmarks.py`: a speck read as punctuation (`ROBO_SPECK_DOUBTS`, on). `picture`
  cuts the mark a token ends on out of its strip (the last run of inked columns within
  the word's own rows; a mark touching its letter gives none); `Specks.survey` measures
  every comma, semicolon and colon of the body against the book's usual picture of that
  mark (`unlike`, `odd_pictures`) and keeps, for each `CUT` or more apart, the token
  without the speck's part (`lesser`: the comma lost, ";" a comma, ":" a stop);
  With the word list, `parted` also offers two known words a mark joins into no word
  ("je'vader"), unless the book has the form `REPEATS` times.
  `Specks.doubts` offers it on an undisputed token, beside `accentmarks.Marks.doubts`.
  Offers kept in `stages/speck-marks.json`.
- `quotemarks.py`: the outer mark of a nested quotation every reader drops
  (`ROBO_NESTED_QUOTES`, off). `span` measures the raised ink at a word's edge on the
  scan against the line's height; `Nested.survey` takes the book's double-mark width from
  the edges the layer and every reading set double, and which mark its quotations are set
  in; `Nested.doubts` offers the nested version (`nested`) where a double-marked edge of
  an undisputed token is `RATIO` times that width, beside `accentmarks.Marks.doubts` in
  `ocrcheck.check`'s `marks`. Kept in `stages/quote-marks.json`.
- `rendercheck.py`: render and compare, the judge `render` among the second vision
  judges (`ROBO_ALARM_MODEL=…,render`), and `render-mark` (`MarkJudge`, off), which votes
  only where the versions differ by a mark over the same letters (`mark_differ`). Where the versions differ in letters beyond case and in no mark (`italic_tells`), each is drawn in the face's italic too. `match` finds the book's
  typeface in the font library (`ROBO_FONTS`, `work/fonts`): 240 lower-case words of
  the text layer cut out along their ink, every font on 40 of them, the best 40 fonts
  on all, and of the best five text cuts (not bold or italic) the one that draws 150
  plain words best as the judge fits them (`near_ties`, `word_strips`, `place_fit`),
  kept with its ink spread, the book's type size and the faces it was chosen among in
  `stages/typeface.json`; book.toml's `typeface` (a file of the library, drafted by
  `init`) is taken instead (two to five minutes a book, once, whatever slice is built; `experiments/match_typefaces.py` does it ahead of a run). `Judge`
  answers `ocrcheck._decide`'s question from the suspect's page and box: the ink
  between the blanks around the layer's words there, each version drawn (`drawings`)
  and laid over it at the best position and stretch (`fits`), the best fit's letter as
  its pick and `sureness` (a logistic model of the fit and its margin) as its confidence. No pick where the layer has no words. Its
  answers are cached with the others, keyed by the typeface and size.
- `contextjudge.py`: the context judge, off unless `ROBO_CONTEXT_MODEL` names a model, and only where the arbiter is at
  least `ROBO_CONTEXT_MIN` sure of its likeliest version (default 0).
  After the arbiter, each suspect it would ask (but one no judge saw a version of) goes
  to a thinking model with the lines around it and the place marked; its answer is held
  to the versions' letters (`OllamaClient.choose`, structured output). Where it picks
  the version the arbiter holds likeliest, the suspect takes that version instead of
  being asked. A judge that thinks past 10,000 tokens, or doesn't answer within the
  client's timeout, leaves it asked (a timeout uncached, so a rerun asks again). Answers
  are cached in `stages/context-judge.json`, keyed by the prompt.
- `typography.py`: the book's ellipsis style (`…`, `...` or `. . .`, with or without a
  space before): its gaps measured on a scan (`measure_ellipses`, cached in
  `stages/ellipsis.json`; the dots and the blanks before and between them against the
  line's word gaps), its glyph or dots read in the text layer (`guess_ellipsis`, alone
  when too few ellipses can be measured), combined by `scanned_style`; or set in
  `book.toml` (`ellipsis`, `ellipsis_space`). It is set on every three-dot ellipsis in the output (no-break
  spaces); four dots and an ellipsis opening a quote are left alone. And the
  book's dash style (en or em; no, thin or word spacing),
  from `book.toml` (`dash`, `dash_spacing`) or, on a scan, measured on the page
  image (the stroke's length against the line's letter width, its gaps against
  the gaps between words; cached in `stages/typography.json`, and printed so a
  human can settle it). Every dash between words in the output is then set that
  way (a no-break space before it, narrow when thin); number ranges and hyphens
  stay. The OCR check doesn't raise dash kind or spacing as a doubt. And a printed
  blank, a rule standing for a withheld word ("het __plein"): where `book.toml` sets
  `blank`, every run of underscores becomes it (`blanked`). A rule the layer reads as a
  dash, or leaves out, is a review question (a dash glued to a word can be the book's
  own).
- `ocr.py`: `latin`, a reading's Cyrillic letters transliterated (the line and page
  readers' output goes through it); tesseract on a page region, for drafts a human corrects (text the
  text layer lacks, or reads as scraps because it is printed sideways).
- `initials.py`: guesses the letter of a decorated initial: the letters that
  make the word beside it a word (book vocabulary plus the system word list),
  then the role model picks among them from the drawing.
- `corrections.py`: a human's answers about regions (text, heading, drop,
  image, initial, caption, optionally the text as printed and the turn that
  makes the region upright; typed text for a missing region is
  inserted where the region sits, blank lines separating paragraphs), stored in
  `work/<book>/review/regions.jsonl` and applied to the line roles on the
  next build.
  It also takes answers about one place in a line (`Flag.span`):
  an answer changes only that span, so several answers about one line, and the
  OCR check's own fixes elsewhere in it, combine (`apply(..., fixes)`). A break
  hyphen's place is asked across the break (`Flag.joined`: "dankbaar" or "dank
  baar") and answered back as the hyphen or none.
- `errata.py`: the edition's departures from its print, misprints the reviewer chose to
  correct, in `work/<book>/errata.toml`: each the page and the printed words, with the
  words as they should read. Applied to the reflowed running text and notes together
  (`apply`), where a printed word broken across lines is whole; quote glyphs match either
  way. An erratum whose words its page holds not exactly once stops the build
  (`Unmatched`). The review writes one from a line and its correction (`from_line`: the
  words that differ, grown by words of the line until unique on the page) and keeps one
  per printed words (`save`). One kept as printed (`keep = "print"`: an edition slip the
  book must not copy) leaves the build alone; `as_printed` sets the reference back to the
  print, in paragraphs and headings, placed by its `chapter` where the edition's words
  occur twice: for every erratum in the trust data's labels, for those kept as printed in
  the reference every score reads (`scoring.reference`, the line-role data).
- `footnotes.py`: the footnotes at a page's foot (`lines`: below the text, in type under
  0.78 of the body's and lighter than 1.2 of its strokes, opening on a mark or on a
  quote glyph the layer read for a star, mostly words), given a role reflow leaves out (`with_notes`, by `Line.source` on corrected
  pages), collected into `ir.Note`s from the checked and answered pages (`collect`), and
  linked to the paragraph carrying the mark on their page (`link`, `Paragraph.notes`).
  `epub.py` sets the mark as a noteref and the note as an `aside` after the paragraph.
- `epigraphs.py`: a motto on a page of its own (`lines`: at most six short lines set in
  at least 0.15 of a full line from the book's margin, read on full pages nearby, three
  words or more, none garbled, not all capitals, no heading on the page). Reflow makes
  each line a paragraph marked `epigraph`, a line the print wrapped joined to the next
  (`_wrapped`); `epub.py` sets a run of them as one
  `blockquote epub:type="epigraph"`. The words stay in the scored paragraphs.
- `pagekinds.set_apart`: each page of the text proper with fewer than 60 words, or with
  most lines ending in a page number, or before the text's first heading, asked the
  page-kind question; a motto's lines set
  apart as an epigraph, a dedication's as a dedication, a table of contents left out (`Paragraph.dedication`, `epigraphs.DEDICATION`), which `epub.py` sets as
  one `div epub:type="dedication"`.
- `chapters.py`: a book's numbered chapters (`openings`: a short line set apart atop a
  sunk page is a heading where most of the book's such openings carry one, a title of
  words too where most of those headings are words, applied to
  the roles after the sorter; `numbered`: each short heading of a run of numbers set to
  its number, old-style look-alikes folded, a lone unreadable one settled by both
  neighbours, up to three misreads side by side by the room the run leaves them, in the
  heading's text and its parts, on the reflowed blocks; numbers after a label ("HOOFDSTUK 12") and before
  a title of words ("30 ALEX") run the same way, and a heading whose label is garbled
  takes the book's where its number is the one the run lacks; `title_lines`: a dropped line under a heading set
  like another heading's second line, or a short one recurring in one type under three
  headings or more, such as a narrator's name, or a display line right under a heading
  on a page with no running text, a part page's title, or one of at most four words in its
  larger heading's own type, the title running on; `numbers_over_titles`: a bare number on
  a page's top line over a heading, not the page's printed number, made the chapter's where
  three or more such count up through the book; `off_run`: a number heading off the run and off the middle,
  where the run's are centred, dropped as a speck, as is a short heading that reads as no
  number under half the numbers' height; `folios`: a bare-number heading at a page's edge
  that is the page's printed number made a page number; `run_gaps`: a dropped number mid-page that
  fills a gap in the run of numbered headings, a misread one read again by glm-ocr where the
  run has a gap, cached in `stages/run-gaps.json`; `heading_case`: an asked heading whose
  versions differ only in capitals set as the book's other headings with that label, on the
  OCR check's decided suspects). All return new data.
- `structure.py`: what a reader would notice in a built document's structure, without a
  model (`findings`: numbered chapters out of their run, a title of words among them, a
  section of fewer than 20 words not set apart); `summary` is the line `build` prints,
  and `pipeline.run` keeps the places in `stages/structure.json`. `flags.structural` asks
  each at its first line in the review (`scoring.questions`).
- `pipeline.lost_breaks`: paragraph starts the build without answers has and the build
  with them lost, on lines no answer covers; `build` prints them.
- `epubdiff.py`: a build against the book's previous dated build (`against_last`): headings
  and paragraphs as plain text (italic runs between asterisks) lined up, each added, removed or changed one listed;
  `build` prints `summary` and writes `report` to `epubs/<book>-changes.txt`.
- `review.py` + `regions.html`: the local review page (stdlib HTTP server on
  127.0.0.1), with scan crops: the flagged regions of any book and, for a golden book,
  its places where our text and the reference differ (`GoldenQuestions`), in the same
  list as a doubt between the two, answered as verdicts.
