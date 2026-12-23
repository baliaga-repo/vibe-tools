---
name: retro
description: "Post-implementation engineering retrospective. Evaluates agent performance, detects friction points, and refines repository rules and guardrails in AGENTS.md."
---

# Skill: Retrospective (Retro)

Evaluate a completed feature or refactoring milestone to continuously harden agent guardrails.

## Retrospective Questions
1. **Friction Points**: Where did the agent get stuck, loop, or write unnecessary boilerplate?
2. **Token Efficiency**: Was context wasted on large file dumps or uncompressed CLI logs?
3. **Spec Alignment**: Did any unnoticed regressions occur during the work?
4. **Action Items**: Concrete updates to apply to `.agents/AGENTS.md` or `vibe_tools/references/self-learning-patterns.md` to prevent similar issues in future runs.

## Instinct Extraction Format (Continuous Learning)
Skip trivial one-off typos; extract only recurring or high-cost failure modes into a dense 4-line instinct entry:
```markdown
- **Pattern (`<short-id>`)**: <1-line domain or tool context>
  - **Symptom**: <observable error or failure mode>
  - **Root Cause**: <underlying technical reason>
  - **Guardrail**: <concrete rule, check, or command to prevent recurrence>
```
- **Routing**: Put project-specific guardrails in `.agents/AGENTS.md`; put 100% universal cross-project patterns in `vibe_tools/references/self-learning-patterns.md` (never bloat `universal-self-learning.md`).
