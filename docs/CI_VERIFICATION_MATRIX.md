# CI Verification Matrix

The CI workflow is separate from the release-build workflow. A successful release build does not substitute for the verification matrix.

## Coverage

- Rust library tests on stable, beta, and nightly across Linux, macOS, and Windows GNU/MSVC toolchains.
- Feature, SIMD fallback, debug/release, Rayon single-thread, no-std, and benchmark configurations.
- BLAKE3 official test vectors in assembly, intrinsics, and pure-Rust modes.
- C bindings, CMake, pkg-config, TBB, TinyCC, and example builds.
- b3sum CLI tests, including no-default-features.
- MSRV, i586/i686 musl, ARM, AArch64, PowerPC, and s390x cross-target checks.
- WASI, Windows MSVC cross tests, Miri, and GCC 5.4 compatibility.

## Supply-chain controls

- GitHub Actions use only the GitHub-owned checkout action pinned to a full commit SHA.
- Rust toolchains are installed using runner-provided rustup.
- CMake 3.9.6 is downloaded from the official Kitware release and checked against its published SHA-256 manifest.
- GCC 5.4 is pinned to its linux/amd64 Docker manifest digest.
- Workflow token permissions are limited to contents: read.
- Global warning promotion is intentionally not enabled; compiler errors remain fatal.

## Evidence interpretation

The release workflow's three-platform binary build is build evidence only. Verification status is determined by the individual jobs in this workflow. A run is not considered complete until all required jobs have reached terminal states and every failure has a recorded disposition.
