<p align="right">
  <strong>English</strong> | <a href="./README.zh-CN.md">简体中文</a> | <a href="./spec/otto-dev-profile.md">Profile Spec</a>
</p>

# otto-dev-skills

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/en/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/en/hero-light.svg">
    <img src="./assets/readme/en/hero-light.svg" width="100%" alt="otto-dev-skills hero overview: five core workflow skills on the left (otto-dev, otto-spec, otto-build, otto-debug, otto-docs) and five independent L0 to L4 permission classes with no approval inheritance on the right">
  </picture>
</p>

**`otto-dev-skills` is an English-backbone engineering workflow suite for coding agents.** It packs 5 focused `SKILL.md` playbooks, 5 non-hierarchical permission classes (`L0`–`L4`), a redacted cross-session handoff contract, and the single-source `otto-dev` Profile v1 spec—shipping 0 runtime business scripts and 0 cross-repo imports.

<p align="center">
  <a href="#quick-start">Quick Start</a> |
  <a href="#five-core-workflow-skills">5 Skills</a> |
  <a href="#collaboration-and-permission-boundaries">Architecture &amp; Gates</a> |
  <a href="#usage-examples">Examples</a> |
  <a href="#shared-otto-dev-profile-v1">Profile v1</a> |
  <a href="#boundaries-privacy-and-compatibility">Boundaries</a>
</p>

## Quick Start

**Prerequisites:** Any `SKILL.md`-compatible coding agent and Python 3.10+ (standard library only, no `pip install`) for running the repository self-check.

### 1. Install the Suite

**Install via CLI (recommended):**

```bash
npx skills add Isaac-ingrid/otto-dev-skills
```

**Or clone manually** and register `otto-dev-skills/skills` in your agent's skill configuration (for example `~/.gemini/config/skills.json`, `~/.claude/skills/`, or `~/.codex/skills/`):

```bash
git clone https://github.com/Isaac-ingrid/otto-dev-skills.git
```

### 2. Verify the Suite Locally

**Strictly read-only static verification (zero writes, no bytecode cache):**

```bash
python -B scripts/verify_repo.py --skip-tests
```

**Full suite verification (includes collection unit tests):**

```bash
python -B scripts/verify_repo.py
```

*Done when:* the read-only check exits `0` with `CHECKS PASSED (skills, links/anchors, leak-scan, scripts/fixtures)`; the collection unit tests all pass and the full run exits `0` without modifying tracked files.

## Five Core Workflow Skills

| Skill | Invocation Policy | Core Scope | Default Permission |
| :--- | :--- | :--- | :--- |
| **[`otto-dev`](./skills/otto-dev/SKILL.md)** | Explicit-only (description-constrained) | Suite navigation, redacted cross-session handoff, on-demand unfamiliar-repo recon, primary-source research, and session retro | `L0` (optional approved `L1`) |
| **[`otto-spec`](./skills/otto-spec/SKILL.md)** | Explicit design-first (`design first` / `grill me` / `先定方案`) | Verify source facts before asking, grill trade-offs, lock interfaces/seams/slices, optional approved logic-only sketch | `L0` (optional approved `L1`) |
| **[`otto-build`](./skills/otto-build/SKILL.md)** | Narrow auto-trigger | Short direct path for 1–2 file edits; deep-module vocabulary and seam-first vertical TDD for new modules; serial by default | `L0` + `L2` |
| **[`otto-debug`](./skills/otto-debug/SKILL.md)** | Narrow auto-trigger | Secret-redacted tight feedback loop gated by run permission, 3–5 falsifiable hypotheses, root-cause fix, and minimal regression test | `L0` inspect (approved `L1`/`L2`) |
| **[`otto-docs`](./skills/otto-docs/SKILL.md)** | Narrow auto-trigger | Technical guides, API/CLI contracts, source-verified runnable examples, link-safe refactors, and concise inline Mermaid diagrams | `L0` + doc-scope edits |

## Collaboration and Permission Boundaries

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/en/architecture-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/en/architecture-light.svg">
    <img src="./assets/readme/en/architecture-light.svg" width="100%" alt="Three-column collaboration diagram linking explicit hub and spec skills, auto-triggered build/debug/docs skills, and standalone otto specialist repositories through advisory dotted handoffs over the shared otto-dev Profile v1 spec">
  </picture>
</p>

The 5 permission classes (`L0`–`L4`, defined in [`phase-boundaries.md`](./skills/otto-dev/references/phase-boundaries.md)) are **mutually independent, not nested levels**. `L3` (read-only code review) never grants `L2` (code edits), and suggesting a next skill never transfers write approval across turns or windows:

- **`L0` Strict Read-Only:** Inspect code, `git status/diff/log`, and output chat analysis or redacted handoffs. Never write temp files, caches, or run side-effecting tests.
- **`L1` Artifact Draft:** Write only user-named plans, ADRs, `GLOSSARY.md`, handoff files, or isolated logic sketches—never touch production code.
- **`L2` Scoped Code & Tests:** Edit confirmed modules/tests and run minimal red-green and targeted module suites. Never auto-commit or push.
- **`L3` Review & Formal Verify:** Hand off diffs to [`otto-code-review`](https://github.com/Isaac-ingrid/otto-code-review) or protocol races/state machines to [`otto-formal-verify`](https://github.com/Isaac-ingrid/otto-formal-verify).
- **`L4` Git & Release:** Delegate all commits, PRs, ships, recovery, and worktree creation/cleanup exclusively to [`otto-git`](https://github.com/Isaac-ingrid/otto-git).

### Companion Specialist Division

`otto-dev-skills` is designed with explicit role boundaries alongside 5 standalone specialist repositories (validate live host routing in a fresh session using [`evals/trigger-and-handoff.md`](./evals/trigger-and-handoff.md)):

| Deliverable / Task | Specialist Owner |
| :--- | :--- |
| Independent risk-tiered diff review & `--allow` scope checks | [`otto-code-review`](https://github.com/Isaac-ingrid/otto-code-review) |
| Sweep Grid, Bounded TLA+ with negative controls, E2E receipts | [`otto-formal-verify`](https://github.com/Isaac-ingrid/otto-formal-verify) |
| Commit, PR/MR, Ship risk brakes, Sync/Clean/Recover, worktree lifecycle | [`otto-git`](https://github.com/Isaac-ingrid/otto-git) |
| Fact-preserving prose editing & voice polish on existing drafts | [`otto-humanize`](https://github.com/Isaac-ingrid/otto-humanize) |
| Visual UI layout, in-app chart ergonomics/a11y, Chrome DevTools QA | [`otto-ui-craft`](https://github.com/Isaac-ingrid/otto-ui-craft) |

## Usage Examples

```text
# Explicit design gate before touching code (L0)
Design first: grill me on retry idempotency and seams for src/queue before editing any files.

# Scoped vertical TDD implementation (L0 + L2; stops before review/commit)
Implement the approved CSV filter helper in src/export/ test-first, reusing src/utils/format.ts.

# Redacted root-cause diagnosis (starts L0; asks before running harnesses or editing)
Diagnose why parse_config() drops nested overrides intermittently and show the minimal repro needed.

# Cross-session handoff (L0 chat output; zero raw remote URLs or secrets)
Use otto-dev to generate a redacted cross-window handoff with HEAD SHA, checks run, and open decisions.
```

## Shared `otto-dev` Profile v1

Repositories can declare one optional `## otto-dev` section in root `AGENTS.md` or `CLAUDE.md` (compatible with `oil-dev` and `dev-profile` headings). Both [`otto-git`](https://github.com/Isaac-ingrid/otto-git) and [`otto-code-review`](https://github.com/Isaac-ingrid/otto-code-review) validate their local implementations against identical copies of [`spec/fixtures/profile-fixtures.json`](./spec/fixtures/profile-fixtures.json)—keeping zero runtime cross-repo imports.

- **Trusted baseline loading:** Reads from resolved `<base_ref>` first (falling back to `HEAD` when no explicit `--base` is given), unioning `AGENTS.md` + `CLAUDE.md` globs fail-closed. Candidate files exceeding the `200,000`-byte cap or failing to read never silently truncate or fall back to the working tree (`otto-git` hard-blocks; `otto-code-review` marks `trusted_base_ref_incomplete`).
- **Deterministic matching:** Preserves leading dots (`.github/**`), runs `O(M · K)` segment-DP for arbitrarily chained `/**/`, validates bracket classes per path segment, applies case-insensitive blocking on `do-not-edit`, and fails closed in `otto-git` on undecidable patterns or unclosed/mixed backtick syntax errors.
- **Metadata only:** Command fields (`quick-test`, `full-test`, `merge-gate`) never grant execution permission under strict `L0` read-only instructions.

<details>
<summary><strong>Optional: example AGENTS.md otto-dev block (click to expand)</strong></summary>

```markdown
## Dev Conventions (otto-dev)
- quick-test: `pnpm test --run`
- full-test: `pnpm -r test`
- merge-gate: `pnpm lint && pnpm test`
- high-risk: `src/auth/**`, `src/storage/**`
- do-not-edit: `vendor/**`, `.github/workflows/**`
- heavy-build: `packages/protocol/**`
- formal-watch: `src/protocol/**`
- file-limit: 500
```

See the full normative contract in [`spec/otto-dev-profile.md`](./spec/otto-dev-profile.md).

</details>

## Boundaries, Privacy and Compatibility

- **When to use:** You want explicit permission stop gates, testable seams, redacted cross-window resumption, and a single project profile shared with `otto-code-review` and `otto-git`.
- **Not a fit for:** Autonomous end-to-end "code + merge while unattended" pipelines, visual UI prototyping (use [`otto-ui-craft`](https://github.com/Isaac-ingrid/otto-ui-craft)), or GitHub homepage SVG redesigns (use [`polish-github-readme`](https://github.com/Isaac-ingrid/polish-github-readme)).
- **Host explicit-invocation note:** Hosts whose `SKILL.md` frontmatter supports only `name` and `description` cannot hard-lock manual-only triggers in metadata. `otto-dev` and `otto-spec` enforce explicit boundaries via narrowed descriptions; verify live routing in a fresh host session with [`evals/trigger-and-handoff.md`](./evals/trigger-and-handoff.md) (20 positives, 8 negatives, 2 cold-start handoffs, 5 blind natural-language probes).
- **Local-first & privacy:** All verification scripts run offline with Python 3.10+ stdlib only and send zero code outside your active agent session. Handoff templates redact tokens, private remote URLs, and raw auth headers, recording env var names only.
- **Verification scope:** The collection unit tests, `verify_repo.py`, and isolated local runs without sibling repositories are verified on Windows (Python 3.10+); macOS, Linux, and fresh-session live host routing await hardware/session verification.

<details>
<summary><strong>Repository layout (click to expand)</strong></summary>

To update the paired artwork, see [README SVG theme checks](./assets/readme/THEME.md).

```text
otto-dev-skills/
├── README.md / README.zh-CN.md      # Bilingual repository homepages
├── LICENSE                          # MIT License
├── assets/readme/
│   ├── THEME.md / dark-palette.json # Reproducible light-to-dark SVG theme map & check
│   └── {en,zh-CN}/                  # Adaptive light/dark SVGs (pinned prussian-indigo palette)
├── spec/
│   ├── otto-dev-profile.md          # Single-source otto-dev Profile v1 contract
│   └── fixtures/profile-fixtures.json # Cross-repo behavioral test fixtures
├── skills/
│   ├── otto-dev/                    # Hub, permission gates, handoff, recon/research, retro
│   ├── otto-spec/                   # Facts-first grilling, seams/slices, logic-only sketch
│   ├── otto-build/                  # Short path, deep modules, seam-first vertical TDD
│   ├── otto-debug/                  # Redacted gated feedback loops & root-cause regression
│   └── otto-docs/                   # Technical guides, verified examples, inline Mermaid
├── evals/trigger-and-handoff.md     # Bilingual positive, negative, handoff & blind probes
├── scripts/verify_repo.py           # Zero-dependency structure, links, leak & hash verifier
└── tests/test_collection.py         # Suite regression tests
```

</details>

## License

[MIT](./LICENSE)
