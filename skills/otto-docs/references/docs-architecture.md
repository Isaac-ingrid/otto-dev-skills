# Docs Architecture, Verified Examples & Link Preservation

## 1. Standalone Docs vs Multi-Page Library Sites

- **Single README / Guide / Contract Note**: Keep it focused and concise—what it solves, prerequisites, shortest working invocation/example, key flags/options, edge cases/constraints, and verification sign-off. Do **not** force multi-page Learn/Guides/Reference quadrants onto one Markdown file.
- **Multi-Page Library / SDK Docs Sites** (use selectively when restructuring full sites):
  - **Quick Start**: Shortest path from install to verified running code for one mode of use (teaches minimal concepts, links deep explanations out).
  - **Learn**: Teaches core **concepts** in prerequisite order without cyclic forward mentions.
  - **Guides**: Standalone task recipes titled how developers search for problems.
  - **Reference**: One authoritative **entry** per public export/CLI command/endpoint, kept synced with source signatures and defaults.

## 2. Single Source of Facts & Link Safety

- Keep each threshold, CLI contract, or API schema in **one home** and link from other docs with at most a one-line summary.
- When renaming files or headings inside an existing repository:
  1. Search all repository Markdown/code files for links and `#anchor` references to old targets.
  2. Update internal cross-links atomically.
  3. Add a redirect entry or compatibility stub if external bookmarks or skills rely on the old path.

## 3. Verifying Code Examples

- Never write plausible-looking code blocks from memory when real source exists.
- Verify symbol names, flags, config keys, and JSON fields directly against implementation files.
- If the repository has typecheck/lint/doc-test commands (`tsc --noEmit`, `doctest`, `pytest`, CLI `--help`), run relevant example verification when authorized (`L2`) and report any unexecuted snippets clearly.
