# Constructing & Tightening Diagnostic Feedback Loops

A fast, sharp pass/fail signal turns debugging from guessing into systematic falsification.

## 1. Feedback Loop Ladder (Fastest Reliable Option First)

1. **Seam unit/integration test**: Drives the failing public boundary with minimal setup.
2. **CLI / API fixture replay**: Replays a captured, redacted JSON payload, stdin input, or request against the handler in isolation.
3. **Trace / event replay**: Saves an anonymized production sequence (without auth headers or secrets) and steps through the exact transition order locally.
4. **Differential / Bisect check (permission-gated)**: With run authorization, use the same input against already-available old and new versions or baseline and candidate configs. If that does not narrow the regression and Git bisection is needed, follow the [L4 Git traversal boundary](../SKILL.md#non-negotiable-rules--permission-gates).
5. **Performance timing baseline**: Uses wall-clock / profiler / query-plan measurement across N warm runs before touching any code; random logging distorts hot-path timings.
6. **Minimal browser script**: Drives real DOM/network flows headless when the defect lives in rendered UI state or browser event timing.

## 2. Tightening Criteria

Improve a slow or noisy loop before diagnosing deeply:
- **Red-capable**: Fails specifically on the user's reported symptom (not a generic crash).
- **Fast**: Runs in seconds so hypotheses iterate cleanly.
- **Deterministic**: Pin clocks, RNG seeds, temp directories, and network mocks where applicable.

## 3. Handling Intermittent Flakes & Unreproducible Bugs Honestly

- **Amplification**: Repeat `50x–100x`, tighten timeouts, or vary concurrency schedules to raise hit rate into actionable territory.
- **Protocol / interleaving root causes**: When failures involve async cancellation, retry/idempotency ordering, Ack vs persistence, or crash recovery, stop guessing with ad-hoc sleeps—document the failure mode, state variables, and invariants, then hand off verification design to **`otto-formal-verify`**.
- **Explicit uncertainty**: If a failure cannot be reproduced reliably, report exact attempts, observed sample frequencies (`e.g. 2/100 runs`), and remaining hypotheses—never fabricate a confirmed root cause or claim a "verified fix".
