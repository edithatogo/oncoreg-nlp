use oncoreg_research::{Cell, Prediction, Reference, ScoreError, score};

#[test]
fn preserves_answerability_and_missingness_denominators() {
    let rows = [
        Cell::new(
            "fictional-a",
            "a",
            Reference::Observed("A"),
            Prediction::Value("A"),
        ),
        Cell::new(
            "fictional-a",
            "b",
            Reference::Derived("B"),
            Prediction::Value("C"),
        ),
        Cell::new(
            "fictional-a",
            "c",
            Reference::Observed("D"),
            Prediction::Abstain,
        ),
        Cell::new(
            "fictional-a",
            "d",
            Reference::Observed("E"),
            Prediction::Missing,
        ),
        Cell::new(
            "fictional-a",
            "e",
            Reference::Unavailable,
            Prediction::Unavailable,
        ),
        Cell::new(
            "fictional-a",
            "f",
            Reference::Unavailable,
            Prediction::Value("F"),
        ),
        Cell::new(
            "fictional-a",
            "g",
            Reference::NotApplicable,
            Prediction::Unavailable,
        ),
        Cell::new(
            "fictional-a",
            "h",
            Reference::Conflict,
            Prediction::Conflict,
        ),
        Cell::new(
            "fictional-a",
            "i",
            Reference::Uncertain,
            Prediction::Uncertain,
        ),
        Cell::new(
            "fictional-a",
            "j",
            Reference::Unassessed,
            Prediction::Value("J"),
        ),
    ];
    let metrics = score(&rows).unwrap();
    assert_eq!(metrics.assessed, 9);
    assert_eq!(metrics.unassessed, 1);
    assert_eq!(metrics.observed, 3);
    assert_eq!(metrics.derived, 1);
    assert_eq!(metrics.answerable_exact, 1);
    assert_eq!(metrics.exact, 4);
    assert_eq!(metrics.incorrect_value, 1);
    assert_eq!(metrics.unsupported_value, 1);
    assert_eq!(metrics.abstained, 1);
    assert_eq!(metrics.missing, 1);
    assert_eq!(metrics.status_mismatch, 1);
    assert_eq!(metrics.asserted_values, 3);
    assert_eq!(metrics.answerable_accuracy(), Some(0.25));
    assert_eq!(
        metrics.exact
            + metrics.incorrect_value
            + metrics.unsupported_value
            + metrics.abstained
            + metrics.missing
            + metrics.status_mismatch,
        metrics.assessed
    );
}

#[test]
fn unassessed_reference_does_not_count_as_an_unsupported_assertion() {
    let rows = [Cell::new(
        "fictional-a",
        "a",
        Reference::Unassessed,
        Prediction::Value("A"),
    )];
    let metrics = score(&rows).unwrap();
    assert_eq!(metrics.unassessed, 1);
    assert_eq!(metrics.unsupported_value, 0);
    assert_eq!(metrics.answerable_accuracy(), None);
    assert_eq!(metrics.assessed_accuracy(), None);
}

#[test]
fn duplicate_case_fields_and_blank_values_fail_closed() {
    let cell = Cell::new(
        "fictional-a",
        "a",
        Reference::Observed("A"),
        Prediction::Value("A"),
    );
    assert_eq!(score(&[cell, cell]), Err(ScoreError::DuplicateCell));
    assert_eq!(
        score(&[Cell::new(
            "fictional-a",
            "a",
            Reference::Observed(""),
            Prediction::Missing,
        )]),
        Err(ScoreError::BlankValue)
    );
    assert_eq!(
        score(&[Cell::new(
            "fictional-a",
            "a",
            Reference::Unavailable,
            Prediction::Value(" "),
        )]),
        Err(ScoreError::BlankValue)
    );
    assert_eq!(
        score(&[Cell::new(
            " ",
            "a",
            Reference::Unavailable,
            Prediction::Missing,
        )]),
        Err(ScoreError::BlankIdentifier)
    );
}

#[test]
fn scoring_is_exact_and_order_independent() {
    let a = Cell::new(
        "fictional-a",
        "a",
        Reference::Observed("01"),
        Prediction::Value("1"),
    );
    let b = Cell::new(
        "fictional-b",
        "a",
        Reference::Observed("01"),
        Prediction::Value("01"),
    );
    let result = score(&[a, b]).unwrap();
    assert_eq!(result.incorrect_value, 1);
    assert_eq!(result.exact, 1);
    assert_eq!(score(&[a, b]), score(&[b, a]));
}

#[test]
fn explicit_abstention_is_not_unavailable_or_missing() {
    let rows = [
        Cell::new(
            "fictional-a",
            "a",
            Reference::Unavailable,
            Prediction::Abstain,
        ),
        Cell::new(
            "fictional-a",
            "b",
            Reference::Unavailable,
            Prediction::Missing,
        ),
    ];
    let metrics = score(&rows).unwrap();
    assert_eq!(metrics.exact, 0);
    assert_eq!(metrics.abstained, 1);
    assert_eq!(metrics.missing, 1);
    assert_eq!(metrics.answerable_accuracy(), None);
}
