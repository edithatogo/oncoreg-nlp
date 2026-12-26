# T25 implementation plan

Status: proposed. [Issue #10](https://github.com/edithatogo/oncoreg-nlp/issues/10).

## Phase 1 — Qualification and implementation
- [ ] T25.01 Record observed repository state and existing issue #1; receive reviewed source on public branch only after pre-transfer guard; keep public and Apache-2.0.
- [ ] T25.02 Adopt pinned central CI/privacy/community/health checks; qualify Rust exact toolchain, cargo fmt/clippy/test/coverage/deny and locked installs; reuse Renovate and conflict observation; no mandatory second reviewer.
- [ ] T25.03 Define workflow_dispatch contracts for plan/verify/discover/admit/acquire/qualify/benchmark/analyse/release; input allowlisted enum/manifest ID and exact SHA, never arbitrary shell or URL; run public PR CI on synthetic input without secrets.
- [ ] T25.04 Use read-only PR permissions, isolated acquisition workflow on trusted reviewed ref, scoped secrets only in approved environment, no pull_request_target checkout/execution, job timeout/concurrency and safe artifact retention.
- [ ] T25.05 Implement content-addressed dataset/source admission and no-cost policy; record fee, rights, host/cloud/redistribution permissions, privacy status, source digest and immutable revision; stop on unknown or paid requirements; metadata-only discovery allowed.
- [ ] T25.06 Stage rights-cleared downloads into user HF namespace after independent privacy review and scoped write token; verify destination file hashes, licences and dataset cards; do not mirror gated data; retain pointer when redistribution blocked.
- [ ] T25.07 Run CPU feasibility/resource pilot before bulk inference; batch/shard by stable IDs, deterministic seeds, bounded retries, quotas, restart from manifest, safe checkpoint state and non-overwriting result IDs; no GPU/paid runners without approval.
- [ ] T25.08 Publish only reviewed safe aggregate receipts; no clinical text, images, source IDs, prompts, raw outputs, private cache or unreviewed model metadata in logs/artifacts. Public runner only if rights and governance explicitly permit; otherwise hold or separately approved isolated runner.
- [~] T25.09 Capture Actions run/job IDs, source SHA, environment, tool versions, dataset/model/ontology hashes, coverage/limits and status; expose read-only summaries for ChatGPT GitHub connector; no auto-merging unverified results or release. Fixed synthetic aggregate receipt and exact replay added to existing native smoke job; hosted qualification pending.
- [ ] T25.10 Verify negative paths, unavailable compute and unavailable HF writes fail visibly; distinguish not-executed/partial/fail/pass, and recover by rerunning exact approved manifest with new attempt identity.


## Extended research acceptance
- [ ] T25.E01 Use T30 traceability and exact-head receipts for every workflow. Keep source/admission, rights, inference, artifact retention and publication separate; no auto mutation or raw dataset output from untrusted PRs.

## Phase checkpoint
- [ ] T25.V Verify applicable focused and milestone checks at exact head, retain evidence and limitations, reconcile metadata/track/PR; do not mark skipped work complete.

## T25.02 toolchain parity, 26 December 2026

PR #27 restored exact toolchain parity for native jobs and the synthetic
replay after #24. The [PR](https://github.com/edithatogo/oncoreg-nlp/actions/runs/51926789303)
and [main](https://github.com/edithatogo/oncoreg-nlp/actions/runs/51927177518)
runs passed all three jobs. [T03 metadata](../t03_github_ci_20261204/metadata.json)
records the exact commits, report hashes and provider results. The separate
source reconciliation failed on both revisions. Keep the existing T25.02
task open. This checkpoint changes no research, access or release status.
