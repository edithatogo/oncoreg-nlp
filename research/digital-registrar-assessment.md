# Digital Registrar: replication and research extension

Assessment date: 2026-12-04. Planning, not experimental results. Track T26, [issue #11](https://github.com/edithatogo/oncoreg-nlp/issues/11); T23 owns the confirmatory comparative study.

## Evidence and what to retain

- Chow et al., *Diagnostics* 2026;16:1644, https://doi.org/10.3390/diagnostics16111644 (published 27 May 2026; HTML updated September 2026). Review the paper, supplements S1–S64, scoring definitions, configuration and annotation protocol separately. Current code observed at https://github.com/kblab2024/digitalregistrar/tree/4ceae0866d2b4c7d98c4699a0358d637e482907f; this is not yet the paper-compatible pin. MIT code rights do not establish the rights of CAP-derived schemas, vendor assets or clinical data.
- Schema-first, model-independent typed DSPy signatures with constrained decoding; ten organ systems, 192 organ-specific scalar field cells (60 unique names), biomarker subfields, and variable-length nodal and margin groups. Preserve organ-specific field semantics rather than deduplicating on labels alone. Their public code, GUI annotation workflow and JSON interchange are useful reference implementations, not runtime dependencies.
- Internal cohort of 893 surgical pathology reports includes 664 organ-specific invasive excisions, 30 other/dual primary reports for triage and 199 negative controls. The paper reports 92.03% organ-macro extraction accuracy for the internal field scope. External TCGA-242 case-field majority accuracy was 77.48%, increasing to 88.02% in a sensitivity analysis that excluded 13 caveat-tagged fields out of 51 unique fields. Do not conflate scalar scope, cascade/biomarker scope, repeated-inference descriptive outputs, or populations. Their external drop is not evidence of a 14.55 percentage-point model-only degradation.
- Their reference-standard study used two pathologists and adjudication, an LLM-seeded primary annotation workflow, and an unseeded control subset (196 reports). That is a useful bias-control precedent, not proof that a model-assisted gold standard is independent. Internal 30-run and external 22-run protocols make stability testable. Retain original denominators, missing-value conventions, and aggregation order in reproduction.
- TCGA benchmark version history: https://zenodo.org/records/17689362 (v1); https://zenodo.org/records/20263861 (v2); paper cites https://doi.org/10.5281/zenodo.20263897. Resolve record/DOI identities, file inventory, checksums, rights, and actual patient/report overlap before admission. Treat the public benchmark as exposed, not a blinded holdout. Do not use its labels or reference model outputs for tuning or retrieval.

## Opportunities, hypotheses and evaluation

| Gap or extension | Proposed experiment | Evidence needed |
| --- | --- | --- |
| Historical reports lack required facts | Independently label field applicability and source answerability; separate documented, derivable, absent, uncertain, conflict, not applicable, not assessed; compare all-field, answerable-field and abstention metrics | Adjudicated source evidence; prespecified denominators, no post hoc exclusions |
| Text-only focus | Same-report native PDF, OCR, VLM, supplied text and oracle text; hold extraction backend constant; compare reading order, cell relationships and clinical errors | Verified PDF–text identity, source anchors, layout reference |
| CAP organ-specific representation | Compare CAP-derived signatures with ENCR, AU/NZ registry fields, international dictionaries and ontology overlays; evaluate representability vs regulatory equivalence | Independently adjudicated mapping set; edition and grain preserved |
| Narrower resection scope | Reportability triage including biopsy, benign/in situ where jurisdiction-relevant, haematology, out-of-scope and multiple primaries; separate radiation/imaging and molecular evidence | Document-type and registry rule strata; no assumption that absence means negative |
| Nested fields | Align specimen, lesion, tumour, margin and node groups by explicit identifiers/relations; test exact-set and matching scores, wrong attribution and duplicate rows | Independently annotated nested relations; matching algorithm frozen |
| Grammar conformity vs factual correctness | Rule-only, neural-only, grammar-only and verified hybrid ablations; NLI and source-span entailment; adversarial negation/units/laterality/edition changes | Clinical severity adjudication, trace validity and calibration |
| Generalisation and annotation bias | Independent no-model-seed confirmatory reference, blinded review, patient/template/institution grouping, historical vs contemporary and leave-domain-out splits | Rater agreement, clustered uncertainty, declared missing labels and contamination |
| Compute burden | Small native encoders/OCR/VLMs and CPU-quantised LLMs; single vs repeated inference and adaptive routing; matched resource and best-achievable configurations | Wall time, throughput, peak RAM/disk, model/load/failure receipts, resource limits |
| Registry utility | Validate complete gold projections, event/reportability and human correction time; false/duplicate notification and silent omission | Appropriate expert review, no live registry transmission |

## Replication protocol

Reconstruct exact source release, model IDs/quantisation, prompt signatures, seed schedule, field scopes, source-derived eligibility and scoring; preserve original reference baseline unchanged. Implement a process-isolated reference adapter with a stable JSONL contract. Test scoring against author-published outputs only if admitted, with explicit unmatched cases and denominators. No GPU/API purchase; 48 GB GPU configuration is reported reference until an authorized no-cost faithful replay exists. CPU fallback is a different experimental arm. Compare repeated majority versus single-run predictions; use patient/template clustered paired bootstrap and a preregistered multiplicity plan. Pin code, model, schema, dataset, split, prompts, rules, metric implementation and runner identity. Never report an unreproduced paper value as a result of this project.

Study 1 tests the incremental value of visual structure, retrieval, entity/relationship modelling and constrained inference; it does not require complete multilingual or pharmacogenomic development. Keep source-data governance, licence and publication gates distinct from technical success.

## Research-first reuse decision
Do not recreate the schema-first Digital Registrar application or its GUI. Try the upstream CLI and scoring utilities at the paper-compatible revision; inspect rights and resource feasibility. Reuse qualified extractors or schema definitions directly via a file/process boundary. Write an independent scoring implementation only if required for verification, interoperability or novel endpoints. If the existing approach is sufficient for a target registry task, document that result and redirect implementation to the clinically important residual error classes. A valid null comparison is publishable evidence, not a requirement to invent a competing method.

## Source selection checkpoint

Use the paper-linked Zenodo record 20263897 for the primary replication after admission. Record 20263861 and historical TCGA-150 remain separate candidates. See [metadata and version observations](tcga-replication-source-observation.md); current upstream code HEAD is not established as the paper-compatible release. Compare published-output replay before repeating expensive inference.
