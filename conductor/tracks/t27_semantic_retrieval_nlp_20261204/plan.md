# T27 implementation plan

Status: proposed. [Issue #9](https://github.com/edithatogo/oncoreg-nlp/issues/9).

## Phase 1 — Qualification and implementation
- [ ] T27.01 Define versioned chunk/span/entity/edge contracts, eligible source and split filters; build lexical and exact cosine baselines with synthetic adversarial negative tests.
- [ ] T27.02 Qualify biomedical and multilingual embeddings, normalization and vector precision; compare exact retrieval to ANN only if measured need, record frozen index and model identities.
- [ ] T27.03 Compare dictionary, rules, encoder and model NER/link/relation extraction; entity grain, negation/temporality, specimen/lesion association and missingness tests.
- [ ] T27.04 Evaluate NLI entailment/contradiction/unknown and reranking with independent labels, calibrated thresholds, adversarial counterfactuals and abstention; compare to simple rules.
- [ ] T27.05 Evaluate supervised classifiers and label-informed metric learning/clustering if warranted using grouped nested CV; compare unsupervised hierarchical, k-means and density-based clustering with resampling stability and independent labels/expert review.
- [ ] T27.06 Implement candidate sparse+dense rank fusion and bounded graph expansion over verified mappings/provenance; filter by jurisdiction/edition/case, no graph edge based solely on similar labels, no benchmark answers indexed.
- [ ] T27.07 Run matched sparse, dense, hybrid and graph retrieval ablations and factorial staged extraction; report recall@k/MRR/nDCG, F1, mapping precision, false support, risk/coverage, compute; calibrate on development data only.
- [ ] T27.08 Qualify Rust core and optional Julia/Python statistical oracles/adapters, exact versions and numerical/resource tests; add dependency or graph/index service only for measured benefit.

## Research-first decision gate
Stage method admission by error taxonomy, feasibility and validation-set utility; retain candidates and negative dispositions without claiming full production integration.

## Phase checkpoint
- [ ] T27.V Verify focused and milestone checks, retain exact-head receipts and limitations, reconcile metadata, issue and PR; never mark skipped work complete.
