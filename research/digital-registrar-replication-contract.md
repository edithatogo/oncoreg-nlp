# T26: published aggregate audit and candidate upstream replay

The reference is Chow et al., *Diagnostics* 2026;16:1644, https://doi.org/10.3390/diagnostics16111644 ([full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC13257040/)). The accompanying JSON records numerical facts from sections 3.2 and 3.9 and Tables 4 and 5. The article is CC BY 4.0; the authored audit code is Apache-2.0. This is not a copy of the TCGA dataset, predictions or clinical labels.

## Executed arithmetic audit

`python scripts/audit_published_aggregates.py` checks published aggregate counts and rounded per-organ estimates; `python -m unittest discover -s tests -p test_published_aggregates.py -v` runs the independent acceptance and malformed-input controls. Accuracy estimates use integer basis points of the proportion (9574 = 95.74%).

| Estimand | Arithmetic from published aggregates | Result |
| --- | --- | --- |
| Internal report-majority eligibility accuracy | 855/893 | 95.74% |
| Internal report-majority sensitivity | 684/685 | 99.85% |
| Internal report-majority specificity | 171/208 | 82.21% |
| Internal pooled eligibility accuracy | 25632/26790 | 95.68% |
| Internal organ-macro scalar accuracy | Unweighted mean of ten displayed percentages, 192 organ-field definitions | 92.03% (after rounding) |

Table 4 displays report-level counts although its caption describes pooled runs. Preserve the report-level interpretation supported by section 3.2, and treat the pooled case-run summary as descriptive, not 26,790 independent reports. Table 1's 694 initially eligible cases and the committee-resolved 685 in section 3.2 are distinct published counts; the nine-report transition cannot be reconstructed from aggregate figures alone. Do not assume a reason. Table 5's reported macro rounds consistently with the displayed estimates; unrounded case-field scores, nested outcomes, and clustering cannot be recovered from this check. External 77.48% organ macro and 88.02% caveat-excluded case-field sensitivity analysis remain **reported only**, with different scopes/aggregation. No model superiority or full score reproduction is asserted.

## Exact upstream candidates

The paper identifies 21 May 2026 as the code access date. GitHub history shows a substantial research/core split that day. Retain these separate candidates, not claims of the original execution identity:

| Candidate | Immutable revision | Reason |
| --- | --- | --- |
| Pre-reorganisation research evaluator | [98168be4c23ea84661cdd2838297437033241885](https://github.com/kblab2024/digitalregistrar/tree/98168be4c23ea84661cdd2838297437033241885) | Full `scripts/eval/cli.py` with cascade entry point; before restructuring |
| Access-date end-of-day | [d9e8588d0055c7ef26af375351377e1c8dcfc095](https://github.com/kblab2024/digitalregistrar/tree/d9e8588d0055c7ef26af375351377e1c8dcfc095) | Moves research components to attic; not an equivalent command surface |
| Publication-date candidate | [7c2a508d87795d5049828ad92d1bfc236e847d9f](https://github.com/kblab2024/digitalregistrar/tree/7c2a508d87795d5049828ad92d1bfc236e847d9f) | Release preparation; dependency changes |

Pre-reorganisation tree `e89eef3aa0ab2fb879d0f7c40505e5d4a1a4a81c`: evaluation CLI blob `8ab92f470da10998ff71f3f1a64be9ca782c25af`, organ-map blob `f81b2b2c1c712c62308b71083f680425a55341f9`, project blob `09138175d20103d7ad2c866f4276a20495974af5`, lock blob `d51a385f730b87b1cced12200ff8531d74813821`. These provider Git identities are not verified payload SHA-256. The candidate has a vendored TNM wheel: inspect rights and integrity, and isolate a minimal evaluator environment before any execution. Do not install the full GPU benchmark extra for aggregate replay if unnecessary.

## Next execution gate

Use the original cascade CLI (`python -m scripts.eval.cli cascade --help`) in a qualified isolated environment at the research candidate revision, then validate dummy-fixture command and output contracts before any actual corpus is admitted. Preserve original eligibility, organ and case-field scope, the actual seed/run IDs, adjudication version, nested matching, and all missingness/caveat rules; reconcile the article's external organ count with the older code's five numeric organ categories and separate Others, rather than assign a guessed mapping. Publication-date correspondence is unverified. Use the paper-linked 20263897 archive first only after source-specific rights/privacy/hosting admission, exact archive bytes and membership verified. No patient data, model inference, paid compute, raw logs or HF transfer in this increment.

## Narrow original-scorer execution gate

The path-limited [field scorer workflow](../.github/workflows/digital-registrar-canary.yml) checks out only twelve pinned upstream code/licence/lock files from the pre-reorganisation candidate. It verifies the commit, tree, file inventory and Git blob bytes before import, records SHA-256 digests, and uses a separate Python 3.13.5 environment with four binary-only, hash-locked packages selected from the upstream lock for Linux x86_64. No upstream application, extractor, CUDA dependencies, vendor wheel, model, report, clinical annotation or prediction archive is installed or read. This minimal field-scorer canary is not qualification of the entire upstream lock or full cascade.

Eleven authored fictional cases distinguish inclusive numeric tolerance, normalization, omitted keys, explicit null, case-level parse failure, null reference, unordered list comparison, subset error, ineligibility and organ-specific dispatch. The upstream outcome classifier is invoked twice and compared with independent, prespecified outcome/answerability/attempt triples. Only the synthetic outcome classifications and version/hash/attempt receipt are retained. Source inventory tampering, symlinks, unexpected/missing files and oracle mismatch fail closed. Do not use the fixture as clinical gold. No upstream code is copied into the consumer repository. Execution evidence must come from the exact hosted workflow; local helper tests are not a native upstream replay.

After this passes, qualify the full cascade CLI and independently specified dummy cohort (stage A/B/C gates and nested structure), still without real reports. Qualify further dependencies only for the measured scorer closure; do not install model extras by default. [PR #19](https://github.com/edithatogo/oncoreg-nlp/pull/19) owns T26.01–02; keep #18's synthetic native comparator and scoring definitions separate.

## 5 December: case-level cascade and nested scorer canary

Retain the previously successful eleven field outcomes from Actions run 47461629120. The extended path-limited workflow adds only the pinned original `nested_metrics.py` to the verified upstream file inventory (now thirteen files). It calls the original `score_case` for seven gating scenarios, verifies an eligible numeric field, and invokes `score_lymph_nodes` and `score_margins` on ten authored fictional comparisons. The independent expected tuples are declared before execution; repeat all comparisons and retain only the fixed synthetic metric projection and source/runtime/attempt evidence. Schema v2 adds `structured_outcomes` without replacing the scalar `outcomes`.

The hypotheses include node grouping by side/category rather than free-text station, split/merge equivalence, count tolerance versus laterality mismatch, margin order and distance tolerance, absent/extra rows, and a deliberately wrong margin category with matching involvement status. The upstream greedy match can count a structural match without category correctness; keep both measures and do not equate matching with clinical correctness. Do not infer clinical absence from an empty list. Stage gating and nested primitives are exercised directly, not the full cohort-level cascade CLI, reductions, report generation or clinical reference. The full CLI remains a later dependency/fixture qualification.

Local tests exercise oracle refusal for gate/group discrepancies, missing cases and bool/int coercion. Exact-head hosted execution is required before claiming any new upstream outcomes verified. No real TCGA source admission, acquisition, inference or publication.

## Single-run cohort qualification candidate (T26.02)

Extend the same path-limited canary to execute the original cascade CLI twice on nine authored fictional annotation records and eight pre-authored predictions. Explicitly include correct and incorrect eligibility, a missing prediction file, wrong organ, both-others, numeric tolerance, a wrong size and an omitted field. Original output CSV/Parquet and manifest are read in temporary storage; only integer aggregate observations are retained. Prespecify eligibility 6/9, organ classification 4/5 (actual B rows), and tumour-size 1 correct of 2 attempted out of 3 eligible. Compare original funnel counts with actual stage membership. Verify both nested reducers write outputs. Additional wheel pins derive from the same upstream lock; no model stack, vendor TNM wheel, clinical archive, paid resources or new workflow. This is a single-run synthetic qualification, not the paper's repeated-run analysis; no clinical accuracy claims. Keep T26.02 partial until exact-host evidence, cohort reducer qualification, and independent review.

## Repeated-cohort qualification candidate

Reuse the existing CLI and ten-wheel scoring environment. Run01 is the established nine-report fictional cohort; run02/run03 deliberately agree with its authored reference. These are control predictions, never model outputs. Check pooled eligibility 24/27, distinct reports 9, strict majority-correct eligibility 9/9, stage case-run counts 27/19/15 and tumour-size counts 13 correct / 14 attempted / 15 eligible. Inspect the five original multirun consistency output files. The case-level funnel counts any passing run and is not the actual stage case-run denominator. Majority of binary correctness here is a controlled diagnostic, not a general implementation of the paper's modal-value aggregation or clinical performance. Repeated-cohort hosted evidence remains separate from the already passing single-run receipt (47515998050).
