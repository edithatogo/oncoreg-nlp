# T07 implementation plan

Status: partial synthetic document qualification.

## Phase 1 — Qualification and implementation
- [~] T07.01 Test text/coordinates and reading order on clean vs raster pages; PDF renderer licence/security/resource limits
- [~] T07.02 Implement minimal native extraction plus Tesseract/modular Docling as available; no guessed structure
- [~] T07.03 Compare CER/WER, layout, table relationships, failure/referral and resource metrics on identical inputs; exact pinned receipts

- [ ] T07.04 Qualify native Rust document candidates docling.rs, pdf_oxide, lopdf/pdfium-render, ocrs/oar-ocr/xberg with golden fixtures and security sandbox; prefer minimal qualified baseline, compare original Python/Tesseract

## Phase checkpoint
- [ ] T07.V Run applicable focused and integration checks; retain exact revision, result, limitations and rollback; reconcile metadata/track/PR.

Tracking: [Issue #4](https://github.com/edithatogo/oncoreg-nlp/issues/4).

## 6 December — native text and OCR baseline

Reuse existing Poppler and Tesseract commands rather than a new parser or OCR implementation. `scripts/document_baseline.py` generates one fixed authored two-page PDF and checks native page-wise text and OCR of 180-DPI greyscale rasters. Preserves page count/order and exact token case/content after whitespace normalisation, SHA-256 source/page/raster/model identities and observed tool versions. Three local negative-control tests and both real tool paths passed on Poppler 25.06.0 and Tesseract 5.5.0. Path-limited hosted canary in PR #20 requires tools to be present and records the actual versions; no floating installation, full environment freeze or hosted pass asserted yet. Fixed input only, no clinical PDF, arbitrary file intake, bounding boxes, layout/table claims or real corpus qualification. Actual parser/runtime admission, CER/WER, resource measurement, and independent source rights remain open.

Hosted diagnostic [47554877111](https://github.com/edithatogo/oncoreg-nlp/actions/runs/47554877111) confirmed all four commands absent. The path-limited Ubuntu 24.04 canary now requests exactly the observed signed-repository package candidates: Poppler `24.02.0-1ubuntu9.11`, Tesseract `5.3.4-1build5`, English data `1:4.1.0-2`. No unverified alternate download or floating top-level install; apt resolves authenticated transitive dependencies and logs them, so this is not a fully frozen system image. Verify actual execution and receipt before any qualification claim. If the package version is unavailable, fail closed rather than silently upgrade.
