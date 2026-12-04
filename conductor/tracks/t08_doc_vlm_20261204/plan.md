# T08 implementation plan

Status: proposed; verify current base and scope before edits.

## Phase 1 — Qualification and implementation
- [ ] T08.01 Audit Granite 258M/V2 500M/2B and alternative candidates, weights/revisions, processor and licence; qualify exact compatible environments
- [ ] T08.02 Use offline safe inference, fixed rendering and token limits; record parsing failures/omissions; normalize output to evidence contract
- [ ] T08.03 Run paired baseline comparison and table/region tests; record compute, quantisation eligibility and pretraining overlap risks

- [ ] T08.04 Test exact native inference architecture and processor support with Candle/ort/mistral.rs/llama.cpp candidates; compare against isolated reference Python; require numerical/structure equivalence before substitution

- [ ] T08.05 Qualify candidate compact document models and text/medical comparators on Actions CPU; full benchmark T23, record unavailable GPU-only models rather than claiming comparison.

## Phase checkpoint
- [ ] T08.V Run applicable focused and integration checks; retain exact revision, result, limitations and rollback; reconcile metadata/track/PR.

Tracking: [Issue #4](https://github.com/edithatogo/oncoreg-nlp/issues/4).
