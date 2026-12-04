# Session Retrospective & Architecture Deepening Candidates

Run only when explicitly requested after completing a task or encountering friction. **Default permission is `L0` proposal only**—never edit `AGENTS.md`, review rules, hooks, or worktrees without separate user approval (`L1`/`L2`, or `otto-git` for worktree cleanup).

## Part 1: Session Retrospective (Preventive Rule of One)

1. **Ground every finding in concrete session evidence**: Read actual conversation/tool outcomes or user-specified diffs—never invent generic advice.
2. **Propose ONE high-leverage guardrail per verified failure**: Prefer deterministic checks over prose rules:
   - Repeated mechanical bug (banned API, bad path handling, broken import, schema drift) -> add a focused unit test, linter check, or CI gate.
   - True judgment call or missed project convention -> tighten one crisp pointer in `AGENTS.md` / `DESIGN.md` and prune any noisy rule already covered by automation.
3. **Check existing repo commands first**: Inspect `package.json`, `pyproject.toml`, `Makefile`, or `.github/workflows/` before inventing a new script so unwired existing checks are surfaced first.
4. **Stop gate**: Deliver the single highest-impact recommendation with exact evidence and proposed file change, then ask before editing.

## Part 2: Architecture Deepening Candidates

1. **Do NOT mistake Git churn alone for architectural defects**: Recent commit hotspots only indicate *where friction matters* (`YAGNI`), not that a module is broken. Confirm real structural friction in source:
   - Shallow pass-through wrappers failing the **deletion test** (deleting them merely moves complexity nowhere, or concentrates it clearly).
   - Understanding one behavior requires bouncing across fragmented tiny helpers lacking **locality**.
   - Hidden side-channel coupling that prevents testing through a clean public **interface** at a natural **seam**.
2. **Respect active ADRs**: Mention existing ADRs that constrain the candidate; only recommend revisiting an ADR when concrete friction justifies the cost.
3. **Stop cleanly before redesigning**: Rank the top `2–4` candidates by structural friction + caller **leverage** and ask the user which candidate (if any) to send to **`otto-spec`** or **`otto-build`**. Do not clean branches or worktrees here—delegate Git/worktree inspection and cleanup exclusively to **`otto-git`**.
