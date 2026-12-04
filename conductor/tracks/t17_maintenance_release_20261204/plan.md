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
