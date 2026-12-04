# T23 implementation plan

Status: proposed. [Issue #7](https://github.com/edithatogo/oncoreg-nlp/issues/7).

## Phase 1 — Qualification and implementation
- [ ] T23.01 Audit Digital Registrar source, dataset release/versions and published baseline settings; map TCGA-150/242 overlap and underlying report/case IDs; lock public gold as test-only.
- [ ] T23.02 Acquire all admitted TCGA text/PDF and free public datasets via T05/T25; audit exact linkage, near duplicates, provenance, prior training exposure and template/institution overlap; separate evaluation families.
- [ ] T23.03 Prespecify common task contract: case eligibility, field extraction, evidence spans, nested specimen/margins/nodes, coding, missingness and jurisdictional rules. Freeze gold and sampling before confirmatory runs; independent clinician/registrar adjudication.
- [ ] T23.04 Replicate rule-only, DeepPhe, BERT and Digital Registrar local model arms where runnable; report unavailable/proprietary arms as not executed; use published metrics only as contextual reference.
- [ ] T23.05 Compare native PDF and classical OCR, Granite Docling 258M/V2 500M/2B, qualified alternative VLMs, medical and general open-weight models, neural-only and hybrid symbolic inference; use matched inputs and free CPU feasibility qualification.
- [ ] T23.06 Factor parser, representation and extractor while holding downstream model fixed where possible; separate oracle-text extraction, parser fidelity, end-to-end and mapping error; compare equal resource and native-best settings.
- [ ] T23.07 Measure field macro/micro F1, exact nested matching, clinically consequential errors, source grounding, false-positive on absent evidence, selective risk/coverage, rule consistency, time/memory and cost per verified fact; paired clustered intervals and multiplicity plan.
- [ ] T23.08 Run full admitted corpus in bounded resumable shards; use independently annotated subset for confirmatory metrics; keep weak/TCGA structured labels and synthetic counterfactuals separate.
- [ ] T23.09 Publish benchmark task definitions, synthetic controls, code, splits and safe results/allowed labels; extend by country, organ, format, language and time; no claims of AU/NZ real-world validity from synthetic data.


## Extended research acceptance
- [ ] T23.E01 Use T26 exact reproduction and T27 sparse/dense/GraphRAG/NER/NLI/cluster candidate results to define staged ablations and answerability-first scoring; no assumption of full independence of public TCGA-242. Distinguish published, reproduced and newly evaluated arms.
- [ ] T23.E02 Prespecify grouped paired and clinically weighted error analyses, calibration, missingness and annotation agreement. Keep model-assisted reference and independent confirmatory gold separate; first paper does not depend on T28 or T29.

## Research-first decision gate
Freeze the primary comparison and feasible arm set before confirmatory testing; keep full-corpus expansion as separately reported coverage and do not delay the primary analysis for optional method development.

- [~] T23.E03 Independently qualify the proposed answerability-aware scalar metric kernel (`research/scalar-metrics.md`); freeze alignment grain, missing/extra predictions, reference states, nested and clinical-severity extensions, and independent numeric oracle. Keep Digital Registrar original scoring as a separate arm. Candidate exact-key left join, separate extra-row counters and five synthetic alignment tests added; native compilation, fmt, Clippy and tests passed on receiving main `34f038921b81b74b849d4a007e641c4335037aed` ([run](https://github.com/edithatogo/oncoreg-nlp/actions/runs/47336585246)). The fixed six-cell/two-arm aggregate replay and independent hand-tallied oracle are prepared; its exact-head hosted acceptance and clinical numerical qualification remain open.

## Phase checkpoint
- [ ] T23.V Verify applicable focused and milestone checks at exact head, retain evidence and limitations, reconcile metadata/track/PR; do not mark skipped work complete.
