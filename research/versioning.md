# Versioned experiment contract (T04/T15)

No floating model/data or terminology references in a confirmatory run. Each run binds Git commit and dirty-state refusal, protocol version and freeze ID, dataset source version/file manifest + rights decisions + group split digest, annotation schema and adjudication revision, preprocessing/prompt/template/config digest, model repository/revision/weights/tokenizer/processor hashes, exact runtime/lock/hardware/precision/seeds, canonical schema and mapping/terminology versions, evaluator revision, raw output manifest, metrics and report hashes. Derive run identity from canonical JSON of all immutable inputs; timestamp not identity; reruns separate attempts with receipt. Missing provenance is unverified, no overwrite of published results, no patient hashes in public receipts. Track corpus/pipeline/mapping/model versions independently. Keep local restricted evidence outside Git; release safe aggregated outputs and reproducible authored synthetic fixtures only after separate review. No DVC/MLflow until manifests insufficient.

Each bronze asset version, silver transformation, gold registry profile and standards edition has a separate immutable identity. Publish only rights-cleared synthetic fixtures and approved aggregates. Compare native implementations to independently versioned Julia/Python reference calculations; changing library, model, schema or mapping creates a new candidate, not a replacement of frozen results.

## Synthetic manifest identity, v1 (partial implementation)

`scripts/experiment_manifest.py` supplies a dependency-free Python control-plane validator, separate from the Rust scientific kernel. It freezes only explicitly fictional inputs. The schema requires exact lowercase nonzero SHA-256 role digests for protocol, sources, rights, split, reference, annotation schema, preprocessing, extractor configuration, standards, mapping, terminology, rules, evaluator, runtime lock and runtime environment; an exact Git commit, bounded ASCII freeze label, seed and backend. External-model declarations additionally require a model-manifest digest; deterministic runs require an explicit null model binding. These bindings are declarations, not verified asset hashes or source approvals.

Canonical identity is SHA-256 over the validated input JSON with lexically sorted keys, no insignificant whitespace, ASCII strings and integer seed. Its envelope binds `run_id` to the full input object; a changed input produces a different identity. Freeze refuses a stale or dirty checkout, duplicate JSON keys, unknown roles, mutable references and destinations inside the source tree. Output uses exclusive create with private permissions; it is not a tamper-proof storage service. The verify command checks the envelope and identity, not asset bytes, actual runtime or permission. No clinical data accepted, no acquisition or remote writes, and no actual model invoked.

```sh
python -m unittest discover -s tests -p test_experiment_manifest.py -v
python scripts/experiment_manifest.py freeze /outside/source/synthetic-inputs.json /outside/source/frozen.json
python scripts/experiment_manifest.py verify /outside/source/frozen.json
```

The fixture builder in the unit tests illustrates the schema using deliberately fictional digests. The hosted source-check job will run these tests through the existing harness. T15 remains partial: actual per-role asset verification, external-model bundle contents, grouped split generation, separate attempt/output identities, medallion lineage and cross-language oracle are later gates. The declared run identity is not sufficient to authorize a benchmark or disclose raw clinical hashes.

## Synthetic role-manifest byte verification

The optional `verify --assets /private/synthetic-role-manifests` mode compares every required digest to the corresponding fixed-name `<role>.json` file, plus `model_manifest.json` for the external-model declaration. It refuses missing or unexpected directory entries, symlinks at the bundle/leaf boundary, nonregular or oversized files (4 MiB per role), changed file metadata during reading and digest mismatches. Use a stable private Linux-runner directory under trusted parent paths. The bundle contains synthetic metadata only; this is not a concurrent-writer sandbox, proof of a file's clinical classification, verification of indirectly referenced assets, or permission to run an experiment. No input content or file identities are printed on error.

`python scripts/experiment_manifest.py verify /outside/source/frozen.json --assets /outside/source/synthetic-role-manifests`

## Fixed synthetic scalar execution (T15/T23/T25)

The native smoke job runs `cargo build --locked --offline --bin synthetic_benchmark`
then `python3 -m scripts.synthetic_replay --output "$RUNNER_TEMP/oncoreg-synthetic"`.
The executable accepts no input files and compares two explicitly authored prediction
sets against six fictional reference cells. It emits aggregate counts only. The
Python acceptance oracle is independently hand-tallied and requires exact output
bytes, including both arms and all denominators. Run the executable twice and reject
any discrepancy, unexpected stderr or changed binary/source/role manifest. The
fixed roles hash the actual tracked fixture, evaluator, runtime lock and protocol
files. Unused roles are explicitly not applicable, not placeholders for real data.
The frozen input identity is distinct from the GitHub run/attempt identity. A
create-only directory outside Git retains the frozen manifest, synthetic metadata
role files and success receipt; the existing native job uploads these only after
successful validation. No clinical dataset, model inference, performance claim,
external acquisition or publication. This verifies the evaluation transport, not
Digital Registrar's published metric or the confirmatory study.
