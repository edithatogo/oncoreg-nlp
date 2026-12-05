//! Fixed fictional comparison; not an extraction model or clinical benchmark.
#![forbid(unsafe_code)]

use oncoreg_research::{
    AlignedScore, Prediction, PredictionCell, Reference, ReferenceCell, score_universe,
};

fn emit(arm: &str, result: AlignedScore) {
    let s = result.score;
    println!(
        "{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{}",
        arm,
        s.assessed,
        s.unassessed,
        s.observed,
        s.derived,
        s.answerable_exact,
        s.exact,
        s.incorrect_value,
        s.unsupported_value,
        s.abstained,
        s.missing,
        s.status_mismatch,
        s.asserted_values,
        result.missing_prediction_rows,
        result.unassessed_value_rows,
        result.out_of_universe_rows,
        result.out_of_universe_value_rows,
    );
}

fn main() {
    let gold = [
        ReferenceCell::new("fictional-a", "fixture/v1/a", Reference::Observed("A")),
        ReferenceCell::new("fictional-a", "fixture/v1/b", Reference::Unavailable),
        ReferenceCell::new("fictional-b", "fixture/v1/a", Reference::Derived("B")),
        ReferenceCell::new("fictional-b", "fixture/v1/b", Reference::Conflict),
        ReferenceCell::new("fictional-c", "fixture/v1/a", Reference::Observed("C")),
        ReferenceCell::new("fictional-c", "fixture/v1/b", Reference::Unassessed),
    ];
    let a = [
        PredictionCell::new("fictional-a", "fixture/v1/a", Prediction::Value("A")),
        PredictionCell::new("fictional-a", "fixture/v1/b", Prediction::Value("X")),
        PredictionCell::new("fictional-b", "fixture/v1/a", Prediction::Value("X")),
        PredictionCell::new("fictional-b", "fixture/v1/b", Prediction::Conflict),
        PredictionCell::new("fictional-c", "fixture/v1/b", Prediction::Value("X")),
        PredictionCell::new("fictional-d", "fixture/v1/a", Prediction::Value("X")),
    ];
    let b = [
        PredictionCell::new("fictional-a", "fixture/v1/a", Prediction::Value("A")),
        PredictionCell::new("fictional-a", "fixture/v1/b", Prediction::Unavailable),
        PredictionCell::new("fictional-b", "fixture/v1/a", Prediction::Value("B")),
        PredictionCell::new("fictional-b", "fixture/v1/b", Prediction::Abstain),
        PredictionCell::new("fictional-c", "fixture/v1/a", Prediction::Value("C")),
        PredictionCell::new("fictional-c", "fixture/v1/b", Prediction::Missing),
    ];
    let a = score_universe(&gold, &a).expect("fixed fixture A must score");
    let b = score_universe(&gold, &b).expect("fixed fixture B must score");
    println!(concat!(
        "arm,assessed,unassessed,observed,derived,answerable_exact,exact,incorrect_value,",
        "unsupported_value,abstained,missing,status_mismatch,asserted_values,",
        "missing_prediction_rows,unassessed_value_rows,out_of_universe_rows,out_of_universe_value_rows"
    ));
    emit("fixture_a", a);
    emit("fixture_b", b);
}
