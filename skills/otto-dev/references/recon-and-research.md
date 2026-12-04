# Unfamiliar Repo Recon & Primary-Source Research

Use these `L0` read-only workflows only when explicitly requested for an unfamiliar large codebase or out-of-repo technical fact verification.

## A. Unfamiliar Codebase Inventory (`L0`)

1. **Skip heavy scans on familiar small tasks**: If target paths are already known (`<= 3` files), do not run a repo-wide survey; inspect those files directly via `otto-spec` / `otto-build` / `otto-debug`.
2. **Read governance & profile first**: Inspect root `AGENTS.md`, `CLAUDE.md`, `DESIGN.md`, `REVIEW.md`, `package.json` / `pyproject.toml` / `Cargo.toml` / `go.mod`, and `.github/workflows/`. Extract any `otto-dev` conventions (`quick-test`, `full-test`, `merge-gate`, `high-risk`, `do-not-edit`, `formal-watch`).
3. **Map modules along real boundaries**: Use file tree + `rg` + non-writing `git log -n 15 --oneline` to map entry points, shared core helpers (to prevent reimplementation), and test commands. **Only when** the host supports isolated read-only subagents **AND parallel subagent fan-out is explicitly authorized for this task**, partition exploration along **disjoint directories** (`<= 3` parallel slices) and read targeted line ranges (`<= 150` lines per read) rather than dumping whole files; otherwise inspect serially in the current context.
4. **Deliver brief and stop**: Return top-level structure, active profile guardrails, verified entry points (`file:line`), reusable shared modules, and exact test commands without modifying files or running cache-writing test suites.

## B. Primary-Source Technical Research (`L0` / Approved `L1`)

1. **Trace claims to primary owners**: Use official docs, upstream specifications, actual dependency source code in `node_modules`/site-packages/vendor, or live tests—never stop at secondary blog summaries when verifying API guarantees or version behavior.
2. **Check installed versions first**: Verify the repo's lockfile and manifest version before reading external docs so advice matches the pinned release rather than unreleased docs.
3. **Separate observed from inferred**: Label every claim with its verified source URL or exact `file:line`, and clearly flag open unknowns or unverified behaviors.
4. **Stop gate**: Output the cited answer in chat (`L0`); save to a Markdown note only at a user-approved path (`L1`).
