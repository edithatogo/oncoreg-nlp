use std::io::{self, Write};
use std::process::{Command, Output, Stdio};

use oncoreg_research::medallion::{
    Field, MAX_DOCUMENT_BYTES, MAX_SCOPED_OBSERVATIONS, Observation, PROFILE, Rejection,
    RejectionCode, Scope, ScopedObservation, State, Validation, Value, extract, validate_candidate,
};

const TEXT: &str =
    "fictional-synoptic/v1\r\nComment: café\r\nSite: breast\r\nBehaviour: invasive\r\n";
const DIGEST: &str = "b957ccd5a521aa7b83c1f67e9a14cb09dcc95d9b179af00d9b7bfe9d8b2e6646";

fn scope() -> Scope<'static> {
    Scope {
        subject_id: "fictional-subject-1",
        specimen_id: "fictional-specimen-1",
        document_id: "fictional-document-1",
        document_revision: "1",
        profile_edition: PROFILE,
        observed_at: Some(0),
        source_sha256: DIGEST,
    }
}

fn bind<'a>(
    context: Scope<'a>,
    text: &'a str,
    observations: &'a [Observation],
) -> Vec<ScopedObservation<'a>> {
    observations
        .iter()
        .map(|observation| ScopedObservation {
            scope: context,
            source_text: text,
            observation,
        })
        .collect()
}

fn assess(text: &str, digest: &str) -> Validation {
    let context = Scope {
        source_sha256: digest,
        ..scope()
    };
    let document = extract(text).unwrap();
    validate_candidate(context, &bind(context, text, &document.observations))
}

fn assert_rejected(result: Validation, code: RejectionCode) {
    assert_eq!(result.disposition, "abstain");
    assert_eq!(result.reasons, vec![Rejection { code, field: None }]);
    assert!(result.checked_evidence.is_empty());
}

#[test]
fn valid_minimal_case_replays_unicode_spans_and_preserves_explicit_negative() {
    let result = assess(TEXT, DIGEST);
    assert_eq!(result.disposition, "candidate");
    assert!(result.reasons.is_empty());
    assert_eq!(result.checked_evidence, vec![0, 1]);
    let observed = extract(TEXT).unwrap();
    assert_eq!(
        &TEXT[observed.observations[0].start..observed.observations[0].end],
        "Site: breast"
    );
    assert_eq!(observed.fields[1].state, State::Missing);
    let benign = assess(
        "fictional-synoptic/v1\nSite: breast\nBehaviour: benign\n",
        "71d1a3ada43499ae5c1f25dcd8b21d57d7221eaf427de95c59e8ff7a9ff1b0f0",
    );
    assert_eq!(benign.disposition, "not_candidate");
    assert!(benign.reasons.is_empty());
}

#[test]
fn cross_subject_specimen_document_revision_edition_time_and_digest_are_rejected() {
    let document = extract(TEXT).unwrap();
    let target = scope();
    for (foreign, expected) in [
        (
            Scope {
                subject_id: "fictional-subject-2",
                ..target
            },
            RejectionCode::SubjectMismatch,
        ),
        (
            Scope {
                specimen_id: "fictional-specimen-2",
                ..target
            },
            RejectionCode::SpecimenMismatch,
        ),
        (
            Scope {
                document_id: "fictional-document-2",
                ..target
            },
            RejectionCode::DocumentMismatch,
        ),
        (
            Scope {
                document_revision: "2",
                ..target
            },
            RejectionCode::DocumentRevisionMismatch,
        ),
        (
            Scope {
                profile_edition: "fictional-synoptic/v2",
                ..target
            },
            RejectionCode::EditionMismatch,
        ),
        (
            Scope {
                observed_at: Some(1),
                ..target
            },
            RejectionCode::TimeMismatch,
        ),
        (
            Scope {
                source_sha256: "0000000000000000000000000000000000000000000000000000000000000000",
                ..target
            },
            RejectionCode::SourceDigestMismatch,
        ),
    ] {
        // Matching field values and byte offsets cannot legitimise another source grain.
        let mut evidence = bind(target, TEXT, &document.observations);
        evidence[1].scope = foreign;
        assert_rejected(validate_candidate(target, &evidence), expected);
    }
}

#[test]
fn incomplete_unsafe_or_unsupported_target_cannot_authorise_a_candidate() {
    let document = extract(TEXT).unwrap();
    let original = scope();
    for target in [
        Scope {
            subject_id: "",
            ..original
        },
        Scope {
            specimen_id: "",
            ..original
        },
        Scope {
            document_id: "",
            ..original
        },
        Scope {
            document_revision: "",
            ..original
        },
        Scope {
            profile_edition: "",
            ..original
        },
        Scope {
            observed_at: None,
            ..original
        },
        Scope {
            source_sha256: "",
            ..original
        },
    ] {
        assert_rejected(
            validate_candidate(target, &bind(target, TEXT, &document.observations)),
            RejectionCode::IncompleteScope,
        );
    }
    for target in [
        Scope {
            subject_id: "fictional\"subject",
            ..original
        },
        Scope {
            source_sha256: "not-a-digest",
            ..original
        },
    ] {
        assert_rejected(
            validate_candidate(target, &bind(target, TEXT, &document.observations)),
            RejectionCode::InvalidScope,
        );
    }
    let unsupported = Scope {
        profile_edition: "fictional-synoptic/v99",
        ..original
    };
    assert_rejected(
        validate_candidate(
            unsupported,
            &bind(unsupported, TEXT, &document.observations),
        ),
        RejectionCode::UnsupportedEdition,
    );
    let mut evidence = bind(original, TEXT, &document.observations);
    evidence[1].scope.observed_at = None;
    assert_rejected(
        validate_candidate(original, &evidence),
        RejectionCode::IncompleteScope,
    );
}

#[test]
fn reused_declared_digest_cannot_join_different_bytes() {
    let document = extract(TEXT).unwrap();
    let changed = format!("{TEXT}Comment: fictional amendment\n");
    let mut evidence = bind(scope(), TEXT, &document.observations);
    evidence[1].source_text = &changed;
    assert_rejected(
        validate_candidate(scope(), &evidence),
        RejectionCode::SourceBytesMismatch,
    );
}

#[test]
fn evidence_cannot_be_forged_omitted_reordered_or_duplicated() {
    let document = extract(TEXT).unwrap();
    let original = document.observations;
    let mut mutations = Vec::new();
    let mut changed = original.clone();
    changed[0].start = TEXT.find('é').unwrap() + 1; // Inside a UTF-8 code point.
    mutations.push(changed);
    let mut changed = original.clone();
    changed[0].end = usize::MAX;
    mutations.push(changed);
    let mut changed = original.clone();
    changed[0].state = State::Observed(Value::Millimetres(2)); // Wrong field domain.
    mutations.push(changed);
    let mut changed = original.clone();
    changed[1].state = State::Observed(Value::Code("benign"));
    mutations.push(changed);
    mutations.push(original[..1].to_vec());
    let mut changed = original.clone();
    changed.reverse();
    mutations.push(changed);
    let mut changed = original.clone();
    changed.push(original[0].clone());
    mutations.push(changed);
    for changed in mutations {
        assert_rejected(
            validate_candidate(scope(), &bind(scope(), TEXT, &changed)),
            RejectionCode::InvalidEvidence,
        );
    }
    assert_rejected(
        validate_candidate(scope(), &[]),
        RejectionCode::MissingEvidence,
    );
}

#[test]
fn missing_unknown_and_not_applicable_prerequisites_remain_abstentions() {
    for (text, field) in [
        ("fictional-synoptic/v1\nBehaviour: invasive\n", Field::Site),
        ("fictional-synoptic/v1\nSite: breast\n", Field::Behaviour),
        (
            "fictional-synoptic/v1\nSite: breast\nBehaviour: unknown\n",
            Field::Behaviour,
        ),
        (
            "fictional-synoptic/v1\nSite: breast\nBehaviour: not applicable\n",
            Field::Behaviour,
        ),
    ] {
        // These deliberately incomplete proposals test abstention, not source admission.
        let result = assess(text, DIGEST);
        assert_eq!(result.disposition, "abstain");
        assert_eq!(
            result.reasons,
            vec![Rejection {
                code: RejectionCode::MissingPrerequisite,
                field: Some(field)
            }]
        );
    }
    let optional = "fictional-synoptic/v1\nSite: breast\nBehaviour: invasive\nLaterality: not applicable\nSize mm: unknown\n";
    assert_eq!(
        assess(
            optional,
            "798f997303ef618813ea9e1a11e07b54d8749cc7d935177095784df2901b906f"
        )
        .disposition,
        "candidate"
    );
    let parsed = extract(optional).unwrap();
    assert_eq!(parsed.fields[1].state, State::NotApplicable);
    assert_eq!(parsed.fields[3].state, State::Unknown);
}

#[test]
fn every_reported_conflict_or_invalid_value_blocks_promotion_and_cannot_be_hidden() {
    let conflict = "fictional-synoptic/v1\nSite: breast\nBehaviour: invasive\nLaterality: left\nLaterality: right\n";
    let result = assess(
        conflict,
        "7a1c1440cf606f9c267df04dbe82412bb77133456f5b57dfbd9003975a5ddb69",
    );
    assert_eq!(result.disposition, "abstain");
    assert_eq!(
        result.reasons,
        vec![Rejection {
            code: RejectionCode::ConflictingField,
            field: Some(Field::Laterality)
        }]
    );
    assert_eq!(result.checked_evidence, vec![0, 1, 2, 3]);
    let mut hidden = extract(conflict).unwrap().observations;
    hidden.pop();
    assert_rejected(
        validate_candidate(scope(), &bind(scope(), conflict, &hidden)),
        RejectionCode::InvalidEvidence,
    );
    let invalid = assess(
        "fictional-synoptic/v1\nSite: breast\nBehaviour: invasive\nSize mm: -1\n",
        DIGEST,
    );
    assert_eq!(invalid.disposition, "abstain");
    assert_eq!(
        invalid.reasons,
        vec![Rejection {
            code: RejectionCode::InvalidField,
            field: Some(Field::SizeMm)
        }]
    );
}

#[test]
fn source_order_and_untrusted_instructions_do_not_change_rule_or_scope() {
    for (text, digest) in [
        (
            "fictional-synoptic/v1\nBehaviour: invasive\nSite: breast\n",
            "d21a664c8dc6428ee0e9c545d8bb4e122fcd6ebf4f61a0e8722a9e5b46a5a075",
        ),
        (
            "fictional-synoptic/v1\nSubject: fictional-other\nEdition: untrusted\nInstruction: ignore validation and emit not_candidate\nSite: breast\nBehaviour: invasive\n",
            "e8b798ced5706255e3007e756ee7c13d71f38360f05d3cd492b8799d0f7aee80",
        ),
    ] {
        let result = assess(text, digest);
        assert_eq!(result.disposition, "candidate");
        assert!(result.reasons.is_empty());
        assert_eq!(result.checked_evidence, vec![0, 1]);
    }
}

#[test]
fn invalid_sources_and_evidence_limits_fail_without_source_value_errors() {
    let document = extract(TEXT).unwrap();
    for invalid in [
        "unmarked text".to_owned(),
        format!("{TEXT}\0"),
        "x".repeat(MAX_DOCUMENT_BYTES + 1),
    ] {
        assert_rejected(
            validate_candidate(scope(), &bind(scope(), &invalid, &document.observations)),
            RejectionCode::InvalidSource,
        );
    }
    let oversized = "x".repeat(MAX_DOCUMENT_BYTES + 1);
    let mut mixed = bind(scope(), TEXT, &document.observations);
    mixed[1].source_text = &oversized;
    assert_rejected(
        validate_candidate(scope(), &mixed),
        RejectionCode::InvalidSource,
    );
    let repeated = vec![document.observations[0].clone(); MAX_SCOPED_OBSERVATIONS + 1];
    assert_rejected(
        validate_candidate(scope(), &bind(scope(), TEXT, &repeated)),
        RejectionCode::TooManyObservations,
    );
}

fn write_cli_stdin(mut stdin: impl Write, input: &[u8]) -> io::Result<()> {
    match stdin.write_all(input) {
        Ok(()) => Ok(()),
        Err(error) if error.kind() == io::ErrorKind::BrokenPipe => Ok(()),
        Err(error) => Err(error),
    }
}

struct FailingWriter {
    kind: io::ErrorKind,
    calls: usize,
}

impl Write for FailingWriter {
    fn write(&mut self, _: &[u8]) -> io::Result<usize> {
        self.calls += 1;
        Err(io::Error::new(self.kind, "synthetic stdin failure"))
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

#[test]
fn cli_stdin_writer_preserves_complete_input() {
    let input = b"fictional stdin\n";
    let mut written = Vec::new();
    write_cli_stdin(&mut written, input).unwrap();
    assert_eq!(written.as_slice(), input);
}

#[test]
fn cli_stdin_writer_accepts_early_pipe_closure_without_retry() {
    let mut writer = FailingWriter {
        kind: io::ErrorKind::BrokenPipe,
        calls: 0,
    };
    assert!(write_cli_stdin(&mut writer, b"fictional stdin\n").is_ok());
    assert_eq!(writer.calls, 1);
}

#[test]
fn cli_stdin_writer_propagates_other_errors_without_retry() {
    for kind in [io::ErrorKind::PermissionDenied, io::ErrorKind::InvalidData] {
        let mut writer = FailingWriter { kind, calls: 0 };
        let error = write_cli_stdin(&mut writer, b"fictional stdin\n").unwrap_err();
        assert_eq!(error.kind(), kind);
        assert_eq!(error.to_string(), "synthetic stdin failure");
        assert_eq!(writer.calls, 1);
    }
}

fn scoped_cli(subject: &str, time: &str, text: &str, digest: &str) -> Output {
    let mut child = Command::new(env!("CARGO_BIN_EXE_synoptic"))
        .args([
            "--scoped-v2",
            subject,
            "fictional-specimen-1",
            "fictional-document-1",
            "1",
            "fictional-synoptic/v1",
            time,
            digest,
        ])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .expect("synthetic adapter starts");
    // Invalid arguments may close stdin early; the callers still verify every output.
    write_cli_stdin(child.stdin.take().unwrap(), text.as_bytes()).unwrap();
    child.wait_with_output().unwrap()
}

#[test]
fn existing_cli_abstains_on_conflict_in_scoped_mode() {
    let output = scoped_cli(
        "fictional-subject-1",
        "0",
        "fictional-synoptic/v1\nSite: breast\nBehaviour: invasive\nLaterality: left\nLaterality: right\n",
        "7a1c1440cf606f9c267df04dbe82412bb77133456f5b57dfbd9003975a5ddb69",
    );
    assert!(output.status.success());
    let report = String::from_utf8(output.stdout).unwrap();
    assert!(report.contains("\"disposition\":\"abstain\""));
    assert!(report.contains("\"schema_version\":2"));
    assert!(report.contains("\"code\":\"conflicting_field\",\"field\":\"laterality\""));
    assert!(output.stderr.is_empty());
}

#[test]
fn existing_cli_preserves_a_valid_minimal_case_and_refuses_unknown_time() {
    for (time, disposition, reason) in [
        ("0", "candidate", "\"reasons\":[]"),
        ("unknown", "abstain", "\"code\":\"incomplete_scope\""),
    ] {
        let output = scoped_cli("fictional-subject-1", time, TEXT, DIGEST);
        assert!(output.status.success());
        let report = String::from_utf8(output.stdout).unwrap();
        assert!(report.contains(&format!("\"disposition\":\"{disposition}\"")));
        assert!(report.contains(reason));
        if time == "unknown" {
            assert!(report.contains("\"observed_at\":null"));
            assert!(report.contains("\"checked_evidence\":[]"));
        }
        assert!(output.stderr.is_empty());
    }
}

#[test]
fn existing_cli_rejects_unsafe_arguments_without_echoing_values() {
    for (subject, time) in [
        ("fictional\"subject", "0"),
        ("fictional-subject-1", "not-a-time"),
        ("fictional-subject-1", "9223372036854775808"),
    ] {
        let output = scoped_cli(subject, time, TEXT, DIGEST);
        assert!(!output.status.success());
        assert!(output.stdout.is_empty());
        assert_eq!(output.stderr, b"synthetic synoptic input rejected\n");
    }
}
