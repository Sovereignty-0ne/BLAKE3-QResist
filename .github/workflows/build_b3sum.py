#! /usr/bin/env python3

from pathlib import Path
import os
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).parent.parent.parent
if len(sys.argv) != 2:
    raise SystemExit("usage: build_b3sum.py <rust-target>")
RUST_TARGET = sys.argv[1]

subprocess.run(
    ["cargo", "build", "--locked", "--target", RUST_TARGET, "--release"],
    cwd=ROOT / "b3sum",
    check=True,
)

system = platform.system()
if system == "Windows":
    original_exe_name = "b3sum.exe"
    new_exe_name = "b3sum_windows_x64_bin.exe"
elif system == "Darwin":
    original_exe_name = "b3sum"
    new_exe_name = "b3sum_macos_x64_bin"
elif system == "Linux":
    original_exe_name = "b3sum"
    new_exe_name = "b3sum_linux_x64_bin"
else:
    raise RuntimeError("Unexpected platform: " + system)

out_dir = ROOT / "b3sum" / "target" / RUST_TARGET / "release"
original_exe_path = out_dir / original_exe_name
new_exe_path = out_dir / new_exe_name
if not original_exe_path.is_file():
    raise FileNotFoundError(f"Cargo build reported success but binary is missing: {original_exe_path}")

# copy2 preserves the executable mode on POSIX (unlike copyfile).
shutil.copy2(original_exe_path, new_exe_path)
if not new_exe_path.is_file() or new_exe_path.stat().st_size == 0:
    raise RuntimeError(f"Release artifact is missing or empty: {new_exe_path}")
if system != "Windows" and not os.access(new_exe_path, os.X_OK):
    raise RuntimeError(f"Release artifact is not executable: {new_exe_path}")

# Verify the copied artifact is byte-identical to Cargo's output.
if original_exe_path.read_bytes() != new_exe_path.read_bytes():
    raise RuntimeError("Copied release artifact differs from Cargo output")

output_file = os.environ.get("GITHUB_OUTPUT")
if not output_file:
    raise RuntimeError("GITHUB_OUTPUT is required; legacy set-output is not supported")
with open(output_file, "a", encoding="utf-8") as output:
    output.write(f"bin_path={new_exe_path}\n")

print(f"BUILD_ARTIFACT_VERIFIED={new_exe_path.name}")
print(f"BUILD_ARTIFACT_BYTES={new_exe_path.stat().st_size}")
