use oncoreg_research::{
    Prediction, PredictionCell, Reference, ReferenceCell, ScoreError, score_universe,
};

#[test]
fn left_join_keeps_every_gold_cell_and_counts_extra_predictions() {
    let gold = [
        ReferenceCell::new("fictional-a", "profile/v1/a", Reference::Observed("A")),
        ReferenceCell::new("fictional-a", "profile/v1/b", Reference::Derived("B")),
        ReferenceCell::new("fictional-a", "profile/v1/c", Reference::Unassessed),
        ReferenceCell::new("fictional-b", "profile/v1/a", Reference::Unavailable),
    ];
    let predictions = [
        PredictionCell::new("fictional-a", "profile/v1/a", Prediction::Value("A")),
        PredictionCell::new("fictional-a", "profile/v1/c", Prediction::Value("C")),
        PredictionCell::new("fictional-b", "profile/v1/a", Prediction::Abstain),
        PredictionCell::new("fictional-a", "profile/v2/a", Prediction::Value("A")),
        PredictionCell::new("fictional-c", "profile/v1/a", Prediction::Unavailable),
    ];
    let result = score_universe(&gold, &predictions).unwrap();
    assert_eq!(result.score.assessed, 3);
    assert_eq!(result.score.unassessed, 1);
    assert_eq!(result.score.answerable_exact, 1);
    assert_eq!(result.score.answerable_accuracy(), Some(0.5));
    assert_eq!(result.score.missing, 1);
    assert_eq!(result.score.abstained, 1);
    assert_eq!(result.missing_prediction_rows, 1);
    assert_eq!(result.unassessed_value_rows, 1);
    assert_eq!(result.out_of_universe_rows, 2);
    assert_eq!(result.out_of_universe_value_rows, 1);
    let mut reversed_gold = gold;
    reversed_gold.reverse();
    let mut reversed_predictions = predictions;
    reversed_predictions.reverse();
    assert_eq!(
        score_universe(&reversed_gold, &reversed_predictions),
        Ok(result)
    );
}

#[test]
fn missing_rows_are_not_abstentions_or_evidence_of_absence() {
    let gold = [
        ReferenceCell::new("fictional-a", "a", Reference::Observed("A")),
        ReferenceCell::new("fictional-a", "b", Reference::Unavailable),
        ReferenceCell::new("fictional-a", "c", Reference::Unassessed),
    ];
    let result = score_universe(&gold, &[]).unwrap();
    assert_eq!(result.score.missing, 2);
    assert_eq!(result.score.abstained, 0);
    assert_eq!(result.score.exact, 0);
    assert_eq!(result.missing_prediction_rows, 3);
}

#[test]
fn duplicates_are_rejected_even_for_unassessed_gold_and_extra_predictions() {
    let cell = ReferenceCell::new("fictional-a", "a", Reference::Unassessed);
    assert_eq!(
        score_universe(&[cell, cell], &[]),
        Err(ScoreError::DuplicateCell)
    );
    let extra = PredictionCell::new("fictional-b", "a", Prediction::Value("A"));
    assert_eq!(
        score_universe(&[cell], &[extra, extra]),
        Err(ScoreError::DuplicateCell)
    );
}

#[test]
fn malformed_extra_predictions_and_empty_gold_fail_closed() {
    let gold = [ReferenceCell::new(
        "fictional-a",
        "a",
        Reference::Unavailable,
    )];
    let empty_value = PredictionCell::new("fictional-b", "a", Prediction::Value(" "));
    let blank_id = PredictionCell::new("fictional-b", " ", Prediction::Unavailable);
    assert_eq!(
        score_universe(&gold, &[empty_value]),
        Err(ScoreError::BlankValue)
    );
    assert_eq!(
        score_universe(&gold, &[blank_id]),
        Err(ScoreError::BlankIdentifier)
    );
    assert_eq!(score_universe(&[], &[]), Err(ScoreError::EmptyUniverse));
}

#[test]
fn explicit_missing_marker_and_omitted_row_have_same_scoring_but_distinct_audit() {
    let gold = [ReferenceCell::new(
        "fictional-a",
        "a",
        Reference::Observed("A"),
    )];
    let explicit = score_universe(
        &gold,
        &[PredictionCell::new("fictional-a", "a", Prediction::Missing)],
    )
    .unwrap();
    let omitted = score_universe(&gold, &[]).unwrap();
    assert_eq!(explicit.score, omitted.score);
    assert_eq!(explicit.missing_prediction_rows, 0);
    assert_eq!(omitted.missing_prediction_rows, 1);
}
