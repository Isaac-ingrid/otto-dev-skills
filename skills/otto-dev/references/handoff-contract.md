# Cross-Session Handoff Contract

A handoff transfers **state, constraints, and verification pointers** so a fresh session can resume safely without reading prior transcripts or duplicating full specs, diffs, or logs.

## Rules

1. **Redaction is mandatory (`L0` safe)**: Strip tokens, secrets, raw auth headers, internal-only credentials, and full `git_preflight.py` JSON payloads containing private remote URLs. Replace sensitive literals with `<REDACTED>`.
2. **Never enable reruns by pasting secrets**: Record required env var **names** and safe retrieval method (local keychain / env file path / secret store) rather than secret values or authenticated URLs.
3. **One screen max**: Reference existing specs, ADRs, commits, or modified files by workspace-relative path instead of pasting their contents.
4. **Never infer permissions**: Ending with `Next step: <action> via <skill>` is a suggestion only; the user in the new session grants execution permission.
5. **Bind verification state honestly**: Record exact repo/worktree path, command working directory (`cwd`), Git working-tree state breakdown, and exact `HEAD`/diff state at verification time.
6. **Default to chat output**: Output the handoff block in chat under `L0`. Save to a file (such as an OS temp directory or an explicit user-chosen path) only when the user authorizes `L1` persistence.

## Canonical Handoff Template

```markdown
# Handoff: <short-title>
- Workspace & worktree: `<abs-or-named-workspace>` | worktree `<primary|secondary>` | default cwd: `<rel-cwd>`
- Repo & branch: `<repo-name>` | branch `<branch>` | base `<base-ref>` | HEAD `<short-sha>` | upstream `<upstream|none>` (ahead +<n> / behind -<m>)
- Working tree state: staged=<n>, unstaged=<n>, untracked=<n>, unmerged=<n> (note: `<clean | key modified files>`)
- Goal: <1-2 sentences stating exact objective>
- Non-goals: <explicit exclusions>
- Decided:
  - <settled choice> (see `<relative-path>` if saved)
- Open decisions: <unresolved choices blocking progress, or "None">
- Key artifacts: <comma-separated workspace-relative paths to spec/ADR/changed files only>
- Verification status:
  - Validated at: HEAD `<short-sha>` + `<clean | diff state summary>`
  - Ran & passed: `<exact command>` | cwd `<rel-path>` | requires `<L0|L2|L3>` | side effects `<none|cache|temp>` (<counts/scope>)
  - Failed / blocked: `<exact command + error>` or "None"
  - Unverified layers: <explicit gaps, e.g., E2E / production deploy / other OS>
- Env & secrets needed (names only): <e.g., `GITHUB_TOKEN` via `gh auth`, `TEST_DB_URL` from `.env.local` — never values>
- Next step: <single concrete action> (suggested skill: `<skill-name>`; requires explicit user grant in this session)
```

## Cold-Start Resume Protocol (Mandatory in New Session)

1. Check what permission class (`L0`–`L4`) the user granted in the **current** prompt before executing any command or editing files (reading a handoff implies `L0` only unless the user asks to act).
2. Compare current workspace path, `HEAD` SHA, upstream status, and `git status --short` against `Validated at` in the handoff.
3. If `HEAD` or working-tree state changed since `Validated at`, treat prior `Ran & passed` results as stale and re-verify before relying on them (only after execution permission is granted).
