# Universal Self-Learning Bug & Architecture Patterns Archive (On-Demand Reference)

> **Usage**: Do NOT load this entire file into context. Use `grep` / `Select-String` on the index below and read only the matching 10–25 line slice when troubleshooting a related domain.

## Quick Index (5-Stack Map — Patterns 1–58)
- **`[RUST/TAURI]`** (`P31, P33, P35–36, P40–41, P44–45, P48, P50, P55`): Async `Drop` guard & Win32 clipboard relay (`31`), Webview JS/React effect clobber (`33, 41`), offline blueprints & 2-layer spec sync (`35–36`), shared LRU raw cache & custom asset dir sync (`44–45`), `portable.mode`/`Cargo.lock` (`48`), Rust DSP/atomic WAV + Python Facade (`50`), single-source generators & instant UI feedback (`55`).
- **`[NLE/RESOLVE]`** (`P15, P25, P30, P32, P37–39, P42–43, P46, P52, P54`): MediaPool `.srt` limit (`15`), `Pan`/`Tilt` proxy scale (`25`), Fusion templates & RPC commit quirk (`30, 37`), audio-only render & bin hygiene (`32, 38–39`), Still-image comp canvas vs timeline space (`42`), boot-race watchdog & sidecar respawn (`43`), strict overlay filter & post-placement SFX (`46`), ownership regex & exact template match (`52`), in-place `StyledText` mutation & `.ytt` `Pos Y < 50%` auto-anchor (`54`).
- **`[AI/CLI]`** (`P11–12, P16–19, P22, P26, P28, P34, P53, P56–58`): Multi-model ASR & duration sync (`11–12`), stale audio cache & force re-export (`16`), speaker tags/SRT ms/3-barrier `[...]`/biometric diarization (`17–19`), word timestamps & 24-bit PCM (`22, 28`), tiered cache hash (`26`), `yt-dlp` impersonation (`34`), multilingual `%TEMP%` safe staging & hard-drop (`53`), `agy` `stream-json` stdin/audio `--add-dir` (`56`), validator vs struct parser & inline ```` ``` ```` fence strip (`57`), mode-aware self-healing Smart Resume & idempotent `@handle` (`58`).
- **`[WIN/OS]`** (`P05–06, P10, P20, P29, P47, P49, P51`): Excel/`[WinError 32]` locks (`5–6`), CUDA 3-phase DLL loading (`10`), relative paths (`20`), UTF-8 `cp1252` sidecars (`29`), PS 5.1 `NativeCommandError` & pure-ASCII (`47`), incremental `robocopy /E /XO` backup (`49`), Windows `taskkill /PID /T /F` tree-kill vs pipe deadlock (`51`).
- **`[LEGACY/PY]`** (`P01–04, P07–09, P13–14, P21, P23–24, P27`): SQLite streaming ETL & PDF UDFs (`1–4`), `py_compile`/`pyflakes`, `parents[N]`, & 3-layer API keys (`7–9`), web automation & substring overlap (`13–14`), Qt6 `QSignalBlocker`, `QMovie` grid, `&` mnemonic & keyless scraper (`21, 23–24, 27`).

***

## Patterns 1–6: SQLite Streaming ETL, PDF Extraction, & Windows File Locks

1. **SQLite Streaming & Native DDL (`CREATE TABLE AS SELECT`) vs Python Loops**:
   - For large tables (>100k rows from PDF/Excel/CSV), avoid holding full lists/DataFrames in RAM or row-by-row Python transforms.
   - Use disk-backed SQLite with `PRAGMA journal_mode = WAL;` and run native DDL `CREATE TABLE [clean_tbl] AS SELECT ... FROM [raw_tbl];`.
2. **Single SQL Query & Header Name References `[COL_NAME]` vs Static Column Letters (`A, B, C`)**:
   - Avoid static Excel column letters (`A, B, C`) that shift when columns are inserted/deleted.
   - Use a single SQLite query referencing original header names in brackets (`[IDPEL]`, `[NO METER]`).
3. **SQL `TRIM()` Trap vs Python UDF `BERSIHKAN_SPASI()` on PDF-Extracted Numbers/IDs**:
   - PDF table extraction splits long strings/coordinates across lines, introducing inner spaces (e.g., `'115.2484562 2479914'`).
   - SQL `TRIM()` only strips leading/trailing spaces. Register a Python UDF stripping internal whitespace for IDs, serial numbers, and coordinates.
4. **Dynamic Dictionary UDF for Broken PDF Words vs Rigid `CASE WHEN`**:
   - Avoid huge `CASE WHEN` blocks for split words (`'Norm al'` -> `'Normal'`). Register a case-insensitive dictionary normalizer via `conn.create_function(...)`.
5. **Early File Lock Check (`[Errno 13] Permission denied`)**:
   - Before heavy transforms and before writing Excel outputs, test opening with `"a+b"`. If locked in Excel, prompt `askretrycancel` so the user can close the file without restarting.
6. **Windows SQLite Lock (`[WinError 32]`) & JSON Path Sanitization**:
   - Always close `cursor` and `conn` inside `finally` before `os.rename()`/`os.remove()` on `.db` files on Windows.
   - Normalize Windows directory paths with forward slashes (`/`) before persisting to `.json` to avoid `JSONDecodeError: Invalid \escape`.

## Patterns 7–9: Static Gates, Subprocess Paths, & API Key Fallbacks

7. **Silent Syntax & Undefined Symbol Gate (`py_compile` + `pyflakes`)**:
   - `python -m py_compile` only checks syntax AST and misses `NameError` (e.g., missing `Path`/`Union` import). Always run both `py_compile` and `pyflakes` after `.py` edits.
8. **Subprocess Path Hierarchy (`parents[N]`) & Anti-Partial Path Pollution**:
   - Nested scripts invoked as subprocesses inherit leaf `sys.path[0]` or external `cwd`, breaking hierarchical imports (`ModuleNotFoundError`).
   - Avoid chained `os.path.dirname()`; use `Path(__file__).resolve().parents[N]` and inject `sys.path` in order: (1) Project Root, (2) Package parent, (3) Module/config dirs.
9. **No Silent Import Swallowing & 3-Layer API Key Fallback**:
   - Never swallow config import errors with `except Exception: pass`.
   - Resolve API keys in 3 layers: (1) `os.environ.get(...)`, (2) project config module, (3) local key file `~/.gemini/<key_name>.txt`. API clients must run layers 1 & 3 autonomously before raising `ValueError`.

## Patterns 10–14: Windows CUDA DLLs, Multi-Model ASR, Cache Sync, & Automation

10. **Windows 3-Phase CUDA DLL Loading (CTranslate2 / Faster-Whisper)**:
    - C++ backends lazy-load CUDA DLLs (`cublas64_12.dll`, `cudnn64_9.dll`) where native `LoadLibrary` ignores isolated `site-packages/nvidia/*/bin`.
    - Execute 3 phases before inference: (1) `os.add_dll_directory(bpath)`, (2) prepend to `os.environ["PATH"]`, (3) early bind via `ctypes.CDLL(...)`.
    - Detect CUDA via `ctranslate2.get_cuda_device_count() > 0` (not `torch` if absent), and wrap lazy generator materialization in `try...except` with CPU `int8` fallback.
11. **Multi-Model ASR Feature Negotiation (No Provider Leakage)**:
    - Never hardcode provider-specific flags (e.g., `diarize: True`) in global payloads; verify capability first (`model_supports_diarization()`).
    - Without diarization, default honestly to `"SPEAKER_00"` instead of fake round-robin speaker IDs.
12. **Bidirectional Media Duration Cache Sync**:
    - Never use one-sided cache checks (`actual >= expected * 0.8`), which allow stale longer audio when a timeline is trimmed shorter.
    - Enforce two-sided tolerance: `abs(actual_dur - expected_dur) <= max(1.5, expected_dur * 0.02)`.
13. **Generic Web Automation Completion Heuristic**:
    - Avoid hardcoding domain keywords in browser polling loops. Use generic structural completeness checks (text length > 250, multi-line > 5, code fences) and auto-scroll before scanning copy buttons.
14. **Model Identifier Substring Overlap (`"scribe"` in `"transcribe"`)**:
    - Match specific model identifiers first or sanitize overlapping tokens (`"scribe" in m.replace("transcribe", "")`) to avoid misclassifying models containing `"transcribe"`.

## Patterns 15–19: NLE SDK, Subtitle Timecode, & Speaker Diarization

15. **NLE MediaPool vs Timeline Subtitle Track Limitation**:
    - `media_pool.ImportMedia()` imports `.srt` into a Media Pool bin only; it does not auto-place onto the Timeline Subtitle Track. Log explicit physical path and placement instructions.
16. **Stale Timeline Audio Cache & Media Pool Overwrite**:
    - Duration match alone misses audio content edits (muted tracks/replaced clips). Provide `--force-reexport` / UI checkbox to bypass and purge stale WAV cache, and delete old SRT clips (`DeleteClips`) before re-importing.
17. **Speaker Token Contract Normalization & SRT Millisecond Overflow**:
    - Normalize raw integer speaker fields (`{"speaker": 0}`) via `_normalize_speaker_tag()` -> `SPEAKER_00`. Never treat generic `@Speaker` as a registered voiceprint member.
    - Compute SRT milliseconds strictly from fractional seconds: `det_frac = (sec % 3600) % 60`, `ms = int(round((det_frac - int(det_frac)) * 1000))` with carry-over (`ms -> sec -> min -> hr`).
18. **3-Barrier Isolation for Bracketed Audio Events (`[...]`)**:
    - Detect via `type == "audio_event"` or `[...]`. Flush pending dialogue chunk (pre-barrier), emit isolated bracket segment with its own timestamps, and prevent standalone punctuation attachment (post-barrier).
19. **Cloud Diarization Under-Clustering & Per-Turn Biometric Refinement**:
    - Pass `num_speakers` in provider options when roster size is known.
    - Validate each speech turn individually against the voiceprint bank rather than coarse cluster stamping, and provide FFmpeg fallback when `wave.open` fails on compressed WAV headers (e.g., FLAC format code `61868`).

## Patterns 20–24: Portable Paths, Qt6 Signals, Word Timestamps, & Async Media Grids

20. **No Hardcoded Legacy Paths & Mandatory `mkdir(parents=True, exist_ok=True)`**:
    - Resolve cache/runtime dirs from `Path(__file__).resolve().parents[N]` or centralized `paths` config, never hardcoded absolute machine paths, and always call `target.parent.mkdir(parents=True, exist_ok=True)`.
21. **Qt Signal Cascade Poisoning & Explicit Apply Gate**:
    - Wrap widget restoration from cache in `QSignalBlocker(...)`.
    - Decouple exploratory UI controls (sliders/spinboxes) from destructive external API writes using an explicit Apply button; never trigger write-back inside read-sync callbacks.
22. **Local vs Cloud Word-Level Timestamps Parity**:
    - Enable `word_timestamps=True` on local ASR (`faster-whisper`), emit standardized `raw_words` (`word, start_sec, end_sec, speaker_tag, confidence`), persist `{name}_whisper_words.json` via `_full` functions, and keep legacy wrappers for backwards compatibility.
23. **Keyless Media Scraper & Qt6 `Download-Then-Play` Preview**:
    - Avoid deprecated public demo keys (`HTTP 403`); use co-located HTML anchor scraping with base-ID deduplication.
    - Download short preview clips/GIFs on a background thread to local cache for `QMediaPlayer`/`QMovie` instead of raw streaming or `QWebEngineView` (which crashes under `QT_QPA_PLATFORM=offscreen`).
24. **SSR/RSC Pagination Cap & Virtualized Async `QMovie` Grid**:
    - Inspect live HTTP responses first; parse embedded JSON state (`<script id="store-cache">`), handle absolute/relative `href`, exclude static `_s.gif`, and degrade pagination cleanly when keyless.
    - In Qt6 `QListWidget` (`IconMode`, `setUniformItemSizes(True)`): guard `QThreadPool` callbacks with a generation counter + `@Slot`, virtualize active `QMovie` instances (<= 32 visible, debounce ~80 ms, release offscreen via `stop()`, `setFileName("")`, `setDevice(None)`, `deleteLater()` to prevent Windows `[WinError 32]`), and update selection styles in O(1).

## Patterns 25–28: NLE Coordinates, Priority Filtering, Qt Cell Widgets, & 24-bit PCM

25. **NLE `Pan`/`Tilt` Scale-to-Fit & Proxy Resolution Calibration**:
    - Compensate both aspect-ratio fit fraction (`x_scale`, `y_scale`) and proxy scale (`quarter=4.0`, `half=2.0`, `original=1.0`, checking timeline setting then project setting fallback) in one helper: `Pan = (cx - cw*0.5) / (proxy_scale * x_scale)`.
26. **Tiered Entity Priority & Cache Hash Isolation**:
    - Preserve per-track entity/character metadata before batching to LLM, filter stopwords from overlap scoring, split prompt quota (e.g., 2/3 priority + 1/3 general fallback), include normalized entity in cache MD5 key, and exclude entity aliases from bare slug matching.
27. **Qt `setCellWidget` Clipped Buttons & `&` Mnemonic Escape**:
    - Use compact cell button padding (`padding: 3px 10px;`), set `verticalHeader().setDefaultSectionSize(38)`, fixed column width >= combined `sizeHint().width()` + margin, verify under `QT_QPA_PLATFORM=offscreen`, and escape `&` -> `&&` on dynamic button labels.
28. **24-bit PCM (`sampwidth=3`) Silent Corruption & Unknown Speaker Cluster Collapse**:
    - Explicitly decode `sampwidth in (2, 3, 4)` (including 24-bit sign-extension to 32-bit) and resample to `target_sr=16000` before voiceprint scoring.
    - Preserve unique ordinal labels per unknown cluster (`@Speaker_1`, `@Speaker_2`, ...) instead of collapsing all into `@Speaker_2`, and restrict host lock to registered voiceprint members only.
## Patterns 29–33: Windows UTF-8 Sidecars, NLE Fusion Templates, Async Drop Guards, Audio Render, & Webview JS

29. **Windows Subprocess JSON-RPC `cp1252` Crash (`UnicodeEncodeError`)**:
    - On Windows pipes, Python defaults to `cp1252` (`charmap`), crashing `sys.stdout.write(json.dumps(..., ensure_ascii=False))` on CJK/emoji payloads.
    - Always spawn Python sidecars with `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8`, reconfigure `stdin`/`stdout`/`stderr` to UTF-8 on startup, and write JSON lines as raw UTF-8 bytes via `sys.stdout.buffer.write(line.encode("utf-8"))`.
30. **NLE Fusion Template Placement, Dynamic Node Probing, & Media Pre-Import**:
    - Never use `InsertFusionTitleIntoTimeline("Text+")` for timestamped cues (it ignores `recordFrame` and appends sequentially); always resolve the Media Pool template clip and place via `media_pool.AppendToTimeline([{"mediaPoolItem", "trackIndex", "recordFrame", "startFrame", "endFrame"}])`.
    - Pre-import dependent media assets into a dedicated sub-bin *before* the timeline loop (restoring root folder afterwards), probe Fusion tool names flexibly (`MediaIn1` -> `MediaIn1_1` -> `GetToolList(False, "MediaIn")`), and skip missing media cleanly instead of polluting timelines with fallback markers.
31. **Tauri/Rust Async Job `Drop` Guard & 2-Step Clipboard Relay**:
    - Never rely on manual `running.store(false)` at function end; wrap every async job in an RAII `Drop` guard that resets `AtomicBool`, emits `job://active` (`0`), and emits a terminal progress event on every `Err`/`?` early exit.
    - For 2-step semi-auto browser flows, Step 1 MUST only stage assets, copy Batch 1, and open the browser (zero destructive mutations); Step 2 polls `GetClipboardSequenceNumber` (ignoring own prompt prefixes), auto-copies subsequent batches into the same chat, and executes mutations only after the final batch is captured.
32. **NLE Audio-Only Render Preset & Glob Resolution**:
    - Before rendering timeline audio to WAV, clear stale queue jobs (`DeleteAllRenderJobs()`), prefer `LoadRenderPreset("Audio Only")` (fallback iterating `("Wave", "wav", "WAV")` with `GetRenderCodecs`), try 3-way `StartRendering` signatures, raise RPC timeout (`>= 300s`), and resolve output via `glob("<base>*.wav")` since NLEs often append frame suffixes.
33. **Python Inline JS `SyntaxError` & Webview Sandbox Modal Blocking**:
    - Writing inline `<script>` inside standard Python triple-quoted strings (`"""..."""`) turns `\n` into literal newlines inside JS strings, killing the entire script block; always use Python raw strings (`r"""..."""`) and validate rendered JS with `node --check`.
    - Sandboxed `<iframe>` webviews / IDE Simple Browsers block `window.confirm()` (returning `false`) and ignore `window.alert()`; use inline DOM dialogs/toasts and check `if (document.readyState === 'loading')` before registering `DOMContentLoaded`.
34. **Subprocess Non-Zero Exit Misclassified as `CANCELLED` & Silent Log Callbacks**:
    - Never map `Ok(false)` (`status.success() == false`) to `CANCELLED`; return `CANCELLED` **only** when `cancel_flag.load(...) == true`, and capture the last `ERROR:` stderr line to surface the real subprocess failure.
    - Never pass no-op log callbacks (`|_, _| {}`) to external CLI runners (`yt-dlp`, `ffmpeg`, headless browsers); always forward logs to the app's console buffer/event stream, and reset `cancel_flag.store(false)` at the entry of every command that reads it.
35. **Tauri v2 Mixed-DPI Multi-Monitor Window Shrink (`WM_DPICHANGED`) & `inner_size` Pairing**:
    - On Windows multi-monitor setups with different DPI scales, calling `set_size` before `set_position` triggers `WM_DPICHANGED` upon moving to the target monitor, shrinking the window on every restart.
    - Always restore in order `set_position(PhysicalPosition)` -> `set_size(PhysicalSize)` -> brief settle (~120ms) + re-apply -> `maximize()` -> enable `window_restored` persistence gate afterwards. Pair `outer_position()` with `set_position()` and `inner_size()` (never `outer_size()`) with `set_size()`, validate titlebar intersection against `available_monitors()`, and ignore minimized coordinates (`<= -30000`).

## Patterns 36–38: `yt-dlp` Impersonation, Offline Interactive Blueprints, & 2-Layer Auto-Sync Spec

36. **`yt-dlp` Browser Impersonation Warning (`curl-cffi` vs Standalone Releases)**:
    - `WARNING: The extractor specified to use impersonation for this download, but no impersonate target is available.` is non-fatal (falls back to standard HTTP) and occurs when `yt-dlp` is installed via Python `pip` without optional `curl-cffi`.
    - Fix dev environments via `pip install curl-cffi` and verify targets with `yt-dlp --list-impersonate-targets`; for portable distributions, prefer official standalone GitHub Release binaries which bundle `curl_cffi` natively.
37. **Zero-Build Offline Architecture Blueprint (`file://` CORS-Free & Mobile Single-File Bundle)**:
    - Avoid 3D WebGL (`Three.js`) and raw symbol hairballs for system blueprints; use `<40 KB` 2D SVG Swimlanes + CSS `stroke-dashoffset` data-pulse animations loaded via `<script src="blueprint_data.js">` (zero `fetch()`, immune to `file://` CORS).
    - Separate auto-extracted code topology + **Drift Detection** (`unmapped_commands`, `orphan_invokes`, `unmapped_rpcs`) from curated concept cards (`lessons.json`), and emit a single-file inline HTML bundle (escaping `</script>` -> `<\/script>`) so Android/iOS mobile browsers that block sibling `.js` files render offline cleanly.
38. **2-Layer Auto-Sync Spec & Blueprint Architecture (Universal Rule + Project Routing Table)**:
    - Keep the sync rule 100% project-agnostic in shared toolkits (`auto-sync-spec.md`, zero local paths or private project names) while storing each repo's concrete `Area/File -> 0XX` **Spec Routing Table** inside its local `AGENTS.md`.
    - Trigger same-turn spec updates and `sync_blueprint.py` refreshes automatically whenever behavior, bugfixes, or runtime dependencies change, preventing documentation rot across multi-workspace workflows.

## Patterns 39–41: NLE Fusion RPC Commit Quirk, Still Headroom & Bin Hygiene, & React Effect Clobbering

39. **NLE Python RPC Fusion Comp Commit Quirk & Native `MacroOperator` Injection**:
    - Creating or mutating Fusion nodes via `tl_item.AddFusionComp()` + `comp.AddTool()` from external Python RPC can leave `COMPB_Modified = False`, causing the Edit Page to bypass the Fusion comp completely (no Fusion badge, raw unscaled/opaque image) even though Fusion Page displays it; `comp.Execute("comp:Paste(bmd.readfile(...))")` and `comp.Paste(dvr.readstring(...))` also fail silently for `MacroOperator` settings.
    - Fix: export the base comp via `tl_item.ExportFusionComp(tmp, 1)`, splice the Lua `MacroOperator` block (including `CustomData.Path.Map["Setting:"] = "Templates:\\Edit\\Effects\\"` and `InstanceInput` entries with `Page = "Controls"`) directly before `MediaOut1`, and reload via `tl_item.ImportFusionComp(tmp)` — activating Edit Page rendering and Inspector Effects controls atomically. Verify Edit Page frames headlessly with `project.ExportCurrentFrameAsStill(path)`.
40. **NLE Still Duration Cap vs Infinite Drag, Media Pool Bin Deduplication, & Playhead Append**:
    - NLEs cap initial `AppendToTimeline` duration on Still images to `Standard Still Duration` (e.g., 5s), while plain Stills drag infinitely in Edit Page and `CompoundClip`s lock drag length to their inner timeline length.
    - Fix: keep `<= still_cap` items as plain Stills (infinite drag); for `> still_cap` items, build a temporary-track `CompoundClip` with headroom (e.g., 60s) and trim via `AppendToTimeline(..., startFrame=0, endFrame=dur_f-1)`. On full batch re-insert, delete stale Media Pool bin clips after clearing timeline tracks to prevent duplicates; on playhead-insert mode (`GetCurrentTimecode` minus `GetStartTimecode`), preserve existing timeline/SFX tracks, pick a conflict-free track slot, and reuse existing Still `MediaPoolItem`s.
41. **React `useEffect` Auto-Reload Clobbering User Selections (Unstable Callback Prop Dependency)**:
    - Including an un-memoized parent callback prop (such as a logger helper) inside a `useCallback` / `useEffect` dependency list that hydrates state from disk triggers silent reloads on every parent re-render, reverting user checkbox toggles (`Select All` / `Clear`).
    - Fix: store transient callback props in a `useRef` (`logRef.current = cb`) and guard one-shot disk hydration with a `lastLoadedKeyRef` so auto-load fires strictly when the active project/document key changes.

## Patterns 42–46: NLE Still vs Compound Geometry, Boot-Race Watchdog, Shared LRU Cache, Custom Asset Sync, & Strict Overlay Filters

42. **NLE Still-Image Comp Canvas vs Timeline Space (Single Placement Owner)**:
    - Clip-level Fusion comps on non-16:9 still images inherit the **source image resolution** (`W×H`, e.g., `1080×285`), NOT the timeline resolution (`1920×1080` / `2560×1440`). Shifting a Fusion `Transform` inside a narrow still strip clips the graphic at its source DoD boundary and produces mismatched scales/positions versus 16:9 `CompoundClip`s.
    - Fix: assign **one** owner for placement. Keep Fusion animation macros neutral (`Center=(0.5, 0.5)`, `Size=1.0`, animation-only) and drive all positioning/scaling through Edit Page `Pan`/`Tilt`/`Zoom`. Unify Stills and 16:9 `CompoundClip`s to identical screen pixels by computing `zoom` and target center from the visual card dimensions (`card_w × card_h`) while dividing `dx`/`dy` by each clip's actual Edit Page fitted scale (`fw_clip / cw`, `fh_clip / ch`) and applying `proxy_scale`.
43. **NLE Boot-Race Watchdog, Sidecar Respawn on `RPC_TIMEOUT`, & Project Ready Gate**:
    - Launching a heavy GUI NLE process and polling a persistent JSON-RPC sidecar with a short `ping` timeout (e.g., `2s`) can time out while the C-API DLL initializes, leaving stale responses in the stdin/stdout pipe or firing `CreateProject`/`LoadProject` while the previous project is still loading (`-32003`).
    - Fix: use an `8s` `ping` timeout, kill and respawn the sidecar immediately on `RPC_TIMEOUT`, return an explicit `projectReady` readiness bit (verifying `ProjectManager` and `GetCurrentPage()` are active so Project Manager startup stalls surface actionable guidance), and wrap `ensure_project` in a settle+retry loop (`SaveProject()` + `GotoRootFolder()`) with a generous RPC timeout (`45s`).
44. **Cross-Tab Shared Raw Asset Cache with Deterministic TTL + LRU Pruning**:
    - When an upstream downloader fetches a large raw replay/metadata payload (100–200 MB NDJSON) into `%TEMP%` to produce a small CSV and deletes it, downstream renderers/tabs waste minutes re-downloading the exact same file.
    - Fix: copy the downloaded raw artifact once into `<shared_assets_dir>/_cache/<kind>/<id>.json` and run deterministic pruning (e.g., `14d` TTL + `2 GB` LRU cap while always preserving at least the newest file). Route all upstream/downstream consumers through one `ensure_*_in_dir` helper.
45. **Centralized Custom Asset Dir Sync Across Sidecars (Zero Hardcoded Paths)**:
    - Hardcoding repository or legacy workspace paths inside Python/media sidecars for synthesized SFX, archives, or caches breaks synchronization whenever the user relocates their custom data directory and causes duplicate files across folders.
    - Fix: derive all shared sub-paths (`rangkum_chat`, `assets/sfx`, `_cache/live_chat_raw`) from one persisted `dataAssetsDir` resolver in the host app, pass target paths explicitly in every RPC payload (e.g. `sfxDir`), and emit cross-tab sync events on folder change.
46. **Strict Overlay Item Filtering & Post-Placement Companion SFX Alignment**:
    - (a) Never identify specialized overlay clips on a shared video track using `isOverlayTrack || filenameRegex` (`OR`): arbitrary non-overlay clips (logos/watermarks) placed on that track will leak into bulk transforms. Always require strict filename/path regex matching.
    - (b) When placing companion SFX (e.g. Pop-In/Pop-Out) for multi-track visual overlays, read actual `GetStart()`/`GetEnd()` **after** all visual clips have been placed (accounting for neighbor trims) and allocate audio tracks via `IntervalTrackAllocator` so adjacent SFX never clip or overwrite each other.

## Patterns 47–50: PS 5.1 Hygiene, Portable Desktop Packaging, Incremental Cloud Backup, & Rust Port + Python Facade

47. **PowerShell 5.1 `NativeCommandError` Guard & Pure-ASCII Scripts**:
    - Under `$ErrorActionPreference = "Stop"`, Windows PowerShell 5.1 throws `NativeCommandError` whenever an external CLI (e.g., `gh repo view`, `robocopy`) writes to stderr or exits non-zero—even with `2>$null`—aborting before `$LASTEXITCODE` is checked. UTF-8 `.ps1` files without BOM also corrupt non-ASCII characters (emojis/em-dashes).
    - Fix: author `.ps1` scripts in pure ASCII, temporarily toggle `$ErrorActionPreference = "Continue"` around probing CLIs (restoring `"Stop"` immediately after capturing `$LASTEXITCODE`), treat `robocopy` exit codes `0..7` as success (`>= 8` error), avoid PS7+ operators (`&&`, `??`), and always quote paths containing `&`.
48. **Portable Desktop Packaging (`portable.mode`, `Cargo.lock` Policy, & Tiered Auto-Setup)**:
    - Requiring fresh PCs to install 4+ GB build toolchains (Rust/MSVC/Node) + 2.5 GB GPU ML wheels just to run a desktop app defeats portability. Also, unanchored `.gitignore` rules like `bin/` accidentally ignore Rust `src/bin/`, and ignoring `Cargo.lock` breaks reproducible binary builds.
    - Fix: commit `Cargo.lock`, anchor binary/build ignores (`/bin/`, `/sidecars/bin/`, `/dist_portable/`, `/.venv*/`), support a side-by-side `portable.mode` marker for app state (dev -> repo root, installed -> `%APPDATA%`), and tier first-run setup into Tier 0 (core CLIs into `./bin/`), Tier 1 (stdlib runtime), and Tier 2 (optional isolated `.venv_ml` with auto GPU/CPU choice).
49. **Safe Incremental Cloud Backup (`robocopy /E /XO`) vs Full ZIP for Pre-Compressed Media**:
    - Zipping multi-GB folders of already-compressed media (MP4/PNG/MP3/GIF) yields negligible shrinkage while forcing full multi-GB re-uploads on every tiny change.
    - Fix: use 1-way additive incremental sync (`robocopy /E /XO /FFT`, avoiding `/MIR` by default so accidental local deletions never wipe cloud backups, excluding `_cache`/`*.tmp`), paired with a tiny rolling ZIP snapshot (e.g. keep last 4) exclusively for small JSON/text config directories to preserve point-in-time rollback.
50. **Rust Porting + Python Facade Refactoring (Deterministic DSP, Atomic WAV, & Zero-Regression Re-Exports)**:
    - When porting pure logic/DSP from Python sidecars to Rust: (a) do not chase bit-parity with Python's Mersenne Twister—use a fixed-seed `xorshift32`, write RIFF WAVs atomically (`*.wav.tmp -> rename`), and keep creation idempotent (`if path.exists() { skip }`) so user-customized assets are never overwritten; (b) pass precomputed plans/paths via `#[serde(default)]` optional RPC fields so legacy callers/mocks stay green; (c) when splitting monolithic Python sidecars (`> 300` lines) via the Facade Pattern, extract inner orchestrator phases first so every submodule stays `< 300` lines, enforce one-way imports (zero circular imports), and re-export all public & private symbols in the original facade file.

## Patterns 51–55: Windows Process-Tree Stop, NLE Ownership Guards, Multilingual Safe-Mode Staging, In-Place NLE Mutation & YTT Auto-Anchor

51. **Windows Subprocess Tree Kill (`taskkill /PID /T /F`) vs `child.kill()` Pipe Deadlock**:
    - On Windows, `Child::kill()` (`TerminateProcess`) terminates only the outer wrapper PID (e.g., a PyInstaller CLI) while leaving grandchild worker processes (e.g., FFmpeg) alive holding inherited `stdout`/`stderr` pipes open—causing reader thread `.join()` calls to deadlock until the grandchild finishes naturally, making Stop buttons appear broken.
    - Fix: invoke hidden `taskkill /PID <pid> /T /F` before `child.kill()`/`wait()` so the entire process tree dies atomically and pipe reader threads exit immediately.
52. **NLE Batch Cleanup Ownership Guards & Exact Template Matching (Zero Collateral Deletion)**:
    - (a) Never bulk-delete all items on a shared NLE video track or Media Pool bin without strict asset-ownership regex matching (e.g., `chat_<id>_<hash>.png`), and always restore Media Pool active folder to root after batch import—otherwise user Compound Clips placed on that track or created while the sub-bin remained active get wiped on the next run.
    - (b) Never reuse a fallback template lookup (defaulting to a subtitle `Text+` template) for a different overlay domain: if the fallback template happens to have a `MediaIn1` node, image overlays silently turn into `Text+` clips. Use strict exact-match lookup only.
53. **LLM Safety-Filter False Positives on Raw Multilingual Attachments (Staging + Hard-Drop)**:
    - Sanitizing only the prompt while attaching raw `.txt`/`.csv` files fails when the LLM inspects attachments via Code Execution—especially when multilingual ASR hallucinations (e.g., CJK erotic tokens) co-occur with innocent age/family words, tripping hard CSAM/safety classifiers. Policy-style prompt headers (`CONTENT MODERATION GUIDELINES`) also raise classifier suspicion.
    - Fix: write sanitized copies with neutral filenames to `%TEMP%` (keeping original archives untouched), use compiled multilingual regexes (`OnceLock<Regex>`, substring matching for CJK without `\b`, compound-word redaction), **hard-drop** entire lines hitting hate/extremism or minor+sexual co-occurrence, and use neutral task framing.
54. **In-Place NLE Text Mutation & Top-Positioned Subtitle Auto-Anchor (`Pos Y < 50%`)**:
    - (a) When changing subtitle language on an already-cut/re-laid-out timeline, deleting and re-inserting clips destroys manual splits and shifts; instead, export text directly from existing timeline clips to `.srt` and mutate `StyledText` in-place via time-overlap matching (`overlap > 0.05s`) without touching clip bounds, transforms, or media inputs.
    - (b) In YouTube `.ytt` timedtext, stacking overlapping speakers downward for top-of-screen subtitles (`Pos Y < 50%`) still clips multi-line cues off the top edge if anchor `ap` stays Bottom-Center (`7`). Auto-convert bottom anchors (`6..=8`) to top anchors (`ap % 3`, e.g., `7 -> 1`) when `Pos Y < 50%`, and expose semi-transparent background opacity (`bo`) for mobile apps that drop edge shadows.
55. **Single-Source Animation Generators, Full-Path Media Pool Lookup, & Instant Async UI Feedback**:
    - (a) Keep procedural NLE macro expressions in one generator function shared by both per-clip `.comp` injection and `%APPDATA%` `.setting` templates to eliminate drift; include style version tags in rendered asset hashes and prune stale hash files on re-render.
    - (b) Match Media Pool audio/image clips by normalized full `File Path` (never basename alone) so custom user-selected assets never serve stale cached clips.
    - (c) Always set local `stepBusy` + immediate status/progress logs before long sequential headless-browser or subprocess loops so UI buttons never appear frozen or allow duplicate concurrent triggers.

## Patterns 56–58: Antigravity CLI (`agy`) `stream-json` Stdin & Audio, Validator vs Struct Parser Separation, & Mode-Aware Self-Healing Cache

56. **Antigravity CLI (`agy`) `stream-json` Stdin Delivery & Native Read-Only Audio (`--add-dir`)**:
    - Passing `-p "<prompt_arg>"` on the `agy` CLI causes `agy` to **completely ignore `stdin`**, silently dropping multi-KB piped payloads (speaker rosters, rules, candidate lists, transcripts) without error—resulting in plain unformatted outputs or empty JSON `[]`.
    - Fix: omit `-p` and invoke `agy --input-format stream-json --output-format stream-json --model <id> --disable-slash-commands --print-timeout <sec>s` (plus `--add-dir <dir>` so multimodal Gemini models natively read local `.mp3`/`.wav` chunks via `read_file` in 1 turn **without** `--dangerously-skip-permissions`), write one NDJSON line `{"event":"user","message":{"content": ...}}\n` to `stdin`, and scan stdout lines in reverse for `{"event":"result","result":{...}}`.
57. **Validator Gate vs Struct Parser Separation & Inline Markdown Fence Stripping**:
    - (a) Using the return value of a text-only validation gate (which extracts body lines to verify non-empty dialogue while discarding cue indices and `HH:MM:SS,mmm -->` timestamps) as the serialized `.srt` output produces timestamp-less files that parse back to `0` cues in downstream acoustic aligners. Use the validator strictly as a boolean gate, parse full `SrtCue` structs from the fence-stripped raw response, and serialize via `format_srt`.
    - (b) LLMs frequently close code blocks on the same line as the last sentence without a newline (`"...final line.```"`). Line-start filters (`!line.trim_start().starts_with("```")`) miss trailing inline fences and leak ```` ``` ```` into the last cue; always also strip `.trim_end().strip_suffix("```")` on every line.
58. **Mode-Aware Self-Healing Smart Resume & Idempotent `@Handle` Normalization**:
    - (a) Resume manifests (`completedRounds`) can point to corrupted or mode-stale disk artifacts—either timestamp-less files from a prior failure or plain single-speaker `.srt` chunks cached before 1-Pass Multi-Speaker labeling (`@Speaker:`) was enabled. Always validate on-disk chunk files on resume (`!parse_srt().is_empty()`, plus `cues.iter().any(|c| c.text.trim_start().starts_with('@'))` when speaker labeling is required); if invalid, auto-purge that round from the manifest and re-run self-healingly while reusing existing media chunks.
    - (b) Normalize free-form user `@handle` lists idempotently via `token.trim().trim_start_matches('@').trim()` (`raw.replace(/^@+/, "")` in JS/TS) before prepending a single `@` so copy-pasted `@@Name` typos never break speaker-roster dictionary lookups or UI chips.
