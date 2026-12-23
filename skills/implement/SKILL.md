---
name: implement
description: "Execute engineering tickets sequentially using strict Test-Driven Development (TDD), localized edits, and Ponytail anti-over-engineering defaults. Prevents scope creep, regression, and token exhaustion."
---

# Skill: Implement

Execute specification tickets iteratively with zero regressions and tight scope control.

## Execution Rules
1. **One Ticket at a Time**: Complete, verify, and lock down a ticket before starting the next.
2. **Minimal Edit Footprint**: Strictly use targeted `replace_file_content` instead of whole-file overwrites.
3. **Ponytail Full Default**: Strictly apply `/ponytail full`—prefer Python standard library, plain functions, and existing code. Keep code in the existing file while file size is `< 250 lines`.
4. **Verify As You Go**: Run discrete unit tests for the current ticket:
   ```powershell
   pytest tests/test_<module>.py -k "<test_case>" -q
   ```
5. **Indonesian Documentation**: All docstrings, inline comments, and technical log messages must be in Indonesian.
6. **No Monoliths**: Verify that no modified file exceeds 300 lines. If approaching the limit (250–300 lines), extract helpers via `/modular-refactor` using the Facade Pattern.

## Final Verification Loop (Before Declaring Done)
Run this compact 4-step gate after the last ticket and fix every failure before reporting completion:
1. **Syntax & Undefined Symbols**: `python -m py_compile <modified_files>` and `python -m pyflakes <modified_files>`.
2. **Targeted Tests**: Run the relevant `pytest <test_files> -q` suite (or a fast CLI smoke test if no unit test exists).
3. **Git Diff Scope Audit**: Run `git status -s` and `git diff --stat` to confirm zero unintended files, zero stray debug `print()`, and zero hardcoded secrets/paths.
4. **Line Budget Check**: Confirm all modified `.py` files stay `< 300 lines` (or split via Facade).
