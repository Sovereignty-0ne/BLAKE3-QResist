# b3sum release governance

The `publish_release` job is intentionally separate from the platform build/test matrix.

## Required repository configuration

Before enabling publication, a repository administrator must configure the GitHub Environment named **`b3sum-release`**:

1. Add at least one required reviewer who is an authorized human release owner.
2. Prevent self-review where the repository's GitHub plan/settings support it.
3. Restrict deployment branches/tags to the protected release-tag policy used by this repository.
4. Do not add signing private keys, SSH private keys, API tokens, or other long-lived credentials to this environment.
5. Keep the repository's default workflow token permissions read-only. The publication job alone receives `contents: write`.

The workflow's reference to an environment does **not** prove that required reviewers or deployment branch restrictions are configured. Verify the Environment settings independently before any release.

## Release sequence

1. Push the candidate tag. The tag event runs the platform test/build matrix but does not publish.
2. Inspect successful matrix results and artifact provenance.
3. Dispatch the workflow against that exact tag with `publish_release=true`.
4. An authorized reviewer approves the `b3sum-release` environment.
5. The publication job checks that the tag resolves to the exact `GITHUB_SHA` tested by the workflow, requires exactly the three expected platform binaries, generates `SHA256SUMS`, and creates the release.

A dispatch against a branch cannot publish: the publication job rejects non-tag refs. Existing releases are not overwritten; `gh release create` fails if the tag already has a release.

## Cryptographic boundary

The generated SHA-256 manifest is a transport-integrity inventory for release binaries. It is not a BLAKE3 content seal, SCAR receipt, or PQC signature. Device-held Ed25519 signing keys remain outside this repository and outside GitHub Actions. ML-DSA-87 signing and independently verified BLAKE3 sealing remain separate release-evidence requirements.
