# Synthetic Rust coverage qualification

T03.04 / issue #1; T17 maintenance / issue #6; central repository-standards issue #3.

Coverage measures the existing authored synthetic Rust tests against the tracked
Rust source at the exact submitted commit. It does not measure Python helpers,
upstream Digital Registrar, clinical accuracy, data admission or manuscript
readiness. No production source or fixture is added merely to increase a score.

## Execution and evidence

The existing native smoke job retains its formatting, Clippy, locked offline
tests and frozen scalar comparison. A separate read-only coverage job checks out
the exact pull-request head (or push commit), uses Rust 1.99.1 with
llvm-tools-preview, and runs the same Cargo targets with cargo-llvm-cov 0.8.7.
The upstream Linux binary is bound to the release asset SHA-256; no Cargo
production dependency, lock or scientific input changes.

The pinned executable follows Cargo's subcommand calling convention: a direct
version probe must pass `llvm-cov --version`. The later `cargo llvm-cov` producer
already supplies that subcommand. This follows the
[0.8.7 argument parser](https://github.com/taiki-e/cargo-llvm-cov/blob/c9df45843b856adffbd891c3a9854927e9528523/src/cli.rs);
it does not change the tool version, release checksum, compiler or test scope.

The report gate checks the current source against the Git commit, rejects
untracked/changed/symlink sources, validates every line and count, requires all
tracked Rust source files to remain represented, and refuses empty or wholly
unexecuted reports. Test and function names are discarded. Only repository-relative
source paths and numeric line coverage reach the sanitized LCOV. The receipt
binds its checksum, byte count, source-file count and executable/covered-line
totals to the commit. Both files are generated outside the checkout.

The OIDC job receives only those two files from the same run and attempt. It
checks the measured commit, checksum and numeric report shape, and executes no
checked-out repository code. Its uploader uses explicit file selection, disabled
automatic discovery, no scanner plugins, fail-on-error and short-lived OIDC.
Fork PRs retain native/coverage checks but do not enter this authenticated upload
job. No patient, restricted, model or row-level research artifact is admitted.

A passing uploader proves neither processing nor coverage quality. Acceptance
requires the original test/report evidence, a processed Codecov report for the
same commit, and its provider-issued check/status. Inspect PR and receiving-main
commits separately; retain provider errors and unavailable observations explicitly.
Do not close the parent issues or change a registry row to verified on queued
uploads, source configuration, test success or a status with no processed report.

## Validation and transfer

The focused Python tests cover malformed/empty/inconsistent LCOV, omitted
sources, wrong commits, changed source, symlinks and unsafe report destinations.
They are data-boundary fixtures; they are never uploaded as native coverage.
Run the focused tests and complete bootstrap in hosted Actions under the existing
T25 contract, and retain an actual red checkpoint before the implementation green.
Native qualification, action syntax/security checks and provider ingestion remain
required on the final bytes.

The local pre-transfer guard remains pinned to the consumer's central standards
revision. Its exact interpreter, package locks, scanner canaries, staged/full
checks, independent historical/document review and destination review must pass
before source transfer. This increment introduces no guard waiver, credential,
paid entitlement, autonomous writer or release authorization.

## Acquisition references

- [cargo-llvm-cov 0.8.7 release](https://github.com/taiki-e/cargo-llvm-cov/releases/tag/v0.8.7):
  Linux x86-64 archive SHA-256
  `9a75fe29538d3800b3da57f6f6efb64cba5c720a257bf0cb8b51f39d495a9168`.
- [Upstream manifest](https://github.com/taiki-e/cargo-llvm-cov/blob/v0.8.7/Cargo.toml):
  declared minimum Rust version 1.87; exact 1.99.1 execution still needs hosted qualification.
- [Central Rust workflow at the existing standards pin](https://github.com/edithatogo/repository-standards/blob/57e4a2ef8ed8b0739ab9070d64bc7a41a400a6f8/.github/workflows/rust-ci.yml):
  existing cargo-llvm-cov 0.8.7 and Codecov action choices.
- [Codecov CLI v11.3.2](https://github.com/codecov/codecov-cli/releases/tag/v11.3.2)
  and [download-artifact v8.0.2](https://github.com/actions/download-artifact/releases/tag/v8.0.2):
  release candidates pinned explicitly in the workflow; provider and artifact transfer
  qualification is not inferred from version availability.
