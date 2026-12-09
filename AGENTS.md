# episodeID — rules for AI agents and humans

FastAPI episode-matching app (`app/`), vanilla-JS UI (`app/static/app.js`), plain-script
tests (`tests/`, not pytest), Docker deploy via a Portainer stack.

## Hard rules
- The deterministic TF-IDF matcher in `app/matcher.py` is the SOLE source of scan status.
  The chat model may annotate but never decides.
- Any change to `build_plan` output, stored row fields, or generated detector/reason text
  MUST bump `PLAN_VERSION` (`app/planner.py:358`, currently 30). `/api/series/<id>/plan`
  serves stored rows verbatim until `pv` differs from `PLAN_VERSION` (check at
  `app/main.py:1040-1041`).
- Every new text-comparison boundary goes through `app/textsim.py` (norm/bigrams/
  containment/overlap). Never a private tokenizer or cosine where containment is meant.
- Evidence-gate checks stay aligned across `app/matcher.py`, persisted scan evidence, and
  tests. A gate acceptance must have a materialized high-confidence segment
  (`matcher.promote()`).
- UI-only changes must not touch matching logic, scan status, or planner verdicts.
- Register every new deterministic test suite in `.github/workflows/tests.yml`.
- Before deleting any function or symbol, grep it across `app/`, `app/static/`, `tests/`,
  `tools/`.

## Running tests
- Suites are plain scripts run from the repo root. Use a unique `EPID_TEST_DIR` per suite
  and redirect child stdin from `/dev/null`.
- Planner/matcher suites:
  `EPID_TEST_DIR=$(mktemp -d) uv run --quiet --with scikit-learn --with httpx python tests/<name>_test.py`
- Suites that import the FastAPI app:
  `EPID_TEST_DIR=$(mktemp -d) uv run --quiet --with-requirements requirements.txt python tests/<name>_test.py`
- Clear `SONARR_URL` / `SONARR_API_KEY` when the suite sets its own Sonarr settings; set
  `SIDECAR_SUBTITLES=true` when the suite's dialogue comes from sidecar `.srt` files.
- EXCLUDE titlecard tests unless explicitly asked (slow, CPU-hungry).
- Full gate: the golden gate run on a fresh plan (see `tools/` for the gate script name).

## UI verification
- Deployed app: port **8687** on the media host (not this box). Build currency: the served
  `/static/app.js` must match HEAD — hard reload with cache disabled.
- Known pitfalls (all previously fixed; do not regress):
  - Sticky headers are flex rows rendered OUTSIDE the `<table>`; `position: sticky` on
    `th`/`thead` never anchors in Chromium.
  - Below 900px, plan rows collapse to labeled decision cards and the page stays fixed.
  - At narrow widths click row checkboxes via JS `cb.click()` and confirm the SERVER-side
    `selected` flag, not just the DOM.
  - Compare dialog's two text panes stay level (`align-items: stretch`, `pre { flex: 1 }`)
    with stats below the grid.
- UI labels are telegraphic: number + one-word label, no explanatory sentences.

## Deploy
- Portainer **stack 190**; compose at
  `/home/hermes/workspace/stacks/episodeid/docker-compose.yml` (image line 5).
- Run `stacks/episodeid/deploy.py` LOCALLY from the Hermes host's stacks checkout
  (`/home/hermes/workspace/stacks/`), never over ssh to the remote. Set old = currently
  deployed image, new = built tag.
- Build chain — capture the sha in the SAME shell chain, never hand-typed:
  `sha=$(git rev-parse --short HEAD) && docker build --build-arg GIT_SHA=$sha `
  `--build-arg BUILD_DATE=$(date -u +%FT%TZ) -t ghcr.io/ctznsniiips/episodeid:<tag> .`
- `EPID_IMAGE` must be the FULL image reference, never a bare tag.
- Post-deploy verification (paste real output for each): `/api/status` `build.commit`
  equals the source sha; active container image + health; for planner-policy or row-text
  changes, sampled `/api/series/<id>/plan` items' `pv` equals `PLAN_VERSION`; the compose
  image line names the new tag (patch it if the deploy output describes a transition not
  present there).
- Pull bomb: for host-local rebuilds, never move to a tag that was never pushed to GHCR —
  the app stays down. Build onto the tag the stack already references.
- A successful API call is not proof of deployment.

## Reference store (scout domain)
- Duplicate guard rejects refs at overlap ≥ 0.85 with both sides ≥ 400 bigrams; near-twin
  pairs are one text filed under two codes. OpenSubtitles vs TVDB numbering disputes must
  be flagged and never veto a replacement. Never bulk-scrape; never write the store by hand.
