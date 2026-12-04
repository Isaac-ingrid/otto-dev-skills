# Seams, Slicing & Downstream Contracts

## 1. Choosing Test Seams & Module Shape

- **Prefer existing seams**: Test at the highest stable public interface (route, handler, service module boundary, CLI command) that exercises real behavior without mocking internal collaborators.
- **Avoid shallow seams**: Do not propose one-to-one wrappers just to insert mocks ("one adapter = hypothetical seam; two = real").
- **Note verification gaps early**: If the plan changes concurrency ordering, crash recovery, idempotency, Ack persistence, or a multi-dimensional rule matrix, mark a verification design handoff to **`otto-formal-verify`** before coding.

## 2. Vertical Slices vs Expand–Contract

- **Standard features -> Vertical Tracer-Bullet Slices**: Each slice cuts cleanly from entry contract through storage/state and automated seam tests, verifiable on its own within a single focused context window.
- **Wide mechanical refactors -> Expand–Contract**: When renaming a shared field/API or changing a ubiquitous signature across many callers where one direct cut leaves everything red:
  1. **Expand**: Introduce the new form alongside the old so callers stay green.
  2. **Migrate**: Convert caller batches incrementally while CI passes on every batch.
  3. **Contract**: Remove the deprecated form once zero callers remain.

## 3. Downstream Handoff Contracts (Recommendations Only)

- **To `otto-build`**: Pass agreed behavior, non-goals, exact allowed paths (and `do-not-edit` boundaries), public interface contracts, chosen test seams + acceptance checks, and verified existing helpers to reuse.
- **To `otto-ui-craft`**: Pass user job, data/state constraints, interactive requirements, and target verification criteria—**never** prescribe pixel styling or hand off throwaway CSS from a logic sketch.
- **To `otto-formal-verify`**: Pass exact invariants, failure modes/interleavings of concern, and file pointers—let `otto-formal-verify` select Sweep Grid vs Bounded TLA+ vs isolated receipt.
