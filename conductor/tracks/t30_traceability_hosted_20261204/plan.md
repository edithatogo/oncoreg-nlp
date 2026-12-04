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
