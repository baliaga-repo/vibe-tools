---
trigger: always_on
description: Automatically sync target technical specifications and local blueprint data whenever code behavior, bugfixes, or runtime prerequisites change.
---

# Auto-Sync Specification & Blueprint Rule

1. **Check Spec Routing Table**: When modifying production code, fixing bugs, or updating runtime dependencies in any repository that defines a `Spec Routing Table` in its `AGENTS.md`, map the changed files to their target specification (`docs/specs/0XX_*.md`).
2. **Same-Turn Spec Sync**: Before finishing the turn, append or update 1-3 concise lines in the target spec (e.g., `§0` Living Master or revision notes) describing the behavioral change, fix, or prerequisite. Skip only for purely cosmetic edits (typos/formatting) with zero behavior change.
3. **New Features**: Create the next sequential spec (`0XX_<slug>.md`), register it in `docs/INDEX.md`, and summarize 1 line in the parent Living Master spec.
4. **Blueprint Refresh**: If the repository contains `docs/blueprint/sync_blueprint.py` and the change touches IPC commands, events, RPC endpoints, crates/modules, or specs, run `python docs/blueprint/sync_blueprint.py` and verify zero unexpected drift before closing the turn.
