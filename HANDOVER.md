# Handover

The state of play for the next session: what runs, what comes next, what waits on the
user. Nothing else lives here (AGENTS.md says which file owns what; decisions.md has every
result with its numbers, and git history every earlier version of this file). Rewrite it
at the end of every session.

**Hard stop 2026-12-11 07:30 until the user says continue** (the user, 2026-12-10): screen `stop-0730` freezes every run (`experiments/pause.py`) and pauses the queue; continue with `uv run python experiments/pause.py resume` and `pueue start -g gpu -g cpu`.

**Pieter Daens is ready for the user's review** (338 questions; nothing benched tonight changes it). Before it: merge `accent-book-cut` (the 1% accent cut, identical on both benches) into main once commits sign, or the review's build asks the judges about some 4,600 accent offers first. Then the user runs `uv run roboscriptorium review work/pieter-daens`.

**Session of 2026-12-10 in progress.** Edge crops and the deeper arbiter trees merged
(trees: tuning and validation read, decisions.md). Queue:
- job 94 done: the three render fixes NO CHANGE, not taken (decisions.md); reworked (a comma
  tucked only, FITS 16), WORSE (the ellipsis drawing); third form NO CHANGE, every rescue of an asked error, about seven silent words lost on the Bantam scan by the line band: not taken, branch `render-band` closed (decisions.md); elision offers (branch `elision-quotes`) NO CHANGE: the vision judges can't see the two marks, the arbiter has no labels for the offer; retest once the arbiter reads the render measures or is retrained on data with these offers (decisions.md).
- dot offers: both forms not taken; offers hand their suspects to the offer arbiter, which decides punctuation worse (decisions.md). With the elision offers: one retraining with them in the trust data, after part 2.: the dot offers (branch `dot-offers`, `ROBO_DOT_OFFERS`):
  a whole ellipsis offered where a disputed span's line holds two stops. On tuning's baseline
  about 46 asked and 10 silent errors are an ellipsis with dots lost, and Pieter Daens has 70
  dot questions. Read by its rescues first. Was: the three render fixes on tuning from `../robo-render-band` (line
  band, ellipsis as stops, quote-order tuck), against the shallow-tree baseline
  `tuning-20261210T062048` (`work/runs/render-fixes-tuning-live.sh`; job 78 ran with a dead
  port and failed seven books: the fixes change where a second vision judge is asked). Read by bench-diff, rescues first; if taken: its validation
  bench, then merge `render-band` (it holds `render-quote-order` too).
- job 104 (done): the deeper trees' models into production
  (`work/runs/promote-deep-trees.sh`; shallow ones kept in
  `work/models/ocr-trust-backup-20261210/`), then fresh baselines (`work/runs/baselines.sh`).
  Qwen 4's tuning bench (`work/runs/bench-qwen4-tuning.sh`) runs last tonight (job 153), and so
  does the accent cut's (job 105, branch `accent-book-cut`).
- held-out scorings of the three arbiter parts done: part 1 (judges' records) and part 3 (book words) noise; part 2 (render measures) leans better (22 → 17 silent at the rule's questions), held with main's render judge (22 → 18); built into the build on `render-measures` (FITS 18); both arbiters training on measured data (job 150, cpu), then its tuning bench (job 151, gpu, after the dropped-line reads and the training), then the dropped-lines bench (152), then Qwen 4's (153). Validation only if tuning gains (decisions.md).
- dropped lines: reads done on 35 books; the decision trained (tuning held out: 64 lines back right, 28 wrong, 103 missed; decisions.md), saved `work/models/dropped-lines.pkl`; its tuning bench job 152 (gpu, after 151). Check You're never weird's labels before validation reads it.
- job 148 (cpu, after 146, no model): the line-role trees' lines for the four new tuning books
  and held-out scores. The Bantam scan's trees drop 141 short dialogue lines with a junk tail
  (decisions.md); next, train with them, and try the readers' reading as a feature.
- Blind-spot report after every trust-data rebuild: `experiments/blind_spots.py`
  (`work/probes/blind-spots/`). Open from it: small-capital acronyms the e-books spell in
  lower case; clef and d3 dropping printed accents; golden-text deviations on Dolittle and
  The Nature of a Crime.

## Where things stand (2026-12-09)

- **Qwen 4 is off in builds again** (2026-12-09, the user: "ok"; `config.extra_readers` empty).
  On Pieter Daens its offers raised the reading questions 252 → 631: at 314 places it sets
  the print's "Rijn’." the English way, "Rijn.’", which splits the judges where the arbiter
  used to mend the line (decisions.md, 2026-12-09). It stays in its tuning bench (job 65).
- **Pieter Daens was rebuilt overnight with Qwen 4 on** (job 64): the build ended 11:28,
  `work/pieter-daens/epubs/pieter-daens-2026-12-09.epub`, 244 paragraphs changed since the
  2026-11-14 build (`work/pieter-daens/epubs/pieter-daens-changes.txt`). 709 questions (631
  about a reading, 142 about quote marks), laid out in `work/probes/questions/pieter-daens`;
  the count by kind in `work/runs/pieter-daens-questions.txt`.
- **The bench counts a question about a word broken at a line end** (`quality.catches`,
  merged 2026-12-09): tuning's baseline is re-scored with it (job 69,
  `tuning-20261209T125732`); validation's in `work/probes/baselines-latest/` isn't yet:
  re-score it (`work/runs/rescore-tuning-baseline.sh` with `validation`) before reading a
  validation bench against it.

## Coming back: start here

1. Bring the machine up and check it (each line its own command):
   ```
   experiments/queue.sh status
   experiments/gpu-now.sh
   uv run roboscriptorium doctor
   experiments/detached.sh battery-guard experiments/battery_guard.sh
   ```
   `doctor` first if Ollama updated itself meanwhile (it does, unpinned). If a guard is
   already running, a new guard ends the old one itself.
2. Open threads below, in order.

## The plan (agreed 2026-11-25)

The user, after a day spent on small capitals for about 3% of the silent errors: "i
wonder if you don't get lost in the weeds and lose the big picture sometimes". Agreed
order:

1. **The user's books.** Each rebuilt with the machine as it stands, its questions sampled
   and read by the agent first, then reviewed by the user; kept moving as a pipeline.
2. **Poor scans** are the one improvement theme: the first looks of 2026-11-25 put clean
   scans (Flemish ones included) at the tuning books' 0.09–0.12 silent places a page and a
   browned paperback scan at 2.41.
3. Small kinds (small capitals, scene-break columns, set polish) only where a wanted book
   needs them.
4. One progress number a week: silent places a page on the newest pairs and the user's
   books, not on tuning.

## Open threads, in order

1. **Pieter Daens rebuilt without Qwen 4: parked by the user** (2026-12-09: "no, park it for
   later"). Last night's build, with Qwen 4, is the one on disk; its 709 questions aren't fit
   to review. The script is ready, warm except where Qwen 4 added a version of its own (about
   430 lines the judges answer again); start it only when the user says so:
   ```
   experiments/queue.sh add gpu pieter-daens-noqwen4 -- zsh work/runs/pieter-daens-noqwen4.sh
   ```
   (job 70 ran three minutes and was stopped, nothing lost). Then read its questions
   (`work/runs/pieter-daens-questions.txt`, the crops in `work/probes/questions/pieter-daens`;
   never obvious ones) and the changes against the 2026-11-14 build, then tell the user it is
   ready: `uv run roboscriptorium review work/pieter-daens`. After the review, rebuild with the
   answers and check the rebuild diff (`experiments/rebuild_diff.py`).
2. **Qwen 4's full tuning bench** (job 65, `work/runs/bench-qwen4-tuning.sh`, stashed): about
   37 hours cold, resumable (its readings keep as it goes). Decide first whether edge crops
   (thread 3) merges before it: merged first, the bench measures both together against
   baselines that have neither; merged after, edge crops' benches need its caches again.
   Cleanest: merge edge crops, re-run the baselines (`work/runs/baselines.sh`, Qwen 4 off),
   then this bench. Start it with `pueue enqueue 65`. Read it with `bench-diff` against the
   baselines, by its rescues first; validation only if tuning gains.
3. **Edge crops** (`readers.grown_to_ink`, branch `edge-crops`, worktree `../robo-edge-crops`):
   a line's crop grows to the ink its text-layer box cut off. TAKEN on all three benches
   (decisions.md), held back only until Pieter Daens' rebuild ended, which it now has:
   ```
   git -C ../robo-edge-crops rebase main
   uv run --project ../robo-edge-crops pytest -q
   git merge --ff-only edge-crops
   git push origin main
   ```
   then docs/design.md, docs/modules.md (`readers`) and docs/how-it-works.md (the readers'
   crop) in the same change. Its follow-up (checklist, "Edge crops meeting the lost-line
   reader"): on the Bantam scan it still makes 79 wrong words; read them one by one
   (`bench-diff`) before building anything. Job 69, which it waited for, has run.
4. **Arbiter trees uncapped** (`trust.Trees.fit`, branch `trust-trees`, worktree
   `../robo-trust-trees`): deeper trees (`max_depth=4, max_iter=300, l2_regularization=5.0,
   max_features=0.8`) after the LOO sweep cut silent errors 490/148/72/27 → 452/126/63/24
   (decisions.md). Job 68 trained `work/models/ocr-trust-deep.pkl` (88 min) and
   `work/models/ocr-trust-offers-deep.pkl` (96 min) and benched tuning warm:
   `work/bench/tuning-20261209T125154-d455519-dirty.json`. Against the old baseline it printed
   WORSE on italic errors alone (4493 → 4506), after review better at every slip rate (0.44 →
   0.43), silent fixed 23, made 12. That baseline predates the bench's line-end catch; job 69
   re-scored it: `work/bench/tuning-20261209T125732-d455519-dirty.json`. **Not yet read:**
   compare the two runs (`cli._bench_report` with `against`, or `bench-diff` old new), read every
   fix and made error by kind, the italic rise book by book, then validation if tuning gains,
   then merge `trust-trees` and promote the models (docs/design.md in the same change).
5. **Poor scans, next**: after edge crops, what is left on the Bantam scan by cause
   (letters misread, missing text, words); then the user's scans that look like it.
6. **The user's other books**, each rebuilt overnight, never during the user's day; with
   Qwen 4 on, a cold build costs about 0.5 s a line more (Pieter Daens' 24,322 lines took
   about 4 h 15 min of Qwen 4 reading). Those built before 2026-11-19 also pay a one-time
   first pass of the accent and speck offers: Hoe wij verdwijnen, Ex-minnaar, Andere levens,
   De kus in de nacht (the user's spot-check and the misprints are done, checklist). Een Russische roman is on hold for three photographed pages.
7. **The learned models retrained with the four new tuning books** (`bench.NOT_YET_LEARNED`;
   checklist): until then the bench scores them with the full models.
8. **Heldere hemel's headings**: the build finds 2 of 8 (checklist).

## Waits on the user

- Pieter Daens' review: the rebuild without Qwen 4, with the deeper trees, runs (job 90, done, the
  user's word 2026-12-10, `work/runs/pieter-daens-noqwen4.sh`); its questions are sampled at
  its end. If the render fixes (job 94) are taken, a warm rebuild with them comes before the
  user reviews: they change this book's stop-and-quote questions.
  Built 15:08 with 338 questions; read: 31 are a plain "i" offered an acute by the typeface's
  dot. Branch `accent-book-cut`: the 1% cut identical on both benches (merge it: fewer judge
  calls); a margin that removed the 31 made three silent errors on tuning, not taken
  (decisions.md). The 31 stay: part 1 (each judge's record) held out showed no gain
  (decisions.md). The review waits for the render rework and dot offers benches (jobs 135, 136):
  if either is taken, Daens is rebuilt warm with it and sampled again; then the user reviews.
- Golden pairs: none needed. If one comes up, a second poor scan with its publisher's
  e-book would let poor scans validate too (none does yet).
- Disk housekeeping (checklist, **user**: disk).

## How the machine behaves (learned on 2026-11-24 and 25)

- **Memory.** Ollama's MLX runner grows with every request (qwen3.8 27B from 27 GB to 86
  GB, past the machine's 64 GB; the context size isn't the cause, decisions.md). The
  battery guard (`priority.guard`) unloads Ollama's models under 35% free, checking every
  30 seconds, at most every three minutes; requests in flight get a minute first, and a
  server error from an unload is retried (`clients/retry.patiently`). It can't help when
  several runs reload models at once: **one book at a time** for anything that may ask a
  model, including a "warm" bench on code that changes a stage's cache.
- **Estimates.** Only from a matching row in docs/run-times.md or a run's own measured
  rate: `uv run python experiments/eta.py` gives a running bench's time left from its log.
  Otherwise say "unknown" and measure ten minutes in.
- **The user's day.** No long rebuild of a book the user will review during their day; no
  review offered during it. Ask the user only what the machine can't settle; read the
  reference e-book before asking how a book should look; show crops (their paths) with
  any question about the print.

## Branches and worktrees

Live: `trust-trees` (`../robo-trust-trees`, its bench to read), `edge-crops` (`../robo-edge-crops`), to merge (thread 3). Kept as the record of tried ideas, unmerged or
merged, none needed: `render-columns`, `render-kern`, `quote-closing` (parked at its quick
test), `render-differ`, `render-caps`, `seeing-judges` (not taken), `shisa-seat` (merged),
`smallcaps-size` (not taken), `speck-offers` (off), `trust26-ctl`, `trust26-caps`, `py315`.

## Today's record

Everything done on 2026-12-08 and 09 is in decisions.md under those dates: Qwen 4 screened
as reader and judge (a reader's candidate, no judge), its short test inside the build, its
quick bench, the bench's matching across a line-end hyphen, Qwen 4 switched on, and the
arbiter trees' LOO sweep and retrain (branch `trust-trees`, job 68), and Qwen 4 off in
builds after Pieter Daens' questions.
