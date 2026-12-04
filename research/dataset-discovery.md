# Dataset discovery and Hugging Face storage

Discovery snapshot 2026-12-04; no data admitted. Public access, redistribution, clinical/ethics permission and country provenance are different. Primary discovery metadata is in sources.json; observed revisions/licences are not acquisition receipts.

| Candidate | Country/context | Research role | Admission |
|---|---|---|---|
| ClinOCR-Bench | US-led, synthetic templates (not a population cohort) | 384 clinical scan images, OCR ground truth | MIT and author synthetic/PHI-free claim; private HF mirror attempt refused by token; audit bytes before research admission |
| TCGA-Reports | US-led consortium, site provenance audit | 9,523 text reports + original PDF linkage | source rights and privacy review; no gold registry labels assumed |
| CANTEMIST | Spain, Spanish oncology clinical case reports | 1,301 expert-annotated cases for morphology extraction/coding | provider CC-BY-4.0 label; audit original rights/privacy before mirror |
| OpenDeID | Australia, four urban hospitals | 2,100 pathology reports of 1,833 cancer patients; PHI annotations | access agreement, approved request and AUD 12,500 fee ex tax advertised; no purchase or upload |
| NZCR/CanShare | New Zealand | standards and aggregate registry benchmarking, examples where rights permit | current NZCR dictionary under review; no open unit-level clinical text verified |
| PALGA | Netherlands | registry metadata and future validation | public query metadata only; reports require request |
| Genomics England | UK | 8,370 participants, versioned synoptic reports | controlled research environment, no mirror |
| RealDocBench | country mix not verified | 581 docs across domains; typed QA, healthcare subset | CC BY 4.0 dataset card; audit underlying individual docs |
| RadGraph-XL / MedDocBench | ascertain actual country provenance | radiology entity relations / clinical forms | access and terms audit; no restricted mirror |

Hugging Face account `edithatogo` authenticated. Target `edithatogo/oncoreg-clinocr-bench` (private staging) duplication attempt from ClinOCR-Bench returned access denied for token. No remote dataset creation/download or paid compute occurred. Reconnect with dataset create/write access scoped to chosen destination, verify upstream exact revision, rights/notice and privacy, copy into staging, compare destination file hashes against pinned source, and record receipt. Do not relicense third-party data Apache-2.0. Prefer source pointers if immutable upstream is sufficient; user-selected mirrored archive only after approval. Do not use remote jobs or upload gated/real clinical material without separate authority.

Next: audit publicly available standards examples and source-backed synthetic AU/NZ report families; real local clinical external validation requires appropriate independent annotation, governance and custodian access. Open aggregates contextualize incidence but are not a report-level extraction benchmark.

## Owner decision: no paid data
All discoverable public candidates are inventoried; acquisition requires zero data fee, source-specific rights and privacy, cloud processing permission and content verification. OpenDeID is excluded from acquisition because of its advertised fee. No need to buy or solicit paid extracts. Free controlled access is not open redistribution; include only after verifying access, ethics and hosted processing terms. Keep exhaustive candidate search coverage by country, report type and language; every excluded/held source retains a reason, date and revisit condition. TCGA-242 is the first expert-labelled test candidate; its underlying reports overlap TCGA-Reports, so do not count as external independent cohorts. Reconcile Zenodo records 20263861 and 20263897 and prior TCGA-150 before selecting the version. CORAL is controlled access; only independently annotated subset is gold. RealDocBench, ClinOCR, MedDocBench, noisy medical and MedOCR-Vision remain candidates with different tasks; do not pool all into registry-gold accuracy. See [benchmark and ontology protocol](benchmark-ontology.md). T25 drives acquisition in Actions; no local/manual execution dependency. HF mirror remains blocked until scoped write access and admission. No raw data downloaded in this planning pass.

## 4 December — metadata-only TCGA/Digital Registrar feasibility checkpoint

See [version and rights observation](tcga-replication-source-observation.md). The published paper cites record 20263897 as its external benchmark; use this exact record first after admission, not the separately described record 20263861. The two public descriptions advertise different MD5 values and sizes; no payload equality or licence equivalence established. The TCGA-Reports text release is also indexed at [Mendeley version 1](https://doi.org/10.17632/hyg5xkznpx.1). Preserve original PDF linkage and prohibit reidentification. The 2024 [TNM classification paper](https://doi.org/10.1038/s41467-024-53190-9) is an additional staging comparator: its labels derive from TCGA clinical metadata, not necessarily independently adjudicated report-level evidence. No archives or clinical rows acquired.
