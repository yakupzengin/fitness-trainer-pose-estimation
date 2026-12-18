# Architecture, product design and engineering decisions

Status: **proposed for approval**, not implemented. Baseline evidence is in [PROJECT_AUDIT.md](PROJECT_AUDIT.md); the binding delivery scope, gates and command contract are in [MASTER_PLAN.md](MASTER_PLAN.md). ADRs are consolidated here.

## Current system

```mermaid
flowchart LR
  B["Browser: four Jinja pages and page-local JS"]
  A["Flask app.py: one server thread by default"]
  G["Shared globals: camera, pose model, engine and workout counters"]
  C["OpenCV / DirectShow camera 0 on server"]
  X["ExerciseEngine: angle/rule adapter and OpenCV drawing"]
  Y["YAML loader and Base/Bilateral/Duration classes"]
  W["Per-upload daemon thread and video_analyses dictionary"]
  V["video_processor.py child: OpenCV + separate MediaPipe Pose"]
  J["Relative uploads: input, progress JSON, output video"]
  D["Empty workout_logger.py -> dummy logger"]
  B <-->|HTML, JSON polls and MJPEG| A
  A --> G --> C
  G --> X --> Y
  A --> W --> V --> X
  V --> J --> W
  A --> D
  B --> L["Browser localStorage and hardcoded chart series"]
```

```mermaid
flowchart TD
  S["Live: GET /video_feed"] --> C["DirectShow read on backend"]
  C --> M["Legacy MediaPipe Pose shared by all live streams"]
  M --> P["Pixel landmark triplets; mutable angle cache"]
  U["Video: multipart upload"] --> F["Seek-size check; relative save; OpenCV duration estimate"]
  F --> J["Daemon thread starts one CLI process"]
  J --> O["Decode a frame; infer every frame"]
  O -->|sample by frame index| P
  P --> Q["Free-form YAML conditions and threshold buckets"]
  Q --> T["Wall-clock count, hold and partial score updates"]
  T -->|live| L["Painted JPEG + /get_status; reset set before summary"]
  T -->|upload| V["Painted constant-rate media + JSON snapshots"]
  V --> D["Polling replaces original source; report averages polls"]
  T -.->|manual stop only| N["Dummy log receives planned reps"]
```

**Ownership gaps.** Import initializes logging and an upload directory, tries the empty logger, and constructs the global engine. Catalog listing enumerates/reloads files; WSGI import does not initialize or verify the model. The live generator owns neither the shared device nor the session; its consumers can keep it alive after a route releases the camera. The video thread and CLI use different working-directory assumptions and concurrently publish/read progress files. `localStorage` and dummy data are unrelated to any persisted workout. There are no reliable boundaries for identity, timeline, cancellation, errors or shutdown.

## Target system

Proposed product: **Kinetiq Coach** (working title, subject to availability check; no legal/branding claim). Personal web app and trusted single-host self-host; opaque browser guest profiles, not an anonymous public upload service. Assets and model are served from the same origin. On localhost both inference paths stay on the device; on a trusted self-host, live landmarks reach that host while **live images do not**. Uploaded analysis explicitly sends the selected file to that host for processing. This difference is visible before user consent.

```mermaid
flowchart LR
  subgraph Browser
    UI["TypeScript UI: Home, Library, Train, Analyze, Progress, Settings"]
    Camera["getUserMedia: local preview and explicit lifetime"]
    Worker["Dedicated pose worker: Tasks WASM and local overlay adapter"]
    Camera --> Worker
    Worker --> UI
  end
  subgraph Host["One trusted host / one web process"]
    B["Flask app factory: static UI, /api/v1 and health"]
    S["Application services: workouts, queries, jobs, preferences"]
    E["Pure exercise domain: features, cycles, holds, scoring, events"]
    R["Repositories + SQLite and file storage adapters"]
    B --> S
    S --> E
    S --> R
  end
  subgraph Media["Bounded standalone worker"]
    P["PyAV/FFmpeg decode and encode; Python Tasks pose adapter"]
    H["Job claim, progress, finalize, cleanup"]
    H --> P
  end
  UI <-->|"same-origin JSON: landmarks/events; video only for Analyze"| B
  H <-->|"durable DB jobs and private files"| R
  P -->|"same domain over media timestamps"| E
```

The exercise core consumes typed samples, never a Flask request, image, MediaPipe object, database, or internal clock. The web and worker processes import the same domain package; those arrows are code dependencies, not RPCs. Vision adapters normalize model outputs; pure geometry/feature and filter modules operate in model-neutral coordinates. The domain emits versioned `RepEvaluated`, `HoldProgress`, `SetCompleted`, `FeedbackChanged` and summary DTOs. The app maps these to live snapshots and persistence; web/audio/burn-in renderers independently localize stable codes. Composition is `ExerciseDefinition + TrackerPolicy + QualityRules`; separate policy objects for counted cycles/holds and side arbitration avoid inheritance variants for every exercise. Reuse an estimator only within a stream/job with proven concurrency semantics; reset at owner/stream, exercise or model change. No global mutable per-user fields or per-frame SQL.

```mermaid
flowchart LR
  L["Live: frame presented; monotonic sample time and stream sequence"] --> W["WASM worker; one current and one replaceable pending frame"]
  V["Upload: decode in presentation order; PTS and time_base"] --> P["Python Tasks; bounded inference scheduler"]
  W --> I["PoseSample: timestamp, dimensions, observations or explicit absence"]
  P --> I
  I --> G["Validate landmarks; transform; per-feature filter"]
  G --> F["Confidence + movement features"]
  F --> D["Phase graph and side/hold policy"]
  D --> Q["Assessment and prioritized feedback"]
  Q --> S["Ordered events and immutable summary"]
  S --> J["Live response / rep-level persistence"]
  S --> M["Media timeline / report and annotated playback"]
```

### Package layout and migration

```text
src/kinetiq/
  domain/           # samples, geometry, movement/hold policy, scores, events
  catalog/          # typed schema, rule evaluator, versioned exercise YAML and metadata
  vision/           # model adapter, normalization and filter integration
  application/      # workout orchestration, guest settings, summaries and job use cases
  infrastructure/   # SQLite repos, filesystem, native-media adapter, worker, observability
  web/              # Flask factory, API blueprints, schemas and frontend asset serving
frontend/
  src/              # app shell, screens, feature controllers, worker, theme, locales
  tests/            # component/state checks and Playwright journeys
tests/
  unit/             # pure logic, property-based and geometry tests
  exercise/         # per-definition deterministic golden replays
  integration/      # SQLite, sessions, API, decoding, jobs, cancellation
  fixtures/         # generated/redistributable synthetic media and landmarks only
migrations/         # versioned schema and data migration tests
benchmarks/         # runner, fixture generators and methodology
scripts/            # minimal cross-platform entry helpers/validation
docs/               # technical docs and these four planning documents
.github/            # workflows, dependency review and update configuration
Dockerfile          # verified single-host distribution; no deployed service
pyproject.toml      # package, tool configuration and supported runtime bounds
uv.lock             # reproducible Python dependency graph
```

Runtime DB, media, model cache, build output, logs, local venv, local IDE metadata and test artifacts are ignored, never under public static media. Native assets are fetched/verified by the setup/build command from an approved provenance manifest, not from an unpinned URL at user runtime; no binary is added to Git by default. Frontend production build emits hashed assets used by Flask on one origin; dev uses Vite proxy to Flask, no production CORS workaround.

Incremental move: capture old contracts and fixtures → build pure package alongside current code → implement v1 routes and page shell with deterministic providers → wire live/video to the same core → migrate catalog/screens slice by slice → remove unused endpoints and duplicate overlays after parity tests. Map `app.py` to `web`/`application`, `video_processor.py` to native media adapter/worker, `exercises/` to `domain/catalog`, `pose_estimation/` to `vision`, useful overlays to isolated export/TS rendering. Keep a documented `python app.py` launcher shim during the release transition if it can delegate without opening the legacy camera path. Do not retain unsafe routes as compatibility aliases. Move/remediate the workflow docs; remove unused bytecode, wrappers, obsolete CSS/JS and dummy logger only after reference and regression checks. Legacy assets stay unused pending provenance; any tracked removals are reviewable, forward-only, and never delete local user uploads or rewrite history.

## Domain, time, and pose measurement

### Movement and workout lifecycles

```mermaid
stateDiagram-v2
  [*] --> Preview
  Preview --> Ready: acceptable geometry and consent
  Ready --> Active: start countdown finished
  Active --> Paused: explicit pause or sustained loss
  Paused --> Ready: resume and reacquire baseline
  Active --> Rest: validated set completed
  Rest --> Ready: rest timer elapsed
  Rest --> Finished: finish or final set
  Active --> Finished: finish or final set
  Paused --> Finished: finish
  Preview --> Abandoned: leave without a workout
  Ready --> Abandoned: no active movement
  Finished --> [*]
  Abandoned --> [*]
```

`Finished` freezes the result once, including a partial active set, even if persistence needs retry. A session binds one catalog and algorithm version and a validated goal type. REST-clock seconds and workout active time are separate; pause/rest cannot accrue hold time. Discarding a never-started preview is different from ending an attempted workout. Session expiry or disconnect cannot synthesize movement; explicit finish preserves known activity, with one finalization transaction and retry-safe ID. Browser reload can display the last finalized workout; transient open workouts may become `interrupted` after process loss and are never presented as completed. No automatic second workout on restart.

Repetition policy: `unarmed → stable start → outbound → stable extremum → inbound → stable return → evaluated`. Graph permits a skipped intermediary only when ordered confident endpoints, sampling gap and direction/ROM constraints justify it. Use independent enter/exit boundaries and stable duration in time, not just frame count. A first sample at an extremum is not a rep. Joint-motion derivative estimates direction, not acceleration-based diagnosis. Noisy near-boundary oscillation cannot rearm; stationary poses cannot repeat events. A departure that returns short of required excursion is partial; a full observed cycle can be invalid for timing, side or a configured measurement constraint. Deliberate pause, sustained dropout, timeout, reset and EOF abort an unfinished attempt with a distinct reason. Do not count invalid/partial attempts toward a target; do not throw away those attempts in the summary.

Side arbitration is data: one independently measured cycle per arm for Hammer/Bicep Curl (simultaneous if both qualify), alternating complete side cycles for High Knees, Mountain Climber and alternating Lunge/Side Lunge (wrong side recorded, first side free), synchronized whole-body cycle for moves such as Jumping Jack, and an explicitly selected observable side when the definition supports a single-side view. Missing the other side never substitutes `0` or claims symmetry. Hold policy integrates consecutive confident intervals only; emit completion once per hold on reaching target, never on a phantom exit frame. On EOF, report the observed hold duration, classify sub-target as incomplete and do not round into a completed hold. Bound both short-gap filter retention and the maximum time eligible for integration; do not backfill unobserved hold duration.

### Time contract

| Clock | Source and invariant |
|---|---|
| Uploaded frame time | Presentation order and `frame.pts × time_base` (not DTS, decode order, FPS, elapsed CPU or upload time). Use rational timing until rounded to integer relative µs. Account for stream offsets; overlay and audio share media timeline. Preserve original VFR timing in output. For missing PTS, use an explicitly verified CFR cadence only if reliable, flag `inferred_timestamps`, and mark unverifiable cases unsupported. No silent `30 fps` fallback. |
| Live sample time | `requestVideoFrameCallback` monotonic presentation/capture observation in browser time origin; document approximation when hardware capture clock is unavailable. Fallback to monotonic `performance.now()` at sample acquisition and new-frame detection. Transmit sequence, timestamp and stream epoch, not `Date.now()`. Reject stale epoch, duplicates and backwards samples; don't feed an unbounded delayed queue. Server receipt time is diagnostic only. |
| Domain elapsed | Same sample sequence, version and options ⇒ identical events/scores regardless of processing speed. Epoch boundary after pause/reconnect clears candidate phase and signal history. Distinct timestamps with identical landmarks remain valid observations for static holds. Bounded short gaps may keep a filter warm, but cannot create rep transitions or hold credit from unseen frames; large gaps report `tracking_lost`/abort and require rearming. |
| Operations and history | Monotonic process clock for deadlines, service timings and measurements; UTC wall time for persisted creation/edit/release events, never rep transitions. Workout REST countdown uses a monotonic session clock. Analytics derive local calendar days from chosen timezone; distinguish active movement, total workout, media duration and processing latency. |

Use microseconds in domain and API, seconds for display/metadata, degrees for angles and unitless body-relative ratios. When Tasks' API requires monotonically increasing integer milliseconds, select/coalesce same-millisecond samples and retain source µs for domain; never invent motion time to satisfy the API. Tracking and EOF tests cover jitter, sparse/duplicate/out-of-order frames, camera pauses, missed poses, short/long gaps and variable frame rate. Evaluation of identical landmarks is deterministic; raw browser/model and native video outputs need not be bit-identical.

### Pose and signal strategy

1. **Detection.** Tasks Pose Landmarker Lite is the initial candidate with the same model manifest and controlled options for WASM and native. Source `VIDEO` timestamps explicitly; benchmark Full only against a common fixture and optionally a consented set. `num_poses=1` is the release baseline; do not advertise multi-person detection or identity continuity. Trial two-pose detection behind a dev experiment only if it meets latency and accuracy gates.
2. **Validation and coordinates.** Map 33 indexed landmarks to anatomical names (including heel/foot index). Keep visibility and presence separately; gate the required features before motion. No person, partially visible, low confidence, ready, tracking, temporary loss and paused are real states. Offer exercise-specific orientation and framing guidance; label an estimated view mismatch as guidance only where testable. Never claim to detect wall contact, equipment weight, camera distance in meters, a person identity, or orientation that cannot be observed. Transform orientation once, separate mirrored presentation from anatomical left/right, and preserve aspect ratio on resize/crop. Normalize ratios by a stable torso/segment measure with confidence and an epsilon-length guard. Floating image-plane positions scaled by source width/height preserve aspect geometry; raw normalized x/y angles do not. Use `atan2` cross/dot or clamped cosine after rejecting non-finite/degenerate lengths; signed angles require an explicit plane/reference convention. World landmarks are estimates, not ground truth or absolute range promises; keep an optional 3D feature adapter for evaluation, not automatic 2D/3D mixing.
3. **Filter.** Choose confidence-gated, time-aware EMA per `(session, side, feature)` with `α = 1 − exp(−Δt/τ)` as resettable initial baseline. Test raw vs EMA vs adaptive One Euro on fixed noise, ramp, dropout and irregular cadence; compare jitter RMS, crossing delay, false/missed reps per sequence and CPU. Start from simple hysteresis plus EMA only if it beats raw on jitter without excess delay; median is a candidate for outlier impulses but window delay biases short extrema; moving average has fixed-window lag, Kalman needs motion/noise assumptions and tuning not presently supported. No interpolation across missing features for counting. Prefer timestamped slope over noisy acceleration; audit calibration windows and thresholds per exercise, not globally.
4. **Readiness and calibration.** Check required landmarks, usable body bounds and stable neutral pose for selected camera view. Give one corrective setup prompt and a clear Ready action, with recoverable denial/no camera. Offer a guided, optional neutral and comfortable-range capture with sufficient evidence; clamp suggestion to reviewed exercise bounds, show review/reset, and fall back to defaults if insufficient. Scope profiles by exercise/side/view/definition version; invalidation on incompatible model/config. No calibration to launder bad tracking into passable reps.

### Catalog and rule model

Keep YAML as authoring format, with strict schema models, semantic validator and canonical compiled data. `schema_version` governs format migrations, `exercise_version` immutable exercise meaning. Validate required metadata/equipment/difficulty/muscles/labels, known landmark/feature refs, typed units, finite numeric bounds, duplicate IDs and keys, graph reachability/completion path, phase priority/overlap, side rules, hold target consistency, view/feature availability, score weights, and statically provable impossible predicates. Use a small typed comparison/boolean tree (`all`, `any`, `not`, `between`, comparisons against features or constants) with bounded nodes, enumerated operators and no Python/JavaScript eval, filesystem access or arbitrary expression strings. Check what is provable, then require witness fixtures for each reachable phase/rule; do not imply arbitrary physical feasibility is statically decidable.

Illustrative v2 fragments, not a complete production definition:

```yaml
schema_version: 2
exercise_id: squat
exercise_version: 1
mode: repetition
camera_view: side
features:
  knee_flexion:
    kind: angle_2d
    points: [left_hip, left_knee, left_ankle]
    unit: degrees
phases:
  bottom:
    enter: {feature: knee_flexion, op: le, value: 100}
    exit: {feature: knee_flexion, op: gt, value: 110}
    min_stable_ms: 100
```

This fragment is explicitly left-sided; production definitions that support either view must define each side's feature separately and select one after readiness checks. Other schema sections cover start/return, cycle and ROM limits, hold and side policy, minimum confidence, equipment, instructions, locale keys, overlays, scoring and calibration. Full repetition, bilateral/alternating, and hold examples plus intentional-invalid fixtures are E-01 deliverables. Preserve historical definition versions, and never accept unrestricted user-authored rules via upload.

### Assessment and coaching

Separate tracking availability/coverage, measurement confidence, attempt validity, goal completion, and rubric-based movement quality. Evaluate at appropriate phases: ROM of the observed excursion, measured tempo, alignment when view and support permit, symmetry only for comparable visible sides, hold stability only over a valid window, and consistency across comparable reps. Score if required evidence meets versioned minimum measurement coverage; otherwise `score: null` with a reason and labeled breakdown. A good pose only in one frame is not a perfect rep. Aggregate eligible measurements once per rep or hold; run robust aggregation across reps/sets with counts and comparable versions, not averages of polling frames. Show number of assessable reps and never silently convert unsupported criteria to full credit or a medical grade. Do not compare version-mismatched scores as progress without a comparable-series label.

Priority: tracking/setup > persistent movement correction > encouragement. Require evidence persistence and context before a message, then deduplicate and apply a cooldown; one primary message, optional queued status, never contradictory instructions. Use localized stable reason codes with measured ROM/time where meaningful. Audio coaching is opt-in with sparse local cues, stops on pause/finish and falls back to readable text. Movement rules are coaching heuristics; no diagnosis, injury-risk score, or claim that a universal threshold is safe.

## API, data, and media lifecycle

### Boundaries and contracts

| Boundary | Proposed endpoints and behavior |
|---|---|
| Catalog | `GET /api/v1/exercises`, `GET /api/v1/exercises/:id`; immutable compiled definitions, metadata and modes, validators by version, ETag; localized client copy by key. |
| Sessions | `POST /api/v1/workouts`, `GET /api/v1/workouts/:id`, `POST .../:id/samples`, `POST .../:id/actions` (start, pause, resume, finish, and rest control with supported UI). Response snapshot has event cursor, active/elapsed/rest/hold units, actual and target progress, reason codes, version and optional score. Frame endpoint accepts bounded, finite 33-landmark observations or a typed absence, sequence/epoch/monotonic µs; one in flight per client, latest pending sample, duplicate sequence idempotent and stale state conflict is explicit. |
| History & preferences | `GET /api/v1/history`, `GET /api/v1/analytics`, `GET/PATCH /api/v1/preferences`, local profile import and data export/delete. Cursor pagination by stable key/time, explicit date range/timezone; groups under same owner cannot see other browser's records. Aggregate only persisted measured activity. |
| Analysis | `POST /api/v1/video-jobs` → `202` with job URL, `GET .../:id` with progress/terminal state, `POST .../:id/cancel`, and owner-scoped report/original/annotated media GET/range. Deleting a job or history ends access immediately; durable file cleanup may retry. Re-analysis requires a still-retained source or a new upload and creates a new immutable result. |
| Health | `GET /healthz`: process liveness; `GET /readyz`: schema/config, worker heartbeat/storage and package/model capability for enabled services without opening physical devices. Return sanitized degraded capability or 503, not private paths. |

Use strict schemas (ranges, field types, enum allowlists, sample dimensions, known config IDs) and RFC 9457-style problem bodies with stable `code`, safe `detail`, `request_id`, and field violations. Expected statuses: 400/415 invalid syntax/media, 422 invalid semantics, 404 unknown/not owned, 409 wrong state/version, 413 too large, 429/503 capacity/unavailable with retry hints. Owner derived from an opaque high-entropy signed/hashed guest credential, not request payload or a job UUID. Origin checks/CSRF for cookie-backed mutations; `HttpOnly`, `SameSite`, `Secure` under HTTPS, per-install key externalized and persisted with restricted permissions. Do not store sensitive profile values in cookies. One active workout per owner initially; competing tabs get a state conflict, never silently replace the first session. Idempotency keys scoped to owner and command/body for create/finalize/cancel with consistent results on retries. Enforce ownership before reads and writes, including range serving and exports; private media responses are non-shared and non-cacheable. Restrict Content Security Policy and Permissions Policy to the actual same-origin asset/worker/camera requirements; add `nosniff` and a restrictive referrer policy. OpenAPI includes concrete errors and redacted examples; breaking changes require a version boundary. Client errors and logs never return exception strings or user filenames.

### Persistence

```mermaid
erDiagram
  PROFILE ||--|| PREFERENCES : configures
  PROFILE ||--o{ WORKOUT_SESSION : owns
  PROFILE ||--o{ VIDEO_JOB : owns
  PROFILE ||--o{ CALIBRATION : owns
  EXERCISE_VERSION ||--o{ WORKOUT_SESSION : pins
  EXERCISE_VERSION ||--o{ CALIBRATION : calibrates
  EXERCISE_VERSION ||--o{ VIDEO_JOB : pins
  WORKOUT_SESSION ||--o{ WORKOUT_SET : contains
  WORKOUT_SET ||--o{ REP_EVENT : records
  VIDEO_JOB ||--o| ANALYSIS_RESULT : publishes
  VIDEO_JOB ||--o{ MEDIA_ARTIFACT : retains
  PROFILE {
    string id PK
    datetime created_utc
  }
  EXERCISE_VERSION {
    string definition_key PK
    string exercise_id
    string definition_hash
  }
  WORKOUT_SESSION {
    string id PK
    string profile_id FK
    string definition_key FK
    string algorithm_version
    integer active_us
    datetime ended_utc
  }
  WORKOUT_SET {
    string id PK
    string workout_id FK
    integer ordinal
    integer planned
    integer observed_hold_us
  }
  REP_EVENT {
    string id PK
    string set_id FK
    string side
    string outcome
    integer start_us
    integer end_us
    float score_nullable
  }
  VIDEO_JOB {
    string id PK
    string profile_id FK
    string definition_key FK
    string status
    datetime artifact_expiry_utc
  }
```

Relational source of truth with bounded, versioned analysis event payload if a video is not saved as a workout; avoid two independent rep models. Keep planned reps separate from attempts (valid + invalid + partial) and completed full cycles (valid + invalid); valid reps or successful holds advance goals. Persist set/summary, dedup event ordinals and goal completion atomically with ownership and allowed lifecycle constraints. Store definition/model/rubric version/hash and outcome reasons; record active and elapsed separately. Index `(owner, ended_utc, id)` and job status/lease/expiry; enforce unique finalization, FK integrity, range checks and migrations. Maintain one writer at a time with short transactions and a busy timeout. SQLite local disk with default rollback journaling initially; evaluate WAL only on a patched library and same-host storage. No DB on a network filesystem. Consistent SQLite backup API, restore smoke and migrations on an old fixture; never copy a live DB blindly. PostgreSQL may make sense for multiple hosts/users, but real auth, durable distributed coordination, storage and ops must accompany it; it is not part of this release.

Legacy: there is no server history schema to import. Recognize `fitnessProfile` only as an opt-in migration from the same origin; validate compatible preferences/goal/name units, preview imported fields, preserve the original until the validated transaction succeeds, and never import fake counters, hardcoded scores or unexplained orphan videos. Use the user's explicit deletion action to remove older browser copies. Profiles need no age/gender/height/weight for the approved experience; do not pull them into the new database by default.

### Media jobs

```mermaid
stateDiagram-v2
  [*] --> Validating
  Validating --> Queued: probe and quotas passed
  Validating --> Failed: bad format or limits
  Queued --> Processing: lease acquired
  Processing --> Encoding: analysis complete / mux and verify
  Encoding --> Completed: artifact and result committed
  Queued --> Cancelled
  Processing --> Cancelled
  Encoding --> Cancelled
  Processing --> Failed
  Encoding --> Failed
  Completed --> Expired: media retention elapsed
  Failed --> Expired: scratch cleanup
  Cancelled --> Expired: scratch cleanup
```

- Admission starts with reverse proxy/request and streaming size limits, not `seek` after parse. Store UUID-derived names in a private per-job directory, no user-controlled path segment. Start with 50 MiB, 120 s, ≤1080p and ≤60 fps-equivalent resource budgets (decoded frame/pixel limits independently bound metadata). Validate container signatures/probe, decode limits, orientation, codec, frame count, duration and disk headroom with a deadline. Support documented observed input variants only; reject corrupt/empty/unsupported with actionable error. Preserve valid input for comparison only while the user opts to retain it and TTL allows.
- One local worker slot by default; four queued jobs overall / one active or queued job per owner as initial verified stress-test bounds. SQLite conditional lease with heartbeat, attempts and expiry; one claim per job. Persist progress in bounded increments and back off polling; no polling loops in a request thread and no websocket required. Cancellation transitions are atomic, cooperative at decode/infer/encode boundaries plus a bounded terminate/join for a stuck worker/child. Recover expired leases idempotently once for a safe stage or mark interrupted with a clear retry action. Incomplete files never appear as completed artifacts. Use absolute application-configured paths, trusted executable/argv and local inputs; validate output readability, actual frame count/timebase and publication on same volume with atomic rename. Repair orphan DB/file mismatches on startup and cleanup; native process handles and worker resources must also close on Windows.
- PyAV handles presentation timestamps, rotation-aware coordinate mapping and frames; use FFmpeg/libav for controlled H.264 `yuv420p` MP4 encoding/mux, AAC remux where compatible or explicit transcode; preserve alignment and omit source metadata/unwanted tracks. Prove VFR timestamps and audio duration/sync on generated fixtures before claiming comparison; unsupported inputs fail explicitly rather than quietly replacing the clock or output with AVI. Compose UTF-8/locale text with a font whose redistribution permits it; use DOM overlays for playback and on-demand rasterization for burn-in. Report processing and media duration separately. Default original/annotated TTL 24 h, explicit earlier delete and expiry state; scratch deleted after fail/cancel; private reports remain until user deletion. A job that loses its media retains an honest summary, not a broken playback button.

## Product and interface direction

**Positioning:** a quiet training instrument that answers “Was that rep complete, and what can I change?” at workout distance. Primary personas: solo exerciser with a laptop/phone and limited space; technique learner reviewing a clip; portfolio/demo visitor who wants to see credible CV and how a result was derived. A fourth, developer/researcher, belongs in diagnostics, not the workout UI.

- **Direction A — “Training instrument” (recommended):** ink/gunmetal panels, warm off-white text, a single citrine action accent, restrained technical traces, no glass. Logo concept: two connected joint dots forming an abstract K; can ship with a simple wordmark until trademark/asset checks. Large count/hold, understated evidence/quality state, minimal chrome around camera.
- **Direction B — “Field journal”:** warm paper, red-orange athletic markers, editorial arrangement emphasizing plans and review. Strong for retrospective logging; weaker at a distance against mixed gym lighting. Support a readable light theme informed by this direction without introducing a second brand. Self-host font files only with retained license and Turkish coverage, or use system stacks. Draw simple SVG icons; no borrowed brand assets or remote runtime fonts.

| Screen / nav | Journey and real data/states |
|---|---|
| Home | First-run guest orientation with goal, camera privacy and optional preference entry. Resume only if a real resumable state exists; prominent Train / Analyze, recent sessions and one actionable weekly target. No fake chart or forced signup. |
| Library | Search and equipment/muscle/difficulty/mode filters, view guidance, instructions, common mistakes and explicitly labeled rule-based catalog. Six featured for onboarding; all 18 remain discoverable with their own tested contracts. Favorites and instructions replace an unbacked recommendation page. Do not infer activity from a chosen filter. |
| Train | Local large camera with aligned skeleton and joint emphasis; readiness, neutral check, countdown, rep/set or hold timer, pause/resume, timed rest, finish/confirmation and loss recovery. Metrics bar uses tabular numbers and text labels; controls for mirror/display overlay, device choice, local audio and fullscreen where supported. Change camera resets calibration/continuity. If permission denied/model unsupported, give retry/setup or Analyze entry, not fake tracking. |
| Analyze | Accessible browse/drop, separate upload and processing state, bounded job cancellation, meaningful retry, original/processed toggle or compare (stack on narrow screens), shared timeline and rep/warning markers. Actual report/annotated download only when ready, honest expiry and history, optional re-run from retained input. Native playback accessible and no auto-play surprises. |
| Result and Progress | Same result component for valid saved workout/analyzed video with units and provenance. Actual goals/counts, valid/invalid/partial events, hold/active duration, quality and confidence breakdown, chosen next cue. History filters and small, real labeled frequency/reps/hold/quality charts with text/table equivalent; true empty state. Share via local export with explicit inclusion controls, no public sharing link. |
| Settings | Locale EN/TR, theme, optional audio/privacy, units as applied, local goals/calibration reset, export/delete with clear retention. No dummy toggles, community, or forced account. Navigation is consistent across refresh/deep links; active workout temporarily hides nonessential chrome with a safe exit path. |

Non-production wireframe (content hierarchy):

```text
TRAIN · desktop                           TRAIN · narrow / landscape
[Kinetiq]  Home Library Analyze Progress  [Squat] [Tracking]
[Squat / Set 2 of 3]        [Ready]       [wide camera + overlay]
┌─────────────────────┬───────────────┐   [   8/10 reps | Set 2   ]
│ Wide camera/overlay │  8 / 10 reps  │   [One persistent cue]
│ View guide on setup │  One cue      │   [Pause] [Finish]
└─────────────────────┴───────────────┘
[Pause] [Finish]       [Mirror] [Audio]

ANALYZE
[Exercise & file / validation] → [Upload] → [Job progress | Cancel]
[Original | Annotated]   [Result + confidence / reported duration]
[0:00 ──●────▲──●──── 0:42]  [Rep events and reason details]
[Save result / Download report]   [Expiry or unavailable explanation]
```

**Token and component contract.** Dark base `#101417`, surface `#1B2429`, text `#F4F7F1`, muted `#A8B5B9`, action `#D6F75F` with dark text, warning `#FFC46B`, danger `#FF8D89`, focus `#78DCE8`; light semantic counterparts (`#F7F8F3`, `#FFFFFF`, `#152024`, `#4E6064`, `#365314`, `#835500`, `#A83333`, `#005F72`) are proposals to check in rendered components. Semantic variables (`--surface`, `--text`, `--accent`, `--on-accent`, `--focus`, `--border`, `--status-*`, spacing/motion/z-layer tokens) drive both themes. System sans/monospace tabular metrics; base 16 px, scale 14/16/18/24/32 and `clamp(36px, 8vw, 88px)` for workout progress. 4 px base spacing through 4/8/12/16/24/32/48/64; radius 6/10/16; use border before elevation; single modal/toast layer. Responsive one column <600, split 600–1023 if space, desktop 12-grid ≥1024 and bounded reading width; controls ≥44×44 CSS px target and non-obscured focus. Camera crops/mirroring tested with overlay transform and safe areas.

Reusable semantic buttons/icon buttons, select/search/filter and form fields, status pill, tabs/nav, dialog and toasts, rep/timer/progress meters, video/overlay wrapper, chart+table, exercise card, error/empty/loading states and result sections. All states have explicit default/hover/focus/active/selected/loading/disabled/success/warning/error/empty/unavailable treatment; state is not conveyed by color alone. Dialog restores focus; asynchronous actionable feedback announces only priority changes (no per-frame ARIA or live score chatter). Use 120–240 ms CSS transitions for focus/selection, layout-stable rep tick, countdown/rest/progress and summary reveal; animate opacity/transform, no gratuitous page transitions, flash or blocking celebration. Under `prefers-reduced-motion` use direct state swaps and readable timers; avoid animation dependencies, profile the main thread while inference runs. Test 320, 390, 430, 768, 1024, 1366, 1440 and 1920 CSS px plus mobile landscape, 200% zoom, keyboard, screen reader and high-text-length EN/TR. Use `Intl`, unit conversions at presentation, plural rules, Unicode/localized overlay and locale-aware dates/numbers; store canonical values.

### Product opportunities and research boundaries

| Idea / phase | User value and differentiation | Feasibility, cost/privacy and verification |
|---|---|---|
| Guided setup and “why it counted” · included | Fewer false starts; shows the evidence behind valid/partial reps, useful at workout distance | Rule-based confidence, neutral check and explainable reason codes, no recording. Medium cost; fixture + permission/dropout journey, label confidence honestly. |
| Video comparison and developer replay · included | User can jump to a weak rep; developer can inspect raw vs filtered features/thresholds | Browser playback aligned to media PTS; dev tool uses synthetic or consented local traces, no production pose logging. Medium/high effort; known-relative markers and deterministic replay. |
| Tempo feedback and history trends · included | A meaningful alternative to a single generic score | Event-time signals + compatible versions, opt-in local cues, assessable-rep denominator. Medium; timing/consistency tests and real empty state. |
| Routine builder, rest suggestions, personal records · next | Repeat routines without setup; longitudinal motivation | Requires stable workout taxonomy and enough history; medium/high, local privacy; verify aggregates across timezones and changing exercise versions. No automatic rest recommendation from unvalidated fatigue signals. |
| Offline/PWA, hands-free controls · next/experiment | Useful outside a gym network; less interaction mid-workout | Service-worker/model update policy and offline persistence need additional ownership design; voice control requires clear permission and local/remote speech disclosure. Benchmark device battery, privacy and interruption recovery before release. Ordinary offline use of localhost assets is not a PWA guarantee. |
| Reference/ghost skeleton, similarity, highlights · experiment | Visual movement comparison and easier video review | Start with DTW on aligned, normalized feature sequences and confidence masks with no uploads to third parties. Needs consented, licensed references, viewpoint alignment, temporal acceptance tests; medium/high. Avoid normative claims from one body. |
| Recognition/switching, variation and form classification · research | Automatic exercise selection and personalized suggestions | Baseline engineered features + RF/XGBoost for windows, HMM or DTW for phases. Compare TCN/GRU/LSTM only with enough labeled temporal data; Transformers/ST-GCN require substantially more diverse data and ops. Measure unknown-class behavior and false switches. Rule-based boundaries remain primary until subject-held-out evidence; no simulated accuracy. |
| Fatigue, medical/injury inference, social feed, paid AI · excluded | Low current evidence or incongruent with privacy/use case | No medical or fatigue scoring from monocular video, no paid API or unnecessary biometrics. Social/public sharing and cloud multi-tenancy are separate products with separate approvals. |

Research protocol: obtain specific consent and provenance/redistribution rights, collect only the necessary views and participants; strip metadata/identifiers, separate the consent key, allow withdrawal/deletion under a documented schedule. Label exercise/side, view/visibility, start/end and phase boundaries, full/partial/invalid rep, hold intervals and defined form cues; independent reviewers resolve disagreements and log agreement. Keep all takes/augmentations of a participant together; train/validation/test splits by participant and reserve device/view strata and out-of-distribution examples. Baseline deterministic rules before learned models, version dataset, annotations, config, weights, train environment and model cards; review dataset/model licenses separately from repo MIT. Report per-exercise and macro rep MAE/exact count, event precision/recall/F1 with one-to-one matching (initial ±250 ms boundary tolerance, sensitivity plot), false reps/min, phase accuracy, hold error, form cue precision/recall, measured coverage and p50/p95 latency with uncertainty intervals. Real claims need documented sample counts and uncertainty by exercise, not synthetic regression scores. Deploy in shadow/opt-in before replacing any rule; monitor only consented privacy-preserving aggregate drift, evaluate changes and retain rollback. No external telemetry or sending clips to a research service by default.

## Deployment, resources and observability

One web process + one separately supervised video worker, both on a local disk; many short browser requests through a bounded threaded WSGI server (Waitress candidate on Windows/Linux), no development server in production-like mode. On shutdown stop accepting jobs, terminate/join or mark in-flight jobs recoverable, close DB/iterators and release browser tracks/workers with page/permission lifecycle. Local loopback first; trusted same-host container option with non-root user, minimal image, verified codec dependencies, instance volume and health checks. HTTPS for non-loopback camera; reverse proxy size/deadline limits, secure cookie/origin policy and operator access gate before any remote exposure. No automatic public deployment. Backups and migration checks before upgrade; use compatible old binary/schema or restored snapshot for rollback and keep private data out of CI artifacts. When native/media capabilities fail, surface the reason and do not report an available analysis mode.

Structured logs with correlation/request ID, pseudonymous session/job IDs when needed, phase/outcome/error code, queue depth, processing timings, frame drops, confidence summaries and cleanup reasons. No frames, raw landmarks, filenames, local paths, identifiable profile fields, token/secret material or third-party telemetry. Camera tracks and model worker creation/closure are diagnosable without user data. Dev-only replay shows timestamps, raw/filtered features, threshold/transition reasons, angles and quality breakdown from synthetic or explicitly loaded local traces. Production exposes health and bounded diagnostic counters; reports and training data are not log sinks.

Preserve nonblocking UI and correct sample timing before tuning. Cache compiled catalog/immutable assets, lazy-load model worker and analysis pages, render overlay once and avoid redundant copies, throttle telemetry/status DOM updates and use one-in-flight sample upload. Use a p50/p95 benchmark on fixed CPU/device with harness, warm/cold samples, no-person and positive synthetic/authorized data separated, no images in output. Targets below are **release budgets**, not measured results; exact platform and fixture go into benchmark output.

| Budget | Acceptance method |
|---|---|
| Startup ≤3 s p50 / ≤5 s p95 for first successful local page, excluding installs; `/exercises` p95 ≤50 ms on a warm running reference app | ≥20 fresh launches and ≥100 warm loopback API requests on current reference-class machine; cold model readiness reported separately. |
| Live local capture-to-visible feedback p95 ≤200 ms (desktop) with ≥12 accepted samples/s and preview ≥24 fps if camera supports 30 fps; worker backpressure bounded | 60 s browser profile on reference desktop with deterministic camera stream and positive/fake landmarks; record model/device, no uncontrolled queue. Mobile target ≥8 samples/s on tested reference device; disclose unverified/mobile unavailable rather than extrapolate. Validate accepted exercise replay at actual cadence; do not downsample away fast movement. |
| Video processing ≥1× real time on 30 s 720p24 synthetic CPU fixture with one worker; for annotated person footage report separately; peak worker RSS goal ≤600 MiB | Separate decode/infer/encode durations, include cold job and p95 on repeated warm jobs, CPU usage one-core normalized and host utilization. If slower, profile and justify a changed budget; never weaken timing/quality tests or claim equivalence from throughput alone. |
| Browser app shell compressed JS ≤200 KiB excluding lazy model/WASM, LCP ≤2.5 s, CLS ≤0.10, workout controls/main-thread responsiveness | Production build sizes and controlled Chromium profile on 390×844, record CPU/network settings and model load (cold/cached separately). Check responsive charts, reduced motion and keyboard behavior while inference is active. |
| No unbounded growth | ≥30 min synthetic live run, repeated start/finish/reset, at least 10 video jobs including failures/cancel; file/process/track counts return to steady state and peak-to-steady RSS/resource deltas investigated. Snapshot after warmup and end, do not infer a leak from a single early memory figure. |

## Architecture decision records

All decisions are *proposed*. A failed M0 spike changes the relevant ADR and may change scope only at the user approval boundary; it must not silently produce a degraded feature.

| ADR | Alternatives, trade-offs and decision |
|---|---|
| ADR-01 · Flask modular monolith | Current single-file Flask minimizes setup but couples request, I/O and domain. FastAPI adds typed async/OpenAPI ergonomics but does not accelerate native inference and raises migration and WSGI/ASGI ops cost. Flask factory/blueprints + schema validation + explicit ports is the low-risk move. Keep composition/short-lived I/O only; add WebSocket/ASGI only if measured push/transport needs persist. |
| ADR-02 · Browser pose + shared Python domain | Backend camera ignores remote user's device; browser JPEG ingress consumes bandwidth and duplicates sensitive raw frames; all-browser engine is private/offline but requires duplicate rules or a portable-domain rewrite. Use `getUserMedia`/WASM worker, send bounded landmarks, use native Tasks for uploads, same domain once. Highest cost is browser device/WASM compatibility; M0 spike classic vs module-worker packaging and CPU/Lite fallback. If unsupported, show unavailable and offer Analyze; never silently upload live pictures. A measured server live backend or WebRTC is a later scope decision. |
| ADR-03 · Timestamp model and native media | OpenCV frame-index/CFR estimates are easy but lose VFR/rotation/audio semantics. FFmpeg subprocess-only decode/probe is viable but piping/render timestamp alignment and interop are more complex. PyAV with proven wheels plus bounded FFmpeg/libav mux/encode gives explicit PTS and one media adapter; stand-alone process isolates native failures. Hard gate known timestamp, audio and codec fixtures before supporting formats. |
| ADR-04 · Files and bounded local worker | Thread+JSON dictionary is not recoverable. A separately managed SQLite-backed worker is enough for one host and low throughput, can cancel and retain state, simple backup. Redis/Celery requires extra queue, auth and ops without measured need. No queues hidden behind HTTP; use short DB leases and controlled native process count. |
| ADR-05 · Typed declarative rules and time-aware FSM | Arbitrary eval is flexible but unsafe/unverifiable. JSON-only authoring is interoperable but worse for exercise review; raw Pydantic/JSON Schema checks cannot ensure semantic graph correctness. YAML → strict Pydantic models + semantic validator → bounded typed predicates → immutable graph; use deterministic replay/property tests; avoid a general-purpose expression/ML engine. |
| ADR-06 · SQLite + SQLAlchemy/Alembic | Plain SQLite would be adequate for 1–2 tables, but versioned session/set/event/job migrations and a possible future PostgreSQL port justify a small explicit ORM mapping. Favor SQL query/read models where clarity wins, no generic service/repo abstraction. No PostgreSQL or WAL requirement today; auto-enable WAL only after verified patched library and contention benefit, per upstream restrictions. |
| ADR-07 · Vite + TypeScript with lean components | Jinja + vanilla JS is simplest for static pages; duplicating controller/state, accessible component reuse and typed API/worker across six screens will raise defect cost. Choose Vite/TypeScript and a small React shell (state colocated with feature, no Redux), reusable primitives and local CSS tokens. Vue/Svelte are reasonable, but no measurable benefit warrants extra migration options. Preserve one-origin Flask hosting and deep links; lazy-load workload, cap bundle, reuse accessible native controls. |
| ADR-08 · Local-first distribution, reproducible toolchain | Hosted SaaS and mobile-native are later; local WSGI + optional tested container meets privacy and portfolio needs. uv/`pyproject` lock, npm lock, patch releases within proved matrix, Ruff/type/test tooling; no Docker requirement for ordinary Windows use. Reproducible offline-after-install assets are distinct from an offline web/PWA guarantee. Third-party asset/model/license review is part of the build gate. |
| ADR-09 · Evidence-led filtering and rule-based quality | Existing average mixes joints. Time-aware EMA + phase hysteresis is a small, explainable fix with controlled lag; raw/One Euro comparison measures whether complexity helps. Calibrated 3D/fatigue or learned form requires new data and confidence calibration. No learning in approved release; contract supports future adapters. |

References inspected in Phase 1: [Flask app factories](https://flask.palletsprojects.com/en/stable/patterns/appfactories/), [Google Pose Landmarker and runtime modes](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker/python), [MDN camera secure context/permissions](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia), [PyAV time bases](https://pyav.org/docs/stable/api/time.html), [SQLite WAL constraints and reset fix](https://sqlite.org/wal.html), [OWASP file upload](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html), [WCAG 2.2](https://www.w3.org/TR/WCAG22/). The specifications support the design choices; they do not prove this application's behavior or legal compliance.
