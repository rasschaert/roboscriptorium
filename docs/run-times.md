# How long runs take

Wall-clock minutes of the long runs on this machine (M4 Max, 64 GB), so a run can
be estimated before it starts. `experiments/timed.sh` appends a row per run; the
label says how warm the caches were, which matters more than the page count. A run
with nothing cached costs **0.8–1.1 min per page** for a trust-data rebuild
(glm-ocr, tesseract and qwen3.8 per line, then clef and winnow per suspect).

End to end, PDF to EPUB with no one stepping in (`init`, then `build` on its unconfirmed
setup), on a book never built before:

| Book | Date | Pages | `init` | `build` | Total | Per page | Slowest stages |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Hoe wij verdwijnen | 2026-11-01 | 300 | 1 min | 253 min | 4 h 14 min | 0.85 min | third reading ~2 h 40, judges ~1 h |
| Pieter Daens | 2026-11-02 | 804 | 2 min | 740 min | 12 h 22 min | 0.94 min | third reading ~7 h 15, judges ~3 h 45 |

A run made partly or wholly in macOS Low Power Mode (the battery can't keep up with
Ollama even on the charger) says so in its label and doesn't count towards the
estimate. It slows model runs by half or more: Qwen's page reading went from about 200
pages an hour to 113 over a stretch only partly in Low Power Mode (2026-10-14).

| Date | Run | Pages | Minutes | Exit |
| --- | --- | --- | --- | --- |
| 2026-10-07 | trust data, Goede dochter (Qwen readings cached by the line bench) | 56 | 3 | 0 |
| 2026-10-07 | trust data, Vals alarm, cold | 50 | 39 | 0 |
| 2026-10-07 | trust data, Crime, cold | 94 | 81 | 0 |
| 2026-10-08 | trust data, Goede dochter, short lines only new | 56 | 2 | 0 |
| 2026-10-08 | trust data, Vals alarm, short lines only new | 50 | 2 | 0 |
| 2026-10-08 | trust data, Crime, short lines only new | 94 | 1 | 0 |
| 2026-10-08 | trust data, Dolittle, cold | 91 | 98 | 0 |
| 2026-10-08 | trust data, De tuin, cold | 42 | 51 | 0 |
| 2026-10-08 | trust data, Grand Hotel Europa, cold | 30 | 32 | 0 |
| 2026-10-08 | trust data, Stella, cold | 67 | 53 | 0 |
| 2026-10-08 | trust data relabel, Crime, warm | 94 | 0 | 0 |
| 2026-10-08 | trust data relabel, Dolittle, warm | 180 | 0 | 0 |
| 2026-10-08 | trust data, Metro 2033 pp. 7-111, cold, partly in Low Power Mode | 105 | 156 | 0 |
| 2026-10-08 | trust data relabel, Metro, warm | 105 | 0 | 0 |
| 2026-10-08 | trust data, Goede dochter, re-read of new crops (Qwen via hosted), alongside Artemis and De cipier | 56 | 2 | 0 |
| 2026-10-08 | trust data, de-tuin-van-de-avondnevel--ia-scan, re-read of new crops (Qwen via hosted), alongside other runs | 42 | 4 | 0 |
| 2026-10-08 | trust data, 11/22/63 pp. 15-94, cold, Qwen via hosted, alongside 2 books and a re-read: stopped by a local model call timing out (Ollama overloaded) | 80 | 14 | 1 |
| 2026-10-08 | trust data, Artemis pp. 13-80, cold, Qwen read via hosted bf16 | 68 | 63 | 0 |
| 2026-10-08 | trust data, the-nature-of-a-crime--doubleday-1924, re-read of new crops (Qwen via hosted), alongside other runs | 94 | 9 | 1 |
| 2026-10-08 | trust data, De cipier pp. 9-92, glm-ocr partly cached, Qwen read via hosted bf16, alongside Artemis | 84 | 47 | 0 |
| 2026-10-08 | trust data, 11/22/63 pp. 15-94, resumed (line roles partly cached), Qwen via hosted, alongside 2 runs | 80 | 35 | 1 |
| 2026-10-08 | trust data, the-nature-of-a-crime--doubleday-1924, re-read of new crops (Qwen via hosted), alongside other runs | 94 | 35 | 1 |
| 2026-10-08 | trust data, the-nature-of-a-crime--doubleday-1924, re-read of new crops (Qwen via hosted), alongside other runs | 94 | 6 | 0 |
| 2026-10-08 | trust data, 11/22/63 pp. 15-94, resumed after an Ollama stall, Qwen via hosted, alongside 1 run | 80 | 46 | 0 |
| 2026-10-08 | trust data, Afscheid pp. 9-70, cold, Qwen via hosted, alongside 2 runs | 62 | 40 | 1 |
| 2026-10-08 | trust data, the-story-of-doctor-dolittle--stokes-1920, re-read of new crops (Qwen via hosted), alongside other runs | 180 | 40 | 1 |
| 2026-10-08 | trust data, the-story-of-doctor-dolittle--stokes-1920, re-read of new crops (Qwen via hosted), alongside other runs | 180 | 3 | 0 |
| 2026-10-08 | trust data, Afscheid pp. 9-70, resumed after a GPU out-of-memory, Qwen via hosted, alongside 2 runs | 62 | 18 | 0 |
| 2026-10-08 | trust data, metro-2033--ia-scan, re-read of new crops (Qwen via hosted), alongside other runs | 105 | 34 | 0 |
| 2026-10-08 | trust data, Reis pp. 11-110, Qwen via hosted, alongside 2 runs | 100 | 46 | 0 |
| 2026-10-08 | trust data, You're Never Weird pp. 13-94, cold, Qwen via hosted, alongside 2 runs | 82 | 66 | 0 |
| 2026-10-08 | trust data, De eerlijke vinder pp. 12-95, cold, Qwen via hosted, alongside 2 runs | 84 | 86 | 0 |
| 2026-10-08 | eval Thief-Taker pp. 11-84, Qwen readings via hosted, warm otherwise | 74 | 14 | 0 |
| 2026-10-08 | bench tuning, fixed rule (baseline), warm (Dolittle re-read by local Qwen) | 839 | 32 | 0 |
| 2026-10-08 | bench tuning, retrained trust, warm | 839 | 1 | 0 |
| 2026-10-08 | bench tuning, ellipsis style, retrained trust, warm | 839 | 1 | 0 |
| 2026-10-08 | bench tuning, ellipsis style, fixed rule, warm | 839 | 1 | 0 |
| 2026-10-08 | bench tuning, ellipsis style, retrained trust against fixed rule, warm | 839 | 1 | 0 |
| 2026-10-08 | trust data, Vals alarm pp. 11-60, whole-body style prompt, Qwen via hosted, alongside 1 run | 50 | 3 | 1 |
| 2026-10-08 | trust data, Dolittle, whole-body style prompt, Qwen via hosted, alongside 1 run | 180 | 5 | 1 |
| 2026-10-08 | trust data, the-story-of-doctor-dolittle--stokes-1920, whole-body style, winnow-ollama:e4b, Qwen cached (hosted for misses), alongside 2 runs | 180 | 14 | 0 |
| 2026-10-08 | trust data, vals-alarm--ia-scan, whole-body style, winnow-ollama:e4b, Qwen cached (hosted for misses), alongside 2 runs | 50 | 14 | 0 |
| 2026-10-08 | tryout: build judge set v1 (11 tuning slices, cached), alongside 1 run | 839 | 5 | 0 |
| 2026-10-08 | tryout: judge v1, imajev:2b, alongside 1 run | 518 | 0 | 1 |
| 2026-10-08 | tryout: judge v1, imajev:4b, alongside 1 run | 518 | 0 | 1 |
| 2026-10-09 | tryout: judge v1, imajev 2B via llama.cpp + readout, alongside 1 run | 518 | 1 | 0 |
| 2026-10-09 | tryout: judge v1, imajev 4B via llama.cpp + readout, alongside 1 run | 518 | 2 | 0 |
| 2026-10-09 | tryout: judge v1, imajev 9B via llama.cpp + readout, alongside 1 run | 518 | 4 | 0 |
| 2026-10-09 | trust data, 12 books, winnow-ollama:e4b as check_model, readings cached, alongside 1 run (11 books; stopped on Stella, DeepInfra down) | 1200 | 61 | 143 |
| 2026-10-09 | trust data, Stella, winnow-ollama:e4b as check_model, local Qwen for the uncached lines | 67 | 4 | 0 |
| 2026-10-09 | bench tuning, winnow-ollama + book-wide style, retrained trust, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, first run (baseline), winnow-ollama, retrained trust | 250 | 0 | 0 |
| 2026-10-09 | trust data, 14 books, imajev-4b as third judge (llama.cpp), readings and other judges cached | 1270 | 31 | 0 |
| 2026-10-09 | bench tuning, imajev-4b third judge, retrained trust, warm | 839 | 3 | 0 |
| 2026-10-09 | bench validation, imajev-4b third judge, retrained trust, warm | 250 | 0 | 0 |
| 2026-10-09 | probe: body range, imajev-4b, alongside 1 run | 250 | 13 | 0 |
| 2026-10-09 | probe: body range, clef-flash:9b, alongside 1 run | 250 | 15 | 0 |
| 2026-10-09 | bench tuning, washed-out pages flagged, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, washed-out pages flagged, warm | 250 | 0 | 0 |
| 2026-10-09 | trust data, 14 books, without Qwen (ablation), other readings cached | 1270 | 19 | 0 |
| 2026-10-09 | bench tuning, without Qwen (ablation) | 839 | 2 | 0 |
| 2026-10-09 | bench validation, without Qwen (ablation) | 250 | 0 | 0 |
| 2026-10-09 | tryout: judge v1, clef:27b re-asked (answer variance) | 518 | 12 | 0 |
| 2026-10-09 | bench tuning, baseline: 9f304c2 + measuring fixes (09fbefe), warm | 839 | 2 | 0 |
| 2026-10-09 | bench validation, baseline: 9f304c2 + measuring fixes, warm | 250 | 1 | 0 |
| 2026-10-09 | trust data, vals-alarm--ia-scan, after the review's fixes (new suspects and changed lines only), Qwen via hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | trust data, reis-om-mijn-schedel--ia-scan, after the review's fixes (new suspects and changed lines only), Qwen via hosted, alongside 2 runs | 0 | 2 | 0 |
| 2026-10-09 | trust data, goede-dochter--ia-scan, after the review's fixes (new suspects and changed lines only), Qwen via hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | trust data, de-tuin-van-de-avondnevel--ia-scan, after the review's fixes (new suspects and changed lines only), Qwen via hosted, alongside 2 runs | 0 | 2 | 0 |
| 2026-10-09 | trust data, de-cipier--ia-scan, after the review's fixes (new suspects and changed lines only), Qwen via hosted, alongside 2 runs | 0 | 3 | 0 |
| 2026-10-09 | trust data, stella, after the review's fixes (new suspects and changed lines only), Qwen via hosted, alongside 2 runs | 0 | 0 | 0 |
| 2026-10-09 | trust data, metro-2033--ia-scan, after the review's fixes (new suspects and changed lines only), Qwen via hosted, alongside 2 runs | 0 | 35 | 0 |
| 2026-10-09 | trust data, the-story-of-doctor-dolittle--stokes-1920, after the review's fixes (new suspects and changed lines only), Qwen via hosted, alongside 2 runs | 0 | 4 | 0 |
| 2026-10-09 | trust data, the-nature-of-a-crime--doubleday-1924, after the review's fixes (new suspects and changed lines only), Qwen via hosted, alongside 2 runs | 0 | 17 | 0 |
| 2026-10-09 | trust data, afscheid-van-verspilde-tijd--ia-scan, after the review's fixes (new suspects and changed lines only), Qwen via hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | trust data, 11/22/63 pp. 15-94, fully cold (stages moved aside) after the review's fixes, Qwen via hosted, alongside 2 runs | 80 | 63 | 0 |
| 2026-10-09 | trust data, artemis--ia-scan, after the review's fixes (new suspects and changed lines only), Qwen via hosted, alongside 2 runs | 0 | 12 | 0 |
| 2026-10-09 | trust data, de-eerlijke-vinder--ia-scan, after the review's fixes (new suspects and changed lines only), Qwen via hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | trust data, youre-never-weird-on-the-internet--ia-scan, after the review's fixes (new suspects and changed lines only), Qwen via hosted, alongside 2 runs | 0 | 12 | 0 |
| 2026-10-09 | bench tuning, after the review fixes, retrained trust, warm | 839 | 5 | 0 |
| 2026-10-09 | bench validation, after the review fixes, retrained trust, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, section numbers mid-page, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, section numbers mid-page, warm | 250 | 0 | 0 |
| 2026-10-09 | trust data, stella, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | bench tuning, Qwen second look at 450 dpi as a trust feature (experiment), warm | 839 | 2 | 0 |
| 2026-10-09 | bench validation, Qwen second look (experiment), warm | 250 | 0 | 0 |
| 2026-10-09 | trust data, artemis--ia-scan, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | trust data, vals-alarm--ia-scan, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | trust data, metro-2033--ia-scan, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 2 | 0 |
| 2026-10-09 | trust data, 11-22-63--ia-scan, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | trust data, reis-om-mijn-schedel--ia-scan, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | trust data, goede-dochter--ia-scan, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | trust data, the-story-of-doctor-dolittle--stokes-1920, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 2 | 0 |
| 2026-10-09 | trust data, de-eerlijke-vinder--ia-scan, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 2 | 0 |
| 2026-10-09 | trust data, de-tuin-van-de-avondnevel--ia-scan, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | trust data, the-nature-of-a-crime--doubleday-1924, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 0 | 0 |
| 2026-10-09 | trust data, youre-never-weird-on-the-internet--ia-scan, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | trust data, afscheid-van-verspilde-tijd--ia-scan, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | trust data, de-cipier--ia-scan, Qwen second look at 450 dpi (experiment), hosted, alongside 2 runs | 0 | 1 | 0 |
| 2026-10-09 | bench tuning, label numbers kept when the folio is unknown, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, label numbers kept when the folio is unknown, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, a top number is a section where the folio is printed elsewhere, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, top number with the folio elsewhere, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, numeral slots, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, numeral slots, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, faint pages left out of the OCR check, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, faint pages left out of the OCR check, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, faint pages unchecked, ask below 0.9, warm | 839 | 1 | 0 |
| 2026-10-09 | bench tuning, faint pages unchecked, ask below 0.8, warm | 839 | 1 | 0 |
| 2026-10-09 | bench tuning, errors over a page break on the page holding most, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, errors over a page break on the page holding most, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, faint pages out of the OCR check, budget over pages read, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, faint pages out of the OCR check, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, faint out, ask below 0.9, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, faint out, ask below 0.9, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, faint out, ask below 0.8, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, faint out, ask below 0.8, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, ask below 0.8 by default, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, ask below 0.8 by default, warm | 250 | 1 | 0 |
| 2026-10-09 | bench tuning, drawn numbers above sunk openings, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, drawn numbers above sunk openings, warm | 250 | 1 | 0 |
| 2026-10-09 | bench tuning, baseline before the review fixes, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, baseline before the review fixes, warm | 250 | 0 | 0 |
| 2026-10-09 | trust data, all books, ellipsis style folded and spaced quotes labelled, warm readings | 0 | 5 | 0 |
| 2026-10-09 | bench tuning, break errors, per-place catching, washed-out per line, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, break errors, per-place catching, washed-out per line, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, ellipsis style no OCR difference, relabelled and retrained, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, ellipsis style no OCR difference, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, an unseen version never applied, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, an unseen version never applied, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, page margin and gap paragraph starts, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, page margin and gap paragraph starts, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, paragraph starts, gap not after a broken line, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, paragraph starts, gap not after a broken line, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, arbiter calibrated, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, arbiter calibrated, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, hosted share and italics recorded, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, You re Never Weird italics derived, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, each book its own record, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, each book its own record, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, lost lines asked, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, lost lines asked, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, lost lines asked, no specks or notes, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, lost lines asked, no specks or notes, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, scene breaks, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, scene breaks, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, line roles by trees, new lines read locally | 839 | 4 | 0 |
| 2026-10-09 | bench validation, line roles by trees | 250 | 5 | 0 |
| 2026-10-09 | bench tuning, line roles by trees, repeated headings are running heads, warm | 839 | 1 | 0 |
| 2026-10-09 | bench validation, line roles by trees, repeated headings, warm | 250 | 0 | 0 |
| 2026-10-09 | bench tuning, trees keep doubtful lines, edge repeats are furniture | 839 | 3 | 0 |
| 2026-10-09 | bench validation, trees keep doubtful lines, edge repeats are furniture | 250 | 1 | 0 |
| 2026-10-10 | trust data, all books, Qwen read locally where it was hosted (~30.6k lines) | 0 | 542 | 0 |
| 2026-10-10 | arbiter retrained on local Qwen readings | 0 | 1 | 0 |
| 2026-10-10 | bench tuning, Qwen read locally, Thief-Taker read during it | 839 | 45 | 0 |
| 2026-10-10 | bench validation, Qwen read locally | 250 | 0 | 0 |
| 2026-10-10 | bench tuning, slip rate pooled 10 of 100, warm | 839 | 1 | 0 |
| 2026-10-10 | bench validation, slip rate pooled 10 of 100, warm | 250 | 0 | 0 |
| 2026-10-10 | bench tuning, quote questions with three readings | 839 | 1 | 0 |
| 2026-10-10 | bench validation, quote questions with three readings | 250 | 0 | 0 |
| 2026-10-10 | trust data, five books lengthened (~446 new pages), cold, Qwen local | 446 | 447 | 0 |
| 2026-10-10 | arbiter retrained on the longer slices | 0 | 1 | 0 |
| 2026-10-10 | sorter lines rebuilt and scored, longer slices | 0 | 1 | 0 |
| 2026-10-10 | sorter retrained, longer slices | 0 | 0 | 0 |
| 2026-10-10 | bench tuning, longer slices, new baseline | 1285 | 2 | 0 |
| 2026-10-10 | bench validation, longer slices, new baseline | 320 | 1 | 0 |
| 2026-10-10 | bench tuning, longer slices, sorter on | 1285 | 4 | 0 |
| 2026-10-10 | bench validation, longer slices, sorter on | 320 | 1 | 0 |
| 2026-10-11 | trust data, Thief-Taker and five new books (~567 pages), cold, Qwen local | 567 | 525 | 0 |
| 2026-10-11 | arbiter retrained, new sets | 0 | 5 | 0 |
| 2026-10-11 | sorter lines rebuilt and scored, new sets | 0 | 2 | 0 |
| 2026-10-11 | sorter retrained, new sets | 0 | 0 | 0 |
| 2026-10-11 | bench tuning, new sets, new baseline | 1580 | 2 | 0 |
| 2026-10-11 | bench validation, new sets, new baseline | 410 | 1 | 0 |
| 2026-10-11 | bench tuning, new sets, sorter on | 1580 | 5 | 0 |
| 2026-10-11 | bench validation, new sets, sorter on | 410 | 3 | 0 |
| 2026-10-11 | trust data, bughunt fixes, every book, warm | 0 | 5 | 0 |
| 2026-10-11 | arbiter retrained, bughunt fixes | 0 | 6 | 0 |
| 2026-10-11 | bench tuning, bughunt fixes, against the new baseline | 1580 | 2 | 0 |
| 2026-10-11 | bench validation, bughunt fixes, against the new baseline | 410 | 1 | 0 |
| 2026-10-11 | sorter lines rebuilt, validation of 7 books, bughunt merged | 0 | 11 | 0 |
| 2026-10-11 | sorter retrained, without Monterosso | 0 | 0 | 0 |
| 2026-10-11 | bench tuning, sorter on with the running-text guard | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, 7 books, new baseline (Monterosso and De stilte cold) | 590 | 173 | 0 |
| 2026-10-11 | bench validation, 7 books, sorter on with the guard | 590 | 2 | 0 |
| 2026-10-11 | bench tuning, before running-text, small capitals declared | 1580 | 3 | 0 |
| 2026-10-11 | bench tuning, running-text kept and flagged | 1580 | 4 | 0 |
| 2026-10-11 | bench tuning, running-text, sorter on with the guard | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, running-text kept and flagged | 590 | 2 | 0 |
| 2026-10-11 | bench tuning, paragraph breaks in unindented books | 1580 | 2 | 0 |
| 2026-10-11 | bench validation, paragraph breaks in unindented books | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, ask below 0.9 | 1580 | 2 | 0 |
| 2026-10-11 | bench tuning, ask below 0.7 | 1580 | 2 | 0 |
| 2026-10-11 | bench tuning, lost stops before a closing quote asked | 1580 | 2 | 0 |
| 2026-10-11 | bench validation, lost stops before a closing quote asked | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, lost drawn initials flagged | 1580 | 2 | 0 |
| 2026-10-11 | bench validation, lost drawn initials flagged | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, open quotes at a paragraph's end always asked | 1580 | 5 | 0 |
| 2026-10-11 | bench tuning, open quotes at a paragraph's end always asked | 1580 | 5 | 0 |
| 2026-10-11 | bench validation, open quotes at a paragraph's end always asked | 590 | 2 | 0 |
| 2026-10-11 | bench validation, open quotes at a paragraph's end always asked | 590 | 2 | 0 |
| 2026-10-11 | bench tuning, English compounds judged | 1580 | 4 | 0 |
| 2026-10-11 | bench validation, English compounds judged | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, break parts beside the hyphen only | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, break parts beside the hyphen only | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, initial lost before a word in capitals | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, initial lost before a word in capitals | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, open mark after a word asked where it stands | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, open mark after a word asked where it stands | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, no paragraph inside a broken word | 1580 | 2 | 0 |
| 2026-10-11 | bench validation, no paragraph inside a broken word | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, quoted word read without its marks | 1580 | 2 | 0 |
| 2026-10-11 | bench validation, quoted word read without its marks | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, ellipsis after ? or ! spaced as read | 1580 | 2 | 0 |
| 2026-10-11 | bench validation, ellipsis after ? or ! spaced as read | 590 | 1 | 0 |
| 2026-10-11 | probe text reader qwen3.8 + clef crop, Metro 200 paragraphs | 40 | 3 | 0 |
| 2026-10-11 | probe text reader qwen3.8 + clef crop, Goede dochter 200 paragraphs | 40 | 2 | 0 |
| 2026-10-11 | build, Stella, today's build, every stage cached | 67 | 0 | 0 |
| 2026-10-11 | bench tuning, arbiter without its pair prior (ablation) | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, arbiter without its pair prior (ablation) | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, Reis's note marks as printed | 1580 | 3 | 0 |
| 2026-10-11 | bench tuning, scene breaks scored, references rederived | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, scene breaks scored, references rederived | 590 | 2 | 0 |
| 2026-10-11 | bench tuning, scene breaks with opening and closing classes | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, scene breaks with opening and closing classes | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, page-top scene breaks | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, page-top scene breaks | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, page-top scene breaks, flush at the margin | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, page-top scene breaks, flush at the margin | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, page-top scene breaks, flush within 1.5 pt | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, page-top scene breaks, flush within 1.5 pt | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, row slivers don't split runs | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, row slivers don't split runs | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, narrow row slivers don't split runs | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, narrow row slivers don't split runs | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, footnotes out of the text | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, footnotes out of the text | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, footnotes, words checked | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, footnotes, words checked | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, footnotes, light strokes | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, footnotes, light strokes | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, epigraphs | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, epigraphs | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, epigraphs with reading guards | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, epigraphs with reading guards | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, heading labels called page numbers | 1580 | 3 | 0 |
| 2026-10-11 | bench validation, heading labels called page numbers | 590 | 1 | 0 |
| 2026-10-11 | bench tuning, De eerlijke vinder and Monterosso moved to tuning, models retrained | 1772 | 3 | 0 |
| 2026-10-11 | bench validation, after the move, models retrained | 398 | 1 | 0 |
| 2026-10-11 | build, Ex-minnaar, cold | 271 | 306 | 0 |
| 2026-10-11 | build, Ex-minnaar, cached, today's code, from p. 7 | 273 | 1 | 0 |
| 2026-10-11 | bench tuning, lost lines only under a full line | 1772 | 3 | 0 |
| 2026-10-11 | tryout: reader v1, Qwen3.8-Flash-Next UD-IQ1_S via Unsloth Studio (SSD offload) | 550 | 10 | 0 |
| 2026-10-11 | probe: page kinds by clef-flash, labelled set v1, alongside the validation bench | 1034 | 9 | 1 |
| 2026-10-11 | probe: reader readings at 128k vs 8k context, 1 and 4 at a time, alongside the rebuild | 0 | 25 | 0 |
| 2026-10-11 | probe: Qwen throughput at 1-16 requests at a time, and the instructions as system turn, idle machine | 0 | 10 | 0 |
| 2026-10-11 | probe: Qwen throughput at 1-16 requests at a time, OLLAMA_NUM_PARALLEL=4, idle machine | 0 | 8 | 0 |
| 2026-10-11 | probe: glm-ocr throughput at 1, 4, 8 requests at a time, OLLAMA_NUM_PARALLEL=4, idle machine | 0 | 1 | 0 |
| 2026-10-11 | probe: decision models one at a time vs four, OLLAMA_NUM_PARALLEL=4, idle machine | 0 | 2 | 0 |
| 2026-10-11 | tryout: build reader set v2, 17 tuning books, no models | 0 | 8 | 0 |
| 2026-10-12 | tryout: reader v2, qwen3.8:27b-q8_0 on llama.cpp, incumbents read again (work/tryout lost) | 0 | 49 | 0 |
| 2026-10-12 | probe: qwen3.8:27b-q8_0 (llama.cpp, 4 slots) throughput at 1-16 requests at a time, idle machine | 0 | 14 | 0 |
| 2026-10-12 | tryout: reader v2, qwen3.8:27b-mxfp8 | 850 | 0 | 1 |
| 2026-10-12 | trust data, goede-dochter--ia-scan, a shorter slice from its caches | 154 | 136 | 0 |
| 2026-10-12 | trust data, vals-alarm--ia-scan, cold after work/ was lost, Qwen local | 50 | 45 | 0 |
| 2026-10-12 | trust data, the-nature-of-a-crime--doubleday-1924, cold after work/ was lost, Qwen local | 94 | 58 | 0 |
| 2026-10-12 | trust data, the-story-of-doctor-dolittle--stokes-1920, cold after work/ was lost, Qwen local | 180 | 100 | 0 |
| 2026-10-12 | trust data, reis-om-mijn-schedel--ia-scan, a shorter slice from its caches | 245 | 190 | 0 |
| 2026-10-12 | tryout: reader v2, Qwen3.8-27B UD-Q6_K_XL via Unsloth Studio | 850 | 24 | 0 |
| 2026-10-12 | probe: Studio Q6 at 8k, no speculation, 1/2/4 requests at once | 321 | 11 | 0 |
| 2026-10-12 | tryout: reader v2, Qwen3.8-27B UD-Q8_K_XL via Unsloth Studio | 850 | 25 | 0 |
| 2026-10-12 | trust data, afscheid-van-verspilde-tijd--ia-scan, resumed on a stopped run's caches, Qwen local | 62 | 21 | 0 |
| 2026-10-12 | trust data, goede-dochter--ia-scan, a shorter slice from its caches | 91 | 0 | 0 |
| 2026-10-12 | trust data, reis-om-mijn-schedel--ia-scan, a shorter slice from its caches | 89 | 0 | 0 |
| 2026-10-12 | trust data, metro-2033--ia-scan, cold after work/ was lost, Qwen local | 86 | 99 | 0 |
| 2026-10-12 | trust data, de-cipier--ia-scan, cold after work/ was lost, Qwen local | 25 | 23 | 0 |
| 2026-10-12 | trust data, artemis--ia-scan, cold after work/ was lost, Qwen local | 22 | 18 | 0 |
| 2026-10-12 | trust data, 11-22-63--ia-scan, cold after work/ was lost, Qwen local | 18 | 12 | 0 |
| 2026-10-12 | trust data, de-tuin-van-de-avondnevel--ia-scan, cold after work/ was lost, Qwen local | 19 | 21 | 0 |
| 2026-10-12 | trust data, de-eerlijke-vinder--ia-scan, cold after work/ was lost, Qwen local | 84 | 86 | 0 |
| 2026-10-12 | trust data, youre-never-weird-on-the-internet--ia-scan, cold after work/ was lost, Qwen local | 14 | 13 | 0 |
| 2026-10-12 | trust data, the-thief-takers-apprentice--ia-scan, cold after work/ was lost, Qwen local | 16 | 13 | 0 |
| 2026-10-12 | trust data, het-heft-in-eigen-hand--ia-scan, cold after work/ was lost, Qwen local | 25 | 23 | 0 |
| 2026-10-12 | trust data, doodskleed--ia-scan, cold after work/ was lost, Qwen local | 10 | 7 | 0 |
| 2026-10-12 | trust data, het-ijzige-land--ia-scan, cold after work/ was lost, Qwen local | 11 | 12 | 0 |
| 2026-10-12 | trust data, de-kerk-van-de-dode-meisjes--ia-scan, cold after work/ was lost, Qwen local | 17 | 17 | 0 |
| 2026-10-12 | trust data, vuurspel--ia-scan, cold after work/ was lost, Qwen local | 21 | 26 | 0 |
| 2026-10-12 | trust data, monterosso-mon-amour--ia-scan, cold after work/ was lost, Qwen local | 9 | 8 | 0 |
| 2026-10-12 | train arbiter after the rebuild (refused: no Stella data, needed --partial) | 0 | 0 | 1 |
| 2026-10-12 | bench tuning, new baseline after the rebuild (no arbiter saved: failed at once) | 789 | 0 | 1 |
| 2026-10-12 | train arbiter after the rebuild (--partial: no Stella answers since the loss) | 0 | 4 | 0 |
| 2026-10-12 | bench tuning, new baseline after the rebuild (warm but FKA cold) | 789 | 8 | 0 |
| 2026-10-12 | trust data, monterosso-mon-amour--ia-scan, whole book, first 9 pages warm | 88 | 69 | 0 |
| 2026-10-12 | train arbiter (--partial: no Stella answers since the loss) | 0 | 5 | 0 |
| 2026-10-12 | bench tuning, Monterosso whole, warm | 868 | 3 | 0 |
| 2026-10-13 | bench validation, finishing after a halt (8 of 9 books warm) | 916 | 35 | 0 |
| 2026-10-13 | bench tuning, warm, after verdicts and minus-dash fix | 868 | 3 | 0 |
| 2026-10-13 | bench tuning, warm, review fixes, question price and typography | 868 | 3 | 0 |
| 2026-10-13 | bench tuning, warm, straight quotes curled | 868 | 2 | 0 |
| 2026-10-13 | bench tuning, warm, quote after a dash closes | 868 | 2 | 0 |
| 2026-10-13 | bench tuning, warm, measurement out of the CLI (should be identical) | 868 | 2 | 0 |
| 2026-10-13 | bench tuning, warm, three pairs retired, arbiter retrained | 790 | 2 | 0 |
| 2026-10-13 | bench validation, after retiring three pairs (Stranger's Child re-read finishing) | 790 | 34 | 0 |
| 2026-10-13 | line-role trees against the rules, leave one book out (De aanslag cold, the rest warm) | 1000 | 10 | 0 |
| 2026-10-13 | bench tuning, line-role trees on (retrained 2026-10-13), warm | 790 | 5 | 0 |
| 2026-10-13 | line-role trees against the rules, labels without bare-mark lines as body, warm | 1000 | 1 | 0 |
| 2026-10-13 | bench tuning, warm, a fix's leading dash widens the line's box | 790 | 1 | 0 |
| 2026-10-13 | bench validation, warm, a fix's leading dash widens the line's box | 790 | 1 | 0 |
| 2026-10-13 | bench tuning, warm, line-role trees on, labels fixed | 790 | 2 | 0 |
| 2026-10-13 | bench validation, warm, line-role trees on, labels fixed | 790 | 3 | 0 |
| 2026-10-13 | probe: whole-page reading, Qwen and glm-ocr, 19 tuning pages | 19 | 1 | 1 |
| 2026-10-13 | probe: whole-page reading, Qwen and glm-ocr, 19 tuning pages (glm-ocr's image smaller) | 19 | 6 | 0 |
| 2026-10-13 | line-role trees against the rules, with De tunnels' and Steve Jobs' photo slices (those cold) | 1050 | 8 | 0 |
| 2026-10-13 | bench tuning, warm, line-role trees with the photo slices | 790 | 2 | 0 |
| 2026-10-13 | bench validation, warm, line-role trees with the photo slices | 790 | 2 | 0 |
| 2026-10-13 | bench tuning, warm, line-role trees with photo slices, body weight 10 | 790 | 3 | 0 |
| 2026-10-13 | bench validation, warm, line-role trees with photo slices, body weight 10 | 790 | 2 | 0 |
| 2026-10-13 | probe: glm-ocr whole pages as a reader, tuning pages with a pipeline error plus 40 clean | 306 | 28 | 0 |
| 2026-10-14 | probe: glm-ocr and Qwen whole pages, two readers against the pipeline, 306 tuning pages | 306 | 82 | 0 |
| 2026-10-14 | trust data, het-ijzige-land, page readers (trial of tonight's chain) | 11 | 3 | 0 |
| 2026-10-14 | probe: whole-page reading by qwen3.8:27b-mxfp8 against nvfp4, 19 pages | 19 | 7 | 0 |
| 2026-10-14 | trust data, doodskleed, page readers (trial of tonight's chain) | 10 | 3 | 0 |
| 2026-10-15 | page readers read ahead, tuning and validation books | 1000 | 404 | 0 |
| 2026-10-15 | trust data, goede-dochter--ia-scan, page readers | 91 | 12 | 0 |
| 2026-10-15 | trust data, vals-alarm--ia-scan, page readers | 50 | 3 | 0 |
| 2026-10-15 | trust data, the-nature-of-a-crime--doubleday-1924, page readers | 94 | 2 | 0 |
| 2026-10-15 | trust data, the-story-of-doctor-dolittle--stokes-1920, page readers | 180 | 4 | 0 |
| 2026-10-15 | trust data, reis-om-mijn-schedel--ia-scan, page readers | 89 | 6 | 0 |
| 2026-10-15 | trust data, afscheid-van-verspilde-tijd--ia-scan, page readers | 62 | 5 | 0 |
| 2026-10-15 | trust data, metro-2033--ia-scan, page readers | 86 | 4 | 0 |
| 2026-10-15 | trust data, de-cipier--ia-scan, page readers | 25 | 2 | 0 |
| 2026-10-15 | trust data, artemis--ia-scan, page readers | 22 | 0 | 0 |
| 2026-10-15 | trust data, de-tuin-van-de-avondnevel--ia-scan, page readers | 19 | 3 | 0 |
| 2026-10-15 | trust data, de-eerlijke-vinder--ia-scan, page readers | 84 | 7 | 0 |
| 2026-10-15 | trust data, youre-never-weird-on-the-internet--ia-scan, page readers | 14 | 2 | 0 |
| 2026-10-15 | trust data, the-thief-takers-apprentice--ia-scan, page readers | 16 | 0 | 0 |
| 2026-10-15 | trust data, het-heft-in-eigen-hand--ia-scan, page readers | 25 | 3 | 0 |
| 2026-10-15 | trust data, de-kerk-van-de-dode-meisjes--ia-scan, page readers | 17 | 1 | 0 |
| 2026-10-15 | trust data, vuurspel--ia-scan, page readers | 21 | 3 | 0 |
| 2026-10-15 | trust data, monterosso-mon-amour--ia-scan, page readers | 88 | 11 | 0 |
| 2026-10-15 | train arbiter after the rebuild | 0 | 4 | 0 |
| 2026-10-15 | bench tuning after the rebuild, page readers | 838 | 2 | 0 |
| 2026-10-15 | bench validation, page readers | 790 | 48 | 0 |
| 2026-10-15 | probe: reader ablation with the page readers | 0 | 7 | 0 |
| 2026-10-15 | probe: page kinds by clef-flash, the hand-labelled set | 1034 | 0 | 1 |
| 2026-10-15 | tryout reader ornith-1.5:9b, reader set v2 | 850 | 6 | 1 |
| 2026-10-15 | tryout reader ornith-1.5:35b, reader set v2 | 850 | 7 | 0 |
| 2026-10-15 | bench tuning, cold A/A rerun, resumed (32k context) | 790 | 201 | 0 |
| 2026-10-15 | bench tuning, page numbers apart from their line (text layer v7) | 790 | 1 | 1 |
| 2026-10-15 | bench tuning, page numbers apart from their line (text layer v7) | 790 | 64 | 0 |
| 2026-10-15 | bench validation, page numbers split beside full lines (text layer v8) | 790 | 4 | 0 |
| 2026-10-15 | bench tuning, page numbers split beside full lines (text layer v8) | 790 | 5 | 0 |
| 2026-10-16 | build stella, cold (text layer v8) | 67 | 50 | 0 |
| 2026-10-16 | bench tuning, readings keyed without line positions (reading cache v3) | 790 | 2 | 0 |
| 2026-10-16 | probe: retire line-role rules one at a time (warm builds, no OCR check) | 0 | 12 | 1 |
| 2026-10-16 | probe: retire line-role rules one at a time (warm builds, no OCR check, live) | 0 | 7 | 0 |
| 2026-10-16 | train line-role trees, running-text and numeral-slot retired | 0 | 1 | 0 |
| 2026-10-16 | bench tuning, running-text and numeral-slot retired, trees retrained | 790 | 2 | 0 |
| 2026-10-16 | bench validation, running-text and numeral-slot retired, trees retrained | 790 | 2 | 0 |
| 2026-10-16 | build, Ex-minnaar, cold (caches lost 2026-10-11) | 273 | 283 | 0 |
| 2026-10-16 | bench tuning, epigraph questions narrowed, elisions, blank setting | 790 | 2 | 0 |
| 2026-10-16 | bench validation, epigraph questions narrowed, elisions, blank setting | 790 | 1 | 0 |
| 2026-10-16 | build, Ex-minnaar, elisions curled as apostrophes in the OCR check (warm) | 273 | 2 | 0 |
| 2026-10-16 | bench tuning, elisions curled as apostrophes in the OCR check | 790 | 2 | 0 |
| 2026-10-16 | bench validation, elisions curled as apostrophes in the OCR check | 790 | 2 | 0 |
| 2026-10-16 | bench tuning, a ’ before an elision's short word is an apostrophe | 790 | 2 | 0 |
| 2026-10-16 | bench validation, a ’ before an elision's short word is an apostrophe | 790 | 1 | 0 |
| 2026-10-16 | bench tuning, one OCR question per line | 790 | 2 | 0 |
| 2026-10-16 | bench validation, one OCR question per line | 790 | 2 | 0 |
| 2026-10-16 | probe: reader told about small capitals, reader set | 0 | 20 | 0 |
| 2026-10-16 | bench tuning, epigraphs need a word of four letters | 790 | 2 | 0 |
| 2026-10-16 | bench validation, epigraphs need a word of four letters | 790 | 1 | 0 |
| 2026-10-16 | bench tuning, an OCR doubt folded into the question covering its line | 790 | 2 | 0 |
| 2026-10-16 | bench validation, an OCR doubt folded into the question covering its line | 790 | 1 | 0 |
| 2026-10-16 | bench tuning+validation, Cyrillic letters in readings transliterated | 1580 | 3 | 0 |
| 2026-10-16 | bench tuning+validation, a book's answers in its substitution table | 1580 | 3 | 0 |
| 2026-10-16 | sample Ex-minnaar's questions, book's answers in its table | 273 | 1 | 0 |
| 2026-10-16 | sample Ex-minnaar's questions, answers settle by reader | 273 | 1 | 0 |
| 2026-10-16 | sample Ex-minnaar's questions, quote questions after answers | 273 | 1 | 0 |
| 2026-10-16 | probe: reader told to keep the author's spelling, reader set | 850 | 19 | 0 |
| 2026-10-16 | bench tuning+validation and Ex-minnaar's questions, lines set alike join a question | 1853 | 4 | 0 |
| 2026-10-16 | bench tuning+validation and Ex-minnaar's questions, like-heading and narrow specks | 1853 | 4 | 0 |
| 2026-10-16 | Ex-minnaar's questions, answered lines keep theirs | 273 | 1 | 0 |
| 2026-10-16 | bench tuning+validation, scraps in the margin are specks | 1580 | 3 | 0 |
| 2026-10-16 | build Ex-minnaar after review | 273 | 2 | 0 |
| 2026-10-16 | trust data, ex-minnaar, from the review's answers | 273 | 0 | 0 |
| 2026-10-16 | train the arbiter, Ex-minnaar's answers in | 0 | 0 | 1 |
| 2026-10-16 | trust data, stella, from the review's answers | 67 | 0 | 0 |
| 2026-10-16 | train the arbiter, Ex-minnaar's and Stella's answers in | 0 | 5 | 0 |
| 2026-10-16 | bench tuning+validation, arbiter retrained with Ex-minnaar's and Stella's answers | 1580 | 3 | 0 |
| 2026-10-16 | Ex-minnaar's questions, arbiter retrained | 273 | 2 | 0 |
| 2026-10-16 | role trees retrained on whole-body statistics, then bench tuning+validation | 1580 | 24 | 0 |
| 2026-10-16 | bench tuning+validation, one cache helper (should be identical and warm) | 1580 | 3 | 0 |
| 2026-10-16 | bench tuning+validation, ocrcheck split (should be identical and warm) | 1580 | 3 | 0 |
| 2026-10-16 | bench tuning+validation, reflow split (should be identical and warm) | 1580 | 3 | 0 |
| 2026-10-16 | bench tuning+validation, typography split and one ink threshold (should be identical and warm) | 1580 | 3 | 0 |
| 2026-10-16 | role trees retrained on slice statistics again (whole-body reverted), then bench tuning+validation | 1580 | 4 | 0 |
| 2026-10-16 | bench tuning+validation, crop settings in the judges' cache key (should be identical and warm) | 1580 | 3 | 0 |
| 2026-10-16 | bench tuning+validation, readers' quotes curled by the book's style and closed at a line's end (new judge questions) | 1580 | 11 | 0 |
| 2026-10-16 | paragraph-starts table trained on tuning, then bench tuning+validation | 1580 | 5 | 0 |
| 2026-10-16 | bench tuning+validation, Qwen reads questions without readings (new reads of headings) | 1580 | 8 | 0 |
| 2026-10-17 | bench tuning+validation, break judge v2: text neighbours, told the book's paragraph style (cold judge questions) | 1580 | 359 | 0 |
| 2026-10-17 | bench tuning, break check without the judge (warm) | 0 | 2 | 0 |
| 2026-10-17 | bench validation, break check without the judge (warm) | 0 | 1 | 0 |
| 2026-10-17 | bench tuning, lines at a text block's edge (warm, new glm-ocr reads) | 0 | 2 | 0 |
| 2026-10-17 | bench validation, edge lines and Bruna references without markup spaces (warm) | 0 | 3 | 0 |
| 2026-10-17 | bench tuning, nested quote gaps folded (warm) | 0 | 2 | 0 |
| 2026-10-17 | bench validation, nested quote gaps folded (warm) | 0 | 1 | 0 |
| 2026-10-17 | probe: break judge with ±4 lines against ±1, ~600 judge calls beside the slice growth | 0 | 34 | 0 |
| 2026-10-17 | eval artemis--ia-scan 13-80, growing its slice (46 pages cold) | 46 | 55 | 0 |
| 2026-10-17 | eval the-thief-takers-apprentice--ia-scan 11-84, growing its slice (58 pages cold) | 58 | 56 | 0 |
| 2026-10-17 | eval de-cipier--ia-scan 9-92, growing its slice (59 pages cold) | 59 | 57 | 0 |
| 2026-10-17 | eval het-heft-in-eigen-hand--ia-scan 9-92, growing its slice (59 pages cold) | 59 | 55 | 0 |
| 2026-10-17 | probe: context judge hosted (OpenRouter DeepInfra bf16, 8 at a time), 525 suspects | 0 | 19 | 0 |
| 2026-10-17 | probe: context judge hosted (OpenRouter DeepInfra bf16, 8 at a time), 525 suspects | 0 | 21 | 0 |
| 2026-10-17 | probe: context judge hosted without counts, 336 asked suspects | 0 | 16 | 0 |
| 2026-10-17 | eval de-tuin-van-de-avondnevel--ia-scan 11-97, growing its slice (68 pages cold) | 68 | 83 | 0 |
| 2026-10-17 | eval doodskleed--ia-scan 13-96, growing its slice (74 pages cold) | 74 | 60 | 0 |
| 2026-10-17 | eval het-ijzige-land--ia-scan 11-104, growing its slice (83 pages cold) | 83 | 81 | 0 |
| 2026-10-17 | bench quick, stage (a) baseline (warm) | 0 | 2 | 0 |
| 2026-10-17 | bench tuning, stage (a) baseline (warm) | 0 | 33 | 0 |
| 2026-10-17 | bench validation, stage (a) baseline (warm) | 0 | 2 | 0 |
| 2026-10-17 | train line-role trees, rebuilt data on the long slices (number-lookalikes) | 0 | 10 | 0 |
| 2026-10-17 | trust data, the seven grown slices (warm) | 0 | 2 | 0 |
| 2026-10-17 | arbiter retrained on the long slices | 0 | 7 | 0 |
| 2026-10-17 | bench quick, stage (b): number-lookalikes, trees and arbiter on the long slices | 0 | 4 | 0 |
| 2026-10-17 | bench tuning, stage (b): number-lookalikes, trees and arbiter on the long slices | 0 | 5 | 0 |
| 2026-10-17 | bench validation, stage (b): number-lookalikes, trees and arbiter on the long slices | 0 | 6 | 0 |
| 2026-10-17 | page kinds probe, clef-flash on 958 labelled pages | 958 | 123 | 0 |
| 2026-10-17 | probe: winnow by tokens vs systemone, and Winnow-12B, 40 suspects a book | 0 | 124 | 0 |
| 2026-10-17 | probe: context judge, local qwen3.8 on 100 asked suspects without counts, against the hosted run | 0 | 141 | 0 |
| 2026-10-17 | build het-geluid-van-bananen--ia-scan 9-101 for its first look (cold, no score) | 93 | 67 | 0 |
| 2026-10-17 | build het-schaduwhuis--ia-scan 9-91 for its first look (cold, no score) | 83 | 75 | 0 |
| 2026-10-18 | build steve-jobs--ia-scan 9-100 for its first look (cold, no score) | 92 | 85 | 0 |
| 2026-10-18 | bench tuning warm, cut-off dash | 0 | 3 | 0 |
| 2026-10-18 | build de-geruchten--ia-scan 9-97 for its first look (cold, no score) | 89 | 81 | 0 |
| 2026-10-18 | build verminkt--ia-scan 7-423 for its first look (cold, no score) | 417 | 528 | 0 |
| 2026-10-18 | bench first-look (five books, warm) | 0 | 4 | 0 |
| 2026-10-18 | trust data, stella, Winnow-12B by tokens | 0 | 6 | 0 |
| 2026-10-18 | trust data, goede-dochter--ia-scan | 91 | 14 | 0 |
| 2026-10-18 | trust data, vals-alarm--ia-scan | 50 | 7 | 0 |
| 2026-10-18 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 5 | 0 |
| 2026-10-18 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 15 | 0 |
| 2026-10-18 | trust data, reis-om-mijn-schedel--ia-scan | 89 | 7 | 0 |
| 2026-10-18 | trust data, afscheid-van-verspilde-tijd--ia-scan | 62 | 5 | 0 |
| 2026-10-18 | trust data, ex-minnaar, Winnow-12B by tokens | 0 | 53 | 0 |
| 2026-10-18 | trust data, metro-2033--ia-scan | 86 | 9 | 0 |
| 2026-10-18 | trust data, de-cipier--ia-scan | 84 | 4 | 0 |
| 2026-10-18 | trust data, artemis--ia-scan | 68 | 3 | 0 |
| 2026-10-18 | trust data, de-tuin-van-de-avondnevel--ia-scan | 87 | 11 | 0 |
| 2026-10-18 | trust data, de-eerlijke-vinder--ia-scan | 84 | 8 | 0 |
| 2026-10-18 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 1 | 0 |
| 2026-10-18 | trust data, the-thief-takers-apprentice--ia-scan | 74 | 4 | 0 |
| 2026-10-18 | trust data, het-heft-in-eigen-hand--ia-scan | 84 | 7 | 0 |
| 2026-10-18 | trust data, doodskleed--ia-scan | 84 | 5 | 0 |
| 2026-10-18 | trust data, het-ijzige-land--ia-scan | 94 | 6 | 0 |
| 2026-10-18 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 2 | 0 |
| 2026-10-18 | trust data, vuurspel--ia-scan | 21 | 2 | 0 |
| 2026-10-18 | trust data, monterosso-mon-amour--ia-scan | 88 | 5 | 0 |
| 2026-10-18 | train arbiter after the rebuild | 0 | 6 | 0 |
| 2026-10-18 | bench tuning after the rebuild | 1285 | 2 | 0 |
| 2026-10-18 | bench validation, Winnow-12B by tokens as the text judge | 0 | 41 | 0 |
| 2026-10-18 | bench quick, context judge on (local qwen3.8) | 282 | 38 | 0 |
| 2026-10-18 | train line-role trees, first-look books in their sets | 0 | 1 | 0 |
| 2026-10-18 | trust data, het-geluid-van-bananen--ia-scan | 93 | 5 | 0 |
| 2026-10-18 | trust data, het-schaduwhuis--ia-scan | 83 | 5 | 0 |
| 2026-10-18 | train arbiter after the rebuild | 0 | 9 | 0 |
| 2026-10-18 | bench tuning after the rebuild | 1461 | 4 | 0 |
| 2026-10-18 | bench validation, first-look books in their sets | 0 | 90 | 0 |
| 2026-10-18 | bench tuning, context judge on (local qwen3.8) | 0 | 293 | 0 |
| 2026-10-18 | bench validation, context judge on (local qwen3.8) | 0 | 50 | 1 |
| 2026-10-19 | build andere-levens (cold) | 236 | 200 | 0 |
| 2026-10-19 | build een-russische-roman (cold) | 265 | 225 | 0 |
| 2026-10-19 | context judge probe, can't tell allowed (100 items) | 0 | 57 | 1 |
| 2026-10-19 | bench validation, context judge on (local qwen3.8), rerun | 0 | 4 | 0 |
| 2026-10-19 | bench tuning, hyphen chains (warm) | 0 | 3 | 0 |
| 2026-10-19 | bench validation, hyphen chains (warm) | 0 | 4 | 0 |
| 2026-10-19 | bench tuning, chains + diaeresis + footnote star (warm) | 0 | 3 | 0 |
| 2026-10-19 | bench validation, chains + diaeresis + footnote star (warm) | 0 | 5 | 0 |
| 2026-10-19 | bench tuning, context judge on from sureness 0.7 (warm) | 0 | 3 | 0 |
| 2026-10-19 | bench tuning, context judge on from sureness 0.6 (warm) | 0 | 3 | 0 |
| 2026-10-19 | bench validation, context judge on from sureness 0.6 (warm) | 0 | 3 | 0 |
| 2026-10-19 | build au-pair--ia-scan 7-99 for its first look (cold, no score) | 93 | 125 | 0 |
| 2026-10-19 | bench first-look, Au pair | 93 | 0 | 0 |
| 2026-10-19 | probe: Nemotron-3.5-Bolt-74B-A9B on samples of the reader and judge sets | 0 | 0 | 0 |
| 2026-10-19 | probe: Nemotron-3.5-Bolt-74B-A9B as a context judge, 40 items | 0 | 0 | 1 |
| 2026-10-19 | probe: Nemotron-3.5-Bolt-74B-A9B as a context judge, 40 items | 0 | 11 | 0 |
| 2026-10-20 | build de-vergelding--ia-scan 9-107 for its first look (cold, no score) | 99 | 177 | 0 |
| 2026-10-20 | build glazuur--ia-scan 11-101 for its first look (cold, no score) | 91 | 137 | 0 |
| 2026-10-20 | build vanille-en-andere-smaken--dbnl-scan 9-79 for its first look (cold, no score) | 71 | 158 | 0 |
| 2026-10-20 | bench first-look, De vergelding + Glazuur + Vanille | 261 | 1 | 0 |
| 2026-10-20 | bench tuning, before the hyphen-keep fix (warm) | 0 | 3 | 1 |
| 2026-10-20 | train_sorter --save, Au pair + De vergelding + Glazuur added to tuning | 0 | 1 | 0 |
| 2026-10-20 | bench tuning, before the hyphen-keep fix (warm; sorter retrained on the larger tuning set) | 0 | 4 | 0 |
| 2026-10-20 | bench tuning, line-end hyphen kept by the OCR check (warm) | 0 | 3 | 0 |
| 2026-10-20 | bench tuning, line-end hyphen kept by the OCR check, in the built text too (warm) | 0 | 3 | 1 |
| 2026-10-20 | bench validation, before the hyphen-keep fix (warm; trees retrained) | 0 | 4 | 0 |
| 2026-10-20 | bench validation, line-end hyphen kept (warm) | 0 | 3 | 0 |
| 2026-10-20 | bench tuning, hyphen kept only where the joined word is known (warm) | 0 | 4 | 0 |
| 2026-10-20 | bench validation, hyphen kept only where the joined word is known (warm) | 0 | 4 | 0 |
| 2026-10-20 | trust data, au-pair--ia-scan | 93 | 0 | 0 |
| 2026-10-20 | trust data, de-vergelding--ia-scan | 99 | 0 | 0 |
| 2026-10-20 | trust data, glazuur--ia-scan | 91 | 0 | 0 |
| 2026-10-20 | train arbiter after the rebuild | 0 | 24 | 0 |
| 2026-10-20 | bench tuning after the rebuild | 1744 | 1 | 1 |
| 2026-10-20 | bench tuning after the arbiter retrain on Au pair, De vergelding, Glazuur (warm) | 0 | 3 | 0 |
| 2026-10-20 | bench validation after the arbiter retrain (warm) | 0 | 3 | 0 |
| 2026-10-20 | train arbiter without Au pair, De vergelding, Glazuur (restore) | 0 | 9 | 0 |
| 2026-10-20 | bench tuning after the arbiter restore (warm) | 0 | 3 | 0 |
| 2026-10-20 | trust data, all books, warm, rebuilt for the line-end features | 1500 | 3 | 0 |
| 2026-10-20 | train arbiter with line-end features, bench tuning and validation, warm | 1500 | 16 | 0 |
| 2026-10-20 | bench tuning, line-end arbiter, warm | 1500 | 4 | 0 |
| 2026-10-20 | judge screening, Fusion 27B via tokens, frozen set v1 | 520 | 0 | 1 |
| 2026-10-20 | olmOCR whole-page reading, 105 pages at 1288 px | 105 | 17 | 0 |
| 2026-10-20 | olmOCR suspect crops, all trust-data books, warm builds | 1500 | 6 | 0 |
| 2026-10-20 | olmOCR line readings of 9,349 suspect lines, MLX | 9349 | 84 | 0 |
| 2026-10-20 | H2O-Lightning-Omni-4B line triage, frozen reader set, MPS | 850 | 9 | 0 |
| 2026-10-21 | silent-error set: warm builds of the tuning books on the bench slices, crops | 1500 | 1 | 0 |
| 2026-10-21 | night chain: H2O on silent set, Qwen2.5-VL-72B reader screening | 900 | 53 | 0 |
| 2026-10-21 | bench tuning, sanity check after restoring the earlier arbiter, warm | 1500 | 3 | 0 |
| 2026-10-21 | bench tuning, superscript digits folded by the scorer, warm | 1500 | 3 | 0 |
| 2026-10-21 | bench tuning, whole-book hyphen spellings, warm | 1500 | 3 | 0 |
| 2026-10-21 | bench validation before and after the whole-book spellings, warm | 1500 | 6 | 0 |
| 2026-10-21 | init page kinds: edge pages by clef-flash through pagekinds.kinds, 27 books | 27 | 0 | 0 |
| 2026-10-21 | read model with thinking on, reader set v2 (850 lines), score and vote simulation | 850 | 60 | 0 |
| 2026-10-21 | page kinds: wording variant 2 on every edge page of 27 books, clef-flash | 27 | 22 | 0 |
| 2026-10-22 | page kinds: clef:27b on every edge page of 27 books | 27 | 62 | 0 |
| 2026-10-22 | title and author from the title and copyright pages, 27 books, read model | 27 | 66 | 0 |
| 2026-10-23 | bench tuning, trimmed sets, arbiter still with Crime (warm) | 0 | 3 | 0 |
| 2026-10-23 | bench tuning, arbiter retrained without Crime (warm) | 0 | 4 | 0 |
| 2026-10-23 | bench validation, arbiter retrained without Crime (warm) | 0 | 4 | 0 |
| 2026-10-23 | Laya line roles: 60-step timing run, then 19k validation predictions | 0 | 2 | 1 |
| 2026-10-23 | Laya line roles: 60-step run, then 19k validation predictions | 0 | 7 | 0 |
| 2026-10-23 | Laya line roles: 2 epochs on 11k clean rows, then 19k validation predictions | 0 | 22 | 0 |
| 2026-10-23 | page-level break probe: qwen on 94 tuning pages, resumed (warm) | 94 | 16 | 0 |
| 2026-10-23 | eval goede-dochter--nolayer 9-99 (cold, text layer stripped) | 91 | 91 | 0 |
| 2026-10-23 | eval goede-dochter--ia-scan 9-99 (warm, same models, for the pair) | 91 | 0 | 0 |
| 2026-10-23 | page-level line-role probe: qwen on 208 tuning pages (warm) | 208 | 49 | 0 |
| 2026-10-23 | eval goede-dochter--nolayer 9-99 with first-reading words (judges' crops cold) | 91 | 17 | 0 |
| 2026-10-23 | Kraken line recogniser, fold a (~22k lines, MPS, early stop) | 0 | 0 | 1 |
| 2026-10-23 | Kraken line recogniser, fold b (~22k lines, MPS, early stop) | 0 | 0 | 1 |
| 2026-10-23 | page-level roles, short answer: qwen on 208 tuning pages (warm) | 208 | 40 | 0 |
| 2026-10-23 | Qwen grid-padded crops, frozen reader set (800 lines) | 0 | 20 | 0 |
| 2026-10-24 | Qwen page roles, line-role training pages (cold), trees left one out | 2687 | 527 | 0 |
| 2026-10-24 | bench tuning, defaults before page roles (warm) | 0 | 10 | 0 |
| 2026-10-24 | bench tuning, page roles into the role trees (warm) | 0 | 11 | 0 |
| 2026-10-24 | bench tuning, ask threshold per kind (warm) | 0 | 11 | 0 |
| 2026-10-24 | qwen image-gain: frozen reader set with and without crops (800 lines) | 0 | 41 | 0 |
| 2026-10-24 | LightOnOCR-3-4B on the reader set (800 lines), pad 0 | 0 | 10 | 0 |
| 2026-10-24 | LightOnOCR-3-4B on the reader set (800 lines), pad 120 | 0 | 22 | 0 |
| 2026-10-24 | bench tuning, line-end comma kept before lower case (warm) | 0 | 10 | 1 |
| 2026-10-24 | bench validation, defaults (warm) | 0 | 14 | 0 |
| 2026-10-24 | bench validation, line-end comma kept before lower case (warm) | 0 | 5 | 0 |
| 2026-10-24 | bench tuning, half-accented doubled vowels dropped (warm) | 0 | 10 | 0 |
| 2026-10-24 | bench validation, half-accented doubled vowels dropped (warm) | 0 | 6 | 0 |
| 2026-10-24 | bench tuning, half accents and garbled readings dropped (warm) | 0 | 11 | 0 |
| 2026-10-24 | bench validation, half accents and garbled readings dropped (warm) | 0 | 6 | 0 |
| 2026-10-24 | bench tuning, half accents and marks dropped (warm) | 0 | 10 | 0 |
| 2026-10-24 | bench validation, half accents and marks dropped (warm) | 0 | 5 | 0 |
| 2026-10-24 | bench tuning, comma kept before lower case mid-line too (warm) | 0 | 10 | 0 |
| 2026-10-24 | bench validation, comma kept before lower case mid-line too (warm) | 0 | 6 | 0 |
| 2026-10-24 | bench tuning, arbiter without winnow (warm) | 0 | 1 | 1 |
| 2026-10-24 | bench tuning, arbiter without winnow (warm) | 0 | 10 | 0 |
| 2026-10-24 | page kinds at the edges by qwen (27 books, ~430 pages) | 430 | 54 | 0 |
| 2026-10-24 | bench tuning, page roles with picture marks into the trees (warm) | 0 | 10 | 0 |
| 2026-10-24 | bench validation, page roles with picture marks into the trees (warm) | 0 | 7 | 0 |
| 2026-10-24 | bench quick, defaults (warm) | 282 | 6 | 0 |
| 2026-10-24 | bench quick, without winnow (warm) | 282 | 6 | 0 |
| 2026-10-24 | bench quick, picture-marked page roles (warm) | 282 | 6 | 0 |
| 2026-10-24 | bench tuning, a short line ending in a comma starts a paragraph (warm) | 0 | 9 | 0 |
| 2026-10-24 | bench validation, a short line ending in a comma starts a paragraph (warm) | 0 | 5 | 0 |
| 2026-10-24 | bench tuning, any short line in justified text ends a paragraph (warm) | 0 | 9 | 0 |
| 2026-10-24 | bench validation, any short line in justified text ends a paragraph (warm) | 0 | 5 | 0 |
| 2026-10-24 | eval goede-dochter--nolayer 9-99, dashes measured on the image (warm) | 91 | 33 | 0 |
| 2026-10-24 | bench tuning, dash style measured on the line's height (warm) | 0 | 11 | 0 |
| 2026-10-24 | bench validation, dash style measured on the line's height (warm) | 0 | 96 | 0 |
| 2026-10-24 | bench tuning, ellipses measured through a first reading (warm) | 0 | 10 | 0 |
| 2026-10-25 | bench validation, ellipses measured through a first reading (Vanille re-read) | 0 | 97 | 0 |
| 2026-10-25 | bench tuning, seven slices grown (cold for ~585 new pages) | 585 | 503 | 0 |
| 2026-10-25 | bench tuning, arbiter trained on the grown slices (warm) | 0 | 11 | 0 |
| 2026-10-25 | bench validation, arbiter trained on the grown slices (warm) | 0 | 5 | 0 |
| 2026-10-25 | bench tuning, picture-marked page roles on the grown slices (page roles cold for new pages) | 585 | 120 | 0 |
| 2026-10-25 | bench validation, picture-marked page roles (warm) | 0 | 6 | 0 |
| 2026-10-25 | bench tuning, defaults on the grown slices with Au pair's verdicts (warm) | 0 | 12 | 0 |
| 2026-10-25 | bench tuning, page roles without picture pages (warm) | 0 | 11 | 0 |
| 2026-10-26 | bench tuning, eleven slices grown (cold for ~860 new pages) | 860 | 769 | 0 |
| 2026-10-26 | bench tuning, 3 questions a page (warm) | 3100 | 14 | 0 |
| 2026-10-26 | bench validation, 3 questions a page (warm) | 0 | 5 | 0 |
| 2026-11-01 | Hoe wij verdwijnen end to end: init, cold | 300 | 1 | 0 |
| 2026-11-01 | Hoe wij verdwijnen end to end: build after init, cold | 300 | 253 | 0 |
| 2026-11-01 | Pieter Daens end to end: init, cold | 804 | 2 | 0 |
| 2026-11-02 | Pieter Daens end to end: build after init, cold | 790 | 740 | 0 |
| 2026-11-02 | bench tuning, chapter numbers + short pages asked + structure check (warm) | 3100 | 21 | 0 |
| 2026-11-02 | bench validation, chapter numbers + short pages asked + structure check (warm) | 0 | 7 | 0 |
| 2026-11-02 | bench tuning, 15 books in parallel (warm), equality check | 3100 | 10 | 0 |
| 2026-11-02 | Pieter Daens rebuilt warm, body_pages [7, 787], today's code | 781 | 3 | 0 |
| 2026-11-02 | bench tuning, contents pages + front pages asked + title-page lines (warm, parallel) | 3100 | 10 | 0 |
| 2026-11-02 | bench validation, contents pages + front pages asked + title-page lines (warm, parallel) | 0 | 3 | 0 |
| 2026-11-02 | bench tuning, motto lines joined (warm, parallel) | 3100 | 10 | 0 |
| 2026-11-02 | bench validation, motto lines joined (warm, parallel) | 0 | 3 | 0 |
| 2026-11-02 | bench tuning, obvious questions out (warm, parallel) | 3100 | 10 | 0 |
| 2026-11-02 | bench validation, obvious questions out (warm, parallel) | 0 | 3 | 0 |
| 2026-11-02 | bench tuning, blank pages only when washed out (warm, parallel) | 3100 | 10 | 0 |
| 2026-11-02 | bench validation, blank pages only when washed out (warm, parallel) | 0 | 3 | 0 |
| 2026-11-02 | bench tuning, possessive after s-sounds (warm, parallel) | 3100 | 10 | 0 |
| 2026-11-02 | bench validation, possessive after s-sounds (warm, parallel) | 0 | 3 | 0 |
| 2026-11-02 | bench tuning, quotes closed at paragraph end (warm, parallel) | 3100 | 10 | 0 |
| 2026-11-02 | bench validation, quotes closed at paragraph end (warm, parallel) | 0 | 3 | 0 |
| 2026-11-03 | bench tuning, thirteen slices grown (cold for ~925 new pages, one book at a time) | 925 | 904 | 0 |
| 2026-11-03 | bench tuning, the changes of 2026-11-02 afternoon and evening (warm, parallel) | 4000 | 13 | 0 |
| 2026-11-03 | bench validation, the changes of 2026-11-02 afternoon and evening (warm, parallel) | 0 | 5 | 0 |
| 2026-11-03 | bench tuning, a spaced hyphen before punctuation set as a dash (warm, parallel) | 4000 | 12 | 0 |
| 2026-11-03 | bench validation, a spaced hyphen before punctuation set as a dash (warm, parallel) | 0 | 3 | 0 |
| 2026-11-03 | Pieter Daens rebuilt with the changes of 2026-11-02 and 03 (warm, judges re-asked where readings regroup) | 781 | 3 | 0 |
| 2026-11-03 | bench tuning, a lone italic word leans as far as the book's runs (warm, slants measured again) | 4000 | 13 | 0 |
| 2026-11-03 | bench validation, a lone italic word leans as far as the book's runs (warm, slants measured again) | 0 | 3 | 0 |
| 2026-11-03 | bench tuning, a lone italic word leans as far as the book's runs (warm, slants measured again) | 4000 | 13 | 0 |
| 2026-11-03 | bench tuning, a lone italic word on few stems needs 12 degrees (warm, slants measured again) | 4000 | 12 | 0 |
| 2026-11-03 | bench validation, a lone italic word on few stems needs 12 degrees (warm, slants measured again) | 0 | 3 | 0 |
| 2026-11-03 | bench tuning, baseline after Het schaduwhuis' italic classes (warm) | 4000 | 12 | 0 |
| 2026-11-03 | bench tuning, a lone word with a diagonal letter or acute accent needs 12 degrees (warm) | 4000 | 13 | 0 |
| 2026-11-03 | bench validation, a lone word with a diagonal letter or acute accent needs 12 degrees (warm) | 0 | 3 | 0 |
| 2026-11-03 | italic words with features and labels, tuning (warm builds, no models) | 4000 | 12 | 0 |
| 2026-11-03 | italic words with features and labels, validation (warm builds, no models) | 0 | 19 | 0 |
| 2026-11-04 | italic words from italics.features, tuning and validation (warm builds, no models) | 4000 | 17 | 0 |
| 2026-11-04 | bench tuning, learned italics and recurring chapter labels (warm) | 4000 | 12 | 1 |
| 2026-11-04 | bench tuning, learned italics and recurring chapter labels (warm) | 4000 | 13 | 0 |
| 2026-11-04 | bench validation, learned italics and recurring chapter labels (warm) | 0 | 4 | 0 |
| 2026-11-04 | bench tuning, learned italics, labelled chapter numbers settled (warm) | 4000 | 13 | 0 |
| 2026-11-04 | bench tuning, learned italics, opening boxes, numbers over labels settled (warm) | 4000 | 13 | 0 |
| 2026-11-04 | bench validation, learned italics, opening boxes, numbers over labels settled (warm) | 0 | 3 | 0 |
| 2026-11-04 | build stella, all changes since 2026-10-24 (warm) | 67 | 0 | 0 |
| 2026-11-04 | arbiter offline, leave one out, before the stop-before-lower feature | 0 | 26 | 0 |
| 2026-11-04 | arbiter offline, leave one out, with the stop-before-lower feature | 0 | 26 | 0 |
| 2026-11-04 | bench tuning, a stop added at a line end before lower case no version (warm) | 4000 | 13 | 0 |
| 2026-11-04 | bench validation, a stop added at a line end before lower case no version (warm) | 0 | 3 | 0 |
| 2026-11-05 | sorter lines rebuilt (warm builds, rules' roles) and scored with number_run | 0 | 24 | 0 |
| 2026-11-05 | sorter scored without number_run (cached lines) | 0 | 0 | 1 |
| 2026-11-05 | sorter scored without number_run (cached lines) | 0 | 2 | 0 |
| 2026-11-05 | train_sorter --save on the grown slices' lines (cached) | 0 | 1 | 0 |
| 2026-11-05 | bench tuning, line-role trees retrained on the grown slices (warm) | 4000 | 13 | 0 |
| 2026-11-05 | bench validation, line-role trees retrained on the grown slices (warm) | 0 | 4 | 0 |
| 2026-11-05 | sorter scored, bare folios at page edges never body (cached lines) | 0 | 2 | 0 |
| 2026-11-05 | train_sorter --save, folios never body | 0 | 1 | 0 |
| 2026-11-05 | bench tuning, line-role trees retrained, folios never body (warm) | 4000 | 13 | 0 |
| 2026-11-05 | golden overview regenerated (no models) | 0 | 14 | 0 |
| 2026-11-05 | bench tuning, nine books whole (cold for ~512 new pages, one book at a time) | 512 | 401 | 0 |
| 2026-11-05 | bench tuning, the night's heading changes (run gaps, sunk first lines, titled openings, drawing junk), warm | 4500 | 16 | 0 |
| 2026-11-05 | bench validation, the night's heading changes, warm | 0 | 4 | 0 |
| 2026-11-05 | bench tuning, a line repeated under a running head no running head (warm) | 4500 | 14 | 0 |
| 2026-11-05 | bench validation, a line repeated under a running head no running head (warm) | 0 | 3 | 0 |
| 2026-11-05 | bench tuning, an h read as b no version (warm) | 4500 | 14 | 0 |
| 2026-11-05 | bench validation, an h read as b no version (warm) | 0 | 3 | 0 |
| 2026-11-05 | bench tuning, a stop mid-line before a lower-case letter no version (warm) | 4500 | 12 | 0 |
| 2026-11-05 | bench validation, a stop mid-line before a lower-case letter no version (warm) | 0 | 3 | 0 |
| 2026-11-05 | bench tuning, mid-line stop with the next word undisputed, and an ij misread no version (warm) | 4500 | 12 | 0 |
| 2026-11-05 | bench validation, mid-line stop with the next word undisputed, and an ij misread no version (warm) | 0 | 3 | 0 |
| 2026-11-06 | bench tuning, a line of dots read from an inked slot between layer lines (warm) | 4500 | 13 | 0 |
| 2026-11-06 | bench validation, a line of dots read from an inked slot between layer lines (warm) | 0 | 4 | 0 |
| 2026-11-06 | bench tuning, dot lines from slots kept as body, a space read as a quote no version (warm) | 4500 | 13 | 0 |
| 2026-11-06 | bench validation, dot lines from slots kept as body, a space read as a quote no version (warm) | 0 | 3 | 0 |
| 2026-11-06 | bench tuning, dot lines from slots kept as body with their quote marks, a quote mark misread no version (warm) | 4500 | 13 | 0 |
| 2026-11-06 | bench validation, dot lines from slots kept as body with their quote marks, a quote mark misread no version (warm) | 0 | 3 | 0 |
| 2026-11-06 | bench tuning, a lost line of text read from an inked slot (warm) | 4500 | 13 | 0 |
| 2026-11-06 | bench validation, a lost line of text read from an inked slot (warm) | 0 | 3 | 0 |
| 2026-11-06 | bench tuning, a lost line of text read from an inked slot, as long as a line of the page (warm) | 4500 | 13 | 0 |
| 2026-11-06 | bench validation, a lost line of text read from an inked slot, as long as a line of the page (warm) | 0 | 3 | 0 |
| 2026-11-06 | bench tuning, a Dutch line-end break between clashing vowels keeps its hyphen (warm) | 4500 | 13 | 0 |
| 2026-11-06 | bench validation, a Dutch line-end break between clashing vowels keeps its hyphen (warm) | 0 | 3 | 0 |
| 2026-11-06 | tryout: quiet set v1, Qwen3.8-Flash-Next UD-Q2_K_XL via Unsloth Studio (SSD offload), stopped at 175 lines | 175 | 45 | 0 |
| 2026-11-06 | probe: Qwen3.8-Flash-Next UD-Q2_K_XL, crops doubled, 63 quiet-set lines | 63 | 15 | 0 |
| 2026-11-06 | probe: Qwen3.8-Flash-Next UD-Q2_K_XL, thinking on doubled crops, stopped at 12 lines | 12 | 6 | 0 |
| 2026-11-06 | bench tuning, a Dutch line-end break between clashing vowels keeps its hyphen, a word after it, no glide before (warm) | 4500 | 12 | 0 |
| 2026-11-06 | bench validation, a Dutch line-end break between clashing vowels keeps its hyphen, a word after it, no glide before (warm) | 0 | 3 | 0 |
| 2026-11-06 | bench tuning, a misread line where the chapter run has a gap read again (warm) | 4500 | 13 | 0 |
| 2026-11-06 | bench validation, a misread line where the chapter run has a gap read again (warm) | 0 | 3 | 0 |
| 2026-11-06 | bench tuning, a display line under a heading on a page without text is part of it (warm) | 4500 | 13 | 0 |
| 2026-11-06 | bench validation, a display line under a heading on a page without text is part of it (warm) | 0 | 3 | 0 |
| 2026-11-06 | bench tuning, a heading off the run and off-centre dropped (warm) | 4500 | 13 | 0 |
| 2026-11-06 | bench validation, a heading off the run and off-centre dropped (warm) | 0 | 3 | 0 |
| 2026-11-06 | bench tuning, punctuation after a chapter number left out of its value (warm) | 4500 | 13 | 0 |
| 2026-11-06 | bench validation, punctuation after a chapter number left out of its value (warm) | 0 | 3 | 0 |
| 2026-11-06 | bench tuning, a run-on heading measured against the book's full line (warm) | 4500 | 13 | 0 |
| 2026-11-06 | bench tuning, a text block the layer lost whole read line by line (warm) | 4500 | 13 | 0 |
| 2026-11-06 | bench validation, a text block the layer lost whole read line by line (warm) | 0 | 3 | 0 |
| 2026-11-06 | bench tuning, a text block the layer lost whole read line by line, none inside a region the layer reads (warm) | 4500 | 12 | 0 |
| 2026-11-06 | bench validation, a text block the layer lost whole read line by line, none inside a region the layer reads (warm) | 0 | 3 | 0 |
| 2026-11-06 | bench tuning, subscript digits and the fraction slash folded by the scorer (warm) | 4500 | 12 | 0 |
| 2026-11-06 | bench validation, subscript digits and the fraction slash folded by the scorer (warm) | 0 | 3 | 0 |
| 2026-11-07 | bench tuning, Goede dochter, De cipier and Het heft whole (cold for ~720 new pages, one book at a time) | 720 | 669 | 0 |
| 2026-11-07 | bench tuning, a repeated scan page left out, a short speck under half the chapter numbers' height no heading, Goede dochter's missing pages a verdict (warm) | 5200 | 15 | 0 |
| 2026-11-07 | bench validation, a repeated scan page left out, a short speck under half the chapter numbers' height no heading (warm) | 0 | 3 | 0 |
| 2026-11-07 | tryout: build judge set v2 (both judges' questions, 20 tuning books, warm) | 5200 | 30 | 0 |
| 2026-11-07 | bench tuning, a heading that is its page's printed number made the page number (warm) | 5200 | 16 | 0 |
| 2026-11-07 | bench validation, a heading that is its page's printed number made the page number (warm) | 0 | 3 | 0 |
| 2026-11-07 | tryout: judge set v2, clef:27b told the kinds of OCR error | 0 | 30 | 0 |
| 2026-11-07 | tryout: judge set v2, clef:27b told the kind its versions differ by | 0 | 25 | 0 |
| 2026-11-07 | tryout: judge set v2, clef:27b on a wide crop | 0 | 26 | 0 |
| 2026-11-07 | tryout: judge set v2, pplx-decider:27b-nvfp4 | 0 | 22 | 0 |
| 2026-11-07 | tryout: judge set v2, pplx-decider-flash:4b-nvfp4 | 0 | 4 | 0 |
| 2026-11-07 | tryout: judge set v2, pplx-decider:27b-nvfp4 on a wide crop | 0 | 25 | 0 |
| 2026-11-07 | tryout: judge set v2, d3:27b-nvfp4 | 0 | 22 | 0 |
| 2026-11-07 | tryout: judge set v2, d3:9b | 0 | 8 | 0 |
| 2026-11-07 | tryout: judge set v2, autotrust-jev:9b-nvfp4 | 0 | 0 | 1 |
| 2026-11-07 | tryout: judge set v2, autotrust-jev:35b-nvfp4 | 0 | 5 | 0 |
| 2026-11-07 | tryout: judge set v2, autotrust-jev:9b-nvfp4 on the text question | 0 | 4 | 0 |
| 2026-11-07 | bench tuning, a reading's ligature glyph spelled out before the OCR check compares (warm) | 5200 | 18 | 0 |
| 2026-11-07 | bench validation, a reading's ligature glyph spelled out before the OCR check compares (warm) | 0 | 3 | 0 |
| 2026-11-07 | trust data, goede-dochter--ia-scan | 500 | 22 | 0 |
| 2026-11-07 | trust data, vals-alarm--ia-scan | 178 | 7 | 0 |
| 2026-11-07 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 2 | 0 |
| 2026-11-07 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 4 | 0 |
| 2026-11-07 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 6 | 0 |
| 2026-11-07 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 2 | 0 |
| 2026-11-07 | trust data, metro-2033--ia-scan | 257 | 8 | 0 |
| 2026-11-07 | trust data, de-cipier--ia-scan | 474 | 12 | 0 |
| 2026-11-07 | trust data, artemis--ia-scan | 305 | 7 | 0 |
| 2026-11-07 | trust data, de-tuin-van-de-avondnevel--ia-scan | 244 | 16 | 0 |
| 2026-11-07 | trust data, de-eerlijke-vinder--ia-scan | 84 | 4 | 0 |
| 2026-11-07 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 1 | 0 |
| 2026-11-07 | trust data, the-thief-takers-apprentice--ia-scan | 155 | 4 | 0 |
| 2026-11-07 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 20 | 0 |
| 2026-11-07 | trust data, doodskleed--ia-scan | 276 | 9 | 0 |
| 2026-11-07 | trust data, het-ijzige-land--ia-scan | 318 | 11 | 0 |
| 2026-11-07 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 1 | 0 |
| 2026-11-07 | trust data, vuurspel--ia-scan | 21 | 2 | 0 |
| 2026-11-07 | trust data, monterosso-mon-amour--ia-scan | 88 | 2 | 0 |
| 2026-11-07 | trust data, het-geluid-van-bananen--ia-scan | 315 | 11 | 0 |
| 2026-11-07 | trust data, het-schaduwhuis--ia-scan | 320 | 10 | 0 |
| 2026-11-07 | trust data, stella | 67 | 1 | 0 |
| 2026-11-07 | trust data, ex-minnaar | 273 | 13 | 0 |
| 2026-11-07 | train arbiter after the rebuild | 0 | 24 | 0 |
| 2026-11-07 | bench tuning after the rebuild | 5293 | 30 | 0 |
| 2026-11-07 | bench validation, judge panel p1 (autotrust-jev:35b-nvfp4) | 0 | 27 | 0 |
| 2026-11-07 | trust data, goede-dochter--ia-scan | 500 | 39 | 0 |
| 2026-11-07 | trust data, vals-alarm--ia-scan | 178 | 13 | 0 |
| 2026-11-07 | bench tuning, judge panel p1 (autotrust-jev), asking below 0.85 (warm) | 5200 | 16 | 0 |
| 2026-11-07 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 15 | 0 |
| 2026-11-07 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 14 | 0 |
| 2026-11-07 | bench tuning, judge panel p1 (autotrust-jev), asking below 0.9 (warm) | 5200 | 16 | 0 |
| 2026-11-07 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 10 | 0 |
| 2026-11-07 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 4 | 0 |
| 2026-11-07 | bench tuning, today's arbiter asking below 0.85 (warm) | 5200 | 16 | 0 |
| 2026-11-07 | trust data, metro-2033--ia-scan | 257 | 12 | 0 |
| 2026-11-07 | bench tuning, today's arbiter asking below 0.9 (warm) | 5200 | 16 | 0 |
| 2026-11-07 | trust data, de-cipier--ia-scan | 474 | 20 | 0 |
| 2026-11-07 | trust data, artemis--ia-scan | 305 | 11 | 0 |
| 2026-11-07 | trust data, de-tuin-van-de-avondnevel--ia-scan | 244 | 27 | 0 |
| 2026-11-07 | trust data, de-eerlijke-vinder--ia-scan | 84 | 7 | 0 |
| 2026-11-07 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 1 | 0 |
| 2026-11-07 | trust data, the-thief-takers-apprentice--ia-scan | 155 | 7 | 0 |
| 2026-11-07 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 34 | 0 |
| 2026-11-07 | trust data, doodskleed--ia-scan | 276 | 15 | 0 |
| 2026-11-07 | trust data, het-ijzige-land--ia-scan | 318 | 17 | 0 |
| 2026-11-07 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 2 | 0 |
| 2026-11-07 | trust data, vuurspel--ia-scan | 21 | 2 | 0 |
| 2026-11-07 | trust data, monterosso-mon-amour--ia-scan | 88 | 4 | 0 |
| 2026-11-08 | trust data, het-geluid-van-bananen--ia-scan | 315 | 19 | 0 |
| 2026-11-08 | trust data, het-schaduwhuis--ia-scan | 320 | 18 | 0 |
| 2026-11-08 | trust data, stella | 67 | 2 | 0 |
| 2026-11-08 | trust data, ex-minnaar | 273 | 23 | 0 |
| 2026-11-08 | train arbiter after the rebuild | 0 | 24 | 0 |
| 2026-11-08 | bench tuning after the rebuild | 5293 | 55 | 0 |
| 2026-11-08 | bench tuning, judge panel p2 (autotrust-jev, d3), asking below 0.85 (warm) | 5200 | 16 | 0 |
| 2026-11-08 | bench tuning, judge panel p2 (autotrust-jev, d3), asking below 0.9 (warm) | 5200 | 16 | 0 |
| 2026-11-08 | bench validation, judge panel p2 (autotrust-jev:35b-nvfp4,d3:9b) | 0 | 56 | 0 |
| 2026-11-08 | bench validation, judge panel p2, asking below 0.85 (warm) | 0 | 3 | 0 |
| 2026-11-08 | trust data, goede-dochter--ia-scan | 500 | 114 | 0 |
| 2026-11-08 | trust data, vals-alarm--ia-scan | 178 | 36 | 0 |
| 2026-11-08 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 7 | 0 |
| 2026-11-08 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 18 | 0 |
| 2026-11-08 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 28 | 0 |
| 2026-11-08 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 10 | 0 |
| 2026-11-08 | trust data, metro-2033--ia-scan | 257 | 32 | 0 |
| 2026-11-08 | trust data, de-cipier--ia-scan | 474 | 55 | 0 |
| 2026-11-08 | trust data, artemis--ia-scan | 305 | 32 | 0 |
| 2026-11-08 | trust data, de-tuin-van-de-avondnevel--ia-scan | 244 | 78 | 0 |
| 2026-11-08 | trust data, de-eerlijke-vinder--ia-scan | 84 | 20 | 0 |
| 2026-11-08 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 2 | 0 |
| 2026-11-08 | trust data, the-thief-takers-apprentice--ia-scan | 155 | 20 | 0 |
| 2026-11-08 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 97 | 0 |
| 2026-11-08 | trust data, doodskleed--ia-scan | 276 | 43 | 0 |
| 2026-11-08 | trust data, het-ijzige-land--ia-scan | 318 | 45 | 0 |
| 2026-11-08 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 5 | 0 |
| 2026-11-08 | trust data, vuurspel--ia-scan | 21 | 5 | 0 |
| 2026-11-08 | trust data, monterosso-mon-amour--ia-scan | 88 | 12 | 0 |
| 2026-11-08 | trust data, het-geluid-van-bananen--ia-scan | 315 | 57 | 0 |
| 2026-11-08 | trust data, het-schaduwhuis--ia-scan | 320 | 50 | 0 |
| 2026-11-08 | trust data, stella | 67 | 6 | 0 |
| 2026-11-08 | trust data, ex-minnaar | 273 | 71 | 0 |
| 2026-11-08 | train arbiter after the rebuild | 0 | 24 | 0 |
| 2026-11-08 | tryout: judge set v2, d1:3b | 0 | 7 | 0 |
| 2026-11-08 | bench tuning, judge panel p3 (+ pplx wide), asking below 0.9 (warm) | 5200 | 279 | 0 |
| 2026-11-08 | tryout: judge set v2, d1-omni:2b | 0 | 2 | 0 |
| 2026-11-08 | bench validation, judge panel p2, asking below 0.9 (warm) | 0 | 13 | 0 |
| 2026-11-08 | bench tuning, judge panel p3 (+ pplx wide), asking below 0.85 (warm) | 5200 | 19 | 0 |
| 2026-11-08 | bench tuning, a suspended hyphen whose closed form is a word, an abbreviation in capitals keeps its hyphen (warm) | 5200 | 17 | 0 |
| 2026-11-08 | bench validation, the same hyphen rules (warm) | 0 | 3 | 0 |
| 2026-11-08 | trust data, goede-dochter--ia-scan | 500 | 50 | 0 |
| 2026-11-08 | trust data, vals-alarm--ia-scan | 178 | 15 | 0 |
| 2026-11-08 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 3 | 0 |
| 2026-11-08 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 7 | 0 |
| 2026-11-08 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 12 | 0 |
| 2026-11-08 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 5 | 0 |
| 2026-11-09 | trust data, metro-2033--ia-scan | 257 | 13 | 0 |
| 2026-11-09 | trust data, de-cipier--ia-scan | 474 | 23 | 0 |
| 2026-11-09 | trust data, artemis--ia-scan | 305 | 12 | 0 |
| 2026-11-09 | trust data, de-tuin-van-de-avondnevel--ia-scan | 244 | 32 | 0 |
| 2026-11-09 | trust data, de-eerlijke-vinder--ia-scan | 84 | 8 | 0 |
| 2026-11-09 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 1 | 0 |
| 2026-11-09 | trust data, the-thief-takers-apprentice--ia-scan | 155 | 8 | 0 |
| 2026-11-09 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 38 | 0 |
| 2026-11-09 | trust data, doodskleed--ia-scan | 276 | 16 | 0 |
| 2026-11-09 | bench validation, judge panel p3, asking below 0.9 (pplx cold) | 0 | 243 | 0 |
| 2026-11-09 | trust data, het-ijzige-land--ia-scan | 318 | 9 | 0 |
| 2026-11-09 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 1 | 0 |
| 2026-11-09 | trust data, vuurspel--ia-scan | 21 | 1 | 0 |
| 2026-11-09 | trust data, monterosso-mon-amour--ia-scan | 88 | 2 | 0 |
| 2026-11-09 | trust data, het-geluid-van-bananen--ia-scan | 315 | 9 | 0 |
| 2026-11-09 | trust data, het-schaduwhuis--ia-scan | 320 | 8 | 0 |
| 2026-11-09 | trust data, stella | 67 | 1 | 0 |
| 2026-11-09 | trust data, ex-minnaar | 273 | 11 | 0 |
| 2026-11-09 | train arbiter after the rebuild | 0 | 23 | 0 |
| 2026-11-09 | bench tuning after the rebuild | 5293 | 29 | 0 |
| 2026-11-09 | bench validation, judge panel p4 (p2 + autotrust-jev 9B text), asking below 0.9 | 0 | 25 | 0 |
| 2026-11-09 | bench tuning, production after the night's merges (warm) | 5200 | 13 | 1 |
| 2026-11-09 | bench tuning, production after the night's merges (warm) | 5200 | 15 | 0 |
| 2026-11-09 | tryout: judge set v2, Mistral-Small-3.2-24B Q8_0 on the text question | 0 | 13 | 0 |
| 2026-11-09 | probe: small capitals, main with the judge panel | 36 | 8 | 0 |
| 2026-11-09 | probe: small capitals, branch with the judge panel | 36 | 4 | 0 |
| 2026-11-09 | bench tuning, small capitals on production | 5200 | 60 | 0 |
| 2026-11-09 | bench tuning, small capitals on production | 5200 | 15 | 0 |
| 2026-11-09 | probe: small capitals read lower, vision judges | 207 | 15 | 0 |
| 2026-11-09 | init ends with unsure page kinds asked again (27 labelled books, beside the Nervous build) | 0 | 19 | 0 |
| 2026-11-09 | Nervous System build resumed in the judging, judges one at a time (warm readings) | 280 | 14 | 0 |
| 2026-11-10 | Going into a Dark House end to end: build after init, cold | 187 | 148 | 0 |
| 2026-11-10 | The Loudest Sound and Nothing end to end: build after init, cold | 237 | 148 | 0 |
| 2026-11-10 | bench tuning, the night's changes of 2026-11-09 (warm) | 5293 | 4 | 0 |
| 2026-11-10 | bench validation, the night's changes of 2026-11-09 (warm) | 0 | 1 | 0 |
| 2026-11-10 | probe: the quote check as a reader, off and on, Nervous System, Loudest Sound, De tuin's tuning slice (warm but for the new suspects) | 780 | 45 | 0 |
| 2026-11-11 | probe: small capitals, Nervous System whole on a copy with ROBO_LOWER_CAPITALS (warm but for the new suspects) | 280 | 9 | 0 |
| 2026-11-11 | probe: lower-case small capitals, short test off and on (one book at a time) | 120 | 15 | 1 |
| 2026-11-11 | probe: lower-case small capitals, the judges on the wide crop (tight answers cached) | 0 | 9 | 0 |
| 2026-11-11 | probe: lower-case small capitals, short test off and on (one book at a time, five books' answers cached) | 120 | 8 | 0 |
| 2026-11-11 | probe: the quote check as a reader, off and on, after it takes a pairing reading's end (warm but for the new suspects) | 780 | 4 | 0 |
| 2026-11-11 | bench tuning, main as the baseline for small capitals and the quote reader (warm) | 5293 | 4 | 0 |
| 2026-11-11 | bench tuning, small-caps branch with ROBO_LOWER_CAPITALS (cold for the new suspects, one book at a time) | 5293 | 80 | 0 |
| 2026-11-11 | bench validation, main as the baseline for small capitals and the quote reader (warm) | 0 | 1 | 0 |
| 2026-11-11 | bench validation, small-caps branch with ROBO_LOWER_CAPITALS (cold for the new suspects, one book at a time) | 0 | 25 | 0 |
| 2026-11-11 | bench tuning, small-caps branch with ROBO_LOWER_CAPITALS after the pruning (warm but for changed suspects) | 5293 | 20 | 0 |
| 2026-11-11 | bench validation, small-caps branch with ROBO_LOWER_CAPITALS after the pruning (warm but for changed suspects) | 0 | 3 | 0 |
| 2026-11-11 | trust data rebuilt with ROBO_LOWER_CAPITALS, every book (warm where the benches reached) | 0 | 27 | 0 |
| 2026-11-11 | train arbiter on the trust data with lower-case doubts | 0 | 24 | 0 |
| 2026-11-11 | bench tuning, small-caps branch with ROBO_LOWER_CAPITALS and the arbiter retrained on its doubts (warm) | 5293 | 16 | 0 |
| 2026-11-11 | bench validation, small-caps branch with ROBO_LOWER_CAPITALS and the arbiter retrained on its doubts (warm) | 0 | 3 | 0 |
| 2026-11-11 | bench tuning, small-caps branch with ROBO_LOWER_CAPITALS after the accent pruning (warm but for changed suspects) | 5293 | 17 | 0 |
| 2026-11-11 | bench validation, small-caps branch with ROBO_LOWER_CAPITALS after the accent pruning (warm but for changed suspects) | 0 | 2 | 0 |
| 2026-11-11 | trust data rebuilt without the lower-case doubts, the retraining's control (warm) | 0 | 13 | 0 |
| 2026-11-11 | train arbiter on the control trust data | 0 | 23 | 0 |
| 2026-11-11 | bench tuning, small-caps branch without the doubts, the control arbiter (warm) | 5293 | 16 | 0 |
| 2026-11-11 | bench tuning, small-caps branch with the lower-case doubts off (warm but for changed suspects) | 5293 | 16 | 0 |
| 2026-11-11 | bench validation, small-caps branch with the lower-case doubts off (warm but for changed suspects) | 0 | 2 | 0 |
| 2026-11-11 | train arbiter on production's trust data again (reproduction) | 0 | 23 | 0 |
| 2026-11-11 | bench tuning, the quote check as a reader (cold for its suspects, one book at a time) | 5293 | 127 | 0 |
| 2026-11-11 | bench validation, the quote check as a reader (cold for its suspects, one book at a time) | 0 | 33 | 0 |
| 2026-11-11 | bench tuning, main with the lower-case doubts on by default (warm) | 5293 | 16 | 0 |
| 2026-11-11 | bench validation, main with the lower-case doubts on by default (warm) | 0 | 2 | 0 |
| 2026-11-11 | bench tuning, the quote check as a reader, unpaired paragraphs still asked (cold for new suspects) | 5293 | 17 | 0 |
| 2026-11-11 | bench validation, the quote check as a reader, unpaired paragraphs still asked (cold for new suspects) | 0 | 3 | 0 |
| 2026-11-11 | bench tuning, the arbiter of ten seeds with a smooth calibration (warm) | 5293 | 16 | 0 |
| 2026-11-11 | bench validation, the arbiter of ten seeds with a smooth calibration (warm) | 0 | 2 | 0 |
| 2026-11-11 | bench tuning, the arbiter of ten seeds with a smooth calibration, asking below 0.93 (warm) | 5293 | 16 | 0 |
| 2026-11-11 | bench tuning, the arbiter of ten seeds with a smooth calibration, asking below 0.95 (warm) | 5293 | 17 | 0 |
| 2026-11-11 | bench validation, the arbiter of ten seeds with a smooth calibration, asking below 0.93 (warm) | 0 | 1 | 0 |
| 2026-11-11 | arbiter trained, twenty seeds and the smooth calibration, with a copy without each tuning book (CPU) | 0 | 75 | 0 |
| 2026-11-11 | bench validation, the arbiter of twenty seeds with a smooth calibration, asking below 0.93 (warm) | 0 | 1 | 0 |
| 2026-11-12 | render and compare over every book with trust data, its votes written (CPU) | 0 | 20 | 0 |
| 2026-11-12 | bench tuning, batch five: six books whole (cold for the pages left, one book at a time) | 915 | 779 | 0 |
| 2026-11-12 | arbiter scored leaving one book out, with render and compare as a judge (CPU) | 0 | 98 | 0 |
| 2026-11-12 | bench tuning on batch five's slices, the arbiter of twenty seeds with a smooth calibration, asking below 0.93 (warm) | 0 | 4 | 0 |
| 2026-11-12 | bench tuning, baseline with italics counted by place, batch five's slices (warm) | 0 | 4 | 0 |
| 2026-11-12 | bench tuning, the arbiter of twenty seeds asking below 0.93, italics by place (warm) | 0 | 4 | 0 |
| 2026-11-12 | bench validation, baseline with italics counted by place, batch five's slices (warm) | 0 | 1 | 0 |
| 2026-11-12 | bench validation, the arbiter of twenty seeds asking below 0.93, italics by place (warm) | 0 | 1 | 0 |
| 2026-11-12 | arbiter trained on batch five's trust data, twenty seeds, with a copy without each tuning book (CPU) | 0 | 166 | 0 |
| 2026-11-12 | bench tuning, the arbiter retrained on batch five's trust data, asking below 0.93 (warm) | 0 | 4 | 0 |
| 2026-11-12 | bench validation, the arbiter retrained on batch five's trust data, asking below 0.93 (warm) | 0 | 1 | 0 |
| 2026-11-12 | arbiter scored leaving one book out, the same data without render and compare (CPU) | 0 | 186 | 0 |
| 2026-11-12 | typefaces matched for 33 books, six at a time (CPU) | 0 | 29 | 1 |
| 2026-11-12 | typefaces matched for 33 books, six at a time (CPU) | 0 | 0 | 0 |
| 2026-11-12 | typefaces matched for 33 books, six at a time (CPU) | 0 | 0 | 0 |
| 2026-11-12 | trust data rebuilt with the judge render, six books at a time (warm) | 0 | 18 | 0 |
| 2026-11-12 | bench tuning, baseline before the spacing repairs (warm) | 0 | 5 | 0 |
| 2026-11-12 | bench tuning, the four spacing repairs (warm) | 0 | 5 | 0 |
| 2026-11-12 | bench validation, baseline before the spacing repairs (warm) | 0 | 1 | 0 |
| 2026-11-12 | bench validation, the four spacing repairs (warm) | 0 | 1 | 0 |
| 2026-11-12 | typefaces matched for 33 books, six at a time (CPU) | 0 | 0 | 0 |
| 2026-11-12 | trust data rebuilt with the judge render, six books at a time (warm) | 0 | 18 | 0 |
| 2026-11-12 | typefaces matched for 33 books, six at a time (CPU) | 0 | 0 | 0 |
| 2026-11-12 | arbiter trained on the same data without render, the control (CPU) | 0 | 212 | 0 |
| 2026-11-12 | arbiter trained with the judge render, beside its control (CPU) | 0 | 212 | 0 |
| 2026-11-12 | bench tuning, the control arbiter of the render test, asking below 0.93 (warm) | 0 | 4 | 0 |
| 2026-11-12 | bench validation, the control arbiter of the render test, asking below 0.93 (warm) | 0 | 1 | 0 |
| 2026-11-12 | bench tuning with the judge render, against its control, asking below 0.93 (warm but for its fits) | 0 | 10 | 0 |
| 2026-11-12 | bench validation with the judge render, against its control, asking below 0.93 (warm but for its fits) | 0 | 4 | 0 |
| 2026-11-13 | trust data rebuilt with the judge render, typefaces by the judge's fit, six books at a time (warm but for its fits) | 0 | 18 | 0 |
| 2026-11-13 | arbiter trained with the judge render, second round (CPU) | 0 | 77 | 0 |
| 2026-11-13 | bench tuning with the judge render, second round, against the control, asking below 0.93 (warm but for its fits) | 0 | 10 | 0 |
| 2026-11-13 | bench validation with the judge render, second round, against the control, asking below 0.93 (warm but for its fits) | 0 | 4 | 0 |
| 2026-11-13 | bench tuning with the judge render, no vote on display type, against the control, asking below 0.93 (warm but for its fits) | 0 | 15 | 0 |
| 2026-11-13 | bench validation with the judge render, no vote on display type, against the control, asking below 0.93 (warm but for its fits) | 0 | 4 | 0 |
| 2026-11-13 | bench tuning, the control arbiter of the render test, the branch's code (warm) | 0 | 4 | 0 |
| 2026-11-13 | bench validation, the control arbiter of the render test, the branch's code (warm) | 0 | 1 | 0 |
| 2026-11-13 | bench tuning with the judge render, the branch's code, against its control (warm) | 0 | 4 | 0 |
| 2026-11-13 | bench validation with the judge render, the branch's code, against its control (warm) | 0 | 1 | 0 |
| 2026-11-13 | bench tuning, the control arbiter of the render test, the branch's code (warm) | 0 | 4 | 0 |
| 2026-11-13 | bench validation, the control arbiter of the render test, the branch's code (warm) | 0 | 1 | 0 |
| 2026-11-13 | bench tuning with the judge render, the branch's code, against its control (warm) | 0 | 4 | 0 |
| 2026-11-13 | bench validation with the judge render, the branch's code, against its control (warm) | 0 | 1 | 0 |
| 2026-11-13 | bench tuning, baseline on main: render judge's branch merged, production's arbiter asking below 0.93 (warm) | 0 | 4 | 0 |
| 2026-11-13 | bench validation, baseline on main: render judge's branch merged, production's arbiter asking below 0.93 (warm) | 0 | 1 | 0 |
| 2026-11-13 | trust data for 26 books with the judge render, the three tuning books without any among them, six at a time (warm but for its fits) | 0 | 8 | 0 |
| 2026-11-13 | arbiter trained on 26 books without render, the control (CPU) | 0 | 245 | 0 |
| 2026-11-13 | arbiter trained on 26 books with the judge render, beside its control (CPU) | 0 | 246 | 0 |
| 2026-11-13 | bench tuning, the control arbiter trained on 26 books (warm) | 0 | 4 | 0 |
| 2026-11-13 | bench validation, the control arbiter trained on 26 books (warm) | 0 | 1 | 0 |
| 2026-11-13 | bench tuning with the judge render, the arbiter trained on 26 books, against its control (warm) | 0 | 4 | 0 |
| 2026-11-13 | bench validation with the judge render, the arbiter trained on 26 books, against its control (warm) | 0 | 1 | 0 |
| 2026-11-13 | bench tuning, chapter numbers before a title by their run, production's arbiter (warm) | 0 | 4 | 0 |
| 2026-11-13 | bench validation, chapter numbers before a title by their run, production's arbiter (warm) | 0 | 1 | 0 |
| 2026-11-13 | bench tuning with the judge render, against production's arbiter, both with the chapter run for titled numbers (warm) | 0 | 4 | 0 |
| 2026-11-13 | bench validation with the judge render, against production's arbiter, both with the chapter run for titled numbers (warm) | 0 | 1 | 0 |
| 2026-11-13 | trust data rebuilt with both render judges, six books at a time (warm but for their fits) | 0 | 37 | 0 |
| 2026-11-13 | arbiter trained with both render judges (CPU) | 0 | 85 | 0 |
| 2026-11-13 | bench tuning with both render judges, against production's baseline (warm but for their fits) | 0 | 18 | 0 |
| 2026-11-13 | bench validation with both render judges, against production's baseline (warm but for their fits) | 0 | 9 | 0 |
| 2026-11-13 | bench tuning, baseline with render and compare on by default (warm) | 0 | 5 | 0 |
| 2026-11-13 | bench validation, baseline with render and compare on by default (warm) | 0 | 1 | 0 |
| 2026-11-14 | arbiter trained with render-differ in render's place (CPU) | 0 | 96 | 0 |
| 2026-11-14 | bench tuning, baseline on the references without the e-books' stray spaces (warm) | 0 | 5 | 0 |
| 2026-11-14 | bench validation, baseline on the references without the e-books' stray spaces (warm) | 0 | 1 | 0 |
| 2026-11-14 | bench tuning, render-differ in render's place, against main's baseline on the mended references (warm) | 0 | 5 | 0 |
| 2026-11-14 | bench validation, render-differ in render's place, against main's baseline on the mended references (warm) | 0 | 1 | 0 |
| 2026-11-14 | typefaces matched again with the kerning choice, six at a time (CPU) | 0 | 40 | 0 |
| 2026-11-14 | trust data rebuilt with the render judge kerning per book, six books at a time (warm but for its fits) | 0 | 18 | 0 |
| 2026-11-14 | arbiter trained with the render judge kerning per book (CPU) | 0 | 87 | 0 |
| 2026-11-14 | bench tuning, the render judge kerning per book, against main's baseline on the mended references (warm but for its fits) | 0 | 10 | 0 |
| 2026-11-14 | bench validation, the render judge kerning per book, against main's baseline on the mended references (warm but for its fits) | 0 | 4 | 0 |
| 2026-11-14 | bench tuning, baseline with the golden books' errata from the e-book (warm) | 0 | 5 | 0 |
| 2026-11-14 | bench validation, baseline with the golden books' errata from the e-book (warm) | 0 | 1 | 0 |
| 2026-11-14 | italic words collected on the grown tuning and validation slices (CPU) | 0 | 3 | 0 |
| 2026-11-14 | italic trees saved on the grown slices (CPU) | 0 | 5 | 0 |
| 2026-11-14 | line-role trees rebuilt and saved on the grown slices (CPU) | 0 | 17 | 0 |
| 2026-11-14 | render fits and differ measures drawn for the trust data (CPU, 8 workers) | 0 | 9 | 0 |
| 2026-11-14 | bench tuning, both learned trees retrained on the grown slices (warm) | 0 | 7 | 0 |
| 2026-11-14 | probe: render measures as arbiter columns, both (CPU) | 0 | 4 | 0 |
| 2026-11-14 | bench validation, both learned trees retrained on the grown slices (warm) | 0 | 3 | 0 |
| 2026-11-14 | probe: render measures as arbiter columns, only-fit (CPU) | 0 | 5 | 0 |
| 2026-11-14 | bench tuning, the grown italic trees alone (warm) | 0 | 5 | 0 |
| 2026-11-14 | bench validation, the grown italic trees alone (warm) | 0 | 1 | 0 |
| 2026-11-14 | probe: render measures as arbiter columns, only-differ (CPU) | 0 | 5 | 0 |
| 2026-11-14 | bench tuning, chapter misreads side by side and headings as the EPUB sets them (warm) | 0 | 4 | 0 |
| 2026-11-14 | bench validation, chapter misreads side by side and headings as the EPUB sets them (warm) | 0 | 1 | 0 |
| 2026-11-14 | probe: render measures as arbiter columns, control (CPU) | 0 | 4 | 0 |
| 2026-11-14 | probe: the book's vocabulary as arbiter columns, COUNTS (CPU) | 0 | 4 | 0 |
| 2026-11-14 | probe: the book's vocabulary as arbiter columns, VOCAB_WORDS (CPU) | 0 | 4 | 0 |
| 2026-11-14 | trust data rebuilt with the render judge's measures, six books at a time (warm but for its fits) | 0 | 4 | 0 |
| 2026-11-14 | probe: the book's vocabulary as arbiter columns, VOCAB_KNOWN (CPU) | 0 | 6 | 0 |
| 2026-11-14 | Nervous System rebuilt with the render judge (warm readings and model judges) | 280 | 15 | 0 |
| 2026-11-14 | probe: the book's vocabulary as arbiter columns, VOCAB_CONTROL (CPU) | 0 | 5 | 0 |
| 2026-11-14 | trust data rebuilt with the render judge's measures, six books at a time (warm but for its fits) | 0 | 26 | 0 |
| 2026-11-14 | heading misses on the warm tuning builds (no models) | 0 | 21 | 0 |
| 2026-11-14 | bench tuning, headings' quotes curled (warm) | 0 | 5 | 0 |
| 2026-11-14 | bench validation, headings' quotes curled (warm) | 0 | 1 | 0 |
| 2026-11-14 | Pieter Daens rebuilt with the render judge (warm readings and model judges) | 781 | 98 | 0 |
| 2026-11-14 | arbiter trained with the render judge's measures as columns (CPU) | 0 | 91 | 0 |
| 2026-11-14 | bench tuning, the render judge's measures as arbiter columns (warm) | 0 | 11 | 0 |
| 2026-11-14 | bench validation, the render judge's measures as arbiter columns (warm) | 0 | 5 | 0 |
| 2026-11-14 | bench tuning, headings' marks counted (warm) | 0 | 4 | 0 |
| 2026-11-14 | bench validation, headings' marks counted (warm) | 0 | 1 | 0 |
| 2026-11-14 | trust data, goede-dochter--ia-scan | 500 | 3 | 0 |
| 2026-11-14 | trust data, vals-alarm--ia-scan | 292 | 6 | 0 |
| 2026-11-14 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 0 | 0 |
| 2026-11-14 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 1 | 0 |
| 2026-11-14 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 1 | 0 |
| 2026-11-14 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 1 | 0 |
| 2026-11-14 | trust data, metro-2033--ia-scan | 458 | 6 | 0 |
| 2026-11-14 | trust data, de-cipier--ia-scan | 474 | 2 | 0 |
| 2026-11-14 | trust data, artemis--ia-scan | 305 | 1 | 0 |
| 2026-11-14 | probe: clef:27b on the italic trees' disagreements, 100 words | 0 | 17 | 0 |
| 2026-11-14 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 10 | 0 |
| 2026-11-14 | trust data, de-eerlijke-vinder--ia-scan | 84 | 0 | 0 |
| 2026-11-14 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-14 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 1 | 0 |
| 2026-11-14 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 2 | 0 |
| 2026-11-14 | trust data, doodskleed--ia-scan | 276 | 1 | 0 |
| 2026-11-14 | trust data, het-ijzige-land--ia-scan | 318 | 1 | 0 |
| 2026-11-14 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 0 | 0 |
| 2026-11-14 | trust data, vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-14 | trust data, monterosso-mon-amour--ia-scan | 88 | 0 | 0 |
| 2026-11-14 | trust data, het-geluid-van-bananen--ia-scan | 315 | 1 | 0 |
| 2026-11-14 | trust data, het-schaduwhuis--ia-scan | 320 | 1 | 0 |
| 2026-11-14 | trust data, stella | 67 | 0 | 0 |
| 2026-11-14 | trust data, ex-minnaar | 273 | 2 | 0 |
| 2026-11-14 | Andere levens' questions, crops as they were (clone, warm) | 0 | 1 | 0 |
| 2026-11-14 | probe: character language model as arbiter columns (CPU) | 0 | 6 | 0 |
| 2026-11-14 | probe: character language model's random-column control (CPU) | 0 | 5 | 0 |
| 2026-11-14 | Andere levens' questions, crops stopping at the descenders (clone, judges asked anew where cut) | 0 | 37 | 0 |
| 2026-11-14 | probe: character language model as arbiter columns (CPU) | 0 | 5 | 0 |
| 2026-11-14 | probe: character language model's random-column control (CPU) | 0 | 5 | 0 |
| 2026-11-14 | probe: judges on crops cut at the descenders, 300 places of three golden books | 0 | 18 | 0 |
| 2026-11-14 | Andere levens' questions, lone capitals drawn as small capitals too (clone; render redrawn) | 0 | 3 | 0 |
| 2026-11-14 | train arbiter after the rebuild | 0 | 99 | 0 |
| 2026-11-14 | bench tuning after the rebuild | 6208 | 12 | 0 |
| 2026-11-14 | bench validation, autotrust-jev 9B as a text-question seat beside the render panel (warm) | 0 | 2 | 0 |
| 2026-11-14 | bench tuning, clef:27b settling the two italic tree sets' disagreements | 0 | 36 | 0 |
| 2026-11-14 | probe: the book's spacing of a repeated form as arbiter columns (CPU) | 0 | 5 | 0 |
| 2026-11-14 | bench validation, clef:27b settling the two italic tree sets' disagreements | 0 | 2 | 0 |
| 2026-11-14 | probe: the book's spacing, random-column control (CPU) | 0 | 10 | 0 |
| 2026-11-14 | bench tuning, lone capitals drawn as small capitals too (render redrawn) | 0 | 15 | 0 |
| 2026-11-14 | bench validation, lone capitals drawn as small capitals too (render redrawn) | 0 | 4 | 0 |
| 2026-11-14 | bench tuning, the 4th judge with chapter numbers in words (warm) | 0 | 5 | 0 |
| 2026-11-14 | bench validation, the 4th judge with chapter numbers in words (warm) | 0 | 1 | 0 |
| 2026-11-14 | trust data with heading places, six books at a time (warm) | 0 | 3 | 0 |
| 2026-11-14 | Ex-minnaar rebuilt and its questions sampled (main, warm but for drawings and italic judging) | 0 | 5 | 0 |
| 2026-11-15 | arbiter trained with heading places (CPU) | 0 | 93 | 0 |
| 2026-11-15 | bench tuning, heading places in the arbiter's training (warm) | 0 | 6 | 0 |
| 2026-11-15 | bench validation, heading places in the arbiter's training (warm) | 0 | 1 | 0 |
| 2026-11-15 | bench tuning, the 4th judge, chapter words mended (warm) | 0 | 6 | 0 |
| 2026-11-15 | bench validation, the 4th judge, chapter words mended (warm) | 0 | 1 | 0 |
| 2026-11-15 | bench tuning, main with the italic judge and lone small capitals (warm but for drawings) | 0 | 6 | 0 |
| 2026-11-15 | bench validation, main with the italic judge and lone small capitals (warm but for drawings) | 0 | 1 | 0 |
| 2026-11-15 | probe: extra signals deciding when to ask (CPU) | 0 | 2 | 0 |
| 2026-11-15 | probe: clef:27b on the line-role trees' disagreements, 100 lines | 0 | 6 | 0 |
| 2026-11-15 | probe: extra signals deciding when to ask, random control (CPU) | 0 | 2 | 0 |
| 2026-11-15 | probe: judges on proposed accents | 0 | 35 | 0 |
| 2026-11-15 | probe: line-role judge, whole page, clef:27b | 92 | 11 | 0 |
| 2026-11-15 | De kus in de nacht, first build (cold) | 610 | 1041 | 0 |
| 2026-11-15 | De kus in de nacht, questions sampled (warm) | 0 | 3 | 0 |
| 2026-11-15 | nervous-system rebuilt with production of 2026-11-15 and its questions sampled | 0 | 8 | 0 |
| 2026-11-15 | pieter-daens rebuilt with production of 2026-11-15 and its questions sampled | 0 | 52 | 0 |
| 2026-11-15 | trust data, goede-dochter--ia-scan | 500 | 49 | 0 |
| 2026-11-15 | trust data, vals-alarm--ia-scan | 292 | 4 | 0 |
| 2026-11-15 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 2 | 0 |
| 2026-11-15 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 2 | 0 |
| 2026-11-15 | bench quick, production (warm) | 282 | 3 | 0 |
| 2026-11-16 | bench quick, two extra readers (the read model at twice the size, olmOCR-2) | 282 | 589 | 0 |
| 2026-11-16 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 7 | 0 |
| 2026-11-16 | arbiter with the same pair elsewhere, leave one book out | 0 | 0 | 1 |
| 2026-11-16 | arbiter with the same pair elsewhere, leave one book out | 0 | 4 | 0 |
| 2026-11-16 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 16 | 0 |
| 2026-11-16 | trust data, metro-2033--ia-scan | 458 | 2 | 0 |
| 2026-11-16 | trust data, de-cipier--ia-scan | 474 | 17 | 0 |
| 2026-11-16 | trust data, artemis--ia-scan | 305 | 1 | 0 |
| 2026-11-16 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 6 | 0 |
| 2026-11-16 | trust data, de-eerlijke-vinder--ia-scan | 84 | 32 | 0 |
| 2026-11-16 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-16 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 1 | 0 |
| 2026-11-16 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 5 | 0 |
| 2026-11-16 | trust data, doodskleed--ia-scan | 276 | 6 | 0 |
| 2026-11-16 | trust data, het-ijzige-land--ia-scan | 318 | 3 | 0 |
| 2026-11-16 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 1 | 0 |
| 2026-11-16 | trust data, vuurspel--ia-scan | 21 | 2 | 0 |
| 2026-11-16 | trust data, monterosso-mon-amour--ia-scan | 88 | 2 | 0 |
| 2026-11-16 | trust data, het-geluid-van-bananen--ia-scan | 315 | 9 | 0 |
| 2026-11-16 | trust data, het-schaduwhuis--ia-scan | 320 | 18 | 0 |
| 2026-11-16 | trust data, stella | 67 | 13 | 0 |
| 2026-11-16 | trust data, ex-minnaar | 273 | 2 | 0 |
| 2026-11-16 | train arbiter after the rebuild | 0 | 87 | 0 |
| 2026-11-16 | bench tuning after the rebuild | 6208 | 13 | 0 |
| 2026-11-16 | bench validation, accent doubts (arbiter trained with them) | 0 | 39 | 0 |
| 2026-11-16 | trust data, goede-dochter--ia-scan | 500 | 6 | 0 |
| 2026-11-16 | trust data, vals-alarm--ia-scan | 292 | 2 | 0 |
| 2026-11-16 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 0 | 0 |
| 2026-11-16 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 1 | 0 |
| 2026-11-16 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 2 | 0 |
| 2026-11-16 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 1 | 0 |
| 2026-11-16 | trust data, metro-2033--ia-scan | 458 | 4 | 0 |
| 2026-11-16 | trust data, de-cipier--ia-scan | 474 | 5 | 0 |
| 2026-11-16 | trust data, artemis--ia-scan | 305 | 2 | 0 |
| 2026-11-16 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 5 | 0 |
| 2026-11-16 | trust data, de-eerlijke-vinder--ia-scan | 84 | 1 | 0 |
| 2026-11-16 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-16 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 2 | 0 |
| 2026-11-16 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 5 | 0 |
| 2026-11-16 | trust data, doodskleed--ia-scan | 276 | 2 | 0 |
| 2026-11-16 | trust data, het-ijzige-land--ia-scan | 318 | 4 | 0 |
| 2026-11-16 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 0 | 0 |
| 2026-11-16 | trust data, vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-16 | trust data, monterosso-mon-amour--ia-scan | 88 | 1 | 0 |
| 2026-11-16 | trust data, het-geluid-van-bananen--ia-scan | 315 | 2 | 0 |
| 2026-11-16 | probe: every field init drafts, golden books | 0 | 44 | 0 |
| 2026-11-16 | trust data, het-schaduwhuis--ia-scan | 320 | 3 | 0 |
| 2026-11-16 | trust data, stella | 67 | 0 | 0 |
| 2026-11-16 | trust data, ex-minnaar | 273 | 2 | 0 |
| 2026-11-16 | train arbiter, accent offers counted apart | 0 | 183 | 0 |
| 2026-11-16 | train arbiter after the rebuild | 0 | 177 | 0 |
| 2026-11-16 | bench tuning after the rebuild | 6208 | 6 | 0 |
| 2026-11-16 | bench validation, accent doubts and the mark judge | 0 | 2 | 0 |
| 2026-11-16 | trust data, goede-dochter--ia-scan | 500 | 4 | 0 |
| 2026-11-16 | trust data, vals-alarm--ia-scan | 292 | 1 | 0 |
| 2026-11-16 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 1 | 0 |
| 2026-11-16 | probe: page kinds told the ink, 27 labelled books | 0 | 43 | 0 |
| 2026-11-16 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 8 | 0 |
| 2026-11-16 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 1 | 0 |
| 2026-11-16 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 1 | 0 |
| 2026-11-16 | trust data, metro-2033--ia-scan | 458 | 5 | 0 |
| 2026-11-16 | trust data, de-cipier--ia-scan | 474 | 2 | 0 |
| 2026-11-16 | trust data, artemis--ia-scan | 305 | 3 | 0 |
| 2026-11-16 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 9 | 0 |
| 2026-11-16 | trust data, de-eerlijke-vinder--ia-scan | 84 | 0 | 0 |
| 2026-11-16 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-16 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 1 | 0 |
| 2026-11-16 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 2 | 0 |
| 2026-11-16 | trust data, doodskleed--ia-scan | 276 | 1 | 0 |
| 2026-11-16 | trust data, het-ijzige-land--ia-scan | 318 | 1 | 0 |
| 2026-11-16 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 0 | 0 |
| 2026-11-16 | trust data, vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-16 | trust data, monterosso-mon-amour--ia-scan | 88 | 0 | 0 |
| 2026-11-16 | trust data, het-geluid-van-bananen--ia-scan | 315 | 2 | 0 |
| 2026-11-16 | trust data, het-schaduwhuis--ia-scan | 320 | 1 | 0 |
| 2026-11-16 | trust data, stella | 67 | 0 | 0 |
| 2026-11-16 | trust data, ex-minnaar | 273 | 1 | 0 |
| 2026-11-16 | probe: line-end hyphen judge, d3 and autotrust-jev | 0 | 50 | 0 |
| 2026-11-16 | probe: line-role judge, whole page, d3:9b | 92 | 7 | 0 |
| 2026-11-16 | probe: line-role judge, whole page, autotrust-jev:35b-nvfp4 | 92 | 4 | 0 |
| 2026-11-16 | tryout: judge set v2, autotrust-jev:35b-nvfp4, prompt kinds | 0 | 5 | 0 |
| 2026-11-16 | tryout: judge set v2, autotrust-jev:35b-nvfp4, prompt targeted | 0 | 4 | 0 |
| 2026-11-16 | tryout: judge set v2, d3:9b, prompt kinds | 0 | 10 | 0 |
| 2026-11-16 | tryout: judge set v2, d3:9b, prompt targeted | 0 | 9 | 0 |
| 2026-11-16 | train arbiter after the rebuild | 0 | 105 | 0 |
| 2026-11-16 | bench tuning after the rebuild | 6208 | 6 | 0 |
| 2026-11-16 | bench validation, accent doubts, the mark judge and nested quote offers | 0 | 1 | 0 |
| 2026-11-16 | bench tuning, accent offers counted apart | 6208 | 5 | 0 |
| 2026-11-16 | bench validation, accent offers counted apart | 0 | 1 | 0 |
| 2026-11-16 | bench tuning, production, baseline for speck offers | 0 | 5 | 0 |
| 2026-11-16 | bench validation, production, baseline for speck offers | 0 | 1 | 0 |
| 2026-11-16 | trust data, goede-dochter--ia-scan | 500 | 6 | 0 |
| 2026-11-16 | trust data, vals-alarm--ia-scan | 292 | 3 | 0 |
| 2026-11-16 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 1 | 0 |
| 2026-11-16 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 3 | 0 |
| 2026-11-16 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 3 | 0 |
| 2026-11-16 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 2 | 0 |
| 2026-11-16 | trust data, metro-2033--ia-scan | 458 | 10 | 0 |
| 2026-11-16 | trust data, de-cipier--ia-scan | 474 | 5 | 0 |
| 2026-11-16 | trust data, artemis--ia-scan | 305 | 3 | 0 |
| 2026-11-16 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 6 | 0 |
| 2026-11-16 | trust data, de-eerlijke-vinder--ia-scan | 84 | 1 | 0 |
| 2026-11-16 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 1 | 0 |
| 2026-11-16 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 5 | 0 |
| 2026-11-16 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 5 | 0 |
| 2026-11-16 | trust data, doodskleed--ia-scan | 276 | 4 | 0 |
| 2026-11-16 | trust data, het-ijzige-land--ia-scan | 318 | 5 | 0 |
| 2026-11-16 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 1 | 0 |
| 2026-11-16 | trust data, vuurspel--ia-scan | 21 | 1 | 0 |
| 2026-11-16 | trust data, monterosso-mon-amour--ia-scan | 88 | 2 | 0 |
| 2026-11-16 | trust data, het-geluid-van-bananen--ia-scan | 315 | 4 | 0 |
| 2026-11-16 | trust data, het-schaduwhuis--ia-scan | 320 | 4 | 0 |
| 2026-11-16 | trust data, stella | 67 | 1 | 0 |
| 2026-11-16 | trust data, ex-minnaar | 273 | 4 | 0 |
| 2026-11-16 | train arbiter after the rebuild | 0 | 81 | 0 |
| 2026-11-16 | bench tuning after the rebuild | 6208 | 9 | 0 |
| 2026-11-16 | bench validation, speck offers (arbiter trained with them) | 0 | 6 | 0 |
| 2026-11-17 | bench tuning, hyphen judges together | 6208 | 37 | 0 |
| 2026-11-17 | bench validation, hyphen judges together | 0 | 8 | 0 |
| 2026-11-17 | bench tuning, line-role referee | 6208 | 31 | 1 |
| 2026-11-17 | bench tuning, offers on their own arbiter | 6208 | 5 | 0 |
| 2026-11-17 | bench validation, offers on their own arbiter | 0 | 1 | 0 |
| 2026-11-17 | bench tuning, accent offers alone on their own arbiter | 6208 | 5 | 0 |
| 2026-11-17 | bench validation, accent offers alone on their own arbiter | 0 | 1 | 0 |
| 2026-11-17 | bench tuning, line-role referee | 6208 | 23 | 0 |
| 2026-11-17 | bench validation, line-role referee | 0 | 9 | 0 |
| 2026-11-17 | silent screen, arete-q4, book | 0 | 5 | 0 |
| 2026-11-17 | silent screen, arete-q4, zoom | 0 | 8 | 0 |
| 2026-11-17 | tryout: judge set v2, arete-q4 by tokens | 0 | 21 | 0 |
| 2026-11-17 | silent screen, groot, book | 0 | 1 | 0 |
| 2026-11-17 | silent screen, groot, zoom | 0 | 2 | 0 |
| 2026-11-17 | tryout: judge set v2, groot by tokens | 0 | 3 | 0 |
| 2026-11-17 | silent screen, arete-q6, book | 0 | 5 | 0 |
| 2026-11-17 | silent screen, arete-q6, zoom | 0 | 8 | 0 |
| 2026-11-17 | tryout: judge set v2, arete-q6 by tokens | 0 | 21 | 0 |
| 2026-11-17 | build De kus in de nacht, quote fix | 610 | 4 | 0 |
| 2026-11-17 | bench tuning, production, new heading count | 0 | 5 | 0 |
| 2026-11-17 | bench validation, production, new heading count | 0 | 1 | 0 |
| 2026-11-17 | bench tuning, line-role referee, new heading count | 0 | 5 | 0 |
| 2026-11-17 | bench validation, line-role referee, new heading count | 0 | 1 | 0 |
| 2026-11-17 | bench tuning, Au pair doubled singles | 0 | 5 | 0 |
| 2026-11-17 | bench tuning, speck offers on their own arbiter | 0 | 5 | 0 |
| 2026-11-17 | bench validation, speck offers on their own arbiter | 0 | 1 | 0 |
| 2026-11-17 | bench tuning, quote questions at their mark, stray openings offered | 0 | 5 | 0 |
| 2026-11-17 | bench validation, quote questions at their mark, stray openings offered | 0 | 1 | 0 |
| 2026-11-17 | silent screen, surya-ocr-2, own prompt | 0 | 1 | 0 |
| 2026-11-17 | surya-ocr-2 layout on line-role error pages | 212 | 12 | 0 |
| 2026-11-18 | bench tuning, production, baseline for offers together | 0 | 6 | 0 |
| 2026-11-18 | bench validation, production, baseline for offers together | 0 | 1 | 0 |
| 2026-11-18 | trust data, goede-dochter--ia-scan | 500 | 4 | 0 |
| 2026-11-18 | trust data, vals-alarm--ia-scan | 292 | 1 | 0 |
| 2026-11-18 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 1 | 0 |
| 2026-11-18 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 1 | 0 |
| 2026-11-18 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 1 | 0 |
| 2026-11-18 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 1 | 0 |
| 2026-11-18 | trust data, metro-2033--ia-scan | 458 | 2 | 0 |
| 2026-11-18 | trust data, de-cipier--ia-scan | 474 | 2 | 0 |
| 2026-11-18 | trust data, artemis--ia-scan | 305 | 3 | 0 |
| 2026-11-18 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 2 | 0 |
| 2026-11-18 | trust data, de-eerlijke-vinder--ia-scan | 84 | 0 | 0 |
| 2026-11-18 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-18 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 1 | 0 |
| 2026-11-18 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 2 | 0 |
| 2026-11-18 | trust data, doodskleed--ia-scan | 276 | 1 | 0 |
| 2026-11-18 | trust data, het-ijzige-land--ia-scan | 318 | 1 | 0 |
| 2026-11-18 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 0 | 0 |
| 2026-11-18 | trust data, vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-18 | trust data, monterosso-mon-amour--ia-scan | 88 | 1 | 0 |
| 2026-11-18 | trust data, het-geluid-van-bananen--ia-scan | 315 | 1 | 0 |
| 2026-11-18 | trust data, het-schaduwhuis--ia-scan | 320 | 1 | 0 |
| 2026-11-18 | trust data, stella | 67 | 0 | 0 |
| 2026-11-18 | trust data, ex-minnaar | 273 | 3 | 0 |
| 2026-11-18 | train arbiter after the rebuild | 0 | 84 | 0 |
| 2026-11-18 | bench tuning after the rebuild | 6208 | 5 | 0 |
| 2026-11-18 | bench tuning, accent and speck offers on their own arbiter | 0 | 5 | 0 |
| 2026-11-18 | bench validation, accent and speck offers on their own arbiter | 0 | 1 | 0 |
| 2026-11-18 | bench tuning, hyphen judges together, the break shown as the question says | 0 | 75 | 0 |
| 2026-11-18 | bench validation, hyphen judges together, the break shown as the question says | 0 | 9 | 0 |
| 2026-11-18 | silent screen, tess-q8, book | 0 | 6 | 0 |
| 2026-11-18 | silent screen, tess-q8, zoom | 0 | 34 | 0 |
| 2026-11-18 | tryout: judge set v2, tess-q8 by tokens | 0 | 325 | 0 |
| 2026-11-18 | train the learned hyphen decision | 0 | 0 | 0 |
| 2026-11-18 | bench tuning, learned hyphen decision | 0 | 6 | 0 |
| 2026-11-18 | bench validation, learned hyphen decision | 0 | 1 | 0 |
| 2026-11-19 | surya-ocr-2 layout, every labelled line-role page | 7006 | 231 | 1 |
| 2026-11-19 | bench tuning, learned hyphen decision, Dutch plain words at 0.9 | 0 | 5 | 0 |
| 2026-11-19 | bench validation, learned hyphen decision, Dutch plain words at 0.9 | 0 | 1 | 0 |
| 2026-11-19 | surya-ocr-2 layout, every labelled line-role page | 7006 | 126 | 0 |
| 2026-11-19 | bench tuning, straight opening quote mended | 0 | 5 | 0 |
| 2026-11-19 | bench validation, straight opening quote mended | 0 | 1 | 0 |
| 2026-11-19 | bench tuning, chapter numbers over titles | 0 | 6 | 0 |
| 2026-11-19 | bench validation, chapter numbers over titles | 0 | 1 | 0 |
| 2026-11-19 | probe: Surya's layout as line-role columns | 0 | 13 | 0 |
| 2026-11-19 | tryout: reader set v3, Tess-4.5-27B-GGUF | 0 | 28 | 0 |
| 2026-11-19 | tryout: reader set v3, NousResearch_Arete-27B-GGUF | 0 | 24 | 0 |
| 2026-11-19 | tryout: reader set v3, Groot-19B-A3B-261023-GGUF | 0 | 5 | 0 |
| 2026-11-19 | bench tuning, running heads holding their page number | 0 | 5 | 0 |
| 2026-11-19 | bench validation, running heads holding their page number | 0 | 1 | 0 |
| 2026-11-19 | bench tuning, the grown-slice trees first | 0 | 5 | 0 |
| 2026-11-19 | bench validation, the grown-slice trees first | 0 | 1 | 0 |
| 2026-11-19 | bench tuning, Dolittle's ellipses spaced | 0 | 89 | 0 |
| 2026-11-19 | bench tuning, accent and speck offers on, their arbiter held out per book | 0 | 5 | 0 |
| 2026-11-19 | bench validation, accent and speck offers on | 0 | 17 | 0 |
| 2026-11-19 | bench validation, offers off, warm (no models) | 0 | 1 | 0 |
| 2026-11-19 | trust data, goede-dochter--ia-scan | 500 | 105 | 0 |
| 2026-11-19 | trust data, vals-alarm--ia-scan | 292 | 65 | 0 |
| 2026-11-19 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 7 | 0 |
| 2026-11-19 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 19 | 0 |
| 2026-11-19 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 28 | 0 |
| 2026-11-20 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 11 | 0 |
| 2026-11-20 | trust data, metro-2033--ia-scan | 458 | 56 | 0 |
| 2026-11-20 | trust data, de-cipier--ia-scan | 474 | 58 | 0 |
| 2026-11-20 | trust data, artemis--ia-scan | 305 | 34 | 0 |
| 2026-11-20 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 122 | 0 |
| 2026-11-20 | trust data, de-eerlijke-vinder--ia-scan | 84 | 20 | 0 |
| 2026-11-20 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 3 | 0 |
| 2026-11-20 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 41 | 0 |
| 2026-11-20 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 100 | 0 |
| 2026-11-20 | trust data, doodskleed--ia-scan | 276 | 45 | 0 |
| 2026-11-20 | trust data, het-ijzige-land--ia-scan | 318 | 45 | 0 |
| 2026-11-20 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 5 | 0 |
| 2026-11-20 | trust data, vuurspel--ia-scan | 21 | 6 | 0 |
| 2026-11-20 | trust data, monterosso-mon-amour--ia-scan | 88 | 14 | 0 |
| 2026-11-20 | trust data, het-geluid-van-bananen--ia-scan | 315 | 57 | 0 |
| 2026-11-20 | trust data, het-schaduwhuis--ia-scan | 320 | 53 | 0 |
| 2026-11-20 | trust data, stella | 67 | 7 | 0 |
| 2026-11-20 | trust data, ex-minnaar | 273 | 79 | 0 |
| 2026-11-20 | train arbiter after the rebuild | 0 | 85 | 0 |
| 2026-11-20 | bench tuning after the rebuild | 6208 | 339 | 0 |
| 2026-11-20 | trust data, goede-dochter--ia-scan | 500 | 2 | 0 |
| 2026-11-20 | trust data, vals-alarm--ia-scan | 292 | 1 | 0 |
| 2026-11-20 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 0 | 0 |
| 2026-11-20 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 0 | 0 |
| 2026-11-20 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 1 | 0 |
| 2026-11-20 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 0 | 0 |
| 2026-11-20 | trust data, metro-2033--ia-scan | 458 | 2 | 0 |
| 2026-11-20 | trust data, de-cipier--ia-scan | 474 | 2 | 0 |
| 2026-11-20 | trust data, artemis--ia-scan | 305 | 1 | 0 |
| 2026-11-20 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 2 | 0 |
| 2026-11-20 | trust data, de-eerlijke-vinder--ia-scan | 84 | 0 | 0 |
| 2026-11-20 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-20 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 1 | 0 |
| 2026-11-20 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 2 | 0 |
| 2026-11-20 | trust data, doodskleed--ia-scan | 276 | 1 | 0 |
| 2026-11-20 | trust data, het-ijzige-land--ia-scan | 318 | 1 | 0 |
| 2026-11-20 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 0 | 0 |
| 2026-11-20 | trust data, vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-20 | trust data, monterosso-mon-amour--ia-scan | 88 | 0 | 0 |
| 2026-11-20 | trust data, het-geluid-van-bananen--ia-scan | 315 | 1 | 0 |
| 2026-11-20 | trust data, het-schaduwhuis--ia-scan | 320 | 1 | 0 |
| 2026-11-20 | trust data, stella | 67 | 0 | 0 |
| 2026-11-20 | trust data, ex-minnaar | 273 | 1 | 0 |
| 2026-11-20 | train arbiter after the rebuild | 0 | 77 | 0 |
| 2026-11-20 | bench tuning after the rebuild | 6208 | 5 | 0 |
| 2026-11-20 | bench tuning, ctl-1119, italic-marks scoring (warm, no models) | 0 | 5 | 0 |
| 2026-11-20 | bench tuning, ag, italic-marks scoring (warm, no models) | 0 | 5 | 0 |
| 2026-11-21 | bench validation, ag | 0 | 174 | 0 |
| 2026-11-21 | bench validation, ctl-1119 | 0 | 1 | 0 |
| 2026-11-21 | tryout: judge set v2, qwen3.8 by tokens | 0 | 15 | 0 |
| 2026-11-21 | bench tuning, production, baseline for the judges' seat | 0 | 5 | 0 |
| 2026-11-21 | bench validation, production, baseline for the judges' seat | 0 | 1 | 0 |
| 2026-11-21 | trust data, goede-dochter--ia-scan | 500 | 26 | 0 |
| 2026-11-21 | trust data, vals-alarm--ia-scan | 292 | 2 | 0 |
| 2026-11-21 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 0 | 0 |
| 2026-11-21 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 1 | 0 |
| 2026-11-21 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 9 | 0 |
| 2026-11-21 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 8 | 0 |
| 2026-11-21 | trust data, metro-2033--ia-scan | 458 | 3 | 0 |
| 2026-11-21 | trust data, de-cipier--ia-scan | 474 | 9 | 0 |
| 2026-11-21 | trust data, artemis--ia-scan | 305 | 1 | 0 |
| 2026-11-21 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 5 | 0 |
| 2026-11-21 | trust data, de-eerlijke-vinder--ia-scan | 84 | 14 | 0 |
| 2026-11-21 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-21 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 1 | 0 |
| 2026-11-21 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 3 | 0 |
| 2026-11-21 | trust data, doodskleed--ia-scan | 276 | 5 | 0 |
| 2026-11-21 | trust data, het-ijzige-land--ia-scan | 318 | 2 | 0 |
| 2026-11-21 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 1 | 0 |
| 2026-11-21 | trust data, vuurspel--ia-scan | 21 | 1 | 0 |
| 2026-11-21 | trust data, monterosso-mon-amour--ia-scan | 88 | 1 | 0 |
| 2026-11-21 | trust data, het-geluid-van-bananen--ia-scan | 315 | 6 | 0 |
| 2026-11-21 | trust data, het-schaduwhuis--ia-scan | 320 | 11 | 0 |
| 2026-11-21 | trust data, stella | 67 | 3 | 0 |
| 2026-11-21 | trust data, ex-minnaar | 273 | 2 | 1 |
| 2026-11-21 | trust data, ex-minnaar | 273 | 1 | 0 |
| 2026-11-21 | train arbiter after the rebuild | 0 | 91 | 0 |
| 2026-11-21 | bench tuning after the rebuild | 6208 | 11 | 0 |
| 2026-11-21 | bench tuning, Groot and Arete seated, offers on | 0 | 5 | 0 |
| 2026-11-21 | bench validation, Groot and Arete seated, offers on | 0 | 23 | 0 |
| 2026-11-21 | bench tuning, caches keyed by their code (warm, no models) | 0 | 16 | 0 |
| 2026-11-21 | bench validation, caches keyed by their code (warm, no models) | 0 | 7 | 1 |
| 2026-11-21 | silent screen, inkling, book | 0 | 9 | 0 |
| 2026-11-21 | silent screen, inkling, zoom | 0 | 11 | 0 |
| 2026-11-21 | bench validation, caches keyed by their code, models reachable | 0 | 5 | 0 |
| 2026-11-21 | trust data, goede-dochter--ia-scan | 500 | 2 | 0 |
| 2026-11-21 | trust data, vals-alarm--ia-scan | 292 | 1 | 0 |
| 2026-11-21 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 1 | 0 |
| 2026-11-21 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 0 | 0 |
| 2026-11-21 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 1 | 0 |
| 2026-11-21 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 0 | 0 |
| 2026-11-21 | trust data, metro-2033--ia-scan | 458 | 2 | 0 |
| 2026-11-21 | trust data, de-cipier--ia-scan | 474 | 2 | 0 |
| 2026-11-21 | trust data, artemis--ia-scan | 305 | 1 | 0 |
| 2026-11-21 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 2 | 0 |
| 2026-11-21 | trust data, de-eerlijke-vinder--ia-scan | 84 | 0 | 0 |
| 2026-11-21 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-21 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 1 | 0 |
| 2026-11-21 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 2 | 0 |
| 2026-11-21 | trust data, doodskleed--ia-scan | 276 | 1 | 0 |
| 2026-11-21 | trust data, het-ijzige-land--ia-scan | 318 | 1 | 0 |
| 2026-11-21 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 0 | 0 |
| 2026-11-21 | trust data, vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-21 | trust data, monterosso-mon-amour--ia-scan | 88 | 0 | 0 |
| 2026-11-21 | trust data, het-geluid-van-bananen--ia-scan | 315 | 1 | 0 |
| 2026-11-21 | trust data, het-schaduwhuis--ia-scan | 320 | 1 | 0 |
| 2026-11-21 | trust data, stella | 67 | 1 | 0 |
| 2026-11-21 | trust data, ex-minnaar | 273 | 3 | 0 |
| 2026-11-21 | trust data, goede-dochter--ia-scan | 500 | 2 | 0 |
| 2026-11-21 | trust data, vals-alarm--ia-scan | 292 | 1 | 0 |
| 2026-11-21 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 1 | 0 |
| 2026-11-21 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 0 | 0 |
| 2026-11-21 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 1 | 0 |
| 2026-11-21 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 1 | 0 |
| 2026-11-21 | trust data, metro-2033--ia-scan | 458 | 3 | 0 |
| 2026-11-21 | trust data, de-cipier--ia-scan | 474 | 2 | 0 |
| 2026-11-21 | trust data, artemis--ia-scan | 305 | 1 | 0 |
| 2026-11-21 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 2 | 0 |
| 2026-11-21 | trust data, de-eerlijke-vinder--ia-scan | 84 | 0 | 0 |
| 2026-11-21 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-21 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 1 | 0 |
| 2026-11-21 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 2 | 0 |
| 2026-11-21 | trust data, doodskleed--ia-scan | 276 | 1 | 0 |
| 2026-11-21 | trust data, het-ijzige-land--ia-scan | 318 | 2 | 0 |
| 2026-11-21 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 0 | 0 |
| 2026-11-21 | trust data, vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-21 | trust data, monterosso-mon-amour--ia-scan | 88 | 0 | 0 |
| 2026-11-21 | trust data, het-geluid-van-bananen--ia-scan | 315 | 1 | 0 |
| 2026-11-21 | trust data, het-schaduwhuis--ia-scan | 320 | 1 | 0 |
| 2026-11-21 | trust data, stella | 67 | 1 | 0 |
| 2026-11-21 | trust data, ex-minnaar | 273 | 3 | 0 |
| 2026-11-21 | train arbiter after the rebuild | 0 | 163 | 0 |
| 2026-11-21 | train arbiter after the rebuild | 0 | 161 | 0 |
| 2026-11-21 | bench tuning, Groot and Arete on words only | 0 | 5 | 0 |
| 2026-11-21 | trust data, goede-dochter--ia-scan | 500 | 3 | 0 |
| 2026-11-21 | trust data, vals-alarm--ia-scan | 292 | 11 | 0 |
| 2026-11-21 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 1 | 0 |
| 2026-11-21 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 0 | 0 |
| 2026-11-21 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 2 | 0 |
| 2026-11-21 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 1 | 0 |
| 2026-11-21 | trust data, metro-2033--ia-scan | 458 | 9 | 0 |
| 2026-11-21 | trust data, de-cipier--ia-scan | 474 | 3 | 0 |
| 2026-11-21 | trust data, artemis--ia-scan | 305 | 2 | 0 |
| 2026-11-21 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 13 | 0 |
| 2026-11-21 | trust data, de-eerlijke-vinder--ia-scan | 84 | 1 | 0 |
| 2026-11-21 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-21 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 5 | 0 |
| 2026-11-21 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 5 | 0 |
| 2026-11-21 | trust data, doodskleed--ia-scan | 276 | 2 | 0 |
| 2026-11-21 | trust data, het-ijzige-land--ia-scan | 318 | 3 | 0 |
| 2026-11-21 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 1 | 0 |
| 2026-11-21 | trust data, vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-21 | trust data, monterosso-mon-amour--ia-scan | 88 | 0 | 0 |
| 2026-11-21 | trust data, het-geluid-van-bananen--ia-scan | 315 | 4 | 0 |
| 2026-11-21 | trust data, het-schaduwhuis--ia-scan | 320 | 1 | 0 |
| 2026-11-21 | trust data, stella | 67 | 0 | 0 |
| 2026-11-21 | trust data, ex-minnaar | 273 | 4 | 0 |
| 2026-11-21 | trust data, goede-dochter--ia-scan | 500 | 2 | 0 |
| 2026-11-21 | trust data, vals-alarm--ia-scan | 292 | 1 | 0 |
| 2026-11-21 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 0 | 0 |
| 2026-11-21 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 0 | 0 |
| 2026-11-21 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 1 | 0 |
| 2026-11-21 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 0 | 0 |
| 2026-11-21 | trust data, metro-2033--ia-scan | 458 | 2 | 0 |
| 2026-11-21 | trust data, de-cipier--ia-scan | 474 | 2 | 0 |
| 2026-11-21 | trust data, artemis--ia-scan | 305 | 1 | 0 |
| 2026-11-21 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 2 | 0 |
| 2026-11-21 | trust data, de-eerlijke-vinder--ia-scan | 84 | 0 | 0 |
| 2026-11-21 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-21 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 1 | 0 |
| 2026-11-21 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 2 | 0 |
| 2026-11-21 | trust data, doodskleed--ia-scan | 276 | 1 | 0 |
| 2026-11-21 | trust data, het-ijzige-land--ia-scan | 318 | 1 | 0 |
| 2026-11-21 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 0 | 0 |
| 2026-11-21 | trust data, vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-21 | trust data, monterosso-mon-amour--ia-scan | 88 | 0 | 0 |
| 2026-11-21 | trust data, het-geluid-van-bananen--ia-scan | 315 | 1 | 0 |
| 2026-11-21 | trust data, het-schaduwhuis--ia-scan | 320 | 1 | 0 |
| 2026-11-21 | trust data, stella | 67 | 0 | 0 |
| 2026-11-21 | trust data, ex-minnaar | 273 | 1 | 0 |
| 2026-11-21 | trust data, goede-dochter--ia-scan | 500 | 2 | 0 |
| 2026-11-21 | trust data, vals-alarm--ia-scan | 292 | 1 | 0 |
| 2026-11-21 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 0 | 0 |
| 2026-11-21 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 0 | 0 |
| 2026-11-21 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 1 | 0 |
| 2026-11-21 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 0 | 0 |
| 2026-11-21 | trust data, metro-2033--ia-scan | 458 | 2 | 0 |
| 2026-11-21 | trust data, de-cipier--ia-scan | 474 | 2 | 0 |
| 2026-11-21 | trust data, artemis--ia-scan | 305 | 1 | 0 |
| 2026-11-21 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 2 | 0 |
| 2026-11-21 | trust data, de-eerlijke-vinder--ia-scan | 84 | 0 | 0 |
| 2026-11-21 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-21 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 1 | 0 |
| 2026-11-21 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 2 | 0 |
| 2026-11-21 | trust data, doodskleed--ia-scan | 276 | 1 | 0 |
| 2026-11-21 | trust data, het-ijzige-land--ia-scan | 318 | 1 | 0 |
| 2026-11-21 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 0 | 0 |
| 2026-11-21 | trust data, vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-21 | trust data, monterosso-mon-amour--ia-scan | 88 | 0 | 0 |
| 2026-11-21 | trust data, het-geluid-van-bananen--ia-scan | 315 | 1 | 0 |
| 2026-11-21 | trust data, het-schaduwhuis--ia-scan | 320 | 1 | 0 |
| 2026-11-21 | trust data, stella | 67 | 0 | 0 |
| 2026-11-21 | trust data, ex-minnaar | 273 | 1 | 0 |
| 2026-11-21 | trust data, goede-dochter--ia-scan | 500 | 2 | 0 |
| 2026-11-21 | trust data, vals-alarm--ia-scan | 292 | 1 | 0 |
| 2026-11-21 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 0 | 0 |
| 2026-11-21 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 1 | 0 |
| 2026-11-21 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 1 | 0 |
| 2026-11-21 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 1 | 0 |
| 2026-11-21 | trust data, metro-2033--ia-scan | 458 | 2 | 0 |
| 2026-11-21 | trust data, de-cipier--ia-scan | 474 | 2 | 0 |
| 2026-11-21 | trust data, artemis--ia-scan | 305 | 1 | 0 |
| 2026-11-21 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 2 | 0 |
| 2026-11-21 | trust data, de-eerlijke-vinder--ia-scan | 84 | 0 | 0 |
| 2026-11-21 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-21 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 1 | 0 |
| 2026-11-21 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 2 | 0 |
| 2026-11-21 | trust data, doodskleed--ia-scan | 276 | 1 | 0 |
| 2026-11-21 | trust data, het-ijzige-land--ia-scan | 318 | 2 | 0 |
| 2026-11-21 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 0 | 0 |
| 2026-11-21 | trust data, vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-21 | trust data, monterosso-mon-amour--ia-scan | 88 | 0 | 0 |
| 2026-11-21 | trust data, het-geluid-van-bananen--ia-scan | 315 | 1 | 0 |
| 2026-11-21 | trust data, het-schaduwhuis--ia-scan | 320 | 1 | 0 |
| 2026-11-21 | trust data, stella | 67 | 0 | 0 |
| 2026-11-21 | trust data, ex-minnaar | 273 | 1 | 0 |
| 2026-11-22 | train arbiter after the rebuild | 0 | 334 | 0 |
| 2026-11-22 | train arbiter after the rebuild | 0 | 383 | 0 |
| 2026-11-22 | train arbiter after the rebuild | 0 | 377 | 0 |
| 2026-11-22 | train arbiter after the rebuild | 0 | 360 | 0 |
| 2026-11-22 | bench tuning, quote readers, arbiters trained with them | 0 | 40 | 0 |
| 2026-11-22 | bench tuning, control retrained 2026-11-21 | 0 | 5 | 0 |
| 2026-11-22 | bench tuning, sure headings unasked | 0 | 5 | 0 |
| 2026-11-22 | bench validation, sure headings unasked | 0 | 1 | 0 |
| 2026-11-22 | trust data, goede-dochter--ia-scan | 500 | 4 | 0 |
| 2026-11-22 | trust data, vals-alarm--ia-scan | 292 | 2 | 0 |
| 2026-11-22 | trust data, the-nature-of-a-crime--doubleday-1924 | 94 | 1 | 0 |
| 2026-11-22 | trust data, the-story-of-doctor-dolittle--stokes-1920 | 180 | 2 | 0 |
| 2026-11-22 | trust data, reis-om-mijn-schedel--ia-scan | 245 | 2 | 0 |
| 2026-11-22 | trust data, afscheid-van-verspilde-tijd--ia-scan | 116 | 1 | 0 |
| 2026-11-22 | trust data, metro-2033--ia-scan | 458 | 8 | 0 |
| 2026-11-22 | trust data, de-cipier--ia-scan | 474 | 5 | 0 |
| 2026-11-22 | trust data, artemis--ia-scan | 305 | 2 | 0 |
| 2026-11-22 | trust data, de-tuin-van-de-avondnevel--ia-scan | 364 | 5 | 0 |
| 2026-11-22 | trust data, de-eerlijke-vinder--ia-scan | 84 | 1 | 0 |
| 2026-11-22 | trust data, youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-22 | trust data, the-thief-takers-apprentice--ia-scan | 282 | 4 | 0 |
| 2026-11-22 | trust data, het-heft-in-eigen-hand--ia-scan | 506 | 5 | 0 |
| 2026-11-22 | trust data, doodskleed--ia-scan | 276 | 2 | 0 |
| 2026-11-22 | trust data, het-ijzige-land--ia-scan | 318 | 4 | 0 |
| 2026-11-22 | trust data, de-kerk-van-de-dode-meisjes--ia-scan | 17 | 0 | 0 |
| 2026-11-22 | trust data, vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-22 | trust data, monterosso-mon-amour--ia-scan | 88 | 1 | 0 |
| 2026-11-22 | trust data, het-geluid-van-bananen--ia-scan | 315 | 2 | 0 |
| 2026-11-22 | trust data, het-schaduwhuis--ia-scan | 320 | 3 | 0 |
| 2026-11-22 | trust data, stella | 67 | 0 | 0 |
| 2026-11-22 | trust data, ex-minnaar | 273 | 3 | 0 |
| 2026-11-22 | train arbiter after the rebuild | 0 | 83 | 0 |
| 2026-11-22 | bench tuning, line-mark offers | 0 | 7 | 0 |
| 2026-11-22 | questions, Nervous System, production | 0 | 7 | 0 |
| 2026-11-22 | questions, Nervous System, sure-heading | 0 | 1 | 0 |
| 2026-11-22 | bench tuning, production baseline 2026-11-22 | 0 | 11 | 0 |
| 2026-11-22 | bench validation, production baseline 2026-11-22 | 0 | 2 | 0 |
| 2026-11-22 | bench tuning, crop reach, blank, bulleted lists | 0 | 15 | 0 |
| 2026-11-22 | bench tuning, crop reach, blank, bulleted lists | 0 | 5 | 0 |
| 2026-11-22 | bench validation, crop reach, blank, bulleted lists | 0 | 2 | 0 |
| 2026-11-22 | bench tuning, render draws italics too | 0 | 91 | 0 |
| 2026-11-22 | bench tuning, render's italic only where letters differ | 0 | 21 | 0 |
| 2026-11-22 | bench tuning, render's italic only where letters beyond case differ | 0 | 22 | 0 |
| 2026-11-22 | bench validation, render's italic only where letters beyond case differ | 0 | 42 | 0 |
| 2026-11-22 | bench tuning, prose numbers not garbled | 0 | 76 | 0 |
| 2026-11-22 | bench validation, prose numbers not garbled, on the italic | 0 | 1 | 0 |
| 2026-11-22 | train arbiter, judges that see agreeing (ocr-trust-seeing.pkl) | 0 | 232 | 0 |
| 2026-11-22 | train arbiter, judges that see agreeing (ocr-trust-offers-seeing.pkl) | 0 | 235 | 0 |
| 2026-11-22 | bench tuning, control arbiters of 2026-11-21 | 0 | 5 | 0 |
| 2026-11-22 | bench tuning, arbiters told the judges that see agree | 0 | 5 | 0 |
| 2026-11-22 | trust data 26 (26-1122), goede-dochter--ia-scan | 500 | 3 | 0 |
| 2026-11-22 | trust data 26 (26-1122), vals-alarm--ia-scan | 292 | 2 | 0 |
| 2026-11-22 | trust data 26 (26-1122), the-nature-of-a-crime--doubleday-1924 | 94 | 1 | 0 |
| 2026-11-22 | trust data 26 (26-1122), the-story-of-doctor-dolittle--stokes-1920 | 180 | 1 | 0 |
| 2026-11-22 | trust data 26 (26-1122), reis-om-mijn-schedel--ia-scan | 245 | 1 | 0 |
| 2026-11-22 | trust data 26 (26-1122), afscheid-van-verspilde-tijd--ia-scan | 116 | 1 | 0 |
| 2026-11-22 | trust data 26 (26-1122), metro-2033--ia-scan | 458 | 3 | 0 |
| 2026-11-22 | trust data 26 (26-1122), de-cipier--ia-scan | 474 | 3 | 0 |
| 2026-11-22 | trust data 26 (26-1122), artemis--ia-scan | 305 | 2 | 0 |
| 2026-11-22 | trust data 26 (26-1122), de-tuin-van-de-avondnevel--ia-scan | 364 | 3 | 0 |
| 2026-11-22 | trust data 26 (26-1122), de-eerlijke-vinder--ia-scan | 84 | 0 | 0 |
| 2026-11-22 | trust data 26 (26-1122), youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-22 | trust data 26 (26-1122), the-thief-takers-apprentice--ia-scan | 282 | 2 | 0 |
| 2026-11-22 | trust data 26 (26-1122), het-heft-in-eigen-hand--ia-scan | 506 | 3 | 0 |
| 2026-11-22 | trust data 26 (26-1122), doodskleed--ia-scan | 276 | 1 | 0 |
| 2026-11-22 | trust data 26 (26-1122), het-ijzige-land--ia-scan | 318 | 3 | 0 |
| 2026-11-22 | trust data 26 (26-1122), de-kerk-van-de-dode-meisjes--ia-scan | 17 | 0 | 0 |
| 2026-11-22 | trust data 26 (26-1122), vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-22 | trust data 26 (26-1122), monterosso-mon-amour--ia-scan | 88 | 0 | 0 |
| 2026-11-22 | trust data 26 (26-1122), het-geluid-van-bananen--ia-scan | 315 | 1 | 0 |
| 2026-11-23 | trust data 26 (26-1122), het-schaduwhuis--ia-scan | 320 | 2 | 0 |
| 2026-11-23 | trust data 26 (26-1122), au-pair--ia-scan | 443 | 3 | 0 |
| 2026-11-23 | trust data 26 (26-1122), de-vergelding--ia-scan | 379 | 3 | 0 |
| 2026-11-23 | trust data 26 (26-1122), glazuur--ia-scan | 263 | 4 | 0 |
| 2026-11-23 | trust data 26 (26-1122), stella | 67 | 0 | 0 |
| 2026-11-23 | trust data 26 (26-1122), ex-minnaar | 273 | 3 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), goede-dochter--ia-scan | 500 | 75 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), vals-alarm--ia-scan | 292 | 42 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), the-nature-of-a-crime--doubleday-1924 | 94 | 1 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), the-story-of-doctor-dolittle--stokes-1920 | 180 | 2 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), reis-om-mijn-schedel--ia-scan | 245 | 34 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), afscheid-van-verspilde-tijd--ia-scan | 116 | 20 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), metro-2033--ia-scan | 458 | 8 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), de-cipier--ia-scan | 474 | 83 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), artemis--ia-scan | 305 | 2 | 0 |
| 2026-11-23 | train arbiter, 26 books (ocr-trust-26ctl) | 0 | 271 | 0 |
| 2026-11-23 | train arbiter, 26 books (ocr-trust-26caps) | 0 | 272 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), de-tuin-van-de-avondnevel--ia-scan | 364 | 39 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), de-eerlijke-vinder--ia-scan | 84 | 11 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), youre-never-weird-on-the-internet--ia-scan | 14 | 0 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), the-thief-takers-apprentice--ia-scan | 282 | 4 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), het-heft-in-eigen-hand--ia-scan | 506 | 66 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), doodskleed--ia-scan | 276 | 34 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), het-ijzige-land--ia-scan | 318 | 61 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), de-kerk-van-de-dode-meisjes--ia-scan | 17 | 0 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), vuurspel--ia-scan | 21 | 0 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), monterosso-mon-amour--ia-scan | 88 | 11 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122), het-geluid-van-bananen--ia-scan | 315 | 36 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122, side by side), stella | 0 | 8 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122, side by side), het-schaduwhuis--ia-scan | 0 | 26 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122, side by side), ex-minnaar | 0 | 38 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122, side by side), glazuur--ia-scan | 0 | 39 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122, side by side), de-vergelding--ia-scan | 0 | 61 | 0 |
| 2026-11-23 | trust data 26 (offers-26-1122, side by side), au-pair--ia-scan | 0 | 65 | 0 |
| 2026-11-23 | questions, Nervous System, after the 2026-11-22 merges | 0 | 4 | 0 |
| 2026-11-23 | tryout: judge set v2 first look, tev1 | 0 | 0 | 0 |
| 2026-11-23 | tryout: judge set v2 first look, shisa-de-1 Q8 vision by tokens | 0 | 1 | 0 |
| 2026-11-23 | tryout: judge set v2 first look, shisa-de-1 Q8 by tokens | 0 | 0 | 0 |
| 2026-11-23 | tryout: judge set v2, shisa-de-1 Q8 by tokens | 0 | 4 | 0 |
| 2026-11-23 | trust data, goede-dochter--ia-scan, shisa | 0 | 22 | 0 |
| 2026-11-23 | tryout: judge set v2 first look, autotrust-27b-vl | 0 | 2 | 0 |
| 2026-11-23 | trust data, vals-alarm--ia-scan, shisa | 0 | 4 | 0 |
| 2026-11-23 | trust data, the-nature-of-a-crime--doubleday-1924, shisa | 0 | 1 | 0 |
| 2026-11-23 | trust data, the-story-of-doctor-dolittle--stokes-1920, shisa | 0 | 3 | 0 |
| 2026-11-23 | trust data, reis-om-mijn-schedel--ia-scan, shisa | 0 | 5 | 0 |
| 2026-11-23 | tryout: judge set v2 first look, drex-max-v1 affine-q4 text | 0 | 2 | 0 |
| 2026-11-23 | trust data, afscheid-van-verspilde-tijd--ia-scan, shisa | 0 | 2 | 0 |
| 2026-11-23 | tryout: judge set v2, drex-max-v1 affine-q4 text | 0 | 16 | 1 |
| 2026-11-23 | trust data, metro-2033--ia-scan, shisa | 0 | 11 | 0 |
| 2026-11-23 | trust data, de-cipier--ia-scan, shisa | 0 | 4 | 0 |
| 2026-11-23 | trust data, artemis--ia-scan, shisa | 0 | 6 | 0 |
| 2026-11-23 | trust data, de-tuin-van-de-avondnevel--ia-scan, shisa | 0 | 7 | 0 |
| 2026-11-23 | trust data, de-eerlijke-vinder--ia-scan, shisa | 0 | 4 | 0 |
| 2026-11-23 | trust data, youre-never-weird-on-the-internet--ia-scan, shisa | 0 | 0 | 0 |
| 2026-11-23 | trust data, the-thief-takers-apprentice--ia-scan, shisa | 0 | 8 | 0 |
| 2026-11-23 | tryout: judge set v2 first look, selfjev-4b vision | 0 | 1 | 0 |
| 2026-11-23 | tryout: judge set v2 first look, selfjev-4b text | 0 | 1 | 0 |
| 2026-11-23 | trust data, het-heft-in-eigen-hand--ia-scan, shisa | 0 | 18 | 0 |
| 2026-11-23 | tryout: judge set v2 first look, openjev Q4 vision | 0 | 2 | 0 |
| 2026-11-23 | tryout: judge set v2 first look, openjev Q4 text | 0 | 2 | 0 |
| 2026-11-23 | train arbiter, 26 books, offers | 0 | 190 | 0 |
| 2026-11-23 | bench tuning, production 2026-11-23 | 0 | 6 | 0 |
| 2026-11-23 | bench tuning, arbiters on 26 books | 0 | 7 | 0 |
| 2026-11-23 | build, Nervous System, every answer in | 0 | 1 | 0 |
| 2026-11-23 | tryout: judge set v2, openjev Q4 text | 0 | 16 | 0 |
| 2026-11-23 | trust data, doodskleed--ia-scan, shisa | 0 | 8 | 0 |
| 2026-11-23 | trust data, het-ijzige-land--ia-scan, shisa | 0 | 9 | 0 |
| 2026-11-23 | tryout: judge set v2 first look, shingi-27b vision | 0 | 10 | 0 |
| 2026-11-23 | tryout: judge set v2 first look, shingi-27b text | 0 | 2 | 0 |
| 2026-11-23 | trust data, de-kerk-van-de-dode-meisjes--ia-scan, shisa | 0 | 1 | 0 |
| 2026-11-23 | tryout: judge set v2, shingi-27b text | 0 | 16 | 0 |
| 2026-11-23 | trust data, vuurspel--ia-scan, shisa | 0 | 1 | 0 |
| 2026-11-23 | trust data, monterosso-mon-amour--ia-scan, shisa | 0 | 2 | 0 |
| 2026-11-23 | train arbiter, 26 books, render's case pick | 0 | 56 | 0 |
| 2026-11-23 | trust data, het-geluid-van-bananen--ia-scan, shisa | 0 | 10 | 0 |
| 2026-11-23 | tryout: judge set v2 first look, shisa-de-2 Q8 by tokens | 0 | 1 | 0 |
| 2026-11-23 | trust data, het-schaduwhuis--ia-scan, shisa | 0 | 9 | 0 |
| 2026-11-23 | tryout: judge set v2, selfjev-4b text | 0 | 6 | 0 |
| 2026-11-23 | tryout: judge set v2, shisa-de-2 Q8 text by tokens | 0 | 4 | 0 |
| 2026-11-23 | tryout: judge set v2 first look, shisa-de-2 Q8 vision by tokens | 0 | 1 | 0 |
| 2026-11-23 | trust data, au-pair--ia-scan, shisa | 0 | 9 | 0 |
| 2026-11-23 | trust data, de-vergelding--ia-scan, shisa | 0 | 35 | 0 |
| 2026-11-23 | trust data, glazuur--ia-scan, shisa | 0 | 10 | 0 |
| 2026-11-23 | trust data, stella, shisa | 0 | 1 | 0 |
| 2026-11-23 | trust data, ex-minnaar, shisa | 0 | 2 | 0 |
| 2026-11-23 | trust data, goede-dochter--ia-scan, offers-shisa | 0 | 6 | 0 |
| 2026-11-23 | trust data, vals-alarm--ia-scan, offers-shisa | 0 | 1 | 0 |
| 2026-11-23 | trust data, the-nature-of-a-crime--doubleday-1924, offers-shisa | 0 | 0 | 0 |
| 2026-11-23 | trust data, the-story-of-doctor-dolittle--stokes-1920, offers-shisa | 0 | 1 | 0 |
| 2026-11-23 | trust data, reis-om-mijn-schedel--ia-scan, offers-shisa | 0 | 2 | 0 |
| 2026-11-23 | trust data, afscheid-van-verspilde-tijd--ia-scan, offers-shisa | 0 | 2 | 0 |
| 2026-11-23 | trust data, metro-2033--ia-scan, offers-shisa | 0 | 3 | 0 |
| 2026-11-23 | trust data, de-cipier--ia-scan, offers-shisa | 0 | 3 | 0 |
| 2026-11-23 | trust data, artemis--ia-scan, offers-shisa | 0 | 1 | 0 |
| 2026-11-23 | trust data, de-tuin-van-de-avondnevel--ia-scan, offers-shisa | 0 | 13 | 0 |
| 2026-11-23 | trust data, de-eerlijke-vinder--ia-scan, offers-shisa | 0 | 6 | 0 |
| 2026-11-23 | trust data, youre-never-weird-on-the-internet--ia-scan, offers-shisa | 0 | 0 | 0 |
| 2026-11-23 | trust data, the-thief-takers-apprentice--ia-scan, offers-shisa | 0 | 1 | 0 |
| 2026-11-23 | trust data, het-heft-in-eigen-hand--ia-scan, offers-shisa | 0 | 3 | 0 |
| 2026-11-23 | trust data, doodskleed--ia-scan, offers-shisa | 0 | 3 | 0 |
| 2026-11-23 | trust data, het-ijzige-land--ia-scan, offers-shisa | 0 | 2 | 0 |
| 2026-11-23 | trust data, de-kerk-van-de-dode-meisjes--ia-scan, offers-shisa | 0 | 0 | 0 |
| 2026-11-23 | trust data, vuurspel--ia-scan, offers-shisa | 0 | 0 | 0 |
| 2026-11-23 | trust data, monterosso-mon-amour--ia-scan, offers-shisa | 0 | 1 | 0 |
| 2026-11-23 | trust data, het-geluid-van-bananen--ia-scan, offers-shisa | 0 | 2 | 0 |
| 2026-11-23 | train arbiter, shisa | 0 | 56 | 0 |
| 2026-11-23 | trust data, het-schaduwhuis--ia-scan, offers-shisa | 0 | 5 | 0 |
| 2026-11-23 | trust data, au-pair--ia-scan, offers-shisa | 0 | 2 | 0 |
| 2026-11-23 | trust data, de-vergelding--ia-scan, offers-shisa | 0 | 3 | 0 |
| 2026-11-23 | trust data, glazuur--ia-scan, offers-shisa | 0 | 2 | 0 |
| 2026-11-23 | trust data, stella, offers-shisa | 0 | 0 | 0 |
| 2026-11-23 | trust data, ex-minnaar, offers-shisa | 0 | 1 | 0 |
| 2026-11-23 | scene-break probe: collect the page turns | 0 | 24 | 0 |
| 2026-11-23 | train arbiter, offers-shisa | 0 | 53 | 0 |
| 2026-11-23 | bench tuning, Shisa beside the panel, arbiters on 26 books | 0 | 5 | 0 |
| 2026-11-23 | scene-break probe: collect the page turns | 0 | 30 | 0 |
| 2026-11-23 | train arbiter, shisa on 23 books (main) | 0 | 34 | 0 |
| 2026-11-23 | scene-break probe: ask three models | 0 | 40 | 0 |
| 2026-11-23 | scene-break probe: collect the page turns | 0 | 27 | 0 |
| 2026-11-23 | train arbiter, offers-shisa on 23 books (main) | 0 | 30 | 0 |
| 2026-11-23 | bench tuning, Shisa beside the panel, arbiters on 23 books (main) | 0 | 5 | 0 |
| 2026-11-23 | bench validation, production on main | 0 | 1 | 0 |
| 2026-11-23 | scene-break probe: collect the page turns | 0 | 24 | 0 |
| 2026-11-23 | bench validation, Shisa beside the panel, arbiters on 26 books | 0 | 31 | 0 |
| 2026-11-23 | bench tuning, shisa-main-production-offers | 0 | 5 | 1 |
| 2026-11-23 | bench tuning, production-main-shisa-offers | 0 | 5 | 1 |
| 2026-11-24 | build, Nervous System, Shisa and the 26-book arbiters | 0 | 3 | 0 |
| 2026-11-24 | questions, Nervous System, with Shisa and the 26-book arbiters | 0 | 1 | 0 |
| 2026-11-24 | bench tuning, production on main (Shisa adopted) | 0 | 5 | 0 |
| 2026-11-24 | bench tuning, the scene question | 0 | 7 | 0 |
| 2026-11-24 | bench validation, production on main (Shisa adopted) | 0 | 1 | 0 |
| 2026-11-24 | bench validation, the scene question | 0 | 1 | 0 |
| 2026-11-24 | bench tuning, main with the scene question on | 0 | 5 | 0 |
| 2026-11-24 | bench tuning, render's small capitals at 0.76 and 0.80, one-case preference | 0 | 40 | 0 |
| 2026-11-24 | bench tuning, main, Au pair's reference mended | 0 | 5 | 0 |
| 2026-11-24 | bench tuning, smallcaps-size, Au pair's reference mended | 0 | 6 | 0 |
| 2026-11-24 | trust data, the-story-of-doctor-dolittle--stokes-1920, smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, afscheid-van-verspilde-tijd--ia-scan, smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, reis-om-mijn-schedel--ia-scan, smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, vals-alarm--ia-scan, smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, the-nature-of-a-crime--doubleday-1924, smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, de-eerlijke-vinder--ia-scan, smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, artemis--ia-scan, smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, youre-never-weird-on-the-internet--ia-scan, smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, goede-dochter--ia-scan, smallcaps | 0 | 2 | 0 |
| 2026-11-24 | trust data, de-cipier--ia-scan, smallcaps | 0 | 2 | 0 |
| 2026-11-24 | trust data, metro-2033--ia-scan, smallcaps | 0 | 2 | 0 |
| 2026-11-24 | trust data, de-tuin-van-de-avondnevel--ia-scan, smallcaps | 0 | 2 | 0 |
| 2026-11-24 | trust data, the-thief-takers-apprentice--ia-scan, smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, doodskleed--ia-scan, smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, monterosso-mon-amour--ia-scan, smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, de-kerk-van-de-dode-meisjes--ia-scan, smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, vuurspel--ia-scan, smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, het-geluid-van-bananen--ia-scan, smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, het-ijzige-land--ia-scan, smallcaps | 0 | 2 | 0 |
| 2026-11-24 | trust data, het-heft-in-eigen-hand--ia-scan, smallcaps | 0 | 2 | 0 |
| 2026-11-24 | trust data, het-schaduwhuis--ia-scan, smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, stella, smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, glazuur--ia-scan, smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, au-pair--ia-scan, smallcaps | 0 | 2 | 0 |
| 2026-11-24 | trust data, de-vergelding--ia-scan, smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, ex-minnaar, smallcaps | 0 | 2 | 0 |
| 2026-11-24 | trust data, the-story-of-doctor-dolittle--stokes-1920, offers-smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, afscheid-van-verspilde-tijd--ia-scan, offers-smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, the-nature-of-a-crime--doubleday-1924, offers-smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, reis-om-mijn-schedel--ia-scan, offers-smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, vals-alarm--ia-scan, offers-smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, de-eerlijke-vinder--ia-scan, offers-smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, artemis--ia-scan, offers-smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, youre-never-weird-on-the-internet--ia-scan, offers-smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, goede-dochter--ia-scan, offers-smallcaps | 0 | 2 | 0 |
| 2026-11-24 | trust data, the-thief-takers-apprentice--ia-scan, offers-smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, de-tuin-van-de-avondnevel--ia-scan, offers-smallcaps | 0 | 2 | 0 |
| 2026-11-24 | trust data, de-cipier--ia-scan, offers-smallcaps | 0 | 2 | 0 |
| 2026-11-24 | trust data, metro-2033--ia-scan, offers-smallcaps | 0 | 3 | 0 |
| 2026-11-24 | trust data, doodskleed--ia-scan, offers-smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, de-kerk-van-de-dode-meisjes--ia-scan, offers-smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, vuurspel--ia-scan, offers-smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, monterosso-mon-amour--ia-scan, offers-smallcaps | 0 | 0 | 0 |
| 2026-11-24 | trust data, het-heft-in-eigen-hand--ia-scan, offers-smallcaps | 0 | 2 | 0 |
| 2026-11-24 | trust data, het-geluid-van-bananen--ia-scan, offers-smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, het-schaduwhuis--ia-scan, offers-smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, het-ijzige-land--ia-scan, offers-smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, stella, offers-smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, de-vergelding--ia-scan, offers-smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, glazuur--ia-scan, offers-smallcaps | 0 | 1 | 0 |
| 2026-11-24 | trust data, au-pair--ia-scan, offers-smallcaps | 0 | 2 | 0 |
| 2026-11-24 | trust data, ex-minnaar, offers-smallcaps | 0 | 3 | 0 |
| 2026-11-24 | train arbiter, smallcaps | 0 | 105 | 0 |
| 2026-11-24 | train arbiter, offers-smallcaps | 0 | 47 | 0 |
| 2026-11-24 | bench tuning, render's small capitals at 0.76 and 0.80, arbiters retrained | 0 | 5 | 0 |
| 2026-11-25 | bench first-look, In haar schoenen 9-108 + Heldere hemel (cold) | 190 | 147 | 1 |
| 2026-11-25 | bench first-look one book at a time: The Illustrated Man 7-91 + 9-97, In haar schoenen, Heldere hemel (cold, resumed), Vele hemels warm | 362 | 660 | 0 |
| 2026-11-25 | bench first-look again, warm (Heldere hemel's ligatures) | 0 | 2 | 0 |
| 2026-11-25 | bench first-look, edge crops | 0 | 37 | 0 |
| 2026-11-25 | bench tuning, main (references of 2026-11-25) | 0 | 25 | 0 |
| 2026-11-25 | bench tuning, edge crops (one at a time) | 0 | 135 | 0 |
| 2026-11-25 | bench first-look, edge crops v2 | 0 | 8 | 0 |
| 2026-11-25 | bench validation, main (references of 2026-11-25) | 0 | 3 | 0 |
| 2026-11-25 | bench validation, edge crops | 0 | 32 | 0 |
| 2026-11-25 | bench first-look, edge crops v3 | 0 | 8 | 0 |
| 2026-11-25 | bench validation, edge crops v3 | 0 | 18 | 0 |
| 2026-11-25 | bench tuning, edge crops v3 | 0 | 133 | 0 |
| 2026-12-08 | bench tuning, production baseline at 95c9265 | 0 | 25 | 0 |
| 2026-12-08 | bench validation, production baseline at 95c9265 | 0 | 4 | 0 |
| 2026-12-08 | bench quick, production (Qwen 4 off) | 0 | 4 | 0 |
| 2026-12-09 | bench quick, Qwen 4 as an extra reader | 0 | 133 | 0 |
| 2026-12-09 | pieter-daens rebuilt with Qwen 4 as an extra reader | 781 | 620 | 0 |
| 2026-12-09 | train arbiter, trust-trees-base (d=4, iter=300, l2=5, mf=0.8) | 0 | 89 | 0 |
| 2026-12-09 | train arbiter, trust-trees-offers (d=4, iter=300, l2=5, mf=0.8) | 0 | 96 | 0 |
| 2026-12-09 | bench tuning, trust-trees (d=4, iter=300, l2=5, mf=0.8) | 0 | 6 | 0 |
| 2026-12-09 | bench tuning, production baseline re-scored at d455519 | 0 | 6 | 0 |
| 2026-12-10 | bench tuning, production baseline at 7b43159 | 0 | 139 | 0 |
| 2026-12-10 | bench validation, production baseline at 0c92214 | 0 | 20 | 0 |
| 2026-12-10 | bench validation, trust-trees (d=4, iter=300, l2=5, mf=0.8) | 0 | 21 | 0 |
| 2026-12-10 | pieter-daens rebuilt without Qwen 4, deeper arbiter trees (warm) | 781 | 25 | 0 |
| 2026-12-10 | bench tuning, render: quote order, line band, ellipsis as stops | 0 | 84 | 1 |
| 2026-12-10 | bench tuning, render: quote order, line band, ellipsis as stops (judges live) | 0 | 65 | 0 |
| 2026-12-10 | held-out arbiter scoring, trust-trees | 0 | 0 | 0 |
| 2026-12-10 | bench tuning, production baseline at 45d5ee2 | 0 | 139 | 0 |
| 2026-12-10 | bench validation, production baseline at 45d5ee2 | 0 | 20 | 0 |
| 2026-12-10 | bench tuning, accent offers cut against the book's own fits | 0 | 16 | 0 |
| 2026-12-10 | held-out arbiter scoring, trust-trees | 0 | 0 | 0 |
| 2026-12-10 | bench validation, accent offers cut against the book's own fits | 0 | 3 | 0 |
| 2026-12-10 | pieter-daens rebuilt with the accent offers cut (warm) | 781 | 12 | 0 |
| 2026-12-10 | held-out arbiter scoring, trust-trees | 0 | 0 | 0 |
| 2026-12-10 | bench tuning, accent offers 0.06 above the book's level | 0 | 17 | 0 |
| 2026-12-10 | bench tuning, render: comma tuck only, line band, ellipsis as stops (FITS 16) | 0 | 31 | 0 |
| 2026-12-10 | held-out arbiter scoring, trust-trees | 0 | 0 | 0 |
| 2026-12-10 | held-out arbiter scoring, judge-records | 0 | 24 | 0 |
| 2026-12-11 | bench tuning, dot offers | 0 | 75 | 0 |
| 2026-12-11 | held-out arbiter scoring, book-words | 0 | 19 | 0 |
| 2026-12-11 | bench tuning, render: comma tuck, line band (FITS 17) | 0 | 31 | 0 |
| 2026-12-11 | held-out arbiter scoring, render-measures | 0 | 19 | 0 |
| 2026-12-11 | bench tuning, elision offers | 0 | 32 | 0 |
| 2026-12-11 | bench tuning, dot offers without four stops or a lost quote | 0 | 22 | 0 |
| 2026-12-11 | held-out arbiter scoring, render-measures as main draws | 0 | 23 | 0 |
| 2026-12-11 | train arbiter, render measures (base) | 0 | 161 | 0 |
| 2026-12-11 | line-role lines for the four new tuning books, held-out scores | 0 | 1 | 1 |
| 2026-12-11 | line-role lines for the four new tuning books, held-out scores | 0 | 13 | 0 |
| 2026-12-11 | Pieter Daens warm build check (main, accent cut merged) | 0 | 14 | 0 |
| 2026-12-11 | train arbiter, render measures (offers) | 0 | 350 | 0 |
| 2026-12-11 | line-role held-out scores, left out: all | 0 | 3 | 0 |
| 2026-12-11 | line-role held-out scores, left out: four | 0 | 2 | 0 |
| 2026-12-11 | line-role held-out scores, left out: bantam | 0 | 3 | 0 |
| 2026-12-11 | bench tuning, arbiters reading the render measures (FITS 18) | 0 | 35 | 0 |
| 2026-12-11 | line-role held-out scores, left out: bantam82 | 0 | 3 | 0 |
| 2026-12-11 | bench validation, arbiters reading the render measures (FITS 18) | 0 | 8 | 0 |
