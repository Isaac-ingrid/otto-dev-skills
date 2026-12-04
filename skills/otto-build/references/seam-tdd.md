# Seam-First Vertical TDD

## Vertical Tracer Bullets (Never Horizontal Slicing)

Do **not** write every test upfront before reading/understanding the implementation behavior (horizontal slicing freezes brittle internal shapes). Instead, work one thin end-to-end vertical behavior at a time:

1. **Confirm seam**: Reuse an existing stable seam silently. Confirm with the user only when introducing a new public contract or touching `high-risk` / `formal-watch` areas.
2. **Red**: Write **one** minimal test at the public seam exercising the target behavior; use independent ground-truth expectations (spec literals or worked examples—never recompute expected values using the same formula as production code). Run the smallest test command to watch it fail for the expected reason.
3. **Green**: Write only the minimal code needed to make that test pass. Do not anticipate unrelated future slices. Re-run the smallest test command to confirm green.
4. **Targeted Suite at Slice End**: Once a behavior slice is complete, run the affected module suite (`quick-test` / scoped vitest / pytest / unittest) and static typecheck/lint if fast.

## Anti-Patterns to Reject

- **Implementation-coupled tests**: Mocking internal collaborators or asserting private helpers instead of observable interface outcomes.
- **Tautological tests**: Asserting `result == fn_logic(input)` or copying production helper logic into test setup.
- **Verification gaps on protocol code**: If a slice introduces multi-step concurrency ordering, crash recovery, idempotency, or combinatorial strategy rules beyond ordinary unit seams, flag the gap for **`otto-formal-verify`** before calling the work complete.
