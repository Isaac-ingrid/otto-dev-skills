---
name: otto-dev
description: >-
  Explicit-use suite navigator and session workbench for the otto-* workflow: map requests to the right specialist skill without auto-dispatching writes, generate redacted cross-window handoffs, and run on-demand unfamiliar-repo recon, primary-source research, or session retrospectives (仅在点名 otto-dev，或明确要求跨窗交接、陌生大仓只读盘点、一手源调研、会话复盘时使用). Do NOT select for routine coding, debugging, doc editing, or broad "look at this repo" questions.
license: MIT
compatibility: >-
  Host-neutral Markdown runbook for any SKILL.md-compatible coding agent. Degrades to an explicit single-session read-only pass when the host lacks isolated subagents, and functions as pure navigation documentation when the host lacks manual-only invocation locks.
metadata:
  version: "1.0.0"
---

# otto-dev

Navigation hub, redacted cross-session handoff contract, and explicit-only research/retro workbench for the 10-skill `otto-*` engineering suite. **Never auto-dispatch downstream skills or inherit write approval from upstream steps.**

## Core Guardrails

- **Navigate, do not orchestrate writes**: Suggest the next skill and pass only filtered, redacted evidence. Arrow transitions mean deliverable handoff, never automatic execution or permission inheritance.
- **Strictly honor the 5 permission classes (`L0`–`L4`)**: Infer granted permission solely from the current user prompt using [references/phase-boundaries.md](references/phase-boundaries.md). When phrasing is ambiguous, take the narrower read-only class (`L0`) and ask before writing or running side-effecting tests.
- **Read local `otto-dev` profile safely**: Follow the single-source rules in `AGENTS.md` / `CLAUDE.md` (`quick-test`, `full-test`, `merge-gate`, `high-risk`, `do-not-edit`, `heavy-build`, `formal-watch`, `file-limit`). Command entries are metadata only, never execution authorization under strict read-only prompts.
- **Redact before sharing or saving**: Strip credentials, tokens, private remote URLs, and raw auth headers. Never copy raw `git_preflight.py` JSON verbatim into handoff docs or research notes.

## Suite Navigation Map

| Need | Primary Skill | Default Permission | Expected Stop Point |
| :--- | :--- | :--- | :--- |
| Cross-session resume / suite index | **`otto-dev`** | `L0` (or `L1` if user asks to save file) | Conversation handoff block or approved file |
| Clarify ambiguity / slice decisions | **`otto-spec`** | `L0` (or approved `L1` doc / logic sketch) | Decisions + seams + acceptance criteria |
| Implement agreed scope / seam TDD | **`otto-build`** | `L0` + `L2` | Diff + test commands run + unverified list |
| Diagnose unknown failures / regressions | **`otto-debug`** | `L0` (diag) / `L0`+`L2` (approved fix) | Red-capable loop, root cause, regression test |
| Technical guides / API contracts / Mermaid | **`otto-docs`** | `L0` + doc-scope edits | Source-verified docs + link preservation |
| Diff code review | **`otto-code-review`** | `L0` + `L3` | `Reproduced` vs `Uncertain` report |
| Sweep Grid / Bounded TLA+ / E2E receipts | **`otto-formal-verify`** | `L0` + `L3` | Verification artifacts + proof boundaries |
| Visual UI / in-app charts / DevTools QA | **`otto-ui-craft`** | Mode-gated (`L0` / test-env write) | Prototypes, `DESIGN.md`, or verified UI |
| Commit / PR / Ship / Sync / Clean | **`otto-git`** | `L4` (exclusive Git writer) | Mode boundary stop (`PR`, `MERGED`, etc.) |
| Voice polish preserving facts | **`otto-humanize`** | `L0` audit or approved text edit | Revised prose or numbered revision list |

## Explicit Modes in This Skill

Run a mode **only** when the user explicitly requests that task:

1. **Suite Navigation**: State the single best specialist skill for the next action, what evidence it needs, and its default stop gate per [references/phase-boundaries.md](references/phase-boundaries.md).
2. **Cross-Session Handoff**: Output a compact, single-screen redacted summary using [references/handoff-contract.md](references/handoff-contract.md) so a fresh window can re-run exact verification checks without replaying transcript history. Write to a file only when explicitly authorized.
3. **Unfamiliar Repo Recon & Primary-Source Research**: Read [references/recon-and-research.md](references/recon-and-research.md) before scanning an unfamiliar codebase or verifying third-party specs against official sources (`L0` strict read-only by default).
4. **Session Retrospective & Architecture Deepening Candidates**: Read [references/retro-and-deepening.md](references/retro-and-deepening.md) after finishing a milestone to propose **one** concrete preventive guardrail for an observed failure and/or candidate deepening targets (`L0` proposal only; never auto-edit `AGENTS.md`, tests, or Git worktrees).

## References

- [references/phase-boundaries.md](references/phase-boundaries.md): 5 non-hierarchical permission classes, user-prompt grant matrix, stop gates, and evidence binding rules.
- [references/handoff-contract.md](references/handoff-contract.md): Single-screen cross-session handoff format, redaction rules, and re-verification triggers.
- [references/recon-and-research.md](references/recon-and-research.md): Strict read-only unfamiliar-repo inventory and primary-source verification protocol.
- [references/retro-and-deepening.md](references/retro-and-deepening.md): Failure-grounded retro rules and architecture deepening candidate selection.
