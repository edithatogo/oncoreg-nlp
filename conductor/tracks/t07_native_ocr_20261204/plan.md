# T07 implementation plan

Status: proposed; verify current base and scope before edits.

## Phase 1 — Qualification and implementation
- [ ] T07.01 Test text/coordinates and reading order on clean vs raster pages; PDF renderer licence/security/resource limits
- [ ] T07.02 Implement minimal native extraction plus Tesseract/modular Docling as available; no guessed structure
- [ ] T07.03 Compare CER/WER, layout, table relationships, failure/referral and resource metrics on identical inputs; exact pinned receipts

- [ ] T07.04 Qualify native Rust document candidates docling.rs, pdf_oxide, lopdf/pdfium-render, ocrs/oar-ocr/xberg with golden fixtures and security sandbox; prefer minimal qualified baseline, compare original Python/Tesseract

## Phase checkpoint
- [ ] T07.V Run applicable focused and integration checks; retain exact revision, result, limitations and rollback; reconcile metadata/track/PR.

Tracking: [Issue #4](https://github.com/edithatogo/oncoreg-nlp/issues/4).
