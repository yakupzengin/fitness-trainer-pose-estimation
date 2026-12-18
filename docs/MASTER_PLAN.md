# Master implementation plan — approval contract

Status: **approved — Phase 2 implementation authorized** (2026-12-19). Baseline `4c1fa7f717bc5e0acf242274ad888a41e4c882d5` on local `develop`. Live status: [PROGRESS.md](PROGRESS.md). [Audit](PROJECT_AUDIT.md) is evidence, [architecture](ARCHITECTURE.md) defines design/ADRs and product details, [progress](PROGRESS.md) is the resume point. This file controls scope and acceptance. Commands below describe the **planned** toolchain, not commands that already work at baseline.

## What approval delivers

**Release goal:** a trustworthy local-first workout and clip-review app, packaged for a repeatable demonstration and trusted self-host preparation. The initial workflow is one exercise per workout, with real sets, rest, repeatable counts, meaningful holds and saved outcomes; no login is needed on loopback. P0/P1/P2 and the listed differentiators (P3) are included; not every idea in the architecture backlog is in scope.

- **P0 — Trust and correctness:** replace the unusable legacy pose path and unsafe configuration evaluation; separate owners and clocks; count only validated cycles, handle holds/dropouts/EOF; remove fake scores, progress and records; enforce media ownership, numerical limits and real cancellation; save actual results once.
- **P1 — Foundation:** verified toolchain, modular package, typed config and API, migration-backed guest profile/history/jobs, benchmark and test fixtures, CI and security/privacy/retention. Migrate **all 18** existing exercise IDs to v2, each with a documented view, acceptance fixtures and supported mode. Keep six featured (`squat`, `push_up`, `hammer_curl`, `bicep_curl`, `plank`, `wall_sit`); the other twelve are discoverable, not silently deleted. All are presented as rule-based, never as clinically or empirically validated without evidence.
- **P2 — Product:** coherent EN/TR Home/guest setup, Library with search/filter/favorites, Train (browser camera, setup/readiness, countdown, pause, recovery, rest, goal, optional local cue, safe finish), Analyze (upload/job status/cancel, original vs annotated playback, timeline markers, report/export and retained-input re-analysis), Result, Progress/history and Settings (goals, theme, locale, audio, applied units, calibration and privacy). Responsive, reduced-motion and accessible experience. No dead controls, artificial activity or pretend saved data.
- **Selected P3 — Differentiation:** camera readiness and optional bounded personal calibration, explainable per-rep/hold outcomes, synchronized video comparison with markers, development-only event/feature replay. Recovery, latency and honest confidence are more valuable than adding another dashboard.
- **Release boundary:** local Windows + Linux CI/installation target, trusted single-host HTTPS preparation, one supported Chromium desktop camera path as required real-runtime smoke (can use deterministic webcam input). Desktop/browser and mobile UI behavior tested with stubs; physical iOS/Android inference/camera support only claimed where verified. No silent raw live-frame fallback. Video default support is a tested aligned MP4 output and a documented input capability list, not all codecs/containers by extension.
- **Proposed out of scope (P3/P4):** multi-exercise routine builder, auto-recognition/switching, learned form/fatigue, ghost coach/reference clips, voice commands, achievement/social features, cloud accounts/SSO, public multi-tenant deployment, PWA/native mobile and offline web inference, precise frame editor, generalized visual exercise authoring, PostgreSQL/Redis/Celery, paid API and claims based on unapproved datasets. The old fake badge/favorite/chart states and server camera stream are intentionally replaced; favorites are explicit library preferences. Concept or research docs are not implementation promises.

No pushes, remote settings, PR creation, deployments or merges into `master/main` without separate authorization. After approval, execute all in-scope tasks continuously and commit logically on `develop`, in English, with Conventional Commits; do not request new approval for routine work or milestone transitions. If a gate needs unavailable hardware/credentials, complete independent work and record the precise blocked evidence; material scope/expense or irreversible actions require the user. Do not waive gates to produce a success report.

## Milestones, dependencies and effort

Relative effort: `S=1`, `M=2`, `L=3`, `XL=5` comparison points. Total **69 points**, not days or a calendar promise. Milestone effort includes tests and local commits, but excludes external access/authorization delays. The critical chain is `M0-01 → M0-02 → E-01 → E-02 → E-03/E-04 → A-02 → V-02 → U-02 → O-02 → O-03`; the parallel media release dependency `M0-02 → V-01 → M-01 → M-02 → U-04 → O-02` must also close. `A-01`, persistence and the UI shell can advance when their prerequisites are available. Each milestone below has a gate; passing a code review alone does not close it.

| Milestone | Work packages; relative effort | Exit evidence and release boundary |
|---|---|---|
| 0 · Reproducible guardrails | M0-01, M0-02 · 5 | Red/green fixtures reproduce failures; locked environment and bounded Tasks web/native + PTS prototype proofs; model provenance decision and verified toolchain. Internal engineering checkpoint only. |
| 1 · Domain and vision | E-01–04, V-01 · 19 | 18 valid v2 definitions with per-exercise tests; deterministic events, geometry/absence and null-quality gates. No customer-facing claim yet. |
| 2 · Local workout vertical slice | A-01–03, V-02 · 14 | Browser/device setup through completed/paused/ended sessions, measured history, per-owner isolation and migration/persistence verified. Internal alpha can exercise live flow after controls/shell land. |
| 3 · Media vertical slice | M-01–02 · 10 | Timestamp-aligned report and private playable media, job cancellation, bounded limits, failure/restart cleanup; no public upload. |
| 4 · Complete product | U-01–04 · 12 | All approved screens and live/Analyze/results flows with accessible controls, real data, themes, EN/TR, mobile and verified errors. Demo candidate. |
| 5 · Release evidence | O-01–03 · 9 | Reproducible build/setup, privacy and ops gates, benchmarks, visual/browser and clean-worktree checks, docs match code. Local demo/self-host-ready only to the extent gates are evidenced. |

## Command and evidence contract

Validation IDs below are used by tasks. Final commands are to be provided with the repository; they are cross-platform (`uv run`/`npm --prefix`, no required Unix activation on Windows). Use Python 3.11 and 3.12 and supported patched Node 22.x (at least 22.12) initially; claim additional runtimes only after native wheel/browser tests.

| Command ID | Planned command / output |
|---|---|
| C1 | `uv lock --check`; `uv sync --locked --group dev`; `uv run --locked ruff check .`; `uv run --locked ruff format --check .`; `uv run --locked mypy src/kinetiq`; `uv build` |
| C2 | `uv run --locked pytest tests/unit tests/exercise --cov=kinetiq --cov-branch --cov-report=term-missing`; `uv run --locked coach validate-exercises --strict`; `uv run --locked coach replay --fixture tests/fixtures/landmarks` |
| C3 | `uv run --locked pytest tests/integration`; `uv run --locked alembic upgrade head` on a disposable DB, schema-head/rollback/restore smoke; `uv run --locked coach serve` and `uv run --locked coach worker` against disposable instance; HTTP smoke health/ready/OpenAPI |
| C4 | `npm --prefix frontend ci`; `npm --prefix frontend run lint`; `npm --prefix frontend run typecheck`; `npm --prefix frontend run test:unit`; `npm --prefix frontend run build` |
| C5 | `npm --prefix frontend run e2e` (Playwright/Axe, fixture backend and local deterministic camera), supported-browser smoke and visual snapshots on a fixed runner. Capture synthetic screenshots only with no private capture in CI. |
| C6 | `uv run --locked coach benchmark --scenario baseline --json`; `uv run --locked pytest -m stability`; `npm --prefix frontend run perf`; preserve normalized machine, versions, fixture hashes and p50/p95/resource results for comparison. |
| C7 | `actionlint`; Python dependency audit on the locked export, `npm --prefix frontend audit` against lock, software/asset license inventory; `docker build -t kinetiq:local .` and local `docker run --rm` smoke with a disposable volume/worker profile when runtime is available. |
| C8 | `git status --short --branch`; `git diff --check`; `git diff --stat <baseline>...HEAD`; review committed diff, unit/e2e reports, schema and docs; inspect ignored/generated/private artifacts by path, without discarding existing user work. |

Test isolation: engine fixtures require only numeric samples; no `sleep`, devices, web server, model or DB. Use parametrized pytest + Hypothesis, fake time/vision and per-exercise golden events. Integration uses temporary SQLite migrations, deterministic landmark samples, stub inferencer and generated short H.264/AAC/VFR/rotation/corruption media, child fault injection and client isolation. Browser uses Vitest (state/locale API functions), Playwright (functionality/visual + fake media injection), keyboard/manual screen-reader verification and Axe. Separate expensive real-model, camera, longevity and annotated validation from ordinary PRs. Target ≥80% combined Python line/branch coverage and ≥90% branch coverage on cycle/hold/time and rule validation modules, with explicit denominator and no exclusions of reachable failure branches simply to hit targets. Zero accepted critical workflow regressions even where coverage is numerically high.

## Tasks (all `NOT_STARTED` at the approval gate)

Each task states files or modules, steps, dependency, relative effort/risk and evidence. Keep `PROGRESS.md` current through `IN_PROGRESS` → `IMPLEMENTED` → `VERIFIED` only after the referenced gate.

### Milestone 0 — Guardrails

**M0-01 · Characterize the baseline and create regression seams** — P0 · M · medium · deps: approval.

Objective: protect real behaviors while making confirmed failures explicit (F03–12, F21). Add `tests/fixtures`, `tests/unit`, `tests/exercise`, `tests/integration` and a temporary legacy adapter boundary where needed. Convert the print-only runner into pytest assertions (exit nonzero on failure), capture observable red cases from the audit, distinguish expected broken legacy behavior from target regressions, and record a non-circular golden trace format. Add no-person, invalid transition, phase dropout, broken hold and session overlap cases using fake sources. **Verify:** C2/C3; a deliberately failing assertion fails CI locally, all 18 fixtures have named cases, no model/camera needed and no skipped/xfail defect persists past its fix milestone. AC-01/02.

**M0-02 · Prove runtime and delivery prerequisites** — P0 · L · high · deps: M0-01.

Objective: make compatibility verifiable (F01, F21–22). Establish `pyproject.toml`, uv lock, Node lock/toolchain, `src/kinetiq`, test/format/typing commands; validate install on clean Windows and Linux Python 3.11/3.12. Spike same hashed Tasks model on native + browser worker (test CPU/Lite and classic/module worker packaging as needed), verified model/codec distribution/license, and PyAV PTS+H.264/AAC availability; choose demonstrated versions, one `cv2` provider if still needed. Add capability probes, run shell startup, model load/release, VFR and deterministic browser worker smoke on local synthetic inputs. **Verify:** C1, C3–5; both runtime adapters open the verified model, timestamp probes pass and installation instructions work without the existing venv. If no approved model distribution is possible, use a legal setup-time fetch or flag blocker, not legacy fallback. AC-01/08/16.

### Milestone 1 — Domain and vision

**E-01 · Compile a strict v2 exercise catalog** — P0 · L · high · deps: M0-02.

Objective: remove ambiguous YAML/eval execution (F09/F20). Add `src/kinetiq/catalog/` versioned models, typed predicate interpreter, landmark/feature registry, and immutable registry startup with cached info. Validate types, units, unknown/duplicate keys/IDs, thresholds, graph reachability/references, side policy, witnesses, impossible predicates, hold/rep/scoring and locale/visualization refs. Add complete example configs and semantic-key diagnostics. **Verify:** C1/C2 plus strict CLI rejects malformed configs with file/key errors, reference configs load and the new runtime uses neither eval nor path-based selection. E-03 proves the complete catalog. AC-02/03.

**E-02 · Implement deterministic movement and hold policy** — P0 · XL · high · deps: E-01.

Objective: correct timing and cycle ownership (F04–08). Add `domain/samples`, `domain/tracking`, movement graph, side coordinator, hold accumulator and replay/finalize events. Implement `start→excursion→return`, direction, dwell, hysteresis, min/max durations and ROM, rejection/partial taxonomy, resampling/gap handling and stream reset, independent and alternating outcomes. Test stationary/boundary/fast/slow, wrong starting/terminal state, invalid sample/timestamp/order, pause, switching, EOF, time replay and disposal. **Verify:** C2, identical canonical event streams for identical timestamped samples under different processing speeds; no premature/phantom count, bounded hold credit, proper proof for eligible transitions. AC-03/04.

**E-03 · Migrate and prove all 18 exercise definitions** — P0 · XL · high · deps: E-02, V-01.

Objective: fix each exercise, not just load the files (F04–08/F11). Replace legacy `exercises/definitions` under `catalog/definitions`, review required joints/view, sides/tempo and ranges against the audit matrix; migrate Squat/Push Up and hold/bilateral cases first, then all remaining. Encode progression and supported variants, review and document measurements that cannot be observed. Add per-exercise start/full/partial, interrupted, threshold/cadence/dropout and valid/invalid fixtures; add asymmetric/alternating, hold completion and sparse returns where relevant. **Verify:** C2 strict 18/18 with replay, measured geometry checks and no remaining IDs accidentally assigned to the wrong mode. Catalog retains all IDs. AC-02–04.

**E-04 · Explain quality and deliver structured feedback** — P1 · L · medium · deps: E-02, E-03.

Objective: replace placeholder grades and lost feedback (F10–11). Add `domain/assessment`, phase-gated metrics, persistent/cooldown feedback resolver and score aggregation by rep/hold/set/session. Include observation coverage, unsupported view and evidence reasoning; localize via UI contract. Test insufficient data, detection loss, valid low score, score bounds, mixed-version query and cooldown/time, hold and bilateral behavior, finalization preserves evidence. **Verify:** C2/C3 score nullable, not a medical assessment, stable ranked feedback arrives in both API and job reports. AC-05.

**V-01 · Build model-neutral geometry and native pose adapters** — P0 · L · high · deps: M0-02, E-01 sample/feature schema.

Objective: stop mixing measurements and treating untrusted geometry as evidence (F01/F08/F11). Add `vision/` and pure feature functions in `domain/`, Tasks versioned adapter, landmark confidence and image metadata, aspect and anatomical transforms, finite/degenerate checks, per-feature/side timestamped filter and reset. Benchmark raw/EMA/One Euro on seeded noise/ramp/dropouts, record thresholds and lag chosen for reviewed cadences. Unit-check analytical angles, visibility boundary, mirror/rotation/aspect invariants, handedness and NaN/∞; smoke actual model on synthetic media separately. **Verify:** C2/C6 numerical invariants and explicit absence, timestamped feature values reproducible. AC-03/06/08.

### Milestone 2 — Isolated workouts and persistence

**A-01 · App factory, v1 API and owner boundary** — P0 · L · high · deps: M0-02.

Objective: remove global trust and inconsistent HTTP contracts (F02/F09/F13/F17). Add `web/`, `application` DTOs and OpenAPI, typed limits/errors, guest credential lifecycle, CSRF/origin/header policy, request IDs and server-authorized query boundaries. Preflight inputs before allocating session/job resources. Test two cookie jars, missing/invalid types, unknown IDs, idempotency/replayed action, body/path/size validation and sanitized errors. **Verify:** C1/C3; no cross-guest read/write, correct 4xx/202/409 behavior and safe API examples. AC-07/12.

**A-02 · Workout state, set/rest and transactional result** — P0 · L · high · deps: A-01, E-02, E-04, A-03 schema portion.

Objective: preserve actual activity across stop/goal without resource leaks (F02/F03/F07/F12). Add `application/workouts`, isolated session registry with deadline/serialization per owner, command/epoch and event boundaries, rest and active time, shutdown and database finalization. Use graceful interruption and discrete sample/finish arbitration. Test duplicate start/stop, exit/pause during rep or hold, last-frame/stop race, corrupted/out-of-order frame and expiry, goal auto/manual summary once. **Verify:** C2/C3; actual valid/invalid/partial counts and durations survive reload/finalization, later samples cannot change terminal states. AC-04/07/09.

**A-03 · Schema, preferences, history and analytics read models** — P1 · L · high · deps: A-01; schema first, query integration with A-02.

Objective: make profile/history real (F12/F18). Add SQLAlchemy mappings/repositories, Alembic migrations, constraints and read APIs for trends/streaks/goals. Implement optional legacy same-origin preferences import with idempotent and invalid-input handling, export/delete scoped by owner, accurate timezone/units, validated favorites and privacy defaults. Test fresh and upgrade DB, reopen/process restart, duplicates/transaction rollback, actual vs planned data, timezone boundaries, owner deletion isolation. **Verify:** C3/C5 migration/backup smoke and persisted, version-aware aggregates; truthful empty states. AC-09/12/14.

**V-02 · Browser camera, worker and readiness** — P1/P3 · XL · high · deps: V-01, A-02, M0-02 proof.

Objective: use the exercising person's camera without transmitting live images (F02/F03/F20). Add `frontend/src/camera` and worker, getUserMedia permission and device/constraint UX, one-in-flight/latest-frame transport, no data URLs/raw frame POST, preview/landmark sync, typed pause/reconnect/release and optional versioned calibration/readiness. Handle permissions, missing/ended tracks, camera switch, worker init failure, resize/mirror and no meaningful confidence; include positive synthetic `MediaStream` plus real Tasks worker smoke. **Verify:** C4/C5/C6; network contains only model/landmark/data requests for Train, frame queues bounded, teardown closes tracks/worker and no frames processed after finish. AC-06/07/08.

### Milestone 3 — Reliable analysis

**M-01 · Decode, infer, align and encode media** — P0 · XL · high · deps: V-01, E-04, M0-02.

Objective: produce a faithful annotated clip and deterministic report (F01/F07/F14/F16). Add `infrastructure/media`, bounded input probe/decode and PTS fallback policy, rotation/metadata and VFR, model sampling validated against domain cadence, single summary/EOF semantics, browser-safe encoded MP4, verified audio sync/availability and privacy-cleaned output. Generate test clips with known PTS, variable cadence, rotation, audio and truncated streams; compare timestamped replays at different processing speeds. **Verify:** C2/C3/C6; decode+display+audio align within a source frame or documented codec priming, hold EOF results honestly, corrupt/unsupported media fails cleanly and reports correct unit/duration. AC-04/10.

**M-02 · Durable bounded jobs and private artifacts** — P0 · XL · high · deps: M-01, A-01, A-03.

Objective: eliminate resource leaks, fake cancel and unauthorized artifacts (F02/F13–16). Add `application/jobs`, `infrastructure/worker`/storage and DB lifecycle/lease, request/owner/disk/native limits, real upload and cancel, bounded progress polling, timeouts, atomic publication/recovery, owner-protected range/export, persisted report and TTL cleanup. Test queue saturation, malformed/oversize input, unknown ID, missing artifact, restart/lease, cancel at each stage, idempotency, lack of processed video/audio and Windows file/process cleanup. **Verify:** C3/C5/C6; no cross-owner access, cancelled jobs stop decoding/inference/encoding, private originals/artifacts removed on expiry/cancel policy and retry leaves consistent terminal state. AC-10–12.

### Milestone 4 — Interface and product

**U-01 · App shell, visual system, motion and localization** — P1 · L · medium · deps: M0-02, A-01.

Objective: cohesive, accessible UI without external assets (F17/F19). Add `frontend/src/shell`, local tokens, common controls, locale catalogs, route/deep-link mapping, theme/dark/light and purposeful motion. Use safe text APIs, keyboard/focus/dialog semantics, reduced-motion opt-out behavior and local icons/fonts with licenses. Configure Vitest, Playwright and browser baselines. **Verify:** C4/C5; EN/TR, keyboard/screen-reader representative paths, no CDN dependency, initial bundle and focus budgets. AC-13/15.

**U-02 · Onboarding, catalog and live training journey** — P2 · L · high · deps: U-01, V-02, A-02, E-03.

Objective: make live training legible and usable at distance (F03/F06/F07/F19). Add Home/Library/Train with filters/favorites/instructions, optional calibration, fullscreen/overlay/device settings, start countdown, rest and leave protection, rep/set/hold/feedback and result handoff. Only expose controls that work. Test full synthetic journey, denial, pose loss, wrong exercise, pause/restart, TR line lengths and narrow landscape. **Verify:** C4–6; completed session is saved once, valid exercise modes/units and null score render correctly, browser has no unexplained console errors. AC-08/09/13/15.

**U-03 · Results, progress and settings** — P2 · L · medium · deps: U-01, A-02/A-03.

Objective: productize results without fabricated statistics (F10/F12/F18/F19). Add Result/Progress/Settings screens and reusable chart/text equivalents, filters, settings/goal persistence, legacy import, privacy controls, a true first-user state, export and deletion confirmation. Test compare-by-version, no-data/unavailable, length/TR/units, deletion restricted to correct profile, charts reflect the recorded session after reload. **Verify:** C3–5; every number has a real persisted source and accessible meaning, no fake achievements or dead settings. AC-09/12–15.

**U-04 · Analysis upload, cancel and review journey** — P2/P3 · L · medium · deps: U-01, M-02.

Objective: explain processing and support credible visual review (F13/F15–17/F19–20). Add accessible browse/drop and upload/progress/retry, cancellable durable job, refresh recovery, synchronized original/annotated playback toggle and compare, timeline markers and rep details, report/download/re-analysis/retention states. Browser tests: valid/corrupt, canceled, unavailable/expired; compare seek, content type, reduced motion, narrow screen, no autoplay rejection or disabled frame-route requests. **Verify:** C4–6; playback marker/report aligns to the result, Stop cancels server work and no meaningless default result appears. AC-10–11/13/15.

### Milestone 5 — Quality, operations and handoff

**O-01 · Operational and privacy hardening** — P0/P1 · L · high · deps: A-01, M-02, V-02.

Objective: make the local/self-host boundary credible (F02/F14/F17/F21). Add structured logs/health/readiness, config/env docs, production WSGI server, non-root Docker image, volume/path ownership, migrations and worker graceful-stop, backup/restore, runtime limits and privacy/export/deletion docs. Verify no public static media, safe error surface, same-origin cookies/CSRF/origin and minimal data; no external telemetry, public bind or remote settings. **Verify:** C3/C7; security/permission and restart/shutdown smoke (Linux container if available), owner controls and no private data in logs/build contexts. AC-07/11/12/16.

**O-02 · Measure quality and publish replay diagnostics** — P1/P3 · L · high · deps: E-04, V-02, M-02, U-02–04.

Objective: replace guesses with event and performance evidence (F20/F21/F23). Add `benchmarks/`, dev-only replay inspector and a privacy-preserving real-world evaluation/annotation protocol. Benchmark startup/cadence/compute/browser and media throughput against documented budget; run 30-minute lifecycle and repeated jobs/resources, comparative filtering and stability cases. Set toy/real evidence tags, no inferred accuracy. **Verify:** C2/C5/C6, p50/p95 methods/settings, budgets and leaks checked; actual camera/representative labeled media or specific documented external blocker, never simulated claims. AC-06/15–17.

**O-03 · CI, documentation, cleanup and release candidate** — P1 · L · medium · deps: all prior tasks; basic CI starts in M0.

Objective: reproducible review and accurate presentation (F21/F22). Add `.github/workflows`, Dependabot, required-check recommendations, pinned/minimal-permission CI with Windows/Linux Python matrix, frontend and smoke, local build and release artifacts/SBOM where useful. Add English README/CONTRIBUTING/CHANGELOG/SECURITY, OpenAPI, exercise/vision/score guides, troubleshooting, safe screenshots, licensing and release runbook. Retire old triggers/assets only after grep/reference and parity checks. Review progress against every AC, local commits, working tree and baseline comparisons. **Verify:** C1–8 on available runtimes, workflow YAML/action lint, build/rollback instructions and honest limitations; remote checks not claimed without authorized execution evidence. AC-01/14/16–18.

## CI/CD and developer experience

- CI triggers on pull requests and pushes to `develop` and the verified default `master` (`main` only after any real default-branch change). Paths filters must not skip tests for definition/config/lock changes. Split lint/type/config, Windows/Linux CPython matrix with deterministic and native synthetic integration, frontend build/unit, Chromium E2E/Axe, and container build. Cache by lock and platform; pin actions to verified SHAs, set timeouts/concurrency cancellation and `contents: read` unless a specific job needs more. Never issue secrets to fork PR workflows. Use dependency audit/review, secret scanning recommendations and optional CodeQL/license/image/SBOM checks where available; separate scheduled harder model/performance jobs from PR checks.
- Build validation and release artifacts are not deployment. Define manual release/tag/version/changelog, reproducible wheel/frontend and optional reproducible container build with retention. Recommend branch protections requiring checks and review, no remote changes. Staging/production TLS, access, platform secrets, rollback/migration/backup smoke and deployment promotion remain documented setup; no production workflow executes without an approved target.
- Developer commands cover local setup, serving/working, format/lint/type/test, strict exercise check/replay, benchmark, frontend build/E2E, migration and clean disposable runtime dirs. Provide a Windows PowerShell example and Linux commands, no activation quirks assumed. Use an editor-neutral configuration, ignore dev media/models/venv/coverage, avoid local absolute paths, type critical ports/models, document public interfaces and error categories.

## Validation and acceptance matrix

Evidence must be reproducible and tagged by synthetic, compatible runtime, real hardware or externally blocked. Status not achieved on Phase 1. Performance values are design budgets, not baseline promises.

| Gate | Implementation / requirements | Tests and required evidence |
|---|---|---|
| AC-01 Reproducibility | M0-01, M0-02, O-03 — Git, setup, lock, checks | Clean Windows and Linux setup/run with selected Python; test failures nonzero; package and front build, lint/format/type; Git branch and baseline retained. C1–5/C8. |
| AC-02 All definitions | E-01, E-03 — 18 modes, sides, calibration/config | Strict load for all 18, no dynamic eval, duplicate/missing/unreachable/impossible configs rejected, docs and full rep/hold/bilateral examples; explicit view/mode support and golden phase witnesses. C2. |
| AC-03 Correct cycles | E-02, E-03, V-01 — tracking/math | Full return count once, partial/invalid reason, no stationary/threshold/initial/degenerate phantom reps; Deadlift/Dip intermediate return, Curl/Mountain Climber/High Knees sides; rotate/mirror/aspect/dropout invariants, counter never negative and reset clean. C2. |
| AC-04 Correct time and life cycle | E-02, E-03, A-02, M-01 — wall/media separation | Identical canonical events at varied compute speeds from identical µs sequence; VFR/duplicate/reorder/loss cases, Plank/Wall Sit hold/EOF, pause/rest and capture recovery; automatically/user finalized summary exactly once. C2/C3. |
| AC-05 Quality and feedback | E-04 — versioned, nullable, meaningful | Only supported score `0..100`, `null` with reason when unobservable including no person, no filler A; context-specific feedback cooldown, stable ordered primary cue and saved result deltas; compare only compatible versions. C2/C3/C5. |
| AC-06 Geometry/readiness | V-01, V-02, O-02 — confidence, CV and filtering | Noise/lag comparison and angle math invariants; no person/partial/low confidence do not produce reps; optional calibration has measured review/reset and doesn't count missing evidence. Resource profile labeled with device. C2/C5/C6. |
| AC-07 Isolation and consent | A-01, A-02, V-02, O-01 — session/privacy | Two independent owners' starts/stops, state reads, files/range/cancel/export isolated; CSRF/origin/cookie and sanitized validation; no raw live frames retained/transmitted; stop releases tracks. C3/C5/C7. |
| AC-08 Camera product path | M0-02, V-01, V-02, U-02 — camera worker and browser | Known Chromium fake stream drives a full exercise with proper readiness, loss/pause and finish; separate actual WASM + native Tasks asset smoke, mobile layout/permissions and honest unsupported texts. Hardware labels distinguish physical from fake. C4/C5/C6. |
| AC-09 Real data | A-02/A-03, U-02/U-03 — workouts/profile/goals/history | Auto and manual finish actual not target, recorded valid/partial/invalid and active/elapsed, preferences/history survive restart, create/upgrade/restore DB, no placeholders. Include same-origin migration idempotency and date/units. C3/C5. |
| AC-10 Media correctness | M-01/M-02, U-04 — decode, timing, codec/audio, reports | CFR and VFR + rotated + audio fixture yields decodable MP4, aligned report events/markers/report units, media type verified independently of filename; compare playback and no-person score; unsupported input explicit. C3/C5/C6. |
| AC-11 Media ownership and job recovery | M-02, U-04, O-01 — limits and ID safety | Upload/range/result/TTL/cancel/fault/restart lifecycle, 50 MiB/120 s/codec/pixel/quota checks and bounded children; no access after delete, no indefinite polling or orphan files/processes. Error display not `undefined`. C3/C5/C6. |
| AC-12 Privacy/good defaults | A-01/A-03, M-02, O-01 — storage and transfer | No outside transfer/CDNs, protected private files/config/migration/backup/export/delete; validate negative authorization and appropriate headers/log redaction without ingesting private media. Document supported trusted-host limits; no regulatory certification claim. C3/C5/C7. |
| AC-13 Product UX | U-01–04 — all approved journeys | Product shell, actual actions, empty/loading/success/error degraded states, no fake data or dead buttons; keyboard, touch, theme, EN/TR/locales and purposeful motion/reduced motion. C4/C5. |
| AC-14 Documentation/migration | A-03, U-03, O-03 — preserving previous data and explanation | Reproducible fresh run, known old local browser profile migration, nothing to import from dummy history; setup/API/config/docs screenshots match verified behavior and third-party provenance. C3–5/C8. |
| AC-15 Accessibility/browser | U-01–04, O-02 — WCAG 2.2 AA target | Representative 320–1920 CSS px, tablet orientations/landscape, 200% zoom, two locales, contrast, keyboard focus/trap/restoration, announcements/video/charts, no unexplained console errors and primary E2E. Automated Axe and manual checks, not a compliance certification. C4–6. |
| AC-16 Build/delivery | M0-02, O-01/O-03 — CI/DevOps | CI config/actionlint, artifact/wheel/asset lock, branch rules recommendation, non-root local image health/DB/worker smoke where Docker available, release/backup/rollback runbook. External actions not claimed before approval. C1/C3/C4/C7. |
| AC-17 Measured performance | O-02 — p50/p95 and sustained operation | Bounded ingress/worker and resource usage; tests/bench compare same inputs/config with Architecture budgets, describe observed trade-offs, uncertainty and real-world protocol. Do not declare a missed or unmeasured gate passed. C6. |
| AC-18 Final review | O-03 — engineering completeness | Every in-scope task and acceptance mapped to observed evidence; diff, clean own work, meaningful local commits on `develop`; no generated/secret/media data in Git; report actual/external/deferred separately. C8. |

## Risk register and fallback

| Risk | Likelihood / impact | Mitigation, fallback and owner |
|---|---|---|
| R01 Native/API/WASM version or model license incompatible | High / high | Lock a proven matrix, manifest checksum and redistribution review, isolate adapters. Try Lite CPU or compatible classic-worker package first; if actual support impossible, maintain valid Analyze/Train unavailable messaging and record blocked browser gate. M0-02/V-01/V-02. |
| R02 Camera geometry/model accuracy varies by pose, view, side and device | High / high | Explicit framing/confidence/gap rules, no fabricated scores, review each exercise fixture, benchmark actual view/subject strata only with authorized data. Label unvalidated accuracy; if a view cannot support a claim, expose only measured rep/hold capability or insufficient data. E-03/V-01/O-02. |
| R03 Timing/filter tuning loses fast reps or adds delay | Medium / high | Golden event sequences at multiple cadences, per-feature tuning and compare raw/EMA/One Euro. Reduce overhead before skipping evidence; disable only unproven optional correction, not the core correctness requirement. E-02/V-01. |
| R04 Malformed media overwhelms local host or retained data leaks | High / critical | Explicit private storage/authorization, preflight/native bounds/retention and deadlines, narrow decoder handling, no raw/live data logs. Refuse format or saturated queue, deliberately recover orphan jobs; never expose public storage. M-01/M-02/O-01. |
| R05 VFR/audio/rotation and codec support differ by OS/browser | Medium / high | Generated oracle timestamps and mux validation across Windows/Linux/browser; supported capability list, fallback to explicit unsupported failure or measured decoder/encoder adapter with same time contract. No silent CFR wall-clock/AVI fallback. M0-02/M-01. |
| R06 Persistence upgrade/analytics version mixing alters history | Medium / high | Migration fixture/backup transaction and strict FK constraints, pin definitions/score/algorithm, import opted-in preferences only. Restore tested old DB and compatible app together, no bogus history migration. A-03/O-01. |
| R07 Whole-product rewrite causes scope drift or regression | High / high | Vertical slices and traceable ACs; retain safe user-visible parity, document intentional removal of fake features. Continue independent work; approval only for material scope changes. All milestones. |
| R08 Device, representative data or Docker/CI unavailable | High / medium | Device/numerical fixtures and isolated runtime test, report actual unverified environments, obtain explicit consent for datasets, workflow lint and no remote action without approval. Local flows continue; log external blocks separately. O-02/O-03. |
| R09 Queue/write contention or resource lifetime lacks real-load evidence | Medium / high | Single bounded host, DB transaction/lease recovery, load test multiple guests, close tracks/process/handles on cancel/shutdown. Tighten defaults and measure before distributed redesign. A-02/M-02/O-02. |
| R10 Brand/asset rights, a11y or localization issues at handoff | Medium / medium | Working label until checked, system fonts or licensed assets, reflow/focus/contrast/manual tests with both locales. Replace unclear media with generated permitted assets or no asset; keep functional native controls. U-01/O-03. |

## Definitions of done and execution handoff

- **Task:** associated baseline behavior understood; regression/failure tests added; implementation, targeted plus integration tests, docs and progress evidence updated; reviewed diff and focused local commit as appropriate. `IMPLEMENTED` is not `VERIFIED`.
- **Milestone:** tasks pass their ACs; do not leave confirmed severity regressions in the touched slice; startup, browser paths and resource implications rechecked as applicable; progress records commands/results/commit and next task. Continue immediately without another permission step.
- **Release:** all approved workflows start on a fresh documented installation, deterministic 18-definition, session/persistence and media gates pass, accessible UI and build validated, no fake/unsafe legacy feature exposed, deployment preparation and operational limits truthful. Real-world accuracy or production operation stays unclaimed unless actually validated with authorized evidence. A missed budget, external verification, or material exception is documented honestly, not renamed as a pass.
- **Transformation:** all applicable ACs have evidence, externally blocked ones identify exactly what is missing and which independent work was finished, final security/privacy/diff review and local `develop` commit trail complete, own working tree clean. Deliver the requested Turkish before/after report with actual tests/coverage/measurements/setup and clear remaining limitations.

Approval authorizes starting M0-01 and continuing the scoped roadmap on `develop`; it does not authorize publication, remote changes or use of private clips. Until explicitly approved, keep this as planning only.
