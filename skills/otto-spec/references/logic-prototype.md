# Logic-Only Throwaway Sketches (`L1` Explicitly Approved)

Use this branch **only** when paper reasoning fails to answer a non-visual logic, reducer, or state-machine question and the user explicitly approves writing an isolated throwaway sketch (`L1`).

## Strict Boundaries

- **Never UI / Visual exploration**: If the question is layout, visual direction, responsive behavior, charts, or user interaction feel, route to **`otto-ui-craft`** instead.
- **Keep completely isolated**: Place the sketch under OS temp (`$TMPDIR` / `%TEMP%`) or a clearly marked throwaway scratch file outside production import paths—never import it into production code or keep stray styling in the repo.
- **Zero persistence & zero polish**: Keep state in memory, include simple deterministic step controls or preset scenarios that expose every state transition, and print the full state after each step.
- **Clean capture on completion**: Extract only the **settled decision** (state table, invariants, type shape, or acceptance cases) back into the spec/seam contract, then remove or leave the scratch file untracked/uncommitted when handing off to `otto-build`.
