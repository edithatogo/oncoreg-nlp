# Architecture decision — medallion and standards plane

Status: proposed; initial vertical slice T20 before model evaluation. No runtime has been qualified.

## Layers

| Layer | Grain and physical layout | Promotion gate |
|---|---|---|
| Bronze | One immutable byte asset keyed by SHA-256, separate source/provenance/version/rights manifest; original PDF, image, text, DOCX, CSV, XML, JSON, FHIR; no PHI hash in public output | declared source, bytes/digest, MIME sniffing, size/decompression bounds, no path traversal, explicit admission and rights |
| Silver | One document/version, page, region, evidence span, specimen, lesion, observation or relationship; JSONL canonical exchange and Parquet derived projection | parser/processor revision, coordinate space, page/offset validation, assertion and evidence references, referential integrity; unknown and failure explicit |
| Gold | One candidate registered primary per case/profile/edition with field-level evidence, derived rule IDs, validation errors and disposition; separate approved aggregate analytics | mapped edition, notification scope, mandatory fields, ambiguity, human review; no automatic transmission |
| Standards plane | Versioned source metadata, rights, field definitions, code-system IDs/editions, applicability and deterministic crosswalk rules with source locators; do not copy restricted definitions into Git | independently reviewed mapping, conflict/unknown, version validity, test cases; separate from model/runtime version |

Use content-addressed immutable files plus append-only manifests and atomic temporary-write/rename. Enforce monotonic run IDs and no overwrite; reject unsafe archives, symlinks and malformed/oversized inputs. Hash actual bytes, no external calls during processing. Storage root outside Git, even when public source; raw/derived restricted data never in Git, public HF, or public CI; any private storage needs separate approval. Distinguish source asset ID, document/version, accession, case, specimen, lesion, tumour and registry primary. Preserve amendments and supersession, negation, uncertainty, laterality, units, observed vs inferred values, independent clinical/pathological staging. Missing, absent, unknown, not applicable and conflict cannot collapse. Evidence spans point to original pages/regions or text offsets (coordinate transforms versioned); never invent supporting spans. Model confidence is not calibrated clinical probability. FHIR DiagnosticReport/Observation/Specimen/DocumentReference and mCODE/CanShare optional interoperability profiles after actual validation; not the canonical storage engine.

## Vertical slice

Author fictional inputs with no real patient ancestry. T20: admission, hash and immutable blob + typed source manifest; extract simple explicitly marked fictional text through a baseline; produce silver evidence with actual spans; apply original synthetic mapping rules to gold; validate replay, corruption, missing evidence and amendment cases. No registry compliance claim until T04/10 standard maps are qualified. T07/08 swap parsers without changing contracts. T09 clinical extraction and T10 real jurisdiction rule mapping separate. Measure exact fidelity, clinically consequential error, evidence support, abstention, case-level completeness and reviewer time. T15 binds every input/analysis/output independently. T12/13 add radiology and reconciliation without delaying pathology. T21 packages usable software, independently from journal publication.

## Standards ontology and inference
T22 generates versioned typed source elements, semantic mappings, canonical concepts and jurisdictional rules from one authoritative representation. T24 applies neural candidate extraction plus deterministic typed validation and evidence-linked rule proofs to both standards and actual data. No unverified mapping auto-promotion or unsupported inferred clinical fact. T23 tests the parser/representation/extractor/rule factors in the first study. T25 executes hosted jobs with no paid data. Data admitted to hosted execution only under explicit source-specific permission; restricted sources remain held.
