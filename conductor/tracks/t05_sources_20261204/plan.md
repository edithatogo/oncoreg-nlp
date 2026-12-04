# T05 implementation plan

Status: proposed; verify current base and scope before edits.

## Phase 1 — Qualification and implementation
- [~] T05.01 Audit TCGA-Reports and original PDF linkage, permissions, identifiers, template/patient duplication and training overlap; do not treat OCR text as gold — Metadata-only observations completed for the TCGA text release, Git archive identity and original PDF policy; actual files, rights, linkage and leakage remain held.
- [ ] T05.02 Audit ClinOCR-Bench, RealDocBench, RCPA/ICCR exemplars, RadGraph-XL and other candidates; access/redistribution/rights per file
- [ ] T05.03 Generate synthetic-only independent train/dev/test fixtures; split by patient/case/template/institution/time as applicable
- [ ] T05.04 Plan ethics/custodian/data sovereignty for AU/NZ external validation; manifest exact revisions/digests and independent groups

- [ ] T05.05 International discovery: Spain CANTEMIST, US TCGA/ClinOCR, AU OpenDeID controlled access, NZ CanShare examples and registry aggregates; UK Genomics England and Dutch PALGA controlled; audit additional true open report corpora, report absence explicitly
- [ ] T05.06 For rights-cleared synthetic/open sources record source licence, revision, file manifest and privacy review; create private HF staging mirror only after permission; verify exact copied file digests and preserve notices; no raw clinical/gated material
- [ ] T05.07 Separate official standards, aggregate registry data, document OCR benchmark, annotated clinical NLP, and real patient report cohorts; audit national language/template coverage and train/test overlap; no synthetic clinical validation claim

- [ ] T05.08 No paid datasets or purchasing. Inventory all candidate datasets including TCGA original PDF and text, Digital Registrar TCGA-242, CANTEMIST, ClinOCR, RealDoc, RadGraph-XL and CORAL; classify free controlled datasets separately; acquire only after T25 admission.

## Phase checkpoint
- [ ] T05.V Run applicable focused and integration checks; retain exact revision, result, limitations and rollback; reconcile metadata/track/PR.

Tracking: [Issue #3](https://github.com/edithatogo/oncoreg-nlp/issues/3).
