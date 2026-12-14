use std::io::Write;
use std::process::{Command, Stdio};

#[test]
fn existing_cli_abstains_on_conflict_in_scoped_mode() {
    let mut child = Command::new(env!("CARGO_BIN_EXE_synoptic"))
        .args([
            "--scoped-v2",
            "fictional-subject-1",
            "fictional-specimen-1",
            "fictional-document-1",
            "1",
            "fictional-synoptic/v1",
            "0",
            "7a1c1440cf606f9c267df04dbe82412bb77133456f5b57dfbd9003975a5ddb69",
        ])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .expect("synthetic adapter starts");
    child
        .stdin
        .take()
        .unwrap()
        .write_all(
            b"fictional-synoptic/v1\nSite: breast\nBehaviour: invasive\nLaterality: left\nLaterality: right\n",
        )
        .unwrap();
    let output = child.wait_with_output().unwrap();
    assert!(output.status.success());
    let report = String::from_utf8(output.stdout).unwrap();
    assert!(report.contains("\"disposition\":\"abstain\""));
    assert!(report.contains("\"schema_version\":2"));
    assert!(report.contains("\"code\":\"conflicting_field\",\"field\":\"laterality\""));
    assert!(output.stderr.is_empty());
}
