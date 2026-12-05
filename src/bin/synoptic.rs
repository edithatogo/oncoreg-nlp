//! Synthetic-only stdin adapter. Serializes only fixed schema tokens and integers.
use oncoreg_research::medallion::{MAX_DOCUMENT_BYTES, PROFILE, RULE, State, Value, extract};
use std::io::{self, Read, Write};
use std::process::ExitCode;

fn value_json(state: State) -> String {
    match state {
        State::Observed(Value::Code(code)) => format!("\"{code}\""),
        State::Observed(Value::Millimetres(n)) => n.to_string(),
        _ => "null".to_owned(),
    }
}

fn run() -> Result<(), ()> {
    let mut raw = Vec::new();
    io::stdin()
        .take((MAX_DOCUMENT_BYTES + 1) as u64)
        .read_to_end(&mut raw)
        .map_err(|_| ())?;
    let text = std::str::from_utf8(&raw).map_err(|_| ())?;
    let doc = extract(text).map_err(|_| ())?;
    let observations = doc
        .observations
        .iter()
        .map(|o| {
            format!(
                "{{\"field\":\"{}\",\"state\":\"{}\",\"value\":{},\"start\":{},\"end\":{}}}",
                o.field.id(),
                o.state.label(),
                value_json(o.state),
                o.start,
                o.end
            )
        })
        .collect::<Vec<_>>()
        .join(",");
    let fields = doc
        .fields
        .iter()
        .map(|f| {
            format!(
                "{{\"field\":\"{}\",\"state\":\"{}\",\"value\":{},\"evidence\":{:?}}}",
                f.field.id(),
                f.state.label(),
                value_json(f.state),
                f.evidence
            )
        })
        .collect::<Vec<_>>()
        .join(",");
    let output = format!(
        "{{\"schema_version\":1,\"profile\":\"{PROFILE}\",\"observations\":[{observations}],\"fields\":[{fields}],\"rule\":\"{RULE}\",\"disposition\":\"{}\"}}\n",
        doc.disposition
    );
    io::stdout().write_all(output.as_bytes()).map_err(|_| ())
}

fn main() -> ExitCode {
    if run().is_ok() {
        ExitCode::SUCCESS
    } else {
        eprintln!("synthetic synoptic input rejected");
        ExitCode::FAILURE
    }
}
