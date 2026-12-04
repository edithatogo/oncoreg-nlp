# T29 implementation plan

Status: proposed. [Issue #13](https://github.com/edithatogo/oncoreg-nlp/issues/13).

## Phase 1 — Qualification and implementation
- [ ] T29.01 Design future-compatible specimen/tumour/assay references and observed vs derived molecular fields in early T20/T22; stage later implementation independently.
- [ ] T29.02 Inventory no-fee admitted TCGA/GDC, CIViC, ClinVar, HGNC, ClinGen, VRS, HGVS, sequence ontology, mCODE and FHIR Genomics; distinguish metadata/open/controlled resources and rights.
- [ ] T29.03 Implement report-first biomarker extraction including IHC, ISH, MSI, TMB, SNV, fusion, copy-number, assay method and missing/indeterminate; independently check source spans, identity and units.
- [ ] T29.04 Qualify structured molecular file adapters and variant normalization with reference assembly/transcript, somatic/germline evidence, VAF, zygosity, callability and linkage; no absence-as-reference inference.
- [ ] T29.05 Inspect PharmCAT exact release/container and guideline/allele data, licence and input contract; use bounded Rust adapter for permitted germline VCF/outside calls and structured outputs; preserve warnings, ambiguous calls and guideline provenance.
- [ ] T29.06 Test synthetic germline, wrong specimen/build, missing positions, outside-call conflicts, complex variation and version drift; do not run somatic VCF through PharmCAT.
- [ ] T29.07 Compare molecular report fields to independently measured, authorized linked data if available, analyse concordance and missingness; retain separate PGx technical qualification, no real clinical use or paid data.

## Phase checkpoint
- [ ] T29.V Verify focused and milestone checks, retain exact-head receipts and limitations, reconcile metadata, issue and PR; never mark skipped work complete.
