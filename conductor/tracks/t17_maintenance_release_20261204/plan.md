# T17 implementation plan

Status: proposed; verify current base and scope before edits.

## Phase 1 — Qualification and implementation
- [~] T17.01 Adopt central conformance, Renovate custom managers and bounded conflict observer; no duplicate controller — checkpoint: Central renderer candidate and live Renovate PR #15; central enrolment [repository-standards PR #284](https://github.com/edithatogo/repository-standards/pull/284) (issue #283) merged, registry entry verified; refreshed #285 caller is prepared locally; consumer transfer, receipt and live conformance pending.
- [ ] T17.02 Qualify dependency review, CodeQL, Grype SBOM, Scorecard, provenance/checksums/signing by risk, separate build/publish
- [ ] T17.03 Implement weekly candidate inventories and workload SLOs; lock promotion separate from experimental inputs; bounded retries
- [ ] T17.04 Enable low-risk automerge only for explicit non-scientific paths after proven checks and owner approval; prevent policy/data/model auto-promotion
- [ ] T17.05 Prepare reviewed public source history and release rights/rollback/receipt; no automatic release or publication

- [ ] T17.06 Apply alint, RepoHealth, Scorecard, FAIR4RS, SBOM and signature checks to release candidate, address findings rather than score gaming; verify receiving main and artifact rollback

## Phase checkpoint
- [ ] T17.V Run applicable focused and integration checks; retain exact revision, result, limitations and rollback; reconcile metadata/track/PR.

Tracking: [Issue #6](https://github.com/edithatogo/oncoreg-nlp/issues/6).

## Targeted validation policy

Keep the complete small bootstrap and native synthetic suites until baseline qualification. Do not introduce a test-selection dependency to skip a handful of fast tests. Later expensive model, parser, corpus or statistical jobs use explicit immutable inputs, grouped shards and affected-component selectors. Keep stable mandatory gate names, conservative full-suite fallback for unknown impact, and full milestone runs. No automatic retries for deterministic failures or writes; one bounded retry only for evidenced transient synthetic/read-only failures. Adopt central repair proposals after independent acceptance, not a new mutator.

## Coverage maintenance dependency — 17 December 2026

T03.04 owns the [synthetic Rust coverage increment](../../../docs/coverage.md)
under issue #1 and repository-standards #3. Preserve its separate generation,
upload, processing and receiving-main observations. The exact inspected main
`c481de8e6b400d9723c0bb1e48b98c8e4134e3e5` has passing native and maintenance
workflows but no observed coverage report/upload/provider check. The prepared
increment does not complete T17 or enable auto-merge; provider qualification and
the existing pre-transfer guard remain acceptance gates.

Draft [PR #26](https://github.com/edithatogo/oncoreg-nlp/pull/26) is the actual
consumer proposal, owned by T03.04 under issue #1 and referenced here under issue
#6 (parent issue #1). Its observed tests-only red checkpoint and pending hosted
green qualification are recorded in the [T03 plan](../t03_github_ci_20261204/plan.md)
and metadata: run `49919951841`, job `153855584060`, completed with the expected
missing `scripts.coverage_report` import error. Draft
[repository-standards PR #558](https://github.com/edithatogo/repository-standards/pull/558)
coordinates central issue #3. The red observation does not establish hosted
green, a processed provider report, receiving-main acceptance or auto-merge
eligibility. T17 remains in progress with no additional completed tasks.

Subsequent native run `49930207614` at PR head
`d46864ad89a5b8fad26b743367c7430a62a57846` passed the existing synthetic job but
failed coverage acquisition before measurement: the checksum-bound binary's
direct version probe omitted its required `llvm-cov` subcommand. The source-only
probe repair preserves the exact supplier version, compiler and frozen inputs.
T03 metadata records the failed coverage job and skipped upload; fresh repaired-
head execution, provider and receiving-main qualification remain pending.
