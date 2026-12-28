# T03 implementation plan

Status: proposed; verify current base and scope before edits.

## Phase 1 — Qualification and implementation
- [~] T03.01 Receive the owner-created public remote; preserve initial Apache-2.0 commit; CLI push only reviewed source after pre-transfer gates, verify remote — checkpoint: PR #14 received on main d0a3ad3f; initial source transfer was owner-directed with a recorded pre-transfer scanner limitation. Do not treat it as qualification or a standing exception.
- [~] T03.02 Verify source, shared privacy/community and native required-check names; enrol central standards by reviewed change — central registry PR #284 merged; exact entry read back from central main; consumer source/hosted gates remain open.
- [ ] T03.03 Apply zero-human-approval ruleset with checks, conversation resolution, no deletion/force push, recovery; verify actual settings
- [~] T03.04 Enable Renovate proposals and pinned reusable CI after lock/coverage/provider qualification; no automerge until proven — checkpoint: Renovate provider active: migration PR #15 observed. Keep automerge disabled and do not claim a qualified update.
- [~] T03.05 Add central conflict observer via existing generator; test bounded dedupe/proposals, private queue boundary; no remote writer — checkpoint: PR #27 received the read-only caller at 03f6838. Push and completed-workflow checks passed. Daily catch-up and proposals have separate gates.
- [ ] T03.06 Measure schedule freshness, failures, repair and dependency latency; document alert escalation

- [ ] T03.07 Verify effective community files, local declaration, private reporting, issue chooser, PR template and support; preserve inherited defaults
- [~] T03.08 Qualify signed/checksum-bound alint, advisory RepoHealth, OpenSSF Scorecard, actionlint/zizmor and security baseline before requiring stable checks; record exact tool versions — checkpoint: PR #14 privacy/community and advisory RepoHealth succeeded; ALint access blocked. Native format and Python OS failure addressed in candidate; upstream Python versions manifest confirms 3.13.5 linux x64 Ubuntu 24.04 archive. Rerun before acceptance. Do not replace inaccessible ALint with an unreviewed fork.
- [ ] T03.09 Baseline FAIR4RS and security-insights; measure provider enablement and actual results separately from configuration

## Phase checkpoint
- [ ] T03.V Run applicable focused and integration checks; retain exact revision, result, limitations and rollback; reconcile metadata/track/PR.

Tracking: [Issue #1](https://github.com/edithatogo/oncoreg-nlp/issues/1).

## Coverage qualification increment — 17 December 2026

Owning unit: T03.04, linked to repository-standards #3. See the
[synthetic Rust coverage contract](../../../docs/coverage.md).

Fresh receiving inspection at `c481de8e6b400d9723c0bb1e48b98c8e4134e3e5`
supersedes the earlier native and ALint acquisition failures for those exact bytes:
all seven push workflows passed. The
[native job](https://github.com/edithatogo/oncoreg-nlp/actions/runs/49400848870/job/152049914421)
ran Rust 1.99.1, fmt, Clippy and 25 synthetic integration tests. No coverage
generation or Codecov upload exists at that receiving commit, and no provider
check was observed. This is a bounded source/native observation, not overall
T03 or scientific acceptance.

The candidate adds source-bound LCOV generation from the existing Rust suite and
an isolated OIDC upload job. Production source, compiler pin, Cargo dependencies,
scientific inputs and auto-merge policy remain unchanged. The focused tests are
prepared before implementation; the intended hosted red checkpoint is now
observed below. Hosted green execution and final-head qualification remain
required. Do not call the candidate qualified until the
pinned pre-transfer guard, independent source/history/destination review, hosted
checks, and exact PR plus receiving-main processed-provider receipts are recorded.

### Actual PR checkpoint — hosted red observed, green pending

Draft [PR #26](https://github.com/edithatogo/oncoreg-nlp/pull/26) now records this
T03.04 work under issue #1, with the T17 maintenance dependency under issue #6.
Its initial tests-only head is `3d04a2c137061c06c5b1bb97339b768c302d4e3e`;
tree `aa5deb74f8f04685e203f78b1f311f8961f21c9d` matches the prepared tests-only
checkpoint. The implementation subsequently passed its pre-transfer review and
was received at head `d46864ad89a5b8fad26b743367c7430a62a57846`, tree
`d5597effc32b071c31cd5eaa7ba6bb0386aa1472`. Its hosted qualification remains
incomplete as recorded below.

[Source checks run 49919951841, attempt 1](https://github.com/edithatogo/oncoreg-nlp/actions/runs/49919951841)
completed with `failure`; its
[job 153855584060](https://github.com/edithatogo/oncoreg-nlp/actions/runs/49919951841/job/153855584060)
logged checkout merge `cb880880e7b5219d0e4b90e86208a806fe88611e`, whose tree
matches the tests-only head. The runner reported 43 tests and one error:
`test_coverage_report` could not import `scripts.coverage_report`, with the
expected `ModuleNotFoundError`. The other source verifier checks passed as
logged. This meets the intended red checkpoint criterion; the workflow itself
did not pass. The exact structured checkpoint is in this track's metadata.

Hosted green Python/native/coverage/security checks, processed Codecov reports
and provider-issued checks for the exact PR and receiving-main commits remain
pending. No track task, scientific gate or release acceptance is completed by
this red result.

Central coordination is draft
[repository-standards PR #558](https://github.com/edithatogo/repository-standards/pull/558)
under [repository-standards issue #3](https://github.com/edithatogo/repository-standards/issues/3).
This is cross-repository traceability, not track completion or a native sub-issue
relationship. Keep the local pre-transfer controls on every subsequent update.

### Observed native coverage acquisition failure and bounded repair

[Native run 49930207614, attempt 1](https://github.com/edithatogo/oncoreg-nlp/actions/runs/49930207614)
ran against PR head `d46864ad89a5b8fad26b743367c7430a62a57846`.
The existing synthetic job `153891477769` passed. Coverage job `153903366433`
checked out that exact head and verified the pinned release archive checksum,
then failed before coverage generation: the executable rejected the direct
`--version` argument because its first argument must be `llvm-cov`.
Upload job `153905240600` was skipped. Raw logs remain outside Git; the structured
failure and upstream parser reference are retained in metadata.

The repair adds only that required subcommand to the version probe. It preserves
Rust 1.99.1, cargo-llvm-cov 0.8.7, the release checksum, the locked synthetic suite
and all coverage/upload boundaries. Supplier source confirms the argument
contract; no local consumer development tests were run under T25. The repaired
head still requires the installed local pre-transfer guard, independent review
and a fresh hosted run. No green coverage, provider processing or receiving-main
qualification is inferred from the synthetic job or the corrected source.

## 18 December 2026 — source-bound region format

The acquisition probe is now verified on the existing pinned tool. The real
coverage job at `145a8b71322f1dd52082b7d56d44ea34a037d29a` ran all 25 Rust
integration tests, then rejected inconsistent LCOV summary counts. Its bounded
diagnostic reported 114/112 summary lines/hits versus 107/105 unique line entries;
59 Python source tests passed. The failure and the absence of any upload remain
explicit in metadata and the coverage contract.

A new tests-only checkpoint at `2a3a9158b2dc40e7899fb2509818f26b34041bb1`
completed the expected hosted red: run 50243551158, job 154961622379 executed
68 tests and recorded 53 errors including subtests, all from the missing new
normalizer or format argument. No consumer development tests ran locally.

The implementation uses the same pinned producer's Codecov JSON region fractions
and a strict schema-2 source-bound receipt. Duplicate keys, missing sources,
invalid physical line bounds, out-of-range counters and extra metadata fail
closed. Full, partial and missed line coverage remain distinct. The LCOV gate
still rejects inconsistent totals; no totals are rewritten to force acceptance.
The OIDC job validates only the same-run two-file artifact and uses an empty
network root separate from the report. Production Rust, compiler, checksum,
locked test targets and source/data permissions are unchanged.

These are evidence checkpoints within T03.04, rather than additional track tasks:

- Observed: the real LCOV rejection with bounded counts and the new hosted red.
- Required before transfer: the installed local source/history guard and independent exact-tree review.
- Required before integration: hosted Python/native/coverage green on the implementation bytes.
- Required for provider acceptance: exact PR and receiving-main processed reports plus provider statuses.

This remains T03.04 work linked to central issue #3; T03, T17 and T30 are not
completed by a source repair or by any unobserved provider result.

### Observed native stdin harness failure

[Native run 50245289031](https://github.com/edithatogo/oncoreg-nlp/actions/runs/50245289031)
at PR #26 head `ac8591773b6f22b00322649f061fa107aa4829d7` failed in
job `154967323312`: the scoped CLI invalid-argument test encountered `BrokenPipe`
while writing stdin after the child had already rejected its arguments. The
other eleven scoped candidate tests passed; dependent coverage jobs were skipped.

The bounded repair changes only the test harness to accept `BrokenPipe` from
stdin writes and propagate other write errors. Child exit, stdout and stderr
assertions, production Rust, dependencies and workflow gates remain unchanged.
Three deterministic writer tests cover complete delivery, early closure and
other errors without retries. No consumer tests ran locally under T25. This
observed failure is the red checkpoint; exact repaired-head hosted green,
pre-transfer controls and PR/receiving-main provider acceptance remain required.

### T03.05 supported conflict observation, 26 December 2026

[Run 51925758299](https://github.com/edithatogo/oncoreg-nlp/actions/runs/51925758299)
failed before creating a job on PR #27. The four preceding target events also
failed at startup. The replacement observes Native research smoke and Source
checks on completion. It retains main pushes, manual dispatch and the daily
sweep. It does not execute pull request code or write to the repository.

At `84a2e5d59611f31dc2a9c205eebc9c11c0cb6fc4`, both the
[push](https://github.com/edithatogo/oncoreg-nlp/actions/runs/51927177925)
and [workflow completion](https://github.com/edithatogo/oncoreg-nlp/actions/runs/51927245453)
passed. The [source check](https://github.com/edithatogo/oncoreg-nlp/actions/runs/51927177499)
correctly rejected a completed checkpoint counted as an extra task.
This record belongs to existing T03.05. Keep progress unchanged, require
a fresh passing source run and revert the caller separately if it regresses.

### T03.05 local proposal boundary, 28 December 2026

[Issue #1](https://github.com/edithatogo/oncoreg-nlp/issues/1) remains the
parent. The [pre-transfer steps](../../../docs/github-adoption.md#local-maintenance-proposals)
use the shared diff checker before the existing T02 review. Require exact
hosted receipts for submission and receiving main. No task progress, remote
authority or evidence level changes. Revert this guidance independently of
the read-only caller if the proposal path fails.
