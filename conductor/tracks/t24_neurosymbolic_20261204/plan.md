# T24 implementation plan

Status: partial synthetic source implementation; exact-host software qualification is tracked in [PR #25](https://github.com/edithatogo/oncoreg-nlp/pull/25). Wider acceptance remains open. [Issue #9](https://github.com/edithatogo/oncoreg-nlp/issues/9).

## Phase 1 — Qualification and implementation
- [~] T24.01 Define a typed intermediate fact/rule contract with source span/region, subject grain, assertion, time, edition, rule authority and provenance.
- [ ] T24.02 Implement deterministic readers for tables/dictionaries/schemas and simple clinical patterns; compare neural candidate extraction to adjudicated source definitions.
- [~] T24.03 Select smallest suitable Rust rules runtime (typed predicates first; evaluate Datalog via Ascent or Crepe, Oxigraph for RDF, SHACL/OWL reference oracles only when warranted); pin and qualify each dependency.
- [~] T24.04 Compile approved rules for unit normalization, missingness, scoped applicability, cardinality, cross-field and multiple-primary consistency, temporal precedence and staging edition; no automatic TNM derivation without prerequisites.
- [~] T24.05 Preserve observed facts, inferred candidates, competing facts, proof trace and unresolved conflict; use open-world representation and closed-world validation separately; never coerce unknown into negative.
- [~] T24.06 Test synthetic counterfactuals, proof replay, conflicting rules, negation, absent fields, incompatible editions and source prompt injection; property/metamorphic tests and independent validation oracle.
- [ ] T24.07 Evaluate rule-only, neural-only, constrained decoding and post-extraction hybrid against same frozen reference; report failure modes, not just validity; model-generated suggestions never independently approve mappings or gold.


## Extended research acceptance
- [ ] T24.E01 Consume qualified T27 candidates and provenance; NLI/embeddings/clusters propose, symbolic validation checks and proof or abstention decides. Compare rule-only, neural-only, retrieval-only, grammar-only and hybrid components on identical tasks.
- [~] T24.E02 Preserve source scope, jurisdiction, edition, nested subject identity and explicit absence/uncertainty; evaluate evidence entailment, closed-world constraints, false support and contradictory derivations.

## Phase checkpoint
- [ ] T24.V Verify applicable focused and milestone checks at exact head, retain evidence and limitations, reconcile metadata/track/PR; do not mark skipped work complete.

## Scoped fictional candidate increment

[Contract, research gap and qualification](../../../research/scoped-synoptic-validation.md).
The existing synoptic caller now has a separately versioned scoped path: trusted
subject/specimen/document revision/edition/time/source binding, complete parser
replay, explicit reasons and refusal on contradiction or absent prerequisites.
The original v1 baseline remains unchanged. Existing Python bronze admission
verifies the actual source hash; Rust checks scope/evidence equality and never
claims admission or clinical truth. Typed predicates suffice; no added dependency.
The behavioral red is recorded in the contract; exact-head green receipts belong
to PR #25. Independent scientific acceptance, clinical rules and neural arms
remain open. This is a partial T24 increment linked to central
[implementation follow-through #451](https://github.com/edithatogo/repository-standards/issues/451).
