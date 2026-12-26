# T30 implementation plan

Status: proposed. [Issue #10](https://github.com/edithatogo/oncoreg-nlp/issues/10).

## Phase 1 — Qualification and implementation
- [~] T30.01 Verify live repository identity/visibility, main, issue and PR inventory, exact source revision and central standards; preserve canonical remote licence, reconcile and rebase before source transfer. — checkpoint: Main d0a3ad3f verified; local source tree matches received tree. PR #15 remains open.
- [ ] T30.02 Maintain parent/child work package mapping and per-track issue references in machine register and metadata; explicit linked checklist fallback for missing native nesting, no duplicate issues; verify native relationships if provider exposes them.
- [~] T30.03 Define one-track/coherent-PR convention, stable task references, PR body with related issues, spec/plan paths, scope, test receipt and unverified gates; cross-link actual PRs after opening, use Closes only for completed issue. — checkpoint: Actual PR #14/#15 references reconciled in register and issue map; native nesting and live read-only reconciliation still pending.
- [ ] T30.04 Implement test-first read-only reconciliation on GitHub Actions using exact API snapshots and scoped read token; detect duplicate/missing track/issue/parent/PR links, stale head, closed-without-evidence and unmerged claims; bounded pagination and error handling.
- [ ] T30.05 Reuse central conformance/conflict controller and existing workflows, do not create a second writer; open candidate issues/PRs only under existing authority, keep generated drift visible and preserve privacy.
- [ ] T30.06 Verify synthetic failure cases and actual current-head Actions evidence; record unsupported native sub-issues, blocked runs and unverified rule/provider states; PR creation is not merge or acceptance.

## Phase checkpoint
- [ ] T30.V Verify focused and milestone checks, retain exact-head receipts and limitations, reconcile metadata, issue and PR; never mark skipped work complete.

## Coverage traceability checkpoint — 17 December 2026

T30.03 records actual [PR #26](https://github.com/edithatogo/oncoreg-nlp/pull/26),
owned by T03.04 under issue #1 with the T17 dependency under issue #6 and this
reconciliation under issue #10 (parent #1). Current main remains
`c481de8e6b400d9723c0bb1e48b98c8e4134e3e5`; PR #26 is open and draft. Its tests-only
checkpoint was head `3d04a2c137061c06c5b1bb97339b768c302d4e3e`, tree
`aa5deb74f8f04685e203f78b1f311f8961f21c9d`.

[Source checks run 49919951841](https://github.com/edithatogo/oncoreg-nlp/actions/runs/49919951841)
and [job 153855584060](https://github.com/edithatogo/oncoreg-nlp/actions/runs/49919951841/job/153855584060)
tested merge `cb880880e7b5219d0e4b90e86208a806fe88611e` and completed with the
intended single missing-module error. The exact red checkpoint is retained in
[T03 metadata](../t03_github_ci_20261204/metadata.json); raw logs stay outside Git.
This evidence permits advancing the prepared implementation through its existing
pre-transfer gates. It does not qualify that implementation, an observer,
provider processing, receiving main, native sub-issue edges or a completed track.

[Central PR #558](https://github.com/edithatogo/repository-standards/pull/558)
coordinates [central issue #3](https://github.com/edithatogo/repository-standards/issues/3).
Keep all green and provider gates pending until exact subsequent receipts exist;
T30 remains in progress with no additional completed tasks.

The subsequently received implementation is PR head
`d46864ad89a5b8fad26b743367c7430a62a57846`, tree
`d5597effc32b071c31cd5eaa7ba6bb0386aa1472`. Native run `49930207614`, attempt 1,
passed synthetic job `153891477769`, failed coverage job `153903366433` at the
supplier version probe after a successful checksum check, and skipped upload
job `153905240600`. The exact head/failure and supplier parser are in T03 metadata.
The bounded probe repair is not yet received or hosted-qualified. Reconcile its
actual next head and run before any green/provider/main acceptance claim.

### 26 December receipt reconciliation

PR #26 merged at `bcd57059396a9f2dfc9e6378591b5bb38fcdc73b`.
The final head and main both passed native smoke, coverage and upload.
For #26 and #27, the report digests matched the exact commit receipts,
Codecov returned complete totals and each commit had a passing patch
check or status. See the [T03 records](../t03_github_ci_20261204/metadata.json).
PR #27 still failed the separate progress check. Keep that hold until
a fresh hosted run passes. No issue, sub-issue or track was closed.
