# oncoreg-nlp Conductor context

- [Product](product.md)
- [Product guidelines](product-guidelines.md)
- [Tech stack](tech-stack.md)
- [Workflow](workflow.md)
- [Tracks](tracks.md)
- [Setup and status](setup.md)
- [Machine track register](tracks.json)
- [Research protocol](../research/protocol.md)
- [Source register](../research/sources.json)
- [Engineering decisions](../docs/engineering.md)
- [Medallion architecture](../docs/architecture.md)
- [Estate reuse](../docs/estate-reuse.md)
- [Dataset discovery](../research/dataset-discovery.md)
- [Privacy](../PRIVACY.md)
- [GitHub gates](../docs/github-adoption.md)

Initial context drafted from owner instructions; not yet run through the native Conductor setup/status command. Track specs are proposed for review. No research implementation, hosted acceptance or patient data use is implied.

## Suggested order

T00–T03 establish safe local/hosted delivery. T04–T05 establish jurisdiction and source contracts; T15 implements experiment identities before benchmarks. T20 establishes the medallion vertical slice before T07–T11; T06–T11 implement the pathology pilot and structure ablation; T16 and T18 cover pathology external validation and the first manuscript. T12–T14 and T19 extend radiology, linkage, routing and wider methods. T17 advances maintenance once hosted CI is proven. Track dependencies in tracks.json are authoritative.

T21 qualifies the standalone software release. [Public foundation issue #1](https://github.com/edithatogo/oncoreg-nlp/issues/1) is open; initial source transfer remains held pending local guard. The owner selected Rust-first, public Apache-2.0 software. Native Conductor activation and scientific implementation remain unverified.

## Research extension — 4 December 2026
[Benchmark and ontology protocol](../research/benchmark-ontology.md) · [Hosted execution](../docs/hosted-execution.md) · [Issue #2](https://github.com/edithatogo/oncoreg-nlp/issues/2). T25 precedes T05; T22 precedes T10; T24 and T23 are first-study gates before T18. T16 public external evaluation is default, AU/NZ actual clinical data optional if free and approved. All research tasks remain proposed.

## International semantic, comparator and molecular extension — 4 December 2026

[Digital Registrar assessment](../research/digital-registrar-assessment.md) · [Semantic intelligence and multilingual plan](../research/semantic-intelligence.md) · [Molecular and PharmCAT plan](../research/molecular-oncology.md) · [Issue map](issue-map.json). T30 precedes hosted execution T25. T26 replication and T27 semantic retrieval support T23; T28 multilingual and T29 molecular are future independent extensions, not first-paper prerequisites. T22 evaluates ENCR OWL as an artifact alongside dictionaries; T24 consumes qualified retrieval/NER/NLI candidates. Every track has an actual issue reference; parent checklists link child work packages, native sub-issue mutation unavailable. No PR currently exists. Source transfer remains held until shared pre-transfer controls pass.

## Research-led scope (owner clarification)
[Research scope and reuse decision gates](../research/research-scope.md) govern the study. Prioritise a qualified Digital Registrar reference run, answerability-aware registry abstraction, standards mapping and compact visual/hybrid ablations; do not build an alternative product merely to compare with it. T20 is a minimal reproducibility harness; T21 is an optional later release. T22 tests existing ontology adequacy before proposing new concepts; T27 tests selected semantic methods against simpler baselines, without requiring a production graph platform. T18 remains the first scientific milestone. Scope exclusions or infeasible arms require evidence, not silent completion; later extensions stay separate.

## Native research kernel — candidate
[Independent scalar metric kernel](../research/scalar-metrics.md), tracked by T01.07 and T23.E03, is the first narrowly scoped native Rust candidate. The original Digital Registrar remains the reference implementation. `native-research-smoke.yml` is a proposed exact-toolchain synthetic qualification job, not executed evidence. No data acquisition, no approved release or completed scientific task.
