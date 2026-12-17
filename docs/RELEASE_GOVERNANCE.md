# b3sum release governance

The `publish_release` job is separate from the pull-request/tag multi-platform build matrix. The build workflow compiles release binaries; it does not run the Rust test suite.

## Required repository configuration

Before enabling publication, a repository administrator must configure the GitHub Environment named **`b3sum-release`**:

1. Add at least one required reviewer who is an authorized human release owner.
2. Prevent self-review where the repository's GitHub plan/settings support it.
3. Restrict deployment branches/tags to the protected release-tag policy used by this repository.
4. Do not add signing private keys, SSH private keys, API tokens, or other long-lived credentials to this environment.
5. Keep the repository's default workflow token permissions read-only. The publication job alone receives `contents: write`.

The workflow's reference to an environment does **not** prove that required reviewers or deployment branch restrictions are configured. Verify the Environment settings independently before any release.

## Build and release sequence

1. A pull request targeting `master` runs the Linux, macOS, and Windows release builds. It does not run tests or publish.
2. A candidate tag push runs the same platform builds and uploads the three binary artifacts. It does not publish.
3. Inspect the build results and artifact provenance.
4. Dispatch the workflow against that exact tag with `publish_release=true`.
5. An authorized reviewer approves the `b3sum-release` environment.
6. The publication job checks that the tag resolves to the exact `GITHUB_SHA` built by the workflow, requires exactly the three expected platform binaries, generates `SHA256SUMS`, and creates the release.

A dispatch against a branch cannot publish: the publication job rejects non-tag refs. Existing releases are not overwritten; `gh release create` fails if the tag already has a release.

## Build environment

- Python is provisioned at version 3.14 using the full-SHA-pinned GitHub setup-python action.
- Rust stable and the target triple are installed with the runner-provided `rustup`; no third-party Rust setup action is invoked.
- Cargo builds use `--locked`.
- Compiler warnings are reported normally; global `-D warnings` is not enabled because it previously promoted existing upstream deprecation warnings into build-stopping errors. This is not a suppression of compiler errors.

## Cryptographic boundary

The generated SHA-256 manifest is a transport-integrity inventory for release binaries. It is not a BLAKE3 content seal, SCAR receipt, or PQC signature. Device-held Ed25519 signing keys remain outside this repository and outside GitHub Actions. ML-DSA-87 signing and independently verified BLAKE3 sealing remain separate release-evidence requirements.
