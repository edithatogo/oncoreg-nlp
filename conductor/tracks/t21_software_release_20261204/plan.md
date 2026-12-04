# T21 implementation plan

Status: proposed; test first.

## Phase 1 — Qualification and implementation
- [ ] T21.01 Qualify installed Rust CLI from clean environment, synthetic end-to-end workflow and public API/format compatibility; document supported runtime and scope
- [ ] T21.02 Prepare original Apache-2.0 source release, third-party notices, licence inventory, CITATION.cff, archived reproducibility package, SBOM and signed/checksummed artifacts
- [ ] T21.03 Publish via explicit reviewed release gate, verify exact artifact identities and independent replay; evaluate JOSS or other software publication separately from Pathology
- [ ] T21.04 Assess optional interoperability and institutional adoption without accessing live registries; external clinical validation and operational deployment remain separate

## Research-first decision gate
Assess whether a reproducibility archive and documented adapters suffice before investing in package publication or JOSS.

## Phase checkpoint
- [ ] T21.V Verify applicable gates, reconcile track, record evidence and rollback.

Tracking: [Issue #6](https://github.com/edithatogo/oncoreg-nlp/issues/6).
