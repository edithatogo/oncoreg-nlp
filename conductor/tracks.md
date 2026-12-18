# Track register

`[~]` = partial, `[ ]` = planned, `[x]` = evidence complete. All scientific work remains planned. Issue links are work-package references, not a claim of native nesting.

- [~] **T00** [Conductor foundation and review](tracks/t00_bootstrap_20261204/index.md) — depends on none; [#1](https://github.com/edithatogo/oncoreg-nlp/issues/1)
- [~] **T01** [Solo-developer context and harness](tracks/t01_context_harness_20261204/index.md) — depends on T00; [#1](https://github.com/edithatogo/oncoreg-nlp/issues/1)
- [ ] **T02** [Pre-transfer privacy, security and governance](tracks/t02_privacy_security_20261204/index.md) — depends on T01; [#1](https://github.com/edithatogo/oncoreg-nlp/issues/1)
- [~] **T03** [Early public GitHub adoption and community assurance](tracks/t03_github_ci_20261204/index.md) — depends on T02; [#1](https://github.com/edithatogo/oncoreg-nlp/issues/1); [coverage PR #26](https://github.com/edithatogo/oncoreg-nlp/pull/26), qualification pending
- [ ] **T04** [Australasian registry contracts and protocol freeze](tracks/t04_registry_spec_20261204/index.md) — depends on T01; [#3](https://github.com/edithatogo/oncoreg-nlp/issues/3)
- [~] **T05** [Data acquisition, rights and leakage](tracks/t05_sources_20261204/index.md) — depends on T02, T04, T25; [#3](https://github.com/edithatogo/oncoreg-nlp/issues/3)
- [ ] **T06** [Synthetic counterfactuals and annotation standard](tracks/t06_synthetic_reference_20261204/index.md) — depends on T04, T05, T15; [#3](https://github.com/edithatogo/oncoreg-nlp/issues/3)
- [~] **T07** [Native PDF and classical OCR baselines](tracks/t07_native_ocr_20261204/index.md) — depends on T05, T06, T15, T20; [#4](https://github.com/edithatogo/oncoreg-nlp/issues/4)
- [ ] **T08** [Granite Docling and document VLM qualification](tracks/t08_doc_vlm_20261204/index.md) — depends on T07, T15; [#4](https://github.com/edithatogo/oncoreg-nlp/issues/4)
- [ ] **T09** [Pathology evidence extraction and text baselines](tracks/t09_clinical_extraction_20261204/index.md) — depends on T04, T07, T08, T20; [#4](https://github.com/edithatogo/oncoreg-nlp/issues/4)
- [ ] **T10** [Versioned registry mapping and pathology pilot](tracks/t10_registry_mapping_20261204/index.md) — depends on T06, T09, T15, T20, T22; [#4](https://github.com/edithatogo/oncoreg-nlp/issues/4)
- [ ] **T11** [Structural representation and robustness experiments](tracks/t11_structure_ablation_20261204/index.md) — depends on T08, T09, T10; [#4](https://github.com/edithatogo/oncoreg-nlp/issues/4)
- [ ] **T12** [Radiology evidence and registry support](tracks/t12_radiology_20261204/index.md) — depends on T04, T06, T09; [#5](https://github.com/edithatogo/oncoreg-nlp/issues/5)
- [ ] **T13** [Longitudinal case linkage and evidence reconciliation](tracks/t13_multisource_20261204/index.md) — depends on T10, T12; [#5](https://github.com/edithatogo/oncoreg-nlp/issues/5)
- [ ] **T14** [Quantisation, selective routing and compute](tracks/t14_routing_compute_20261204/index.md) — depends on T08, T11; [#5](https://github.com/edithatogo/oncoreg-nlp/issues/5)
- [~] **T15** [Reproducible experiments and reporting](tracks/t15_experiment_versioning_20261204/index.md) — depends on T04, T05; [#3](https://github.com/edithatogo/oncoreg-nlp/issues/3)
- [ ] **T16** [AU/NZ external validation and health economics](tracks/t16_external_validation_20261204/index.md) — depends on T10, T11, T15; [#5](https://github.com/edithatogo/oncoreg-nlp/issues/5)
- [~] **T17** [Continuous qualification and controlled release](tracks/t17_maintenance_release_20261204/index.md) — depends on T03, T15; [#6](https://github.com/edithatogo/oncoreg-nlp/issues/6); [coverage PR #26](https://github.com/edithatogo/oncoreg-nlp/pull/26), qualification pending
- [ ] **T18** [Pathology original research manuscript](tracks/t18_pathology_paper_20261204/index.md) — depends on T10, T11, T15, T16, T23; [#7](https://github.com/edithatogo/oncoreg-nlp/issues/7)
- [ ] **T19** [Broader methods and clinical translation papers](tracks/t19_methods_translation_20261204/index.md) — depends on T11, T12, T13, T14, T16, T18, T22; [#5](https://github.com/edithatogo/oncoreg-nlp/issues/5)
- [~] **T20** [Rust-first medallion vertical slice](tracks/t20_medallion_core_20261204/index.md) — depends on T01, T02, T04, T15; [#4](https://github.com/edithatogo/oncoreg-nlp/issues/4)
- [ ] **T21** [Research software release and adoption](tracks/t21_software_release_20261204/index.md) — depends on T03, T10, T20, T17, T24; [#6](https://github.com/edithatogo/oncoreg-nlp/issues/6)
- [~] **T22** [International cancer registry data ontology](tracks/t22_registry_ontology_20261204/index.md) — depends on T04, T05, T15; [#8](https://github.com/edithatogo/oncoreg-nlp/issues/8)
- [~] **T23** [Cancer extraction benchmark and initial comparative study](tracks/t23_benchmark_comparison_20261204/index.md) — depends on T06, T07, T08, T09, T10, T11, T22, T24, T25, T26, T27; [#7](https://github.com/edithatogo/oncoreg-nlp/issues/7)
- [~] **T24** [Neurosymbolic standards and clinical evidence inference](tracks/t24_neurosymbolic_20261204/index.md) — depends on T20, T22, T09, T15, T27; [#9](https://github.com/edithatogo/oncoreg-nlp/issues/9)
- [~] **T25** [GitHub Actions-native execution and no-cost source admission](tracks/t25_hosted_research_20261204/index.md) — depends on T03, T02, T01, T30; [#10](https://github.com/edithatogo/oncoreg-nlp/issues/10)
- [~] **T26** [Digital Registrar independent replication and error taxonomy](tracks/t26_digital_registrar_replication_20261204/index.md) — depends on T05, T15, T25; [#11](https://github.com/edithatogo/oncoreg-nlp/issues/11)
- [ ] **T27** [Embeddings, graph retrieval, entity linking, NLI and statistical learning](tracks/t27_semantic_retrieval_nlp_20261204/index.md) — depends on T20, T22, T09, T15; [#9](https://github.com/edithatogo/oncoreg-nlp/issues/9)
- [ ] **T28** [Multilingual clinical extraction and semantic alignment](tracks/t28_multilingual_alignment_20261204/index.md) — depends on T22, T27, T25; [#12](https://github.com/edithatogo/oncoreg-nlp/issues/12)
- [ ] **T29** [Molecular oncology evidence and germline PharmCAT interface](tracks/t29_molecular_pharmcat_20261204/index.md) — depends on T13, T22, T24, T25; [#13](https://github.com/edithatogo/oncoreg-nlp/issues/13)
- [~] **T30** [Conductor and GitHub issue/PR reconciliation](tracks/t30_traceability_hosted_20261204/index.md) — depends on T01, T03; [#10](https://github.com/edithatogo/oncoreg-nlp/issues/10)

## Coverage coordination — 17 December 2026

Draft [OncoReg PR #26](https://github.com/edithatogo/oncoreg-nlp/pull/26) owns
the T03.04 synthetic-coverage increment and its T17 maintenance dependency.
Draft [repository-standards PR #558](https://github.com/edithatogo/repository-standards/pull/558)
coordinates central [issue #3](https://github.com/edithatogo/repository-standards/issues/3).
The tests-only hosted red checkpoint is observed in
[run 49919951841](https://github.com/edithatogo/oncoreg-nlp/actions/runs/49919951841):
Source checks failed with the intended missing `scripts.coverage_report` module.
The [T03 metadata](tracks/t03_github_ci_20261204/metadata.json) binds the actual
head, tree, tested merge and job. T30 records PR/issue reconciliation under
issue #10. Hosted green, processed Codecov reports and receiving-main
qualification remain pending; no track completion or auto-merge is enabled.
