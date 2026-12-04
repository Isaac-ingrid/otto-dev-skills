---
name: otto-docs
description: >-
  Author or update technical guides, API contracts, runnable source-verified examples, link-safe doc refactors, and concise inline Mermaid diagrams. Use when creating, restructuring, or verifying technical documentation accuracy including setup/API sections in README files (技术指南 / 接口文档 / 文内流程图). Do not use for wording-only prose polish keeping facts fixed (otto-humanize), full GitHub homepage visual redesign/Chrome QA (polish-github-readme), or interactive in-app charts (otto-ui-craft).
license: MIT
compatibility: >-
  Host-neutral documentation workflow for any SKILL.md-compatible coding agent. Verifies APIs and examples against local repository source and test runners; requires no external services.
metadata:
  version: "1.0.0"
---

# otto-docs

Write accurate, task-oriented technical documentation whose facts, contracts, links, and code examples stay faithful to current repository source (`L0` inspect + `L1`/`L2` approved doc edits).

## Strict Ownership Boundaries

| Deliverable / Task | Owner | Do NOT Confuse |
| :--- | :--- | :--- |
| Technical facts, API/CLI contracts, runnable setup/usage examples (including technical README sections), link preservation, concise inline Mermaid | **`otto-docs`** | Owns technical accuracy & doc architecture |
| Pure wording/de-hyping/voice cleanup on an existing draft without changing facts | **`otto-humanize`** | Never auto-chain `otto-humanize` silently unless requested |
| Full GitHub homepage showcase redesign, bilingual visual assets, Light/Dark SVGs, and Chrome layout QA | **`polish-github-readme`** | Use for homepage visual/layout upgrades; technical correctness stays source-verified |
| Interactive/responsive UI charts, dashboard UX, Chrome a11y/layout | **`otto-ui-craft`** | Metric meanings stay in project data contracts |
| Standalone brand/editorial diagrams outside code docs | Dedicated diagram skill (only if mounted in host) | Never assume unmounted diagram skills exist |

## Core Rules

1. **Source-truth before prose**: Verify every file path, CLI flag, default value, return field, and constraint in actual code before documenting it.
2. **One authoritative home per fact**: Keep a single canonical owner for each contract or behavior; other pages cross-link instead of duplicating copy that drifts.
3. **Preserve working examples & existing entry links**:
   - Check examples against real source types, compilers, or smoke tests whenever a runner exists; label clearly if unrun.
   - When moving or consolidating pages/headings, preserve anchors, update all cross-links, and keep compatibility links/redirects where external callers depend on old URLs.
4. **Match structure to deliverable**: Use selective Learn / Guides / Reference organization (see [references/docs-architecture.md](references/docs-architecture.md)) for multi-page library docs sites; **never** force a heavy 4-quadrant docs-site template onto a single README, ADR, or standalone note.
5. **Follow target file language**: Write docs in the target repository doc's language (English backbone by default unless targeting a `.zh-CN.md` or Chinese spec); reply in the user's language.

## Workflow

1. **Inspect Audience, Mode & Source (`L0`)**:
   - Read target files, existing doc conventions (`README`, `docs/`, `GLOSSARY.md`), and the live source code implementing the documented behavior.
   - Check whether the user requested a single guide/reference update or a multi-page docs architecture overhaul.
2. **Structure by Task & Reader Journey**:
   - Lead with exact capability, prerequisites, and shortest working usage (quick start -> task steps -> edge cases/contracts).
   - Add concise inline Mermaid diagrams (see [references/inline-diagrams.md](references/inline-diagrams.md)) only where graph/sequence/state structure communicates faster than prose.
3. **Verify Facts, Examples & Links Before Finishing**:
   - Run real doc/example/link checks where available; verify all Markdown relative links and heading anchors resolve; report exact verified vs unverified checks.

## References

- [references/docs-architecture.md](references/docs-architecture.md): Organizing Learn / Guides / Reference sites cleanly vs concise single-doc structure, example testing, and link/redirect preservation.
- [references/inline-diagrams.md](references/inline-diagrams.md): High-signal inline Mermaid diagram patterns (flowchart, sequence, state) that stay legible in GitHub light/dark themes.
