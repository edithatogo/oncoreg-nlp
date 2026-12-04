# T03 implementation plan

Status: proposed; verify current base and scope before edits.

## Phase 1 — Qualification and implementation
- [~] T03.01 Receive the owner-created public remote; preserve initial Apache-2.0 commit; CLI push only reviewed source after pre-transfer gates, verify remote — checkpoint: PR #14 received on main d0a3ad3f; initial source transfer was owner-directed with a recorded pre-transfer scanner limitation. Do not treat it as qualification or a standing exception.
- [~] T03.02 Verify source, shared privacy/community and native required-check names; enrol central standards by reviewed change — central registry PR #284 merged; exact entry read back from central main; consumer source/hosted gates remain open.
- [ ] T03.03 Apply zero-human-approval ruleset with checks, conversation resolution, no deletion/force push, recovery; verify actual settings
- [~] T03.04 Enable Renovate proposals and pinned reusable CI after lock/coverage/provider qualification; no automerge until proven — checkpoint: Renovate provider active: migration PR #15 observed. Keep automerge disabled and do not claim a qualified update.
- [~] T03.05 Add central conflict observer via existing generator; test bounded dedupe/proposals, private queue boundary; no remote writer — checkpoint: Exact central read-only consumer caller refreshed to merged #285 (completed-only workflow-run wakeup); hosted consumer execution pending.
- [ ] T03.06 Measure schedule freshness, failures, repair and dependency latency; document alert escalation

- [ ] T03.07 Verify effective community files, local declaration, private reporting, issue chooser, PR template and support; preserve inherited defaults
- [~] T03.08 Qualify signed/checksum-bound alint, advisory RepoHealth, OpenSSF Scorecard, actionlint/zizmor and security baseline before requiring stable checks; record exact tool versions — checkpoint: PR #14 privacy/community and advisory RepoHealth succeeded; ALint access blocked. Native format and Python OS failure addressed in candidate; upstream Python versions manifest confirms 3.13.5 linux x64 Ubuntu 24.04 archive. Rerun before acceptance. Do not replace inaccessible ALint with an unreviewed fork.
- [ ] T03.09 Baseline FAIR4RS and security-insights; measure provider enablement and actual results separately from configuration

## Phase checkpoint
- [ ] T03.V Run applicable focused and integration checks; retain exact revision, result, limitations and rollback; reconcile metadata/track/PR.

Tracking: [Issue #1](https://github.com/edithatogo/oncoreg-nlp/issues/1).
