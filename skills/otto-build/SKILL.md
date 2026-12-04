---
name: otto-build
description: >-
  Implement agreed behavior with modular design and seam-first red-green tests; take the short direct path for small scoped edits, or slice-by-slice TDD for new modules and behavior changes. Use when implementing approved scope, writing features test-first, or refactoring cleanly (按已定范围实现 / 红绿重构 / 修已定根因). Do not use for UI visual/layout/interactive craft (otto-ui-craft), unknown failures (otto-debug), diff review (otto-code-review), or Git writes (otto-git).
license: MIT
compatibility: >-
  Host-neutral engineering workflow for any SKILL.md-compatible coding agent. Uses target repository test runners; executes serially by default without requiring subagents or external tools.
metadata:
  version: "1.0.0"
---

# otto-build

Deliver scoped, verified behavior changes cleanly. Choose the lightest path that still proves correctness (`L0`+`L2`).

## Choose Path First

| Change Scope | Path | What to Read & Run |
| :--- | :--- | :--- |
| **Small scoped edit** (1–2 known files, clear seam, low risk) | **Short Path** | Read target files + existing tests; edit directly; add/update focused test (red → green when behavior changes); run smallest relevant test/typecheck; stop. Do **not** load extra references. |
| **New module / cross-layer behavior / multi-slice** | **Vertical TDD Path** | Check `AGENTS.md` / `GLOSSARY.md` / `docs/adr/` and [references/local-recon.md](references/local-recon.md); design interface depth with [references/deep-modules.md](references/deep-modules.md); work vertically per [references/seam-tdd.md](references/seam-tdd.md). |
| **UI layout, chart UX/a11y, styling** | **Boundary Handoff** | Hand visual design, layout, and browser QA to **`otto-ui-craft`**; for mixed features, let `otto-ui-craft` lock layout/UX first, then implement pure data/state logic here. |

## Core Guardrails

- **Respect `otto-dev` & file limits**: Read `AGENTS.md` / `CLAUDE.md` first (`do-not-edit`, `high-risk`, `formal-watch`, `file-limit`, `quick-test`). Never touch `[do-not-edit]` paths without explicit approval; avoid inflating big files (default 500 existing / 400 new lines).
- **Reuse existing infrastructure & seams**: Check shared utilities in target directories before writing new helpers. Reuse existing high-leverage test seams without asking per turn; pause to confirm **only** for new public contracts, `high-risk` changes, or high-cost trade-offs.
- **Honest per-cycle testing**: In TDD, run the **smallest failing/passing test on each behavior cycle**, then run the targeted module suite at slice completion. Leave expensive full/merge gates to CI or **`otto-git`** unless requested. Never delete, skip, or weaken assertions to turn red green.
- **Serial by default (`L2` boundary)**: Execute slices serially in the active workspace. Use an already-approved, pre-prepared worktree **only** when the user explicitly authorizes parallelism and write sets, migrations, ports, and caches are strictly disjoint; delegate all worktree creation and cleanup separately to **`otto-git`** (`L4`).
- **Stop after verified delivery**: Report modified files, exact test commands run + results, and explicit unverified layers. Suggest **`otto-code-review`** next; never auto-review, auto-commit, or auto-push (`L4` belongs to **`otto-git`**).

## References (Load Only When Needed)

- [references/local-recon.md](references/local-recon.md): Fast read-only target checks (`<= 3` files direct) and stopping rules before editing.
- [references/deep-modules.md](references/deep-modules.md): Shared design vocabulary (`module`, `interface`, `depth`, `seam`, `adapter`, `leverage`, `locality`) for new or refactored modules.
- [references/seam-tdd.md](references/seam-tdd.md): Vertical tracer-bullet red-green cycle rules and test anti-patterns to avoid.
