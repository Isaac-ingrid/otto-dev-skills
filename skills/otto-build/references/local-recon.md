# Fast Local Recon Before Editing

Run a quick `L0` read-only pass tailored to familiarity:

1. **Known narrow target (`<= 3` files)**: Search with `rg`/`grep` and inspect only the relevant function/line blocks (`<= 150` lines per read). Do not spawn heavy subagent surveys or repo-wide scans.
2. **Check project guardrails once**: Scan root `AGENTS.md` / `CLAUDE.md` (`otto-dev` rules), `GLOSSARY.md` (domain terminology), and local `docs/adr/` (settled constraints). Respect existing invariants.
3. **Look for reusable siblings**: Check sibling utilities/components in the same package before building duplicate validators, matchers, parsers, or formatters.
4. **Stop-loss escalation**: If reading `>= 5` files across `>= 2` directories without finding the call chain or reusable seam, pause editing, explain why a wider codebase survey is needed, and ask the user whether to run an `L0` read-only inventory via **`otto-dev`**.
