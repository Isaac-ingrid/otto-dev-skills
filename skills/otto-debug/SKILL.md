---
name: otto-debug
description: >-
  Diagnose unknown bugs, intermittent flakes, or performance regressions by redacting secrets, constructing a tight red-capable feedback loop before hypothesizing, isolating root cause, and locking a minimal regression test within authorized scope. Use when behavior is broken, failing, or slow without a known cause (原因不明报错 / 偶发失败 / 性能回退). Do not use for implementing known-cause changes (otto-build) or designing formal verification for concurrency/state-machine races (otto-formal-verify).
license: MIT
compatibility: >-
  Host-neutral debugging runbook compatible with any CLI/code-editing agent. Relies on target project test/runtime tools; never requires external SaaS credentials or automatic remote access.
metadata:
  version: "1.0.0"
---

# otto-debug

Find real root causes using verifiable signals—not code-reading guesswork—while honoring strict permission boundaries across reading, repro execution, instrumentation, Git traversal, and fixes.

## Non-Negotiable Rules & Permission Gates

1. **Redact secrets FIRST**: Replace tokens, passwords, private keys, cookies, auth headers, and private remote URLs with `<REDACTED>` in every command, env var example, trace snippet, and report. Run approved harnesses from env vars rather than inline secrets.
2. **Gate every stage by permission**:
   - **`L0` Strict Read-Only inquiry** ("why is this failing?"): inspect source, `git status/diff/log`, and user-supplied logs only. Do **not** run side-effecting/cache-writing tests or create scratch harnesses without explicit run/temp authorization. If running a reproducer is required to progress, stop, name the exact loop command, and request permission first.
   - **Approved repro / `L1` scratch harness**: execute repro loops, trace replays, or isolated temp harnesses only after explicit user authorization to run/create temp artifacts.
   - **Approved `L2` instrumentation & fixes**: add/remove `[DEBUG-<session>]` probes and edit code only within authorized scope (`[do-not-edit]` and sibling sites checked). During cleanup, remove **only** the tags and scratch files created during this session.
   - **`L4` Git traversal (worktree, checkout, `git bisect`)**: never switch branches or run `git bisect` from `otto-debug`. With explicit `L4` authorization, hand off worktree creation/cleanup or recovery to **`otto-git`**. If commit bisection is needed, propose the known-good and known-bad commits and the repro command for the user to run in a clean, isolated worktree; do not hand off bisection itself as an `otto-git` mode.
3. **Evidence before claims**: Do **not** hypothesize fixes before running an authorized repro or explicit sampling signal, and never declare a root cause located or fixed without verified evidence. Escalate concurrency/Ack/crash-recovery races to **`otto-formal-verify`**.

## 6-Phase Diagnostic Workflow

1. **Inspect Evidence (`L0`) -> Gate & Tighten Feedback Loop**: Read [references/feedback-loops.md](references/feedback-loops.md). Design the tightest pass/fail command that reproduces the user's exact symptom, and request permission if running commands or writing temp artifacts is not yet authorized.
   - **Intermittent bugs**: When authorized to run, try stress/timing amplification (`100x` loop, tightened delays, fixed RNG seed). If it stays non-deterministic, report exact sampling pass/fail rate and uncertainty—never pretend an unproven guess is a deterministic root cause.
   - **No reproducible signal**: Stop, list what was tried, and ask the user for a redacted trace, env access, or permission to add temporary diagnostics.
2. **Minimize the Repro**: Strip unrelated inputs, steps, and config one by one until every remaining element is load-bearing for triggering the symptom.
3. **Rank 3–5 Falsifiable Hypotheses**: Write predictions as `"If X is the cause, changing Y will make symptom disappear / worsen."` Discard vague intuitions that predict nothing measurable. Share high-impact candidates before deep instrumentation if helpful.
4. **Instrument & Measure One Variable at a Time**: With authorization, use debugger/targeted assertions/`[DEBUG-<session>]` logs, or measure-then-bisect baselines for performance regressions. Change one variable per observation.
5. **Fix at Source + Lock Regression (`L2` if authorized)**:
   - Write a failing test at the true call-site seam first (if no clean seam exists, flag architectural lack of locality explicitly);
   - Fix where bad state originates rather than masking downstream symptoms, and scan sibling paths for the same defect;
   - Re-run both the new regression test and the un-minimized Phase 1 repro.
6. **Clean Up This Session's Artifacts & Handoff**: Remove only the `[DEBUG-<session>]` instrumentation and scratch artifacts created in this session, summarize verified root cause + commands run + unverified gaps, and suggest **`otto-code-review`** before committing via **`otto-git`**.

## References

- [references/feedback-loops.md](references/feedback-loops.md): Ordered loop techniques (unit seam, replay trace, differential/bisect, perf measurement) and handling intermittent flakes or un-reproducible states honestly.
