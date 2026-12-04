# Permission Classes, Stop Gates & Evidence Binding

All `otto-*` skills enforce **5 mutually independent permission classes**. They are **not** nested levels: `L3` (read-only code review) does not grant `L2` (code edits), and `L4` (Git publish) does not grant `L2` (feature edits). Downstream skill recommendations never transfer permissions across turns or handoffs.

## 1. The 5 Permission Classes

| Class | Allowed Actions | Forbidden Actions | Default Stop Point |
| :--- | :--- | :--- | :--- |
| **`L0` Strict Read-Only** | Read source/docs, `git status/diff/log`, search (`rg`/`grep`), non-writing static checks | Write temp reports, snapshots, or caches (`__pycache__`, `.pytest_cache`); run side-effecting tests; `git fetch`; edit files | Output analysis or redacted handoff in chat |
| **`L1` Artifact Draft** | Write user-approved plan, ADR, `GLOSSARY.md`, handoff file, or isolated logic sketch | Edit production code or existing test assertions; silently overwrite uncommitted edits | Present draft artifact + open questions |
| **`L2` Scoped Code & Tests** | Edit confirmed modules/tests; run targeted unit/type/lint checks (min red-green per cycle + slice suite) | Cross into unconfirmed modules, `[do-not-edit]` paths, auto-commit/push, weaken assertions | Report changed files, exact checks run, and unverified gaps |
| **`L3` Review & Formal Verify** | Independent read-only diff review; run approved isolated Sweep Grid / TLA+ checks | Silent production code fixes; treating `review_helper.py` exit `0` or `auto_fallback` history diff as gate pass | Deliver `Reproduced` / `Uncertain` findings or proof boundaries |
| **`L4` Git & External Write** | `commit`, `push`, PR/MR open/merge, issue writes, branch/worktree cleanup (exclusive to **`otto-git`**) | Bypassing `otto-git` for Git writes; treating "suggest opening PR" as approval to merge | Stop at exact mode gate (`Commit`, `PR`, `Ship`, etc.) |

## 2. User-Wording Grant Matrix

Grant permissions strictly from the **current user prompt**; default to the narrower class when ambiguous:

| User Wording Examples (EN / ZH) | Granted Classes | Explicitly Denied |
| :--- | :--- | :--- |
| "look, analyze, explain, why" / 「看看、分析、为什么、评估」 | `L0` | Any disk write or cache-writing test run |
| "write a plan / ADR / save handoff" / 「写方案、记下 ADR、保存交接单」 | `L0` + `L1` (named artifact only) | Editing production code |
| "implement, fix, refactor, add tests" / 「实现、修掉、改一下、加测试」 | `L0` + `L2` (agreed scope only) | Committing, pushing, expanding scope |
| "review this diff / audit" / 「审一下、查隐患」 | `L0` + `L3` (strict read-only unless tests OK) | Fixing code silently during review |
| "formally verify, TLA+, sweep grid" / 「做形式化验证」 | `L0` + `L3` (isolated harness) | Production feature rewrites |
| "commit, open PR, ship, sync, clean" / 「提交、提 PR、合入、同步清理」 | `L4` (via **`otto-git`** only) | Merging unless explicitly ordered (`ship`/`merge`) |
| "do it end to end" / 「全流程做完」 | Stop first: confirm exact classes and stop gates | Acting across unconfirmed boundaries |

## 3. Evidence Binding & Tool-Output Guardrails

- **Verify helper fields, not just exit code `0`**: When consulting `review_helper.py`, check `scope`, `auto_fallback`, `out_of_scope_files`, `do_not_edit_files`, and `invalid_do_not_edit`. Never treat a clean-tree `auto_fallback` historical diff as pre-implementation clearance, and never treat `--allow` as filesystem write authorization.
- **Re-verify after `HEAD` or diff changes**: Any edit made after review or approval invalidates prior verification for affected files and requires re-running targeted checks.
- **Cross-suite handoff boundaries**:
  - Visual UI layout, interactive states, responsive CSS, in-app chart ergonomics/a11y, and Chrome DevTools QA belong to **`otto-ui-craft`**, not `otto-spec` or `otto-docs`.
  - Pure prose/voice edits without changing technical facts belong to **`otto-humanize`**, not `otto-docs`.
  - Git writes and cleanup actions belong exclusively to **`otto-git`**.
