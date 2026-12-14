# Scoped fictional candidate validation (T24 increment)

## Research question and measured gap

Can the existing synthetic Rust extraction path refuse a candidate when its source
scope, evidence or prerequisites are inconsistent, while preserving the frozen
v1 comparison? At main `2f809f7da3286ce1f4dc257bd75d337543ea5bec`, the fictional
behaviour rule considered Behaviour alone: the admitted fixture contains opposing
laterality observations but returns `candidate`. There was no subject, specimen,
document revision, profile edition or time binding. This is a deterministic
software gap, not evidence of clinical accuracy or an improvement over Digital
Registrar. The latter remains a separately qualified reference path.

The increment reuses `medallion::extract`, its explicit labels, typed states,
field domains, byte offsets and projection. `validate_candidate` adds a bounded
predicate gate; no solver, graph service, model or new dependency is needed.
Track [T24](../conductor/tracks/t24_neurosymbolic_20261204/plan.md),
[issue #9](https://github.com/edithatogo/oncoreg-nlp/issues/9) and central
[implementation follow-through #451](https://github.com/edithatogo/repository-standards/issues/451)
retain the wider acceptance work.

## Contract and trust boundary

The trusted caller supplies a `Scope`, separately from the proposed observations
and original source bytes. Every bound observation must match the requested scope:

| Scope component | Meaning and check |
| --- | --- |
| `subject_id`, `specimen_id` | Exact opaque caller-assigned entity identifiers |
| `document_id`, `document_revision` | Exact document and revision; no merging amendments |
| `profile_edition` | Exactly the supported `fictional-synoptic/v1` value vocabulary |
| `observed_at` | Exact UTC Unix second; missing time remains unknown and prevents promotion |
| `source_sha256` | Caller-verified original-byte digest; equality is checked in Rust |

**Rust does not calculate or authenticate SHA-256, establish subject identity,
admit a document, or verify a caller's authority.** In the existing Python caller,
`stage_bronze` and `verified_bytes` enforce the one admitted fixture's exact bytes
and SHA-256 before assigning this scope or invoking Rust. A standalone CLI caller
must provide its own qualified source binding. The CLI reports
`scope_binding: caller_supplied`; it does not claim source-integrity verification.
Source/model text cannot set scope identifiers, rules or policy. The fixture
marker alone is not a privacy/admission control.

This version accepts one exact document/revision/time grain, at most 65,536
source bytes and 256 observations. It refuses cross-document or cross-subject
aggregation, different bytes under the same declared identity, missing scope,
unsupported editions and temporal mismatches. It does not resolve supersession,
partial dates, intervals, multiple primaries or relationships between documents.
Scope tokens use a bounded ASCII identifier alphabet; they are not clinical names.

All observations must exactly replay through the existing parser, in source
order, including field, typed value/state and half-open UTF-8 byte offsets. A
proposer cannot omit a competing observation, invent a value, reuse another
document's offsets, or duplicate a selected span. Replay establishes this
explicit-label grammar's consistency, not general language entailment or factual
truth. Unrecognised prose remains outside the grammar.

## Fictional rule and explanation

The new rule is `fictional-synoptic/v2/scoped-behaviour-candidate`. It requires
observed Site and Behaviour **only for this named fictional rule**. Every
reported conflict or invalid field blocks promotion. Missing, unknown and
not-applicable optional fields remain distinct and produce no inferred negative.
An explicit benign Behaviour can produce `not_candidate`; uncertainty cannot.
There is no clinical staging, notification eligibility or jurisdiction policy.

The result retains all source observations/projections, a versioned rule ID,
`candidate`/`not_candidate`/`abstain`, value-free reason codes with field IDs, and
the checked evidence indexes. Scope or replay rejection returns no checked
evidence. A field conflict can retain checked evidence while still abstaining;
verified attachment is separate from a supported candidate disposition.

## Existing caller and compatibility

The no-argument `synoptic` CLI and its v1 output remain unchanged. Scoped mode uses
the same stdin source and the following trusted-caller arguments:

```text
synoptic --scoped-v2 SUBJECT SPECIMEN DOCUMENT REVISION PROFILE_EDITION OBSERVED_AT SHA256
```

`OBSERVED_AT=unknown` is represented as JSON null and abstains. Malformed
arguments/unsafe identifiers fail with a fixed value-free error. Domain refusal
returns a valid v2 report with `disposition: abstain`; callers must inspect it.

`scripts/synthetic_medallion.py` runs both modes on the unchanged admitted fixture,
checks complete outputs against independently authored expectations, and replays
them in two fresh private stores. Existing bronze/silver/gold v1 documents remain
unchanged. One new `gold-scoped-v2.jsonl` binds the trusted scope, original digest,
silver digest, checked evidence and refusal. It is a separately versioned result;
the historical v1 `candidate` is not reinterpreted or overwritten.

## Qualification and limits

The focused native checks cover a valid minimal candidate, explicit negative,
missing/unknown/not-applicable prerequisites, conflicting/invalid fields, every
scope component, stale byte identity, omitted/forged/reordered/duplicate evidence,
Unicode/CRLF offsets, source instructions and bounded input. The existing Python
oracle checks the real CLI wire output, complete scope, conflict explanation and
deterministic artifact replay. Its existing negative admission tests remain.

The hosted-first T25 workflow is the acceptance authority. [PR #25](https://github.com/edithatogo/oncoreg-nlp/pull/25)
contains the scoped increment. Its initial behavioral red head
`ffea2640fc74b248abd68e13ace1b5bf7941c45d` has the same tree as local test seed
`60bf4bf854fb50e17469936199aedab05a4d2c6c`.
[Native run 49399325697](https://github.com/edithatogo/oncoreg-nlp/actions/runs/49399325697),
job `152044485542`, used Rust/Cargo 1.99.1. Formatting and Clippy passed, all 13
existing tests passed, and the new CLI test failed at the intended assertion:
the legacy result lacked `disposition: abstain`. Source checks, privacy and
community checks also passed on that head. The separate existing ALint installer
failed upstream acquisition; it is not counted as successful qualification.

The receiving repair updates only the ALint action acquisition path in Repository
Health. Upstream repository ID `1214597864` moved from `asamarts/alint` to
`zeropier/alint`; the old action fetched an unavailable raw installer URL. The
immutable [upstream action `1fad2878`](https://github.com/zeropier/alint/commit/1fad28781688a54ab2c158e8fe31577298437383)
uses its bundled installer and verifies the historical signer with the exact tag
identity. The binary remains explicitly pinned to `v0.22.1` and
`ALINT_REQUIRE_VERIFY=1` remains enabled. This is an acquisition repair, not a gate
exception; the repaired hosted job still has to pass.

Independent source review of the implementation found no concrete blocker in
scope matching, missing-time refusal, complete evidence replay, JSON identifier
safety or the caller's source-byte verification. That review executed no tests.
The successful exact-head green run must be recorded on PR #25 before acceptance;
this document does not treat the red run or source review as a native pass.
No local native test execution is claimed here. No model, actual patient material,
clinical labels, paid compute, data acquisition or automatic staging is used.
T24 remains partial: approved clinical/standards rules, independent scientific
acceptance, neural/hybrid comparisons and the other prerequisite tracks are open.

Rollback is a normal revert of this scoped increment. It restores the previous
caller; the original v1 fixture, semantics and artifacts are already preserved.
