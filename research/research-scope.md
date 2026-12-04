# Research-led scope and reuse decisions

Owner clarification, 4 December 2026: solve the cancer registry abstraction problem and publish the evidence; do not build competing software for its own sake.

## Problem and scientific questions

Primary: can source-grounded methods reliably recover registry-relevant facts from pathology reports and identify when information is absent or uncertain? Compare existing schema-first extraction, rules and compact document-aware/hybrid methods on matched admitted reports. Distinguish transcription, extraction, specimen/tumour association and jurisdiction-specific coding. Secondary: quantify answerability, generalisation, review burden and compute cost. Investigate cross-jurisdiction dictionary compatibility and whether existing ontologies provide sufficient semantics.

## Reuse and extension decision

| Research need | First approach | Extend only when |
| --- | --- | --- |
| Reference extractor | Qualified Digital Registrar upstream CLI/schema and existing baselines | Evidence demonstrates unaddressed clinical errors, incompatible evidence contracts or infeasible resources |
| Registry definitions | Authoritative dictionaries and existing ENCR ontology | Adjudicated missing concepts, rules, version or grain conflicts |
| Native PDF/OCR/VLM | Qualified upstream parsers with file/process adapters | A reproducibility, provenance or representation gap blocks the study |
| Semantic mapping | Dictionary/lexical baseline then embeddings, NER/NLI and graph retrieval candidates | Prespecified validation-set improvement over simpler baseline |
| Statistical learning | Grouped classification and clustering experiments; independently verified analysis | New method answers a specific unresolved question |
| Molecular and PGx | Existing reporting standards and PharmCAT as a separately qualified adapter | Separate justified study with lawful linked source data |

## First-paper critical path

1. Secure hosted repository bootstrap and source admission (T00–T05, T25, T30); exact frozen dataset/experiment identities (T15).
2. Audit and attempt Digital Registrar reproduction (T26); scope ontology adequacy and selected registry fields (T22); preserve public benchmark exposure and overlapping TCGA cohorts.
3. Minimal synthetic vertical slice and qualified upstream parser/extractor adapters (T20, T06–T11); no GUI, service, production integration or alternate product.
4. Feasibility and prespecified method selection: rules, text/schema, structure-aware parsing and neural/symbolic ablations, including candidate embeddings, NER/NLI and retrieval where applicable (T24, T27). Keep independently annotated development and confirmatory groups separate.
5. Freeze the initial comparison, field scope, outcome definitions, grouped inference and reference labels (T23); measure clinically consequential errors, correctness, missingness/abstention, source fidelity and resource use. Report observed results, published-only comparators and unexecuted arms distinctly.
6. Evaluate transportability and review burden where supported by admitted no-fee data (T16); document unavailable external validation rather than invent it. Prepare manuscript (T18).

The Conductor dependency graph remains authoritative for acceptance. Scope the prerequisite tracks to this research question; do not mark optional or unexecuted tasks passed. Record reasoned holds and an explicit scoped acceptance decision before completing any prerequisite. Entire admitted TCGA coverage is a research goal, not a substitute for independently labelled evaluation and not a reason to defer a defensible primary analysis indefinitely.

## Later, independent work

Radiology and multi-report linkage, wider jurisdiction and language coverage, molecular oncology and separate PharmCAT germline-PGx research, optional software and ontology releases. Do not make them prerequisites for the first pathology manuscript. Release only reproducibility material that is rights-cleared, privacy-reviewed and scientifically necessary. Publish findings, including null or negative ones, without a software-superiority claim unless directly supported. No paid data or unapproved compute; no clinical deployment or autonomous notifications.
