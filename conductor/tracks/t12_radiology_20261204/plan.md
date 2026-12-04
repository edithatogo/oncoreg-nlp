# T12 implementation plan

Status: proposed; verify current base and scope before edits.

## Phase 1 — Qualification and implementation
- [ ] T12.01 Qualify CT/MRI/PET report text corpus and annotations; not raw image diagnosis; RadGraph-XL external relation baseline
- [ ] T12.02 Extract lesion anatomy, dimensions, uncertainty, comparison and date; validate cTNM evidence and disease course without inferring stage
- [ ] T12.03 Map only permitted registry fields, preserve modality and conflicts; radiologist review; independent imaging held-out evaluation

## Phase checkpoint
- [ ] T12.V Run applicable focused and integration checks; retain exact revision, result, limitations and rollback; reconcile metadata/track/PR.

Tracking: [Issue #5](https://github.com/edithatogo/oncoreg-nlp/issues/5).
