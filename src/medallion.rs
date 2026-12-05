//! Bounded, fictional-only structured-text baseline. No real registry mapping.

pub const MAX_DOCUMENT_BYTES: usize = 65_536;
pub const PROFILE: &str = "fictional-synoptic/v1";
pub const RULE: &str = "fictional-synoptic/v1/behaviour-candidate";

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
