use oncoreg_research::medallion::{Field, State, Value, extract};

#[test]
fn explicit_observations_preserve_byte_spans_and_conflicts() {
    let text = "fictional-synoptic/v1\r\nComment: café\r\nSite: breast\r\nLaterality: left\r\nLaterality: right\r\nBehaviour: invasive\r\nSize mm: unknown\r\n";
    let result = extract(text).unwrap();
    assert_eq!(result.observations.len(), 5);
    let site = &result.observations[0];
    assert_eq!(&text[site.start..site.end], "Site: breast");
    assert_eq!(
        result.fields[0].state,
        State::Observed(Value::Code("breast"))
    );
    assert_eq!(result.fields[1].state, State::Conflict);
    assert_eq!(result.fields[1].evidence, vec![1, 2]);
    assert_eq!(
        result.fields[2].state,
        State::Observed(Value::Code("invasive"))
    );
    assert_eq!(result.fields[3].state, State::Unknown);
    assert_eq!(result.disposition, "candidate");
}

#[test]
fn explicit_negative_unknown_missing_and_invalid_are_distinct() {
    let result = extract(
        "fictional-synoptic/v1\nLaterality: not applicable\nBehaviour: benign\nSize mm: -1\n",
    )
    .unwrap();
    assert_eq!(result.fields[0].field, Field::Site);
    assert_eq!(result.fields[0].state, State::Missing);
    assert_eq!(result.fields[1].state, State::NotApplicable);
    assert_eq!(result.fields[3].state, State::Invalid);
    assert_eq!(result.disposition, "not_candidate");
    let uncertain =
        extract("fictional-synoptic/v1\nBehaviour: unknown\nBehaviour: invasive\n").unwrap();
    assert_eq!(uncertain.fields[2].state, State::Conflict);
    assert_eq!(uncertain.disposition, "abstain");
    assert!(extract("unmarked text\nSite: breast").is_err());
}

#[test]
fn synthetic_cross_language_pipeline() {
    let status = std::process::Command::new("python3")
        .arg(concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/scripts/synthetic_medallion.py"
        ))
        .arg(env!("CARGO_BIN_EXE_synoptic"))
        .status()
        .expect("Python 3 required for synthetic orchestration");
    assert!(status.success());
}
