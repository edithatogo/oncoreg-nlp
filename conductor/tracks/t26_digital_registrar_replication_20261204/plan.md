# T26 implementation plan

Status: in progress. [Issue #11](https://github.com/edithatogo/oncoreg-nlp/issues/11); [PR #19](https://github.com/edithatogo/oncoreg-nlp/pull/19).

## Phase 1 — Qualification and implementation
- [~] T26.01 Pin publication-compatible source, schemas, MIT notices, configuration, model variants, exact Zenodo file/record versions, upstream source and restrictions; distinguish current observed HEAD from paper version. — Paper-linked record 20263897 selected; separate 20263861 archive metadata differ. Observed current upstream code identity and pre-reorganisation, access-date and publication-date source candidates. Actual executed version, rights and assets remain unresolved. See [replication contract](../../../research/digital-registrar-replication-contract.md).
- [~] T26.02 Reconstruct cohort eligibility and per-organ/cascade/scalar/nested scope, original null/unknown semantics, case-field aggregation and scoring; fixture-test the metric against independently computed expected values. Published aggregate arithmetic audit passed for report-majority, pooled and rounded organ macro measures; eleven prespecified original-scorer synthetic outcome cases, exact source inventory, and isolated four-wheel environment prepared for the path-limited hosted canary. Three local negative controls passed; original field scorer passed hosted run 47461629120 (11 fictional outcomes). Hosted run 47514605770 passed 29 direct scalar and structured outcomes. Next single-run original CLI candidate uses nine fictional reports and eight pre-authored predictions with independently tallied eligibility, organ, field and funnel denominators and nested reducer output checks. Original single-run CLI passed hosted run 47515998050. Three-run fictional fixture and case-run/majority-correctness checks now implemented; hosted repeated-run reducer qualification, external estimates and clinical reference semantics remain open.
- [ ] T26.03 Audit TCGA PDF/text and 150/242 versions, patient/template/document overlap, label provenance and contamination; freeze test-only benchmark and independently adjudicated reference extension.
- [ ] T26.04 Reproduce published output scoring where inputs are admitted; measure CPU feasibility of exact model/quantization and keep any GPU-unreproduced arm explicitly published-only.
- [ ] T26.05 Test all-field vs prespecified answerability strata, single inference vs repeated consensus, source-grounded numeric/negation/edition errors, and no-model-seed annotation bias controls.
- [ ] T26.06 Report per-organ, field, relation and document denominators, resource bounds, clustered intervals, failed runs, reproducibility and external generalisation limits; pass findings to T23.

## Research-first decision gate
Document upstream adapter suitability, exact dependencies, rights and resource feasibility; no reimplementation without a demonstrated gap.

## Phase checkpoint
- [ ] T26.V Verify focused and milestone checks, retain exact-head receipts and limitations, reconcile metadata, issue and PR; never mark skipped work complete.
