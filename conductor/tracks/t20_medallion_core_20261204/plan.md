# T20 implementation plan

Status: partial source implementation; exact-host native qualification pending.

## Phase 1 — Qualification and implementation
- [~] T20.01 Write admission/schema and fixture-first tests for source bytes, file types, sizes, traversal, archive limits, failure and rights refusal
- [~] T20.02 Implement content-addressed bronze blob and manifest with verified SHA-256, bounded ingestion, atomic writes and immutable identity; no raw in Git
- [~] T20.03 Implement silver typed document/page/span, explicit assertion states, specimen/lesion links and version/amendment lineage; require evidence pointers and referential integrity
- [~] T20.04 Implement gold candidate projection with versioned synthetic rule profile, explicit conflict/unknown, validation and no automatic submission; no jurisdiction compliance claim
- [~] T20.05 Expose minimal offline Rust CLI and JSONL interchange; qualify Arrow/Parquet/Polars projection with schema/roundtrip and independent oracle when needed
- [~] T20.06 Test deterministic replay, corruption, duplicate assets, restart recovery, malicious inputs and missing evidence; preserve exact receipts and no-overwrite invariants


## Extended research acceptance
- [ ] T20.E01 Reserve language-neutral concept ID, locale and reversible offsets and specimen/assay/tumour linkage contract extensions before freeze; no premature multilingual or PGx runtime implementation.

## Research-first decision gate
Record the reuse/build decision and measured gap; do not implement an end-user application, GUI, service or feature parity.

## Phase checkpoint
- [ ] T20.V Verify applicable gates, reconcile track, record evidence and rollback.

Tracking: [Issue #4](https://github.com/edithatogo/oncoreg-nlp/issues/4).

## First vertical slice — 5 December

Fixed authored fixture only: private content-addressed SHA-256 bronze publication with exclusive no-replace linking and readback; Rust 2024 explicit-label parser with half-open UTF-8 byte evidence; typed states and a fictional behaviour-candidate rule; bounded stdin adapter and deterministic JSONL lineage. The Python control plane independently checks complete Rust output, evidence spans and duplicate/corrupt/unadmitted/symlink refusal; existing native Cargo tests invoke it twice in fresh stores. No new runtime dependency, workflow, source acquisition, clinical interpretation or actual registry rules. The input marker alone is not admission: the orchestration is restricted to the exact fixture bytes. This intentionally does not implement general archive/PDF/image intake, specimen/tumour identity, amendments, multilingual vocabularies or real standards mappings. Native tests and clinical prerequisites remain separate, open gates.
