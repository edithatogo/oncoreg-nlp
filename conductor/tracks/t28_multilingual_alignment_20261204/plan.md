# T28 implementation plan

Status: proposed. [Issue #12](https://github.com/edithatogo/oncoreg-nlp/issues/12).

## Phase 1 — Qualification and implementation
- [ ] T28.01 Add language-neutral IDs, BCP 47 tags, locale/script, reversible Unicode/offset mapping, original text and reviewed translation provenance to T20/T22 contracts before their freeze.
- [ ] T28.02 Inspect hpo-translations and nlp-policy-nz patterns and source-specific licences; evaluate SSSOM, Babelon/XLIFF, SNOMED language refsets, ICD-O, NCIt and other terminology mappings; never infer mapping by shared labels.
- [ ] T28.03 Start English AU/NZ and TCGA, then Spanish CANTEMIST; discover German, Chinese, French and other no-fee oncology-specific or auxiliary biomedical sources; document missing datasets/rights and language/format coverage.
- [ ] T28.04 Compare direct multilingual models, translation pivot and bilingual/dense hybrid retrieval with qualified native language labels; maintain source spans and code meanings, control language and template/case leakage.
- [ ] T28.05 Evaluate code-switching, regional abbreviations, macrons, decimal/units/date conventions, transliteration and OCR script/layout; report F1, field and link accuracy, calibration, translation loss, fairness and abstention by language.
- [ ] T28.06 Document Māori and Aboriginal and Torres Strait Islander language/data governance, community/expert review, rights and no invented translations; report synthetic versus clinical validation distinctly.

## Phase checkpoint
- [ ] T28.V Verify focused and milestone checks, retain exact-head receipts and limitations, reconcile metadata, issue and PR; never mark skipped work complete.
