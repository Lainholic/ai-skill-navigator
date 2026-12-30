---
name: synapse-harness
description: Hybrid code verification that combines local deterministic checks (syntax, UTF-8 encoding, ruff/mypy when installed, paired tests, smoke import, legacy model-string scan) with an optional one-shot adversarial AI cross-review. Powered by Lainholic/synapse-harness (Python 3.10+). Review requests never modify target files. Use when the user says "run the harness", "verify this before commit", "adversarially review this", or "cross-check with another model".
---

# synapse-harness (Local Check + Adversarial Cross-Review)

A skill wrapper for [**Lainholic/synapse-harness**](https://github.com/Lainholic/synapse-harness). It reduces the self-confirmation bias of an AI agent reviewing its own code by pairing **local mechanical checks** with an **adversarial AI review that runs only when the user asks for it**.

## Companion Repository
- **Repository**: https://github.com/Lainholic/synapse-harness (MIT)
- **Scripts**: `scripts/verify.py` (static verification, JSON output) and `scripts/model_sanitizer.py` (legacy LLM model-string scanner).

## 1. Operating Rules

1. **Review and edit are separate.** When the user asks to review, verify, or check, report findings only and do not modify any file. Edit and save only after an explicit fix instruction.
2. **Stage 1 runs locally right away.** After generating or editing code, or when verification is requested, run `scripts/verify.py`. It suppresses the harness's own bytecode output and compiles in a temporary directory. Cache behavior of external tools (ruff, mypy, pytest) follows their own settings.
3. **Stage 2 runs once, on explicit request only.** Call a sub-agent or an external model only when the user explicitly asks for an adversarial or cross-model review. Ordinary verification requests get Stage 1 only.
4. **Data boundary notice.** Stage 2 may send code snippets and logs to the selected model API. For private or sensitive code, confirm the organization's data governance policy first.

## 2. Procedure

### Step 1: Local Deterministic Check
Run from the repository root:
```bash
python scripts/verify.py "<target_file>"            # syntax, encoding, ruff/mypy if installed
python scripts/verify.py "<target_file>" --strict   # fail if ruff or mypy is missing
python scripts/verify.py "<target_file>" --smoke    # isolated import in a separate process
python scripts/verify.py "<target_file>" --test     # run paired test_<name>.py (pytest + JUnit XML, or unittest)
python scripts/model_sanitizer.py ./project         # scan for outdated model names
```
- If syntax or lint errors are found:
  - **Review request**: report the location and message as-is, then stop.
  - **Fix request**: patch the code based on the log and re-run verification.
- `model_sanitizer.py --fix` rewrites files. Use it only after an explicit fix instruction.

### Step 2: Adversarial Audit (Explicit Request Only, Once)
- **Focus**: unhandled exceptions, boundary conditions, resource leaks, concurrency races.
- **Rule**: look for defects first, but give each finding concrete evidence, impact, and reproduction conditions. If nothing is found, report "No confirmed defects" instead of inventing one.

### Step 3: Evidence-Grounded Synthesis
Cross-check (1) the user's original intent, (2) the actual Stage 1 output, and (3) the Stage 2 critique if it ran. Respect a passing static check, and weigh runtime-risk claims by the strength of their evidence before recommending changes.

## 3. Output Format

```markdown
### Synapse Harness Review: `<file or target>`

- **Scope**: `<target path>`
- **Stage 1 local check**: `<command run and actual result / failure details>`
- **Stage 2 extra AI review**: `<tool and model used / "skipped: not requested">`
- **Findings**:
  - `[Severity] <location>`: `<confirmed issue and evidence>`
  - `[Recommendation]`: `<suggested improvement>`
- **Limits**: `<what this check did not cover, e.g. runtime business logic, non-Python linting>`
```

## Boundaries
- **Not a security sandbox.** `--test` and `--smoke` execute Python code with the current user's privileges. Run untrusted code in a VM or container.
- **Python-focused.** JSON is checked for RFC 8259 validity; Markdown, HTML, and JS are checked for UTF-8 encoding only.
- **Scope.** Catches syntax defects, basic lint/type errors, and outdated strings. It does not replace integration testing or end-to-end QA.
