# T17 implementation plan

Status: proposed; verify current base and scope before edits.

## Phase 1 — Qualification and implementation
- [ ] T17.01 Adopt central conformance, Renovate custom managers and bounded conflict observer; no duplicate controller
- [ ] T17.02 Qualify dependency review, CodeQL, Grype SBOM, Scorecard, provenance/checksums/signing by risk, separate build/publish
- [ ] T17.03 Implement weekly candidate inventories and workload SLOs; lock promotion separate from experimental inputs; bounded retries
- [ ] T17.04 Enable low-risk automerge only for explicit non-scientific paths after proven checks and owner approval; prevent policy/data/model auto-promotion
- [ ] T17.05 Prepare reviewed public source history and release rights/rollback/receipt; no automatic release or publication

- [ ] T17.06 Apply alint, RepoHealth, Scorecard, FAIR4RS, SBOM and signature checks to release candidate, address findings rather than score gaming; verify receiving main and artifact rollback

## Phase checkpoint
- [ ] T17.V Run applicable focused and integration checks; retain exact revision, result, limitations and rollback; reconcile metadata/track/PR.

Tracking: [Issue #6](https://github.com/edithatogo/oncoreg-nlp/issues/6).
