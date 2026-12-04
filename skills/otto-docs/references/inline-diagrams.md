# Concise Inline Mermaid Diagrams

Use inline Mermaid inside technical docs when visualizing a call chain, state machine, or decision sequence avoids a wall of prose. Keep diagrams readable on both light and dark Markdown viewers.

## Supported Diagram Types & Discipline

- Prefer **`flowchart LR` / `flowchart TD`**, **`sequenceDiagram`**, **`stateDiagram-v2`**, **`classDiagram`**, or **`erDiagram`**.
- **Quote labels containing punctuation** (parentheses, brackets, colons, slashes): `A["Validate input (strict)"]` rather than `A[Validate input (strict)]`. Avoid raw HTML tags inside node text.
- **Keep diagrams compact**: Aim for `<= 12` nodes per chart; split sprawling subsystems into two clean focused diagrams rather than one tangled graph.
- **Mark handoff/advisory vs execution semantics explicitly**: Use dotted arrows (`-. "suggests" .->`) for optional/advisory transitions and solid arrows (`-->`) for deterministic runtime data/control flow.
- **Never hardcode theme-breaking hex fills** unless required—default Mermaid theme styling adapts cleanly across GitHub light and dark modes.

## Quick Verification Checklist

1. Every node label matches real codebase module/file/API names.
2. Edge labels state the exact trigger, condition, or artifact passed (not vague "handles").
3. Special characters inside labels (`()`, `[]`, `:`, `/`) are double-quoted cleanly.
