# Grilling Decisions, Domain Terms & Open Decisions

## 1. Grilling Loop

1. **Trace one decision branch at a time**: Start with the highest-risk assumption or ambiguous boundary. State what you already verified in code, ask the next targeted question, and offer a concise recommended default.
2. **Don't ask answerable code questions**: Inspect existing callers, types, schemas, and `AGENTS.md` first before asking the user.
3. **Pause to verify contradictions**: When a requested behavior clashes with an existing invariant or ADR, quote exact `file:line` behavior and ask which side should win.

## 2. Lazy Domain Glossary & Strict ADR Gate

Create or update these files **only when needed** (`L1` approved):

- **`GLOSSARY.md` (single domain vocabulary, zero implementation details)**: Update only when resolving an overloaded term ("order vs shipment", "account vs tenant"). Keep module names, seams, and tests aligned with `GLOSSARY.md`.
- **`docs/adr/NNNN-<slug>.md` (sparingly)**: Offer an ADR **only when all 3 hold**:
  1. Hard to reverse later;
  2. Surprising to a future reader without context;
  3. Chosen over genuine alternatives for explicit trade-off reasons.

## 3. Open Decisions Table (When Direction Is Still Foggy)

Use this compact table in chat (or in a single approved multi-session spec) whenever exploration has not yet converged:

| ID | Open Question | Verified Code Constraint | Options & Trade-Offs | Needed to Decide |
| :--- | :--- | :--- | :--- | :--- |
| `D1` | `<decision>` | `<file:line or profile constraint>` | `A (...)` vs `B (...)` | `<owner answer / logic sketch / verify spike>` |
