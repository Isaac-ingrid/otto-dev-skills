# `otto-dev` Profile Specification (v1)

This specification is the single source of truth for parsing, validating, loading, and matching the project-level `otto-dev` conventions section across `otto-*` tools (`otto-code-review`, `otto-git`, and `otto-dev-skills`).

Consumers **must not** import code across sibling repositories at runtime. Instead, each consumer embeds the deterministic rules below and validates against its copy of [`fixtures/profile-fixtures.json`](./fixtures/profile-fixtures.json).

---

## 1. Purpose & Execution Authorization Boundary

- An `otto-dev` profile lets a repository declare test commands, risk paths, immutable paths, and line-growth advisories in one place.
- Command entries (`quick-test`, `full-test`, `merge-gate`) are **pure metadata**. Reading them never grants permission to execute tests, writes, or remote network calls when the user asked for strict read-only inspection.

---

## 2. File Discovery & Trusted Loading

1. **Candidate files** (checked in order at the **repository root** only; symlinks must be skipped):
   - `AGENTS.md`
   - `CLAUDE.md`
2. **Trusted ref precedence** (when operating inside a Git repository):
   - If a resolved baseline ref exists (`base_ref`), or when **no explicit `--base` was given** and commits exist (`HEAD`), consumers read `AGENTS.md` / `CLAUDE.md` from that trusted baseline ref (`base_ref`, falling back to `HEAD` when branch base like `main`/`master` cannot be resolved) first (`profile_trust: "trusted_base_ref"`). When the user passes an explicit invalid `--base`, preserve unresolved-base error/diagnostics and do not silently swap refs.
   - Only when **no** `otto-dev` section exists at the trusted baseline ref (or the repo has no commits yet) **and** no trusted candidate file hit a size-cap or read error may a consumer fall back to the working tree (`profile_trust: "untrusted_working_tree"`).
   - **Oversized or unreadable candidate files (`> 200,000` bytes or read error)**: Distinguish "file does not exist" (`missing`) from exceeding the `200,000`-byte cap (`profile_oversized:<source>`) or failing to read (`profile_read_error:<source>`). Never silently truncate a candidate file and treat its prefix as complete policy, and never fall back to the working tree to mask a trusted-ref size/read failure:
     - `otto-git` records `profile_incomplete:<count>` in `preflight_blockers` (`BLOCK_PREFLIGHT`, exit code `2`) and sets `profile_trust` to `trusted_base_ref_incomplete` (or `untrusted_working_tree_incomplete`).
     - `otto-code-review` marks `profile_trust` as `trusted_base_ref_incomplete` (or `untrusted_working_tree_incomplete`) and records the error in `profile_diagnostics`.
   - Working-tree edits to `AGENTS.md` / `CLAUDE.md` must **never** weaken `do-not-edit` or `high-risk` rules already present in the trusted baseline. Consumers should emit a diagnostic (`working_tree_profile_modified`) when a working-tree `AGENTS.md` or `CLAUDE.md` has uncommitted changes while a trusted baseline profile is active.
3. **Multi-file merge (`AGENTS.md` + `CLAUDE.md`)**:
   - Both files are inspected (never stop after `AGENTS.md` alone, so `CLAUDE.md` rules or an empty `AGENTS.md` section cannot shadow the other file).
   - **Glob keys** (`high_risk`, `do_not_edit`, `heavy_build`, `formal_watch`): fail-closed union preserving order without duplicates.
   - **Command / limit keys** (`quick_test`, `full_test`, `merge_gate`, `file_limit`): `AGENTS.md` takes precedence when both define non-empty values; if their values differ, emit a conflict entry in `profile_conflicts` (`profile_conflict:<key>(AGENTS.md!=CLAUDE.md)`).

---

## 3. Markdown Parsing Rules (`parse_dev_profile_text`)

1. **Size & encoding**: Enforce a `200,000`-byte cap per candidate file (read up to `200,001` bytes; if `> 200,000` bytes, fail closed with `profile_oversized:<source>` instead of silently truncating). Decode valid files as UTF-8 (`errors="replace"`). Strip any leading UTF-8 BOM (`\ufeff`) before processing line 1 so a file starting with `\ufeff## otto-dev` is never skipped.
2. **Fenced code blocks**: Ignore headings and list items inside fenced code blocks (`` ``` `` or `~~~`, 3+ fence chars; closing fence must match the opening fence character and have at least the opening fence length).
3. **Section matching**:
   - Match ATX headings `^(#{1,6})\s+(.*?)\s*#*\s*$`.
   - Case-insensitive markers matched as substrings of the heading title: `otto-dev`, `oil-dev`, `dev-profile`.
   - The **first** matching heading starts the section at depth `d`; the section ends at the next heading outside fences with depth `<= d`.
   - If a second matching heading appears later in the same file outside fences, keep the first section and emit diagnostic `duplicate_profile_section:<source>:<line>`.
   - If a matched section produces zero effective values across all keys and zero invalid `do-not-edit` rules (even if blank bullets like `- quick-test:` or `- file-limit:` appeared), record its `source` and emit diagnostic `empty_profile_section:<source>:<line>` (so `trusted_loader` continues inspecting the sibling file too). Any recognized bullet key with empty value also emits `empty_profile_value:<key>` (or `invalid_file_limit:` for blank `file-limit`, or `invalid_do_not_edit:empty_pattern` for `do-not-edit`).
4. **Key normalization & frozen 8 canonical keys**:
   - Match bullet lines `^\s*[-*+]\s+([^:：]+?)\s*[:：]\s*(.*)$`.
   - Strip formatting markers ``[*`_]`` and outer whitespace from the label, then `.lower()`.
   - Exact canonical mapping:
     - `quick-test`, `快测`, `快测命令` -> `quick_test` (command)
     - `full-test`, `重测`, `重测命令` -> `full_test` (command)
     - `merge-gate`, `门禁`, `合并门禁` -> `merge_gate` (command)
     - `high-risk`, `高风险`, `高风险目录` -> `high_risk` (glob)
     - `do-not-edit`, `禁改`, `禁改目录` -> `do_not_edit` (glob)
     - `heavy-build`, `重构建`, `重构建触发` -> `heavy_build` (glob)
     - `formal-watch`, `验证触发`, `形式化触发` -> `formal_watch` (glob)
     - `file-limit`, `文件上限` -> `file_limit` (integer limit)
   - **Unknown keys**: Ignore for enforcement and emit non-blocking diagnostic `unknown_profile_key:<raw_label>`.
5. **Value extraction**:
   - **Glob keys** (`high_risk`, `do_not_edit`, `heavy_build`, `formal_watch`): split the RHS on `[、,，]` outside backtick spans so empty items between consecutive/leading/trailing separators (such as `vendor/**,,locked/**`) and empty/whitespace backtick spans (`` `vendor/**`, ``, `locked/**` `` or `` ` ` ``) are **never dropped** or misaligned. Unwrap matching outer backticks per token cleanly; valid tokens stay active even when another token on the same line is invalid/empty. If a single comma-free segment contains multiple whitespace-separated backtick spans (`` `a/**` `b/**` ``), extract each span individually preserving empty/blank spans. If a segment contains an **unclosed backtick** (e.g., `` `a/**, b/** ``) or **unconsumed bare text mixed with backticks** (e.g., `` `a/**` b/** ``), keep any unambiguously closed tokens extracted before/around it, do **not** guess or silently drop the ambiguous fragment, and emit an explicit syntax error (`unclosed_backtick` or `unconsumed_bare_text`).
   - **Command / `file_limit` keys**: if backticks are balanced, extract matching `` `([^`]*)` `` spans (preserving blanks as empty errors), otherwise if unclosed emit `profile_syntax_error:<key>:unclosed_backtick`, otherwise take `[raw.strip()]` if non-empty.
   - Special fail-closed rule for `do_not_edit`: any empty/whitespace token, blank bullet (`- do-not-edit:`), or tokenizer syntax error (`unclosed_backtick`, `unconsumed_bare_text`) records an entry in `invalid_do_not_edit` so Git blocks Fail-Closed while still honoring unambiguously parsed valid tokens on the same bullet.

---

## 4. `file_limit` Validation

- Consumers enforcing per-file bloat (`otto-code-review`) accept only an unsigned positive integer with at most `6` digits (optionally followed by `行`, `line`, or `lines`, case-insensitive) in the inclusive range **`[50, 100000]`**.
- Reject negative numbers (such as `-50`), overly long/overflow integers (such as 5000 digits), zero, floats, non-numeric strings, blank bullets, or out-of-range values without raising uncaught `ValueError`: fall back to defaults (`500` existing, `400` new) and emit truncated non-blocking diagnostic `invalid_file_limit:<snippet>`.

---

## 5. Path Normalization & Glob Matching

1. **Normalization (`norm_rel`)**:
   - Replace backslashes `\` with forward slashes `/`.
   - Strip repeated leading `./` prefixes (`^(?:\./)+`). **Never** call `.lstrip("./")`, because that corrupts leading dots in `.github/**`, `.agents/**`, `.env`, etc.
2. **Matching (`match_glob(path, pattern, *, case_sensitive)`)**:
   - Trim outer whitespace on `pattern`; reject any undecidable pattern (Section 6) by returning `False`.
   - Normalize `path` and `pattern` via `norm_rel`.
   - If normalized pattern ends with `/`, append `**` (`vendor/` -> `vendor/**`).
   - Apply case policy:
     - **`case_sensitive = False` (`do-not-edit` rule)**: apply `.casefold()` to both normalized path and pattern before matching in both `otto-git` (hard block) and `otto-code-review` (`[禁改目录]` flag), so Review never misses a `do-not-edit` violation that `otto-git` will block.
     - **`case_sensitive = True` (advisory/scope rules: `high-risk`, `formal-watch`, `heavy-build`, and `--allow`)**: match case-sensitively against Git's canonical paths in both consumers.
   - Match using **bounded-time slash-segment DP** (`match(path_segments, pattern_segments)`):
     - Split normalized path and pattern on `/` into segments.
     - A standalone `**` segment matches zero or more path segments (`a/**/b` matches `a/b` and `a/x/y/b`; `**/*.tla` matches `Queue.tla` and `formal/Queue.tla`; `vendor/**` matches `vendor`, `vendor/a.py`, and `vendor/a/b.py`; arbitrarily chained `/**/` segments such as `a/**/b/**/c/**/d/**/e/**/f/**` run in $O(M \cdot K)$ with zero arbitrary cap and zero catastrophic backtracking).
     - Any non-`**` segment matches a single path segment using `fnmatch.fnmatchcase` (supporting `*`, `?`, `[...]`). Single `*` does **not** cross `/`.

---

## 6. Undecidable `do-not-edit` Rules (Fail-Closed on Git Side)

A `do-not-edit` pattern is **undecidable** if it hits any of these 5 pattern conditions (after normalizing `\` to `/`, stripping outer whitespace, and checking segments) or either of the 2 bullet tokenizer syntax errors:

1. `empty_pattern`: Empty or whitespace-only after stripping outer whitespace and leading `./` (e.g. `""`, `"   "`, `"./"`, or a bare `- do-not-edit:` bullet with no patterns).
2. `negated_pattern_unsupported`: Starts with `!` (e.g. `"!vendor/ok.py"`).
3. `absolute_path`: Raw/normalized pattern starts with `/`, `~`, or a Windows drive prefix `^[A-Za-z]:` (e.g. `"/etc/passwd"`, `"\\Windows\\System32"`, `"C:\\secret\\**"`, `"c:/secret/**"`, `"~/.ssh/**"`).
4. `parent_traversal`: Any `/`-delimited segment equals `".."` (e.g. `"../secret/**"`, `"src/../../etc/**"`, `"..\\outside"`). Note: filenames containing `..` inside a segment such as `foo..bar/x.py` are **valid**, not traversal.
5. `unclosed_bracket`: Checked **per `/`-delimited segment** using `fnmatch` class grammar (skipping optional `!`/`^` and literal leading `]` immediately after `[`): any `[` without a matching closing `]` inside the **same segment** (e.g. `"src/[abc"`, `"src/[x/y]"`, `"src/[]"`).
6. `unclosed_backtick` (bullet syntax error): An odd/unclosed backtick on a `do-not-edit` bullet (e.g. `` `a/**, b/** ``) that would otherwise swallow subsequent separators/rules.
7. `unconsumed_bare_text` (bullet syntax error): Bare text mixed outside backticks inside the same separator-free glob segment (e.g. `` `a/**` b/** `` or `` c/** `d/**` ``).

All other non-empty relative strings are treated as valid globs.

- **Consumer behavior on undecidable `do-not-edit`**:
  - **`otto-git`**: Emit `preflight_blockers` entry `invalid_do_not_edit:<count>`, set `ship_recommendation = "BLOCK_PREFLIGHT"`, and exit with code `2` (never treat an unreadable rule as "no restriction").
  - **`otto-code-review`**: Record in `profile_diagnostics` and surface a warning so the broken profile is fixed.

---

## 7. Consumer Stage Separation & Rename Rules

- **`otto-git`** owns pre-commit / pre-push / Ship hard blocking (`do-not-edit`, secrets, incomplete probes, scale brakes `>12` files / `>400` churn lines, `high-risk`, `formal-watch`). It does **not** enforce `file-limit` line bloat.
- **`otto-code-review`** owns risk classification, `--allow` scope checks, `heavy-build` rebuild hints, `formal-watch` verification prompts, and `file-limit` per-file growth advisories. It does **not** treat `--allow` or exit code `0` as filesystem write authorization.
- **Renames & Copies**:
  - For **`high-risk` / `do-not-edit` / `formal-watch` / `heavy-build`**, consumers check **both** `path` and `old_path` whenever Git reports renames or copies across staged working-tree renames and committed history (`git log --no-renames --name-only` emits both paths on renames; `git diff --find-renames` emits `R` without `-C`/`--find-copies`, so unconfigured copy operations are normally reported by Git as new target files `A` without duplicating source metadata unless copy detection is enabled).
  - For **`otto-code-review --allow`**, moving a file (`status == "renamed"`) modifies both locations, so **both** `path` and `old_path` must match `allowed`; moving a file into or out of an `--allow` subtree must be reported in `out_of_scope_files`.
