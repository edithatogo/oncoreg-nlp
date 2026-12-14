//! Synthetic-only stdin adapter. Scoped identifiers come from the caller, not source text.
use oncoreg_research::medallion::{
    MAX_DOCUMENT_BYTES, PROFILE, RULE, RejectionCode, SCOPED_RULE, Scope, ScopedObservation, State,
    Value, extract, validate_candidate,
};
use std::io::{self, Read, Write};
use std::process::ExitCode;

fn value_json(state: State) -> String {
    match state {
        State::Observed(Value::Code(code)) => format!("\"{code}\""),
        State::Observed(Value::Millimetres(n)) => n.to_string(),
        _ => "null".to_owned(),
    }
}

fn scope_args(args: &[String]) -> Result<Option<Scope<'_>>, ()> {
    match args {
        [] => Ok(None),
        [
            mode,
            subject,
            specimen,
            document,
            revision,
            edition,
            time,
            digest,
        ] if mode == "--scoped-v2" => Ok(Some(Scope {
            subject_id: subject,
            specimen_id: specimen,
            document_id: document,
            document_revision: revision,
            profile_edition: edition,
            observed_at: if time == "unknown" {
                None
            } else {
                Some(time.parse().map_err(|_| ())?)
            },
            source_sha256: digest,
        })),
        _ => Err(()),
    }
}

fn run() -> Result<(), ()> {
    let args: Vec<_> = std::env::args_os()
        .skip(1)
        .map(|arg| arg.into_string().map_err(|_| ()))
        .collect::<Result<_, _>>()?;
    let scope = scope_args(&args)?;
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
    let output = match scope {
        None => format!(
            "{{\"schema_version\":1,\"profile\":\"{PROFILE}\",\"observations\":[{observations}],\"fields\":[{fields}],\"rule\":\"{RULE}\",\"disposition\":\"{}\"}}\n",
            doc.disposition
        ),
        Some(scope) => {
            let evidence: Vec<_> = doc
                .observations
                .iter()
                .map(|observation| ScopedObservation {
                    scope,
                    source_text: text,
                    observation,
                })
                .collect();
            let validation = validate_candidate(scope, &evidence);
            // Only the closed ASCII scope alphabet can enter the JSON wire format.
            if validation
                .reasons
                .iter()
                .any(|r| r.code == RejectionCode::InvalidScope)
            {
                return Err(());
            }
            let scope_json = format!(
                "{{\"subject_id\":\"{}\",\"specimen_id\":\"{}\",\"document_id\":\"{}\",\"document_revision\":\"{}\",\"profile_edition\":\"{}\",\"observed_at\":{},\"source_sha256\":\"{}\"}}",
                scope.subject_id,
                scope.specimen_id,
                scope.document_id,
                scope.document_revision,
                scope.profile_edition,
                scope
                    .observed_at
                    .map_or("null".to_owned(), |t| t.to_string()),
                scope.source_sha256
            );
            let reasons = validation
                .reasons
                .iter()
                .map(|reason| {
                    let field = reason
                        .field
                        .map_or("null".to_owned(), |f| format!("\"{}\"", f.id()));
                    format!("{{\"code\":\"{}\",\"field\":{field}}}", reason.code.id())
                })
                .collect::<Vec<_>>()
                .join(",");
            format!(
                "{{\"schema_version\":2,\"profile\":\"{PROFILE}\",\"scope\":{scope_json},\"scope_binding\":\"caller_supplied\",\"observations\":[{observations}],\"fields\":[{fields}],\"rule\":\"{SCOPED_RULE}\",\"disposition\":\"{}\",\"reasons\":[{reasons}],\"checked_evidence\":{:?}}}\n",
                validation.disposition, validation.checked_evidence
            )
        }
    };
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
