---
name: otto-spec
description: >-
  Explicit design-first gate: verify facts in existing code first, grill trade-offs and edge cases, resolve domain terms and seams, and agree observable acceptance criteria before writing production code. Trigger ONLY when the user asks to design first, spec this first, or grill assumptions (仅在用户明确要求「先定方案 / 先别实现 / design first / grill me」时使用). Do NOT trigger on broad codebase questions, routine implementation (otto-build), or UI visual prototyping (otto-ui-craft).
license: MIT
compatibility: >-
  Host-neutral Markdown workflow for any SKILL.md-compatible coding agent. Requires source inspection tools; optional interactive questioning degrades cleanly to concise numbered questions in prose when structured prompt UI is unavailable.
metadata:
  version: "1.0.0"
---

# otto-spec

Clarify requirements, lock public interfaces and test seams, and converge on verifiable acceptance criteria before touching production code.

## Core Rules

- **Verify codebase facts before asking**: Never ask the user what code does, where a symbol lives, or what conventions exist when reading source can answer it (`L0` inspect first).
- **Right-size the artifact (`L0` by default)**:
  - Small obvious edits -> propose routing directly to `otto-build` with zero spec files.
  - Routine single-session design -> resolve decisions concisely in chat without creating spec files.
  - Multi-session / cross-window work (only with user `L1` approval) -> write **one** concise Markdown spec / open-decisions doc, plus `GLOSSARY.md` or ADR files **only on demand** (skip ADRs unless hard to reverse, surprising without context, and a real trade-off).
- **Separate logic clarity from UI craft**:
  - You may build an isolated, clearly-marked **logic-only** throwaway sketch on explicit `L1` approval solely to validate complex state transitions or business rules (see [references/logic-prototype.md](references/logic-prototype.md)).
  - Any question of layout, responsive UX, styling, visual direction, or DevTools verification belongs exclusively to **`otto-ui-craft`**. Hand off the problem, candidates, settled rules, and acceptance criteria—never hand off throwaway CSS to production.
- **Stop after decision convergence**: Output the agreed scope, seams, non-goals, and acceptance criteria (`L0`/`L1`). Never start production implementation without explicit user authorization (`L2`).

## Workflow

1. **Fact-First Recon (`L0`)**:
   - Inspect target files, existing shared helpers, `GLOSSARY.md`, `docs/adr/`, and `AGENTS.md` / `CLAUDE.md` (`otto-dev` high-risk, `do-not-edit`, `formal-watch`, test commands).
   - Surface contradictions between the user's description and current code immediately.
2. **Grill Decisions & Edge Cases**:
   - Follow [references/grilling-and-domain.md](references/grilling-and-domain.md): ask concrete scenario-driven questions (one branch at a time, giving your recommended default first).
   - When the user hasn't settled direction yet, keep an explicit **Open Decisions** table instead of pretending the plan is finished.
3. **Lock Interfaces, Seams & Slices**:
   - Read [references/slicing-and-contracts.md](references/slicing-and-contracts.md): define public module interfaces, choose existing high-leverage test **seams** first, decide vertical tracer-bullet slices—or **expand-contract** phases for wide mechanical refactors—and flag high-risk state machines / concurrency protocols for **`otto-formal-verify`** validation design.
4. **Confirm Scope & Handoff Suggestion**:
   - Summarize: goal, non-goals, settled decisions, allowed path scope, seams + acceptance criteria, and any `formal-watch` / UI split.
   - Ask for go-ahead to implement via **`otto-build`** (or **`otto-ui-craft`** / **`otto-formal-verify`** where split). Never imply approval already granted.

## References

- [references/grilling-and-domain.md](references/grilling-and-domain.md): Decision-tree grilling loop, lazy `GLOSSARY.md` & 3-gate ADR triggers, and Open Decisions table format.
- [references/slicing-and-contracts.md](references/slicing-and-contracts.md): Seam selection, vertical tracer-bullet slicing vs expand-contract wide migrations, and handoff contracts to `otto-build` / `otto-ui-craft` / `otto-formal-verify`.
- [references/logic-prototype.md](references/logic-prototype.md): Explicit `L1`-approved throwaway logic/state-machine sketch rules (never visual UI prototyping).
