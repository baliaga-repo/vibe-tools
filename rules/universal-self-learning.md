---
trigger: always_on
description: Lean universal workflow, /swarm quota guardrails, polyglot gates, vibe_tools hygiene, and YAML frontmatter rules.
---

# Universal Self-Learning Core (Always-On)

> **Deep Bug Archive (On-Demand)**: Never paste domain bugs here. Read the 5-Stack Quick Index in `vibe_tools/references/self-learning-patterns.md` (L5–16), then grep/read only the matching `[PXX]` slice.

***

## 1. Golden 2-Prompt Flow & Raw Links
- **Stage 1 (`/grill-me`, Read-Only)**: Zero source edits (`.rs/.ts/.tsx/.py`). Scout (`>5KB` -> 1-liner pre-aggregate) -> Brain Shot #1 -> `ask_question` 1-by-1 -> draft `.md` + copy-paste reminder boxes.
- **Raw-Link Syntax**: Inside reminder boxes, NEVER write `@[path]`; ALWAYS use `[f.md](file;file:///c%3A/p/f.md)` (`:`->`%3A`, space->`%20`) and `[cmd](slashCommand;cmd)`.
- **Stage 2+3 (1-Shot Default)**: Brain Shot #2 -> `docs/specs/0XX_*.md` + `docs/INDEX.md` + `docs/tickets/0XX_*/` -> implement sequentially with Polyglot Gates (§3). *(Allow Stage 2-only split when requested.)*

## 2. `/swarm` Orchestrator & 3-Pool Quota Guardrails
- **Pools**: P1 `Neon` / `Orchestrator (Neon)` (default coord) · P2 `Carbon` / `Orchestrator (Carbon)` / `Helium` / `Hydrogen` (heavy refactor & fallback) · P3 `Claude Sonnet/Opus 5.5` (worker only — **NEVER** park Opus as Coordinator).
- **Escalation & Worker Diet**: 1–2 files -> coord solo (`0%` Claude) · multi-file -> `1x Sonnet Low` · deadlock -> `Sonnet Med`/`Opus High` (1 turn). Brief `<60L` EN, reply `<=35L` EN (diff/CLI only), **auto-`kill` immediately** after 1 reply. Claude `<=15%` -> P2 or `openrouter:tanya_openrouter`.

## 3. Polyglot Gates, Cross-Boundary & Ponytail
- **Gates by Stack**: `.rs` `cargo check/test -p <crate>` · `.ts/.tsx` `tsc --noEmit` · `.py` `py_compile + pyflakes` · IPC/event/spec `sync_blueprint.py` (+ `cargo test --workspace` & `npm --prefix ui run build` at exit).
- **Cross-Boundary**: Any Tauri command/event or sidecar JSON change MUST update Rust + TS wrapper + spec in the same turn.
- **Ponytail & Language**: `<250L` stay flat (`250–300L` Facade split); code comments/docstrings/chat in **Indonesian**, rules/skills in concise **English**.

## 4. `vibe_tools` Hygiene & Antigravity YAML
- **Public Boundary**: `vibe_tools/` has ZERO local paths, tokens, private project names, or domain modules; always `ask_question` before adding/moving files into it.
- **YAML Frontmatter**: Line 1 `---` (`trigger` + `description`), `globs: "*.py"` scalar (NEVER list), use `***` (not `---`) in body, keep `.agents/rules/` deduplicated with `vibe_tools/rules/`.
