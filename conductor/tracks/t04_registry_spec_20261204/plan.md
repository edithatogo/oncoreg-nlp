# T04 implementation plan

Status: proposed; verify current base and scope before edits.

## Phase 1 — Qualification and implementation
- [ ] T04.01 Retrieve official current forms, dictionaries, tumour protocols and reporting rules; rights/version inventory
- [ ] T04.02 Map registry-required vs optional clinical facts, report-level vs case-level, provenance, notifiable and uncertain rules; oncology/registry review
- [ ] T04.03 Define typed evidence objects, assertion state, specimen/lesion and amendment links; test JSON and code contracts
- [ ] T04.04 Specify primary endpoint, estimand, sampling, adjudication and analysis plan; register only after review; freeze test labels before experiments

- [ ] T04.05 Build versioned standards plane: AIHW/METEOR, QCR, NZCR/CanShare/HISO, RCPA/ICCR, ICD-O, staging editions, SNOMED CT/LOINC, NAACCR/SEER, ENCR/IARC and FHIR/mCODE candidates; confirm rights and applicability, no unlicensed bundled terminology
- [ ] T04.06 Map source assertions and specimen/lesion/tumour/primary distinctions, clinical vs pathological staging, recurrence and amendment rules; preserve edition-specific output and unknowns

- [ ] T04.07 Retain national and state notification definitions; delegate global ontology to T22, maintain source scope/version and rights.

## Phase checkpoint
- [ ] T04.V Run applicable focused and integration checks; retain exact revision, result, limitations and rollback; reconcile metadata/track/PR.

Tracking: [Issue #3](https://github.com/edithatogo/oncoreg-nlp/issues/3).
