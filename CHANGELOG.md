# Changelog

Tracks this fork's scan, matcher, and reference-quality changes. Format follows Keep a
Changelog; release image tags identify their source commit.

## [Unreleased] — 2026-11-20

### Fixed
- **Add series shows one folder view, not two.** The dialog used to stack a
  quick-list capped at the first 40 folders above Browse Folders' complete
  list. Now the empty search box opens the complete browser inline; typing
  replaces it with matches, clearing the box brings it back, and the
  redundant Browse Folders link is gone.
- **Browse Folders opens the picker.** The link only offered a toast and left an
  empty pane when the library root was unreachable; the folder view now reports the
  problem inline. The deployed media root pointed at the host path instead of the
  container's, so both Browse and library search found nothing; it is set to the
  in-container path.
- The folder picker opens straight from the search box (the old
  "Browse folders instead…" link is gone with the duplicate list it opened).
- **TVDB search finds shows with possessive names.** TVDB's search endpoint
  tokenizes literally, so "Mike Judge's Beavis and Butt-Head" returned nothing
  even though the series exists; the search now retries apostrophe-free spellings
  before giving up. The automatic folder match and the manual TVDB search box share
  the same path, so both are fixed.

### Changed
- **Protect episode decisions from concurrent edits.** Slow evidence checks run
  outside the SQLite write lock. Approval rejects a changed draft, and series
  settings writes no longer replace a newly recorded decision with stale options.
- **Find better references from a review.** Compare can open a summary suggestion
  and link directly to the reference editor. Search for a subtitle whose release
  name and timings fit one episode, then preview it before saving. Unresolved
  passages offer a targeted title-card rescan; chapter starts are hints only.
- **Remember verified Keep filename decisions.** A confirmation survives rescans
  only while the same file, full dialogue, duration and reference are unchanged.
  Revoke it from the row menu. Nothing propagates silently to another encode.
- **Review unresolved duplicate claims with sampled audio.** A scan may compare
  cached Chromaprint windows when full dialogue cannot settle a competing file.
  A strong audio match produces one review for the pair, not a new episode label;
  approval stages the duplicate separately from Apply. Changed files invalidate
  the evidence and staged action.
- **Match a passage, not the size of the reference.** Ordered dialogue anchors
  show the part of an oversized subtitle that explains the file. Compare opens
  on that passage and can search just the remaining video dialogue. An
  independently labeled reference or full title card can settle a single file;
  strong but unlabeled matches can offer a manual, no-move Keep filename review.
- **Match combined subtitles by independently labeled spans, not their
  midpoint.** A partial or unverified match explains what is known without
  relabeling the whole video. Complete labels in a different order or filename
  can be reviewed as an unticked proposal.
- **Episode proposals have a read-only preview.** A weak candidate is not a
  rename action. Approval stages the reviewed change without moving media;
  stale previews are rejected, and existing selections are preserved.
- **Compare competing files using cached full dialogue.** Check both directions
  so a partial copy is not treated as equivalent content. Matching duplicates
  are not preselected. Keep focus while filtering the plan and group identical
  transcripts in the reference picker.
- **One shared word can now pair a diff row — through containment only.**
  Sources drift at sentence boundaries: the ASR's "Then it would rule." is the
  reference's "Yeah, then it would rule!", but `would` is a stopword and the
  pair shared one content word, under the old floor of two. A lone shared word
  pairs when one side sits wholly inside a side at least twice as long; the
  Jaccard floor — unchanged — is what still rejects catchphrase and same-word
  different-world lines (`NEAR_SHARED` 2→1, pinned both ways). The live Tornado
  diff gained 6 pairs and lost 12 unpaired rows (50 exact / 39 similar /
  26 file / 5 reference); display-only, no rescan.
- **One punctuation view for every comparison.** Smart quotes (`’ ‘ ` ´`)
  tokenized as word-breakers everywhere — a subtitle's `DON’T` scored as "don"
  against an ASR's `DON'T` — so visually identical diff lines paired as nothing
  and word matching silently deflated in the matcher, duplicate guard and shared
  terms alike. `textsim.norm()` folds quotes to `'`, collapses typo'd doubles
  (`I'‘m` → `I'm`), lowercases; every tokenizer, the diff's same/keyword views
  and the matcher's TF-IDF vectorizer now share it. `NEAR_SHARED` 3→2 pairs a
  short line with the run-on sentence that swallowed it, the Jaccard floor
  keeping catchphrase-only pairs out (`textsim_test`, `evidence_view_test`).
  The live "Customers Suck" compilation vs its true episode (Patsies, containment
  1.0) went from scattered unpaired rows to 312 exact / 0 unpaired; its real
  verdict is untouched — `review MISMATCH` suggesting S05E44 for a human to
  confirm (`PLAN_VERSION` 25, rescan run).
- **Half-position settles double-episode twins** (`PLAN_VERSION` 24). One
  OpenSubtitles text filed under an adjacent pair (S09E19 School Test + S09E20
  Snitchers) is broadcast order: the earlier episode fills the first half. When a
  full transcript's word pairs fall ≥2× into one half (≥0.5 containment, ≥0.6
  coverage of that half from the file, file ≤70% of the shared text's words), the
  matcher emits one high segment for that half's episode and lifts the
  identical-reference veto — position IS the proof. On the live library the
  decisive case is Snitchers → S09E20 (0.83 vs 0.10, half covered 0.72); files
  whose ASR matches weakly in absolute terms (~0.10) and real double files both
  fail the gates and stay deferred, as do distant duplicate codes (S05E24/
  S05E36), merely-similar references, and partial recordings of the opening
  (`twin_halves_test`).
- **Telegraphic evidence labels.** The compare dialog reads `83.4% word-pair match · 1006 file pairs`,
  `49 exact · 48 similar · 40 file only · 228 reference only`, `scan matches:` — sentences removed
  where a swatch or the sticky header already carries the meaning; the duplicate word-count line is gone.
- **A shared subtitle is named by every code it covers.** S09E19 and S09E20
  (Beavis) share one OpenSubtitles text filed under both codes: moving the picker
  between them swapped identical text, which reads as a broken picker. `twin_groups`
  groups references whose bigram overlap passes the same duplicate rule the fetch
  guard uses, and the group **is** the subtitle's name — the dropdown entry and the
  diff table's sticky header both read *"Reference · S09E19 School Test, S09E20
  Snitchers"* no matter which member is selected, so switching is visibly a no-op
  with no explanatory banner. Episodes
  with **no** reference are no longer hidden from the picker — they show
  "(no reference)" and selecting one says so in a banner over the file's
  full-width dialogue. The dialog also shows where in the file the scan matched
  (per-segment `start–end → CODE` badges carrying the matcher's own *why* on
  hover) and a plain file-vs-reference word count.
- **Evidence over an unknown filename number is now applicable** (`PLAN_VERSION` 23).
  A file named for an episode the loaded TVDB list doesn't have (Beavis S01E04, where
  season 1 ends at S01E03) used to be a permanent dead-end review — "reload the
  episode list" — even when its dialogue and title card both settled one episode the
  list does have, and the plan's Apply only counts rename rows, so ticking the box
  still said "Apply 0 changes". Such a row now becomes a rename to the episode the
  file's own high-confidence dialogue settles — never pre-ticked, with the reason
  spelling out what to check. The offer is withheld when the answer came from the AI,
  rests on a sample, has a reference conflict or twin, or matches a reference whose
  numbering is disputed (a TVDB renumber's usual footprint — `renumber_test` now
  pins the unticked-contract instead of the old refusal).
- The plan UI gains a **Rename to \<CODE\>** button on review rows whose evidence
  names exactly one listed episode: one click records the episode as your decision
  and opens the normal Apply confirmation, which now lists each file → new path and
  says sidecars move along. A disabled Apply button explains itself when the checked
  rows hold no pending change instead of reading "Apply 0 changes".
- **The Compare dialog now aligns the two transcripts like a diff.** Both arrive as
  one run-on line (Whisper with sentence punctuation, subtitles with speaker dashes),
  so they were unreadable side by side. `textsim.align()` splits each into sentences,
  pairs identical wording green, wording that differs but carries the line yellow
  (needs ≥3 shared content words in order — two bare "yeah"s never pair), and puts a
  sentence found on only one side in its own row with the other side blank; a short
  subtitle line also pairs with a longer transcript chunk that contains it (size
  ratio ≥2, 75% contained) so Whisper's merged lines don't strand their subtitle.
  The dialog renders one table row per aligned sentence with a legend of the counts.

### Fixed
- **An apply no longer aborts mid-rename when something not in the plan sits at the
  target path.** The conflict log line called `relative_to()` on the backup folder,
  which resolves beside the series folder, raising `ValueError` after files had
  already moved. The moved-aside file now takes its **sidecars** with it, before
  anything lands: a stale `.srt` left behind re-paired with the incoming file and
  the next rescan saw the old episode again (found by `synthetic_test`, which now
  passes its carried-plan and undo invariants end to end).
- The plan carried forward after an apply dropped scan entries for files the apply
  moved to the backup folder *before* a rename took their path — no more phantom
  duplicate rows for the same filename.

## [Unreleased] — 2026-11-14

### Fixed
- **Explicit per-file rescans now force title-card OCR.** Selecting a row and rescanning
  it means “inspect this file,” so that file is checked even if its dialogue previously
  matched, even if summary evidence had settled it, and even when the series auto-probe
  previously found no cards. Title-card detection now uses the real container duration
  when a sample result only recorded a sample length. Normal series-wide scans keep
  their normal scope and still skip already-confirmed files unless title cards are set to
  check every file. Pinned by `tests/titlecard_forced_test.py`.

### Changed
- **Duration now qualifies matches.** The Duration detector compares a file with the
  combined TVDB runtime for its expected episode(s) and reports actual versus expected
  duration with the calibration and ratio used. Because TVDB runtimes can include
  advertisements, intros, or combined multi-episode listings, the comparison is
  calibrated from at least five already-settled files in the same season and episode-count
  cohort; a softer uncalibrated comparison is shown without vetoing a plan. Once
  calibrated, an impossible runtime converts an automatic match or proposed move into a
  review and unselects it, while merely unusual runtimes leave the action available but
  unchecked. Review notes state the mismatch directly instead of repeating the detector
  tooltip. Plan version 22 rebuilds existing draft plans without a rescan.
- **Title-card scans always state their result.** A manual title-card check now groups
  its frames and returns one prominent verdict: a matched episode, partial candidates,
  title-sized text with no known match, or no title card found; it also names the OCR
  backend used. Scan logs state whether title cards were skipped and summarize checked
  files, matched cards, partial reads, and files with no card. The explicit
  “Rescan, re-reading title cards” action now checks every file included in that scan
  pass, overriding the automatic probe, series off setting, dialogue-confirmed scope,
  and summary-confirmed skips. The global title-card setting remains a hard kill switch.
- **Manual title-card checks are durable jobs.** Each per-file “Check title cards”
  action now runs through the normal job queue and appears in the series log with its
  file, time range, decode and OCR backend, per-card findings, and final verdict. The
  GUI polls that same job and renders its stored result, so the visible scan log and the
  check summary cannot diverge.
- **Weak dialogue detections are no longer green.** A dialogue candidate below the
  configured `min_score` now reports amber/inconclusive with its score and threshold in
  the detail, even when another signal (such as a title card) settles the row. Plan
  version 19 rebuilds existing draft plans so corrected states appear without a rescan.
- **Evidence segments now have a real layout.** Each segment is a block with dedicated
  flex rows for its primary result and title-card/receipt details. Episode pills, title
  cards, times, titles, and references receive a consistent 6 px gap instead of relying
  on collapsed HTML whitespace; warnings and alternatives sit on their own note lines.
- **Row controls use one visual language.** Compare, Rescan, and More now share the
  same 82×27 size, fill, border, radius, and baseline. The More `<summary>` receives
  the same specificity and box model as a normal button instead of retaining its
  default smaller list-item styling.
- **Plan badges get a dedicated flex row.** The status/origin badges now wrap with a
  consistent 6 px gap, preventing them from touching or overlapping as badge counts
  or browser font metrics change.
- **Plan spacing uses the available viewport.** The page now scales up to 1500 px,
  and the plan columns rebalance so the checkbox stays 44 px, filename and evidence
  receive the recovered width, detection rows remain compact, and Actions stays just
  wide enough for its buttons. Tablet widths get a separate column allocation, while
  mobile cards move the checkbox to the content's right edge, stretch detection values
  across the card, place actions in a wrapping row, and keep the long series path from
  widening the page.

## [Unreleased] — 2026-11-12

### Added
- **Title-card OCR can use the Intel GPU through OpenVINO.** The OCR backend selector
  now prefers NVIDIA CUDA when present, then OpenVINO GPU, then CPU;
  `titlecard_ocr_device=openvino` forces the Intel path and
  `titlecard_openvino_device` selects `GPU`, `GPU.0`, `GPU.1`, or `AUTO`. The image
  carries a pinned Intel compute-runtime/IGC/Level Zero stack plus
  `onnxruntime-openvino`; OpenVINO runs FP32 because that matched the CPU OCR output
  on every test frame while the default FP16 dropped a word. The OCR cache signature
  includes the backend and OpenVINO version, so a CPU read is never reused as a GPU
  read; a GPU initialization/runtime failure falls back to CPU once. On the Iris Xe
  96 EU this measured **78 ms/frame vs 1,344 ms** on CPU (about 17×) with identical
  text, so a discrete Arc is not required. Title cards remain disabled globally until
  the normal per-series test/enable flow. Pinned by
  `tests/titlecard_ocr_backend_test.py` and `tests/titlecard_partial_test.py`.

- **Entrypoint keeps the render group when dropping privileges.** `setpriv
  --clear-groups` removed Docker’s `group_add` GID, so the app user (PUID 99) could
  see only the OpenVINO CPU device while a root `docker exec` saw the GPU. The
  entrypoint now derives the GID from `/dev/dri/renderD128` (or `RENDER_GID`) and
  passes it through `setpriv`; the live app reports `OCR: Intel GPU (OpenVINO: GPU)`.
  The title-card cache tag is now `v3`, so old CPU cache entries cannot be reused
  as GPU results. AV1 title-card decode still falls back to CPU on this VAAPI stack;
  H.264/HEVC hardware decode remains codec/format dependent.

- **Repeated title-card reads and in-scene text no longer create false splits.** A
  title card read twice in one file (`S06E06` at 0:01 and 4:28) is collapsed to one
  segment per episode, and a mid-file text read that matches another episode
  (`BURGER WORLD` in `S06E13`) is ignored unless the file is long enough to actually
  hold a second episode. Both rows now resolve to one episode with no split targets.

- **Plan rows can be rescanned individually or in bulk.** Every row now has a
  `Rescan` action that re-reads the whole file; the plan header has
  `Rescan checked (N)`, which sends all checked sources to the existing scan job
  API. Rows can be checked for rescan even when they are `ok` or `review`; Apply
  remains limited to actionable changes.

- **AV1 title-card decode fallback is per-file.** AV1 profile 0 has no VAAPI decoder on
  the Iris Xe, so ffmpeg falls back to CPU for that file. The fallback no longer marks
  hardware decode failed for the whole process; a later H.264/HEVC file in the same
  scan can still use VAAPI. OCR remains on the OpenVINO GPU.

- **Plan rows now show detector-by-detector results.** Each row carries a
  `methods` list rendered as compact pills: Dialogue, Title card, Summary,
  Parts, AI/release-name when present, and Duration metadata. Green means a
  result, amber means the detector ran but was inconclusive, red means it could
  not run, and neutral means metadata-only. The plan version was bumped so
  existing draft plans rebuild from their saved scan without a rescan.
  A title-card pass intentionally skipped because another detector already settled
  the file is neutral “not needed”; red is reserved for disabled or unavailable
  detectors.

- **UI refresh for faster scanning and clearer status.** The six integration
  chips are consolidated into an “All systems ready” popover, the series page
  has a compact hero with title-card/reference/last-scan stats, plan tools are
  grouped, rows are filename-first with an aligned table header and selected-row
  highlight, and secondary row actions live behind a small More menu. The plan
  table now uses Arr-style columns — selection checkbox, File, Evidence,
  Detection, and Actions — with detector results in the right-hand Detection
  column. The selection column has a fixed width so header and row checkboxes
  cannot overlap the file column, while actions remain a compact right-aligned
  stack sized to their labels. Below 900px the plan becomes full-width labeled
  decision cards, exposes Select all in the toolbar, and the reference/history
  tables scroll inside their own wrappers instead of widening the page.

## [Unreleased] — 2026-11-11

### Added
- **Episode summaries are a calibrated fallback when a reference transcript is
  missing.** A per-series TF-IDF index is fitted on the available reference dialogue
  and queried with `title + cleaned overview` (the Beavis music-video block is
  stripped). Calibration selects a score/margin suggestion gate from the top-1 candidate's
  score and margin (default Wilson lower-bound target 0.80, because the live
  libraries cannot support 0.95 without a tiny coverage); it also reports 5-fold
  out-of-fold precision. A summary alone still requires the 0.99 gate; a passing
  suggestion gate plus an agreeing title card is the normal automatic path, and a
  high-scoring summary that agrees with the file's existing name may settle an OK
  (never a rename). Calibration is refreshed automatically when references or
  summaries change. When an episode has
  no reference, a full read of the file's own ASR/embedded dialogue is scored against
  every summary. A summary can settle an OK at the stricter auto gate or when it
  strongly agrees with the existing name; a rename needs a title card/LLM agreement,
  and a sidecar is always review-only. Rows carry
  `summary_match` evidence (code, score, margin, terms, gate) and a
  `summary`/`summary+title` badge. `PLAN_VERSION` is 15. Pinned by
  `tests/summary_index_test.py`, `tests/summary_calibration_test.py`, and
  `tests/summary_fallback_test.py`.
- **Multi-part files verify themselves from their own audio.** When one file holds
  two or three parts of a story, the parts' reference transcripts overlap and no
  score can tell the parts apart — but the shape can. `planner._parts_complete()`
  accepts the segments when each part owns a substantial, ordered, non-overlapping
  span of the runtime, the file is about as long as the parts together, and the text
  came from the file itself (`remote …` ASR or `embedded …`). Sidecars are excluded
  by contract: a third party can drop in a subtitle that describes a different
  release, so a sidecar must never be able to turn a multi-part file into an
  automatic OK. Verified rows carry the `parts` evidence strength and
  `decided_by: "parts"`; a file named for one part while covering three is renamed
  to the combined name instead of going to review. `PLAN_VERSION` is 15, and
  `tools/golden_check.py` judges a `parts` row by its segments rather than treating
  its low score as a deferral. A parts row keeps its real `LOW_CONFIDENCE` status but
  its note says why the score stays low, so the badge and the reason agree.
  Pinned by `tests/parts_verify_test.py` (10 cases, including a sidecar negative).

### Removed
- **Dead code with no caller anywhere:** `media_text.has_image_subs()` and
  `IMAGE_SUB_CODECS` (nothing ever looked for image-based subtitles), `GET /api/guess`
  (the add-series dialog uses `/api/folders/*`, which share `guess_query`), and the
  `replan` job handler with its allowlist entry and UI label (plan rebuilding already
  happens in `plan_get` for stale versions and in `_plan_after_apply` after an apply).

### Changed
- **Settings whose names outlived their feature are renamed.** `decision_sample_*`,
  `decision_fast_path`, `decision_full_escalate`, `decision_mismatch_windows` and
  `decision_conflict_similarity` are now `sample_*`, `sampling_*` and
  `reference_duplicate_similarity`; `reference_conflict_similarity` is now
  `reference_twin_similarity`, which says what it measures. Old names keep working:
  stored `settings.json` keys are folded onto the new ones on read, old environment
  variables are still honoured (the live stack.env exports `DECISION_*`), the new name
  wins when both are set, and `env_locked_keys()` reports the new name. Pinned by
  `tests/settings_alias_test.py`.
- **`main.py` is about HTTP again.** The series/evidence read models (`series_out`,
  `episode_match`, `ref_note`, `best_dialogue`) moved to `app/views.py`; `main.py` went
  from 1,336 to 1,178 lines.

### Fixed
- **Reference repair now believes the file, not the release name.** `fetch_opensubs()`
  can download a second candidate and keep the one the episode's own ASR/embedded
  text actually contains (containment ≥ 0.5); `repair_reference_conflicts()` passes
  the last scan's trusted dialogue in and replaces only corroborated references,
  recording version-2 markers. The S09E02 case — a part-1 subtitle named for part 2 —
  is now fixed automatically instead of looking like a valid pair. Version-1 keep
  markers are retried once when file dialogue is available. A full read keeps its
  transcript in the read-only text cache rather than the scan row, so the cache is
  the second source — it never transcribes or writes.
- **Parts survive combined or missing runtimes.** `_parts_check()` accepts a duration
  that fits the max runtime when TVDB lists the combined runtime on each part (90/90
  for one 87-minute story), and falls back to a five-minute-per-part floor when no
  runtime is known at all.
- **Multipart near-misses say which check failed.** The review note and reason carry
  the failed condition — sidecar text, a sample read, a short span, a weak score, a
  duration mismatch, or too little coverage — instead of a bare "Needs a decision".
- **A sidecar never pre-ticks an action.** Sidecar-only evidence can still suggest a
  rename, split, join or aside, but the row starts unselected with a reason, because a
  third party can drop a subtitle next to a file it does not describe.
- **Local whisper counts as the file's own text.** Parts verification, split-release
  comparison and reference corroboration now accept `whisper …` (faster-whisper)
  alongside `remote …` ASR and `embedded …` subtitles; previously a local-ASR install
  could never verify a multipart file or corroborate a reference.
- **A split release is not a duplicate.** Two files can both match S01E01 because the
  episode was released as two halves. The planner used to see the weaker file as a
  duplicate and pre-select moving it to `backup/duplicates`. It now compares the two
  files' own dialogue with `textsim.overlap`: identical text is a duplicate, different
  text is a split release and both files stay, and missing or sidecar text is a
  review — never an automatic move. The kept half is labelled `split files`.
- **An AI annotation no longer displaces proved parts.** On a multi-part file whose
  segments are low because their references overlap, a 9B segment annotation used to
  replace the structural evidence and push the row back to review. Structural parts
  now win; the annotation remains a hint on other rows.
- **S09E02's reference was the other half's subtitle.** The cached OpenSubtitles
  record (id 1836471) is named for S09E02 but its text is part 1's dialogue: 0.89
  bigram containment with the S09E01 file, 0.17 with its own. The pair therefore
  matched one text twice and the plan could not settle either file. It was replaced
  with candidate 1835344, which the S09E02 file's own parakeet transcript supports
  at 0.85 (0.15 against S09E01); the old file is kept as
  `S09E02.json.bak-part1-20261111-125905`. Both files now match their own references
  at high confidence (0.57 / 0.71), and the live golden check is 217/217.
- **A complete sample was labelled "excerpt".** A scan stores the whole sample window
  now, so the cached sample and the stored text are the same length and the `>` check
  never fired; `best_dialogue` now treats an equal-length cache as the sample (`>=`) and
  calls it `excerpt` only when there is no sample cache at all.
- **A short audio track made a healthy file look damaged.** The integrity check decoded
  video and audio in one ffmpeg pass, and ffmpeg stops at the *shortest* mapped stream:
  a 30 s file with 18 s of audio reported "decoding stopped at 0:18 of 0:30 — the file
  may be cut short" and was classed `bad`. Video and audio are decoded separately now;
  video decides truncation, audio reports its own stop, and the audio/video length
  mismatch falls back to the decoded lengths when the container omits per-stream
  durations. `tests/check_files_test.py` pins the short-audio case as `warn`, not `bad`.
- **Reference repair markers never expired.** `_repairs.json` remembered "already
  repaired" and "don't retry, the replacement was the other part" with no link to the
  reference they described, so a reference that later changed stayed unrepairable for
  good. Each marker now stores a hash of the reference it was made for; markers with a
  different hash (and legacy markers with none) are dropped and the pair may be repaired
  again. Pinned by `tests/repair_marker_test.py`.
- **Two tests were asserting against the homelab, not their fixtures.** `auth_naming`
  now clears `SONARR_URL`/`SONARR_API_KEY` from the environment (the deployment exports
  them, and env beats stored settings, so the test was checking the real key), and the
  `cache_prune` fixture writes files of distinct sizes (the cache key is `size|mtime`,
  and equal sizes written in one clock tick collide on overlayfs).

### Added
- **History retention.** A scan stores ~0.5 MB of per-file results and nothing ever
  trimmed them, so the database grew with every scan (45 MB of scan/plan JSON at 66
  scans). After each scan the newest 20 scans and 20 plans of that series are kept, a
  scan still referenced by a surviving plan is never removed, finished jobs older than
  30 days are deleted (their log lines cascade), and the file is compacted when anything
  was pruned. `tests/db_retention_test.py`.
- **CI runs the tests.** `.github/workflows/tests.yml` installs ffmpeg and
  `requirements.txt` and runs the fast, deterministic suites on pull requests and on
  `main`; the docker workflow only ever built images, which is why three stale tests
  and the short-audio integrity bug went unnoticed.
- **README covers the transcript view and the sampling settings:** containment vs
  cosine, sample vs whole-file scope, "Read whole file", the per-episode match score,
  the `SAMPLE_*` / `SAMPLING_*` / `REFERENCE_*` variables and their `DECISION_*`
  aliases, and the bounded history.
- **"Read whole file" in the transcript dialog** for any sample-scope file, not only
  review rows — a full read is the like-for-like check on a sample verdict.
- **A `sample` chip on plan rows**, so a verdict from the first ten minutes is visible
  without opening the dialog.
- **`ai_check` survives a rename:** if the row's exact path is gone from the last scan
  it uses the same file name when that file is really on disk, and otherwise says the
  file was renamed or replaced instead of "isn't in the last scan".
- **The title-card vision fallback is documented where it is used.** The settings help
  says it is off by default, that OCR always runs first, that it needs a vision-capable
  model (`llm_vision_model`, or the text model if that is blank and can see images),
  and that the model only supplies title text; `llm.vision_available()`,
  `llm.read_title_card()` and `pipeline._vision_check()` carry the same contract.

## [Unreleased] — 2026-11-10

### Changed
- **The transcript view scores containment, not cosine.** "Does this reference contain the
  dialogue we heard" is a containment question: the share of the file's word pairs that
  appear in the reference. Cosine punished a 10-minute sample for being shorter than a
  full reference — on S04E12 the same reference read 36.1% (stored clip), 46.8% (real
  sample) and 88.0% (whole file) — while containment reads the same whether the
  reference is three times longer or ten. Measured over 217 files: the episode's own
  reference contains **0.70–0.94** of the file's word pairs (median 0.84), the closest
  unrelated reference **0.18** (p90 0.23). The score line names the share, the pair
  count and the reference size, colours it (≥60% green, ≥35% amber, below that red) and
  the closest-references list now ranks by containment. `textsim.bigrams()` is the one
  tokenizer, shared with the duplicate-reference guard (whose `overlap()` is the same
  measure read both ways); the evidence view's cosine path is gone — the cosine remains
  only where it answers a different question (reference-conflict detection and
  flagged-reference verification). Reference word pairs are cached per series and
  invalidated by each file's mtime and size (`reference_grams()`), so a repeat open
  costs 70–100 ms instead of ~600 ms.

### Fixed
- **A swapped reference pair can be repaired by fetching again.** The duplicate guard
  refused any fetched transcript that repeated another episode's reference — right for a
  wiki page that is really another episode's text (the Memento Mori case), but with two
  OpenSubtitles references swapped, each *correct* page equals the other reference's
  text, so both pages were refused and the swap could never be fixed by a fetch. Only
  **trusted** references veto a page now; a reference flagged with a numbering conflict
  is the thing the fetch exists to replace. Trusted/external disagreement is unaffected:
  the guard test's S04E14 page is still refused against S04E12's good transcript.
  `tests/reference_swap_test.py` had also been failing for an unrelated reason — it
  reads sidecar `.srt` files only and the deployed stack runs with
  `SIDECAR_SUBTITLES=false`, so it saw `NO_TEXT` and never reached the swap logic; it
  now sets the setting it depends on instead of inheriting the environment.
- **The transcript view compared a clipped excerpt, not the sample a scan matched.** A
  scan stored only `dialogue_text(dlg["cues"])`'s default 1,400-character head+tail clip
  as `sample_text` — 242 words of S04E12's 619-word sample window — and the evidence view
  scored that clip against the whole reference. Measured on S04E12 against the same
  reference: stored clip **36.1%**, the real 10-minute sample **46.8%**, a whole-file read
  **88.0%**. The view now reads the sample window back from the dialogue cache
  (`cached_sample()`, read-only), prefers a cached whole-file transcript above it, and
  falls back to the stored clip only when neither exists (labelled `excerpt`); new scans
  keep the whole sample (`limit=20_000`). The similarity line names both sides and their
  word counts and says that a sample is diluted by length, so 36% and 88% cannot be read
  as the same kind of number.
- **A fetched transcript that repeats another episode's reference is refused.** The
  X-Files wiki's `Memento Mori/Transcript` is the Leonard Betts transcript, and the
  fetch path would happily accept it — on an upgrade it would even *replace* the
  OpenSubtitles reference that fixed S04E14. `refresh_references` now compares each
  fetched page against the other references (`duplicate_reference`) and, on a match,
  keeps what it has, logs which episode the page really is, and marks the episode
  `fandom_tried` so the wiki is not asked again. The measure is **bigram containment**
  (share of the other reference's bigrams present in the page), not cosine: the page
  carries gallery/nav chrome that drops the cosine to 0.745 while still holding every
  bigram. Measured: bad page vs S04E12 **0.911**, next-closest different episode
  **0.232**, genuine two-parters 0.81–0.85; threshold 0.85 with a 400-bigram floor.
  Pinned by `tests/reference_duplicate_guard_test.py`.
- **S04E14's reference was S04E12's transcript.** The X-Files wiki's
  `Memento Mori/Transcript` page (revid 176572) really does contain the Leonard Betts
  transcript — it is not a scraper bug, so re-fetching from the wiki can never fix it.
  Replaced from OpenSubtitles (the upload's own file name carries "S04E14 - Memento
  Mori"): 3,261 words, Penny Northern present, Betts absent, 0.22 similarity to
  S04E12's reference. Both files then settle on dialogue alone — `S04E12 → S04E12`,
  `S04E14 → S04E14` — and the plan goes from 211 to **213 correct, 4 deferred**.
- **Plan rows say what changed and what settled them** (see Added): the scan records
  `previous` on rows whose kind/status moved, so a settled file cannot look as if it had
  always been correct.
- `tools/golden_check.py` counted **every** `kind == "ok"` row as correct, so a
  plan that marked all 211 files OK scored 97% and exited 0 — the one failure the
  gate existed to catch. An OK is now correct only when the row's own high-confidence
  segments name nothing outside its `expected` episodes; a bare or contradicting OK
  is a `wrong_ok` and fails the run. An `ok` row carrying an unsettled status is
  judged as a deferral instead (the plan leaves it alone), which is what the six
  undecidable files need. Verified against the live plan (211 correct, 6 deferred,
  exit 0), a single wrong OK (exit 1) and an all-OK plan (0%, exit 1).
- Evidence-gate promotions now create a high-confidence segment instead of only changing
  the status to `OK`. Without it, the planner treated S03E09, S04E01 and S05E10 as
  review rows despite the gate accepting them. The segment records the file-wide span,
  score and the window/word evidence that justified the promotion (`02a5c5d`).
- The decision model's `confidence` came straight from the endpoint's field of
  that name, but LM Studio's value contradicts its own probability list and
  drifts between identical replays (measured on one packet: 0.09 vs 0.20, with
  the chosen option's probability 0.31 vs 0.40) — so a file the model actually
  favoured at ~40% could be labelled `too weak 9%`. The chosen option's
  probability is now the confidence whenever the probability list covers it.
- The retired model's score badge is no longer part of the current UI; current rows show
  the evidence source and confidence only when those fields affect the decision.

### Added
- **Every episode shows its match score.** The Episodes & references table gains a
  Match column: the score of the segment that points at that episode, its confidence
  (`high` green, anything else amber), `sample` when it came from a sample window, and
  a tooltip with the margin, status and file behind it. Episodes with no file show a
  dash. The score comes from the latest plan — the verdict on screen, including
  promoted evidence, title cards and overrides — and falls back to the last scan's own
  segments for a series with no plan. Clicking a score opens that file's dialogue
  beside that episode's reference, so a number can be checked by reading. The
  transcript dialog's episode picker and reference line carry the same score.
  Pinned by `tests/episode_scores_test.py`.
- **Read the transcript and the reference, side by side, from a plan row.** Every row
  whose file was read gets a **Compare…** button: it opens the dialogue the scan
  actually judged (the sample it matched, or a whole-file transcript when one is
  cached — it never starts a transcription) beside one episode's reference text, with
  a picker for any episode that has a reference. Under the reference: the whole-text
  similarity, the words both texts use (names and places settle a match faster than a
  score does), and the six closest references as one-click buttons — so a doubtful row
  can be settled by reading instead of guessing. The **Episodes & references** table
  gets a **View** button per episode for the reference on its own. Served by
  `GET /api/series/<id>/evidence`; pinned by `tests/evidence_view_test.py`.
- **Plan rows say what settled them and what changed.** A scan that settles a row used to
  leave no trace: an `ok` row looked identical whether it had always been right or a
  full-file match had just decided it. Each row now carries `decided_by` and
  `decided_confidence` (`dialogue`, `AI`, `title card`, `release name`, `you`), the scan
  records the previous verdict on rows whose kind or status changed (`previous`, a
  `changed` chip, and a `Changed: …` line in the job log), and the kind badge reads
  `correct` instead of `ok`. A row the AI settled shows `AI 95%` next to it.
- **Audio longer than the upload cap is transcribed in parts and joined.** The remote
  ASR refuses any single request over `whisper_max_upload_seconds`, so the 87-minute
  joined two-parter (S09E19-20) was refused before encoding on every scan and stayed an
  `ERROR` row whose audio was never read. `transcribe()` now splits such a span into
  equal consecutive parts, transcribes each with its file-relative offset, and returns
  the cues joined in order; a span that exactly fits still goes up as one request.
  Measured on the real file: **2 uploads of 2,606 s, 326 cues, 74 s**, first cue at
  440 s and last at 5,137 s of 5,211 s.
- **Evidence gate: a weak absolute score no longer means "no idea"**
  (`evidence_gate`, default on; `gate_min_window_share` 0.30, `gate_min_windows` 4,
  `gate_min_words` 60). `min_score` is calibrated on whole transcripts, so a
  6.6-minute sample of the right episode can sit under it while most 90-second
  windows still vote for that episode: on the X-Files library 7 of the 11
  unsettled files had the correct episode at top-1 and were deferred anyway.
  A deferral is now accepted as `OK` only when the whole transcript's best
  episode *is* the file's single episode, at least 30% of the usable windows
  rank it first, at least four windows carry real dialogue and the file holds at
  least 60 words of it, no surviving segment names another episode, and the
  winning reference has no near-duplicate twin. Every other case keeps its
  deferral. Measured on the 217-file golden corpus: 206 → 209 correct decisions,
  false assertions 1 → 0.
- **Near-identical references can no longer produce a confident match**
  (`reference_conflict_similarity` 0.70). References are compared through the
  shared document view (`app/textsim.py`), not the matcher's phrase vectorizer:
  when the runner-up's reference is nearly the same text — a wiki transcript
  filed under two numbers (S04E12/S04E14 at 0.998), or both parts of a two-parter
  (S09E01/S09E02 at 0.840) — the segment is marked `low` with that reason stated,
  because a match on one of them cannot prove which was read.
- `tests/matcher_evidence_test.py` drives both behaviours through the real
  `match_file` → `classify` path: acceptance on broad thin evidence, refusal by
  each floor, the kill switch, the contradiction check, and the duplicate
  reference.
- **Automatic full re-read after a weak sample** (`decision_full_escalate`,
  default on). Files still `LOW_CONFIDENCE` / `NO_MATCH` after the sample
  windows and the decision model's first look are no longer parked for a human
  to press *Full-file match* on: the scan reads the whole file once (cached like
  any full read), re-matches every line, and asks the decision model again on
  the complete transcript. Whatever the full read still cannot settle goes to
  the AI fallback. Files whose reference is a near-duplicate of another
  episode's are skipped — no transcript length settles that pair — and a full
  read that turns up foreign-language dialogue flags the file instead.
  New `tests/full_escalation_test.py` drives the pass end to end.
- **Decision-model score on every plan row** (`decision_score_every_file`,
  default on). The decision model is now asked about every file with dialogue,
  not only the ones the matcher left unsettled, so each GUI row can show its
  pick and confidence — including `OK` rows, where the answer is an annotation
  that never changes the file's status.
- `adjudication.adjudicate()` gained `text=` (ask on a caller-supplied
  transcript instead of the file's own excerpt) and `quiet=` (no per-file log
  line, for the annotation-only scoring pass).

### Removed
- **The auxiliary decision model is out of the scan.** Measured against the 9B judge
  the app already runs on the same LM Studio server: 8–9 of 18 files correct
  versus 14, **zero unique correct answers** across the 217-file library (its one
  win, S09E01, the 9B already calls at 1.0), 126 disagreements with answers the
  matcher had right, and a confidence that does not separate right from wrong.
  Deleted: `app/decision.py`, `app/adjudication.py`, the decision pass, the plan's
  result field and the GUI badge, and nine `decision_*` settings with their
  `DECISION_*` env vars. Kept: the sample fast path (`decision_fast_path`,
  `decision_sample_*`, `decision_mismatch_windows`), the full re-read
  (`decision_full_escalate`), and `decision_conflict_similarity` for the reference
  check — the `decision_` prefix there is historical.
- `evidence.py` is now only the reference-conflict map (`ReferenceConflicts`,
  formerly `Lexicon`): the per-episode weights, descriptors, reference lines and
  packet selection existed for the decision model alone.
- `dialogue_text()` moved to `media_text` — the scan still stores a row's
  `sample_text` with it.

### Changed
- `Matcher.match_file()` returns an `evidence` block (`windows`, `words`,
  `rank_share`, `top1`, `top1_score`, `conflicted`, `twin`) — the window votes the
  segment gates used to discard. `classify()` takes it as an optional fourth
  argument, and every re-classification path passes the stored block, so a
  reloaded plan reaches the same status as a fresh scan. Scan entries and plan
  rows carry it; `PLAN_VERSION` 8 → 9 so stored draft plans rebuild.
- **The decision packet now carries the sample, not a handful of lines.** Two
  measured defects: `select_evidence()` kept at most four sentences and filled
  267 of the 1,403 characters available, and candidates were described by
  95-character truncated TVDB synopses while the file's text is dialogue. The
  selector now backfills to its budget (distinctive lines first, then the rest of
  the sample), candidates are described by their own reference lines with the
  synopsis as fallback (`Lexicon.reference_lines`), and the budget default rose
  800 → 1100. On the 18-file sample this moved the auxiliary model from 6–7 correct to 8–9 with
  refusals 8–9 → 6–7.
- **The budget is a token limit in disguise.** The deployed decision server
  rejects any input over its *physical batch* (512 tokens — `input (539 tokens)
  is too large to process`), so ~1100 characters of dialogue plus four candidate
  descriptions is the ceiling; 1,403 characters was measured at 11–15/18 while a
  larger batch was in effect. Raising `decision_max_input_chars` without raising
  the server's batch turns every call into a 500 and loses the annotation.
- `Lexicon` descriptors are built lazily now: with reference lines as the primary
  description, precomputing all 225 synopsis descriptors per scan was dead work.
- `select_evidence()` returns the sample instead of `""` when nothing in it is
  distinctive; the old empty string only existed to fall back to the raw sample,
  which the caller now receives directly (short line deleted).
- Every plan row once carried a model-result field (`{code, confidence, model}`) when
  the auxiliary model answered; that field and badge were retired with the feature.
  `PLAN_VERSION` was bumped so stored draft plans rebuilt from their scans.
- Scan logs gained the `Full re-read:` and `Decision model: scored …` lines;
  escalated rows say so in their note (`Full re-read after a weak sample — …`).
- Both new settings ship GUI-editable and are deliberately **not** in
  `stack.env` (env-provided keys lock the selector).

## [b96b211] — deployed 2026-11-09/10

### Changed
- Remote transcripts overlap instead of queueing behind the model lock
  (`b96b211`): 8 cold files 148 s → 72 s (2.06×); warm scans ~28 s.
- Deployment config: `WHISPER_REMOTE_MODEL` pinned to
  `parakeet-tdt-0.6b-v3.oss-align.q8_0` after the chip-pc `:8090` ASR switched
  its default from the 30B `salm` model (parakeet measured 164× realtime vs
  24.7× on the same clip; `salm` kept as rollback on the ASR host). The
  advertised ASR id follows the GGUF filename, so it changed with the model —
  consumers must re-read `GET /v1/models` after any model swap.
- Full-file matching stays a per-file operation on purpose, and inside an
  overlapping story pair (X-Files `S09E01/S09E02` at 0.84) the text winner
  flips with the transcript source — only the review row plus AI confirmation
  is a trustworthy signal there; the score alone is not.

## [earlier scan work] — 2026-11-07…09

- Fast path: 10-minute first sample, adaptive non-adjacent window expansion
  (up to 5 windows), multi-window voting before any rename is proposed.
- One language setting for dialogue, subtitles and metadata; foreign-language
  tracks and audio are detected, flagged and never matched blindly.
- Evidence selection for the decision model, reference-conflict quarantine,
  story-pair explanation, title-card OCR passes, elimination, joins, and the
  X-Files golden set (`tools/golden_check.py`) as the scanner regression gate.
