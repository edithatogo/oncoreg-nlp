//! Candidate independent scalar evaluation kernel, not the published Digital Registrar scorer.
//! No clinical inputs, model execution, source admission, or registry submission.

#![forbid(unsafe_code)]

pub mod medallion;

use std::collections::{BTreeMap, BTreeSet};

/// Independently adjudicated answerability and canonical value for one case-field cell.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Reference<'a> {
    Observed(&'a str),
    Derived(&'a str),
    Unavailable,
    NotApplicable,
    Uncertain,
    Conflict,
    Unassessed,
}

/// A comparator's output, after a separately qualified lossless adapter.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Prediction<'a> {
    Value(&'a str),
    Unavailable,
    NotApplicable,
    Uncertain,
    Conflict,
    Abstain,
    Missing,
}

/// One field at the frozen scalar evaluation grain, not an arbitrary nested group.
#[derive(Clone, Copy)]
pub struct Cell<'a> {
    case_id: &'a str,
    field_id: &'a str,
    reference: Reference<'a>,
    prediction: Prediction<'a>,
}

impl<'a> Cell<'a> {
    pub fn new(
        case_id: &'a str,
        field_id: &'a str,
        reference: Reference<'a>,
        prediction: Prediction<'a>,
    ) -> Self {
        Self {
            case_id,
            field_id,
            reference,
            prediction,
        }
    }
}

/// One independently adjudicated member of the frozen case-field universe.
#[derive(Clone, Copy)]
pub struct ReferenceCell<'a> {
    case_id: &'a str,
    field_id: &'a str,
    reference: Reference<'a>,
}

impl<'a> ReferenceCell<'a> {
    pub fn new(case_id: &'a str, field_id: &'a str, reference: Reference<'a>) -> Self {
        Self {
            case_id,
            field_id,
            reference,
        }
    }
}

/// An emitted comparator row, keyed independently of reference availability.
#[derive(Clone, Copy)]
pub struct PredictionCell<'a> {
    case_id: &'a str,
    field_id: &'a str,
    prediction: Prediction<'a>,
}

impl<'a> PredictionCell<'a> {
    pub fn new(case_id: &'a str, field_id: &'a str, prediction: Prediction<'a>) -> Self {
        Self {
            case_id,
            field_id,
            prediction,
        }
    }
}

/// Value-free errors; do not expose case IDs or source text in logs.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ScoreError {
    BlankIdentifier,
    DuplicateCell,
    BlankValue,
    EmptyUniverse,
}

/// Explicit denominators and mutually exclusive outcomes on assessed cells.
/// A value on a non-answerable cell is a flagged assertion, not by itself proof
/// of hallucination or clinical harm. Unassessed cells never enter accuracy.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Score {
    pub assessed: usize,
    pub unassessed: usize,
    pub observed: usize,
    pub derived: usize,
    pub answerable_exact: usize,
    pub exact: usize,
    pub incorrect_value: usize,
    pub unsupported_value: usize,
    pub abstained: usize,
    pub missing: usize,
    pub status_mismatch: usize,
    pub asserted_values: usize,
}

impl Score {
    pub fn answerable_accuracy(&self) -> Option<f64> {
        let denominator = self.observed + self.derived;
        if denominator == 0 {
            None
        } else {
            Some(self.answerable_exact as f64 / denominator as f64)
        }
    }

    pub fn assessed_accuracy(&self) -> Option<f64> {
        if self.assessed == 0 {
            None
        } else {
            Some(self.exact as f64 / self.assessed as f64)
        }
    }
}

/// Outcome of aligning against the complete frozen reference universe.
/// Audit marginals are deliberately separate from the assessed accuracy denominator.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct AlignedScore {
    pub score: Score,
    pub missing_prediction_rows: usize,
    pub unassessed_value_rows: usize,
    pub out_of_universe_rows: usize,
    pub out_of_universe_value_rows: usize,
}

fn validate_key(case_id: &str, field_id: &str) -> Result<(), ScoreError> {
    if case_id.trim().is_empty() || field_id.trim().is_empty() {
        Err(ScoreError::BlankIdentifier)
    } else {
        Ok(())
    }
}

fn validate_prediction(prediction: Prediction<'_>) -> Result<(), ScoreError> {
    if matches!(prediction, Prediction::Value(v) if v.trim().is_empty()) {
        Err(ScoreError::BlankValue)
    } else {
        Ok(())
    }
}

/// Left-join independently supplied comparator rows to the complete frozen gold universe.
/// Missing rows become Missing, never Unavailable; extra rows are counted, not silently dropped
/// or treated as adjudicated errors. Reject duplicates and malformed predictions everywhere.
/// Exact keys must already encode the agreed case and profile/edition-specific field grain.
/// Does not infer source availability, validate provenance, or align nested groups.
pub fn score_universe<'a>(
    gold: &[ReferenceCell<'a>],
    predictions: &[PredictionCell<'a>],
) -> Result<AlignedScore, ScoreError> {
    if gold.is_empty() {
        return Err(ScoreError::EmptyUniverse);
    }
    let mut emitted = BTreeMap::new();
    for row in predictions {
        validate_key(row.case_id, row.field_id)?;
        validate_prediction(row.prediction)?;
        if emitted
            .insert((row.case_id, row.field_id), row.prediction)
            .is_some()
        {
            return Err(ScoreError::DuplicateCell);
        }
    }
    let mut result = AlignedScore::default();
    let mut cells = Vec::with_capacity(gold.len());
    for row in gold {
        let prediction = match emitted.remove(&(row.case_id, row.field_id)) {
            Some(value) => value,
            None => {
                result.missing_prediction_rows += 1;
                Prediction::Missing
            }
        };
        if row.reference == Reference::Unassessed && matches!(prediction, Prediction::Value(_)) {
            result.unassessed_value_rows += 1;
        }
        cells.push(Cell::new(
            row.case_id,
            row.field_id,
            row.reference,
            prediction,
        ));
    }
    result.score = score(&cells)?;
    result.out_of_universe_rows = emitted.len();
    result.out_of_universe_value_rows = emitted
        .values()
        .filter(|p| matches!(p, Prediction::Value(_)))
        .count();
    Ok(result)
}

/// Score pre-aligned cells with exact canonical value equality. The caller must
/// supply every frozen gold cell (including Missing predictions), resolve
/// duplicate records upstream and account separately for out-of-universe
/// predictions. No normalization, evidence entailment, or clinical severity
/// judgment is performed here.
pub fn score(cells: &[Cell<'_>]) -> Result<Score, ScoreError> {
    let mut keys = BTreeSet::new();
    let mut totals = Score::default();
    for cell in cells {
        validate_key(cell.case_id, cell.field_id)?;
        if !keys.insert((cell.case_id, cell.field_id)) {
            return Err(ScoreError::DuplicateCell);
        }
        if matches!(cell.reference, Reference::Observed(v) | Reference::Derived(v) if v.trim().is_empty())
        {
            return Err(ScoreError::BlankValue);
        }
        validate_prediction(cell.prediction)?;
        if cell.reference == Reference::Unassessed {
            totals.unassessed += 1;
            continue;
        }
        totals.assessed += 1;
        let answer = match cell.reference {
            Reference::Observed(v) => {
                totals.observed += 1;
                Some(v)
            }
            Reference::Derived(v) => {
                totals.derived += 1;
                Some(v)
            }
            _ => None,
        };
        match cell.prediction {
            Prediction::Value(value) => {
                totals.asserted_values += 1;
                match answer {
                    Some(expected) if value == expected => {
                        totals.answerable_exact += 1;
                        totals.exact += 1;
                    }
                    Some(_) => totals.incorrect_value += 1,
                    None => totals.unsupported_value += 1,
                }
            }
            Prediction::Abstain => totals.abstained += 1,
            Prediction::Missing => totals.missing += 1,
            status => {
                if matches!(
                    (cell.reference, status),
                    (Reference::Unavailable, Prediction::Unavailable)
                        | (Reference::NotApplicable, Prediction::NotApplicable)
                        | (Reference::Uncertain, Prediction::Uncertain)
                        | (Reference::Conflict, Prediction::Conflict)
                ) {
                    totals.exact += 1;
                } else {
                    totals.status_mismatch += 1;
                }
            }
        }
    }
    Ok(totals)
}
