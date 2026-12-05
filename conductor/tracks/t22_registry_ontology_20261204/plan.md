# T22 implementation plan

Status: partial structural metadata implementation. [Issue #8](https://github.com/edithatogo/oncoreg-nlp/issues/8).

## Phase 1 — Qualification and implementation
- [ ] T22.01 Reproduce European registry OWL validation precedent; inventory upstream artefacts, licences, versions, provenance and reusable definitions.
- [~] T22.02 Discover national/state population-based registry minimum datasets and notification specifications worldwide; prioritise AU/NZ, ENCR/IARC, NAACCR, COSD, oBDS, OSIRIS, mCODE and CCRR; retain search disposition and coverage gaps.
- [~] T22.03 Extract structured XML/JSON/FHIR/tabular definitions deterministically; use document parser and neural candidate extraction for narrative conditions with page/span evidence, then typed symbolic constraints and contradiction checks.
- [~] T22.04 Represent field identity, entity grain, requiredness and conditional triggers, date/edition, permissible codes, units, missingness, cardinality, derivation, authority and evidence locators.
- [~] T22.05 Generate candidate lexical/embedding/terminology mappings; exact, broader, narrower, overlap, incompatible and unknown relations; reject unsafe transitive equivalence and preserve non-equivalent concepts.
- [ ] T22.06 Adjudicate a stratified independent mapping reference; measure relation precision/recall, completeness, conflict detection and source traceability; assess inter-rater agreement.
- [ ] T22.07 Generate RDF/OWL/SKOS mappings and SHACL or equivalent closed-world validation shapes from one canonical typed representation; use versioned jurisdictional overlays; verify round trip and reasoner consistency.
- [ ] T22.08 Publish original ontology source and rights-cleared mappings only; no unlicensed code tables, verbatim protocols or false endorsement; pin releases and differential tests.


## Extended research acceptance
- [ ] T22.E01 Evaluate original ENCR OWL archive and 2023 design-pattern follow-up as ontology artifacts; compare Digital Registrar, NCIt, mCODE, CCRR and OSIRIS alongside each dictionary for coverage, inferential soundness, completeness, grain, rights, edition and reasoner resource use.
- [ ] T22.E02 Adopt qualified concepts/rules rather than recreating them; represent SSSOM directed mapping predicates, language-tagged labels, explicit unavailable/overlap and provenance. Compare OWL open-world reasoning and SHACL/typed closed-world validation; preserve jurisdiction profiles.

## Research-first decision gate
Admit and evaluate the ENCR ontology alongside dictionaries; report adequate existing coverage or concrete gaps, and extend only independently adjudicated gaps.

## Phase checkpoint
- [ ] T22.V Verify applicable focused and milestone checks at exact head, retain evidence and limitations, reconcile metadata/track/PR; do not mark skipped work complete.

## 6 December — bounded first importer

[Structural dictionary inventory](../../../research/standards-dictionary-inventory.md): selected NAACCR base XML and FHIR StructureDefinition snapshot facets, immutable identity, same-family edition drift, and directed unreviewed mapping candidates. Six authored-fixture tests pass; independently observed mirror metadata counts are not actual importer qualification. ENCR/AU/NZ source rights, full definitions, semantic adjudication, mapping validation, actual hosted acceptance and ontology projection remain open. No new dependencies or graph service.
