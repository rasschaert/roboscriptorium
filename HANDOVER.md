# Handover

The state of play for the next session: what runs, what comes next, what waits on the
user. Nothing else lives here (AGENTS.md says which file owns what; decisions.md has every
result with its numbers, and git history every earlier version of this file). Rewrite it
at the end of every session.

**Running on CPU (2026-12-09):** job 68 (`trust-trees`, `work/runs/trust-trees.sh`, no models;
about 4–6 hours, resumable), then job 69 (`rescore-tuning-baseline`: the tuning baseline
scored again on warm caches with main's bench, which now counts a question on a word broken at
a line end; about 25 minutes; the trust-trees bench is read against it). GPU work is paused at the user's request ("can we take a break after
shisa is done here?"): the queue holds the Qwen 4 tuning bench (job 65), stashed so it doesn't
start by itself. Everything else is committed and pushed.

## Where things stand (2026-12-09)

- **Qwen 4 is on as an extra reader in every build** (`config.extra_readers`, the uncensored
  `hf.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF:Q4_K_M`; the user, 2026-12-08: "let's
  optimistacally put qwen 4 to work, use it for builds"). Its readings become offers to the
  judges; it is no judge itself. The evidence so far and its numbers: docs/models.md (its row)
  and decisions.md, 2026-12-08 and 09. Not settled until its full tuning bench (thread 2).
- **Pieter Daens was rebuilt overnight with Qwen 4 on** (job 64): the build ended 11:28,
  `work/pieter-daens/epubs/pieter-daens-2026-12-09.epub`, 244 paragraphs changed since the
  2026-11-14 build (`work/pieter-daens/epubs/pieter-daens-changes.txt`). 709 questions (631
  about a reading, 142 about quote marks), laid out in `work/probes/questions/pieter-daens`;
  the count by kind in `work/runs/pieter-daens-questions.txt`.
- **The bench counts a question about a word broken at a line end** (`quality.catches`,
  merged 2026-12-09): the baselines in `work/probes/baselines-latest/` were scored before it;
  re-score them (`bench` on warm caches) before reading a bench against them.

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

1. **Pieter Daens' questions, read by the agent** before the user is sent to review. Read
   on 2026-12-09: Qwen 4's offers raised the reading questions 252 → 631, mostly its English
   quote order against the print's ("Rijn’." offered as "Rijn.’"; decisions.md, 2026-12-09).
   Proposed to the user; the review waits on their answer. Then: read
   `work/runs/pieter-daens-questions.txt` and its crops (never obvious ones), compare the
   count with the 2026-11-14 build, skim the 244 changed paragraphs for anything Qwen 4's
   offers broke. Then tell the user it is ready; the review is theirs to time:
   `uv run roboscriptorium review work/pieter-daens`. After it, rebuild with the answers and
   check the rebuild diff (`experiments/rebuild_diff.py`).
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
   (`bench-diff`) before building anything. Merge it only after job 69 (the re-score runs
   main's code on warm caches; edge crops would change the crops it looks up).
4. **Arbiter trees uncapped** (`trust.Trees.fit`, branch `trust-trees`, worktree
   `../robo-trust-trees`, job 68, `work/runs/trust-trees.sh`): all 20 seeds of `ocr-trust.pkl`
   and `ocr-trust-offers.pkl` were hitting `max_iter=100`; LOO sweep over the 23 trainable books
   cut silent errors 490/148/72/27 → 452/126/63/24 at 0/0.25/0.5/1.0 q/p with
   `max_depth=4, max_iter=300, l2_regularization=5.0, max_features=0.8` (decisions.md). Job 68
   trains `work/models/ocr-trust-deep.pkl` and `work/models/ocr-trust-offers-deep.pkl`, then runs
   warm `bench tuning` (`ROBO_EXTRA_READERS=`); read it with `bench-diff` against job 69's
   re-scored baseline, not the 2026-12-08 one. If tuning gains, run `bench validation`, then merge `trust-trees` and promote the models (and
   update `docs/design.md`).
5. **Poor scans, next**: after edge crops, what is left on the Bantam scan by cause
   (letters misread, missing text, words); then the user's scans that look like it.
6. **The user's other books**, each rebuilt overnight, never during the user's day; with
   Qwen 4 on, a cold build costs about 0.5 s a line more (Pieter Daens' 24,322 lines took
   about 4 h 15 min of Qwen 4 reading). Those built before 2026-11-19 also pay a one-time
   first pass of the accent and speck offers: Hoe wij verdwijnen (waits on the user's
   read-through), Ex-minnaar, Andere levens (seven candidate misprints wait on the user),
   De kus in de nacht. Een Russische roman is on hold for three photographed pages.
7. **The learned models retrained with the four new tuning books** (`bench.NOT_YET_LEARNED`;
   checklist): until then the bench scores them with the full models.
8. **Heldere hemel's headings**: the build finds 2 of 8 (checklist).

## Waits on the user

- Pieter Daens' review (thread 1), whenever the user chooses, once the agent has read its
  questions and said it is ready.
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

Live: `trust-trees` (`../robo-trust-trees`, job 68 running), `edge-crops` (`../robo-edge-crops`), to merge (thread 3). Kept as the record of tried ideas, unmerged or
merged, none needed: `render-columns`, `render-kern`, `quote-closing` (parked at its quick
test), `render-differ`, `render-caps`, `seeing-judges` (not taken), `shisa-seat` (merged),
`smallcaps-size` (not taken), `speck-offers` (off), `trust26-ctl`, `trust26-caps`, `py315`.

## Today's record

Everything done on 2026-12-08 and 09 is in decisions.md under those dates: Qwen 4 screened
as reader and judge (a reader's candidate, no judge), its short test inside the build, its
quick bench, the bench's matching across a line-end hyphen, Qwen 4 switched on, and the
arbiter trees' LOO sweep and queued retrain (branch `trust-trees`, job 68).
