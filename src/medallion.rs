//! Bounded, fictional-only structured-text baseline. No real registry mapping.

pub const MAX_DOCUMENT_BYTES: usize = 65_536;
pub const PROFILE: &str = "fictional-synoptic/v1";
pub const RULE: &str = "fictional-synoptic/v1/behaviour-candidate";
pub const SCOPED_RULE: &str = "fictional-synoptic/v2/scoped-behaviour-candidate";
pub const MAX_SCOPED_OBSERVATIONS: usize = 256;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Field {
    Site,
    Laterality,
    Behaviour,
    SizeMm,
}

impl Field {
    const ALL: [Self; 4] = [Self::Site, Self::Laterality, Self::Behaviour, Self::SizeMm];

    pub fn id(self) -> &'static str {
        match self {
            Self::Site => "site",
            Self::Laterality => "laterality",
            Self::Behaviour => "behaviour",
            Self::SizeMm => "size_mm",
        }
    }

    fn from_label(label: &str) -> Option<Self> {
        match label {
            "Site" => Some(Self::Site),
            "Laterality" => Some(Self::Laterality),
            "Behaviour" => Some(Self::Behaviour),
            "Size mm" => Some(Self::SizeMm),
            _ => None,
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Value {
    Code(&'static str),
    Millimetres(u32),
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum State {
    Observed(Value),
    Unknown,
    NotApplicable,
    Invalid,
    Missing,
    Conflict,
}

impl State {
    pub fn label(self) -> &'static str {
        match self {
            Self::Observed(_) => "observed",
            Self::Unknown => "unknown",
            Self::NotApplicable => "not_applicable",
            Self::Invalid => "invalid",
            Self::Missing => "missing",
            Self::Conflict => "conflict",
        }
    }
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Observation {
    pub field: Field,
    pub state: State,
    /// Half-open UTF-8 byte offsets into the original source, excluding line ending.
    pub start: usize,
    pub end: usize,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Projection {
    pub field: Field,
    pub state: State,
    /// Indices into the same document's observation list; not source offsets.
    pub evidence: Vec<usize>,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Document {
    pub observations: Vec<Observation>,
    pub fields: Vec<Projection>,
    pub disposition: &'static str,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum InputError {
    TooLarge,
    InvalidMarker,
    InvalidControl,
}

/// One exact fictional source context, assigned by the trusted caller, never by a model.
/// The caller must verify `source_sha256` against the original bytes before binding it.
/// This module checks equality, not SHA-256 authenticity or source admission.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Scope<'a> {
    pub subject_id: &'a str,
    pub specimen_id: &'a str,
    pub document_id: &'a str,
    pub document_revision: &'a str,
    pub profile_edition: &'a str,
    /// Exact caller-supplied UTC Unix second; None remains unknown, never a default date.
    pub observed_at: Option<i64>,
    pub source_sha256: &'a str,
}

/// A proposed observation bound to its original bytes and trusted source context.
/// Supplying this struct does not establish that the observation or scope is correct.
pub struct ScopedObservation<'a> {
    pub scope: Scope<'a>,
    pub source_text: &'a str,
    pub observation: &'a Observation,
}

/// Value-free reasons: safe to record without source text or subject identifiers.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum RejectionCode {
    InvalidScope,
    IncompleteScope,
    UnsupportedEdition,
    SubjectMismatch,
    SpecimenMismatch,
    DocumentMismatch,
    DocumentRevisionMismatch,
    EditionMismatch,
    TimeMismatch,
    SourceDigestMismatch,
    SourceBytesMismatch,
    MissingEvidence,
    TooManyObservations,
    InvalidSource,
    InvalidEvidence,
    ConflictingField,
    InvalidField,
    MissingPrerequisite,
}

impl RejectionCode {
    pub fn id(self) -> &'static str {
        match self {
            Self::InvalidScope => "invalid_scope",
            Self::IncompleteScope => "incomplete_scope",
            Self::UnsupportedEdition => "unsupported_edition",
            Self::SubjectMismatch => "subject_mismatch",
            Self::SpecimenMismatch => "specimen_mismatch",
            Self::DocumentMismatch => "document_mismatch",
            Self::DocumentRevisionMismatch => "document_revision_mismatch",
            Self::EditionMismatch => "edition_mismatch",
            Self::TimeMismatch => "time_mismatch",
            Self::SourceDigestMismatch => "source_digest_mismatch",
            Self::SourceBytesMismatch => "source_bytes_mismatch",
            Self::MissingEvidence => "missing_evidence",
            Self::TooManyObservations => "too_many_observations",
            Self::InvalidSource => "invalid_source",
            Self::InvalidEvidence => "invalid_evidence",
            Self::ConflictingField => "conflicting_field",
            Self::InvalidField => "invalid_field",
            Self::MissingPrerequisite => "missing_prerequisite",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Rejection {
    pub code: RejectionCode,
    pub field: Option<Field>,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Validation {
    /// Fictional candidate/not_candidate/abstain, never a staging or notification decision.
    pub disposition: &'static str,
    pub reasons: Vec<Rejection>,
    /// Observation indices whose complete source replay and scope checks succeeded.
    pub checked_evidence: Vec<usize>,
}

impl Validation {
    fn rejected(code: RejectionCode) -> Self {
        Self {
            disposition: "abstain",
            reasons: vec![Rejection { code, field: None }],
            checked_evidence: Vec::new(),
        }
    }
}

fn scope_error(scope: Scope<'_>) -> Option<RejectionCode> {
    let tokens = [
        scope.subject_id,
        scope.specimen_id,
        scope.document_id,
        scope.document_revision,
        scope.profile_edition,
        scope.source_sha256,
    ];
    if tokens.iter().any(|token| {
        token.len() > 128
            || !token
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'-' | b'_' | b'.' | b'/' | b':'))
    }) {
        return Some(RejectionCode::InvalidScope);
    }
    if tokens.iter().any(|token| token.is_empty()) || scope.observed_at.is_none() {
        return Some(RejectionCode::IncompleteScope);
    }
    if scope.source_sha256.len() != 64
        || !scope
            .source_sha256
            .bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
    {
        return Some(RejectionCode::InvalidScope);
    }
    None
}

/// Validate a candidate for one exact source grain; cross-document aggregation is unsupported.
/// Replays the existing explicit-label parser and requires all its observations, in source
/// order. This prevents dropping a contradiction, substituting a value, or forging a span.
/// Site and Behaviour are prerequisites of this fictional rule only. Other absent/unknown
/// fields remain explicit; any reported conflict or invalid field prevents promotion.
pub fn validate_candidate(target: Scope<'_>, evidence: &[ScopedObservation<'_>]) -> Validation {
    if let Some(code) = scope_error(target) {
        return Validation::rejected(code);
    }
    if target.profile_edition != PROFILE {
        return Validation::rejected(RejectionCode::UnsupportedEdition);
    }
    let Some(first) = evidence.first() else {
        return Validation::rejected(RejectionCode::MissingEvidence);
    };
    if evidence.len() > MAX_SCOPED_OBSERVATIONS {
        return Validation::rejected(RejectionCode::TooManyObservations);
    }
    if first.source_text.len() > MAX_DOCUMENT_BYTES {
        return Validation::rejected(RejectionCode::InvalidSource);
    }
    for item in evidence {
        if item.source_text.len() > MAX_DOCUMENT_BYTES {
            return Validation::rejected(RejectionCode::InvalidSource);
        }
        if let Some(code) = scope_error(item.scope) {
            return Validation::rejected(code);
        }
        let differences = [
            (
                item.scope.subject_id != target.subject_id,
                RejectionCode::SubjectMismatch,
            ),
            (
                item.scope.specimen_id != target.specimen_id,
                RejectionCode::SpecimenMismatch,
            ),
            (
                item.scope.document_id != target.document_id,
                RejectionCode::DocumentMismatch,
            ),
            (
                item.scope.document_revision != target.document_revision,
                RejectionCode::DocumentRevisionMismatch,
            ),
            (
                item.scope.profile_edition != target.profile_edition,
                RejectionCode::EditionMismatch,
            ),
            (
                item.scope.observed_at != target.observed_at,
                RejectionCode::TimeMismatch,
            ),
            (
                item.scope.source_sha256 != target.source_sha256,
                RejectionCode::SourceDigestMismatch,
            ),
        ];
        if let Some((_, code)) = differences.into_iter().find(|(different, _)| *different) {
            return Validation::rejected(code);
        }
        if item.source_text != first.source_text {
            return Validation::rejected(RejectionCode::SourceBytesMismatch);
        }
    }
    let Ok(replayed) = extract(first.source_text) else {
        return Validation::rejected(RejectionCode::InvalidSource);
    };
    if replayed.observations.len() != evidence.len()
        || replayed
            .observations
            .iter()
            .zip(evidence)
            .any(|(expected, item)| expected != item.observation)
    {
        return Validation::rejected(RejectionCode::InvalidEvidence);
    }
    let reasons: Vec<_> = replayed
        .fields
        .iter()
        .filter_map(|field| {
            let code = match field.state {
                State::Conflict => RejectionCode::ConflictingField,
                State::Invalid => RejectionCode::InvalidField,
                State::Missing | State::Unknown | State::NotApplicable
                    if matches!(field.field, Field::Site | Field::Behaviour) =>
                {
                    RejectionCode::MissingPrerequisite
                }
                _ => return None,
            };
            Some(Rejection {
                code,
                field: Some(field.field),
            })
        })
        .collect();
    Validation {
        disposition: if reasons.is_empty() {
            replayed.disposition
        } else {
            "abstain"
        },
        reasons,
        checked_evidence: (0..evidence.len()).collect(),
    }
}

fn decode(field: Field, value: &str) -> State {
    if value == "unknown" {
        return State::Unknown;
    }
    if value == "not applicable" {
        return State::NotApplicable;
    }
    let code = match field {
        Field::Site => match value {
            "breast" => Some("breast"),
            "colorectal" => Some("colorectal"),
            "lung" => Some("lung"),
            _ => None,
        },
        Field::Laterality => match value {
            "left" => Some("left"),
            "right" => Some("right"),
            "bilateral" => Some("bilateral"),
            _ => None,
        },
        Field::Behaviour => match value {
            "benign" => Some("benign"),
            "in situ" => Some("in_situ"),
            "invasive" => Some("invasive"),
            _ => None,
        },
        Field::SizeMm => {
            return if !value.is_empty() && value.bytes().all(|b| b.is_ascii_digit()) {
                match value.parse::<u32>() {
                    Ok(n) => State::Observed(Value::Millimetres(n)),
                    Err(_) => State::Invalid,
                }
            } else {
                State::Invalid
            };
        }
    };
    code.map_or(State::Invalid, |v| State::Observed(Value::Code(v)))
}

/// Explicit labels only; never infer from free prose or conflate absence with a negative.
/// This marker is a synthetic test contract, not a privacy or data admission control.
pub fn extract(text: &str) -> Result<Document, InputError> {
    if text.len() > MAX_DOCUMENT_BYTES {
        return Err(InputError::TooLarge);
    }
    if text
        .chars()
        .any(|c| c.is_control() && !matches!(c, '\n' | '\r' | '\t'))
    {
        return Err(InputError::InvalidControl);
    }
    if text.lines().next() != Some(PROFILE) {
        return Err(InputError::InvalidMarker);
    }
    let mut observations = Vec::new();
    let mut offset = 0;
    for part in text.split_inclusive('\n') {
        let line = part.trim_end_matches(['\r', '\n']);
        if let Some((label, value)) = line.split_once(':')
            && let Some(field) = Field::from_label(label.trim())
        {
            observations.push(Observation {
                field,
                state: decode(field, value.trim()),
                start: offset,
                end: offset + line.len(),
            });
        }
        offset += part.len();
    }
    let fields: Vec<_> = Field::ALL
        .into_iter()
        .map(|field| {
            let evidence: Vec<_> = observations
                .iter()
                .enumerate()
                .filter_map(|(i, obs)| (obs.field == field).then_some(i))
                .collect();
            let state = match evidence.first() {
                None => State::Missing,
                Some(&first) => {
                    let initial = observations[first].state;
                    if evidence.iter().all(|&i| observations[i].state == initial) {
                        initial
                    } else {
                        State::Conflict
                    }
                }
            };
            Projection {
                field,
                state,
                evidence,
            }
        })
        .collect();
    // Deliberately fictional applicability rule, not a legal/clinical rule.
    let disposition = match fields[2].state {
        State::Observed(Value::Code("invasive" | "in_situ")) => "candidate",
        State::Observed(Value::Code("benign")) => "not_candidate",
        _ => "abstain",
    };
    Ok(Document {
        observations,
        fields,
        disposition,
    })
}
