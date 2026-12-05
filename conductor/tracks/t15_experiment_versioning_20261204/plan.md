# T15 implementation plan

Status: proposed; verify current base and scope before edits.

## Phase 1 — Qualification and implementation
- [~] T15.01 Implement canonical immutable run manifest, split IDs, exact model/weight/lock/prompt/mapping/evaluator hashes and deterministic seeds — synthetic-only control-plane implementation and six focused tests passed locally. Nine focused tests now pass, including actual synthetic role-manifest byte verification. Real source permission, referenced data/weight bytes, exact hosted execution, attempt lineage and artifact evidence remain unqualified.
- [~] T15.02 Use JSONL plus optional Parquet/DuckDB for approved derived outputs; hashes, separate attempts, no overwrite. Fixed synthetic candidate binds actual source and role manifests, separate GitHub attempt identity, exact replay and create-only aggregate receipt; native hosted replay pending. Clinical output schemas and admission remain open.
- [ ] T15.03 Add replay, drift, missing provenance, nondeterminism/tolerance and aggregate report tests; safe output release gate

- [ ] T15.04 Version medallion layer manifests and standards editions separately; immutable run lineage from source bytes to gold aggregates; no raw patient hashes in public receipts
- [ ] T15.05 Julia independent analysis oracle; compare grouped paired estimates and CIs with Rust/Python results at prespecified tolerances


## Extended research acceptance
- [ ] T15.E01 Include embedding/chunk/index/graph/translation and terminology/rule versions and molecular assay/assembly/guideline editions where applicable; preserve exact source, split, prompt and runner identities.

## Phase checkpoint
- [ ] T15.V Run applicable focused and integration checks; retain exact revision, result, limitations and rollback; reconcile metadata/track/PR.

Tracking: [Issue #3](https://github.com/edithatogo/oncoreg-nlp/issues/3).
