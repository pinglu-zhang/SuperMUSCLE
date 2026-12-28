# Changelog

SuperMUSCLE is a derivative work continuing development of [MUSCLE5](https://github.com/rcedgar/muscle) by Robert C. Edgar (branched from upstream commit [`29aa067`](https://github.com/rcedgar/muscle/commit/29aa0671d0e46c862457749c7f2d87f29007b8eb)), distributed under the GNU General Public License v3.0 (GPL-3.0).

## [1.0.0] - 2026-12-28

### Added

- **Single unified CPU + CUDA distribution**: `supermuscle` runs on **CPU by default** and enables CUDA 12 GPU acceleration via `-gpu` and `-gpu_device` (alias `-gpu-device`). Statically links `libcudart_static` with zero dynamic `libcudart.so`/`libcuda.so` dependencies and probes GPU kernel/driver compatibility at runtime—automatically warning and falling back to CPU when no compatible GPU, driver, or architecture is available (including in `CPU_ONLY=1` builds).
- **Cross-platform builds & packages**: Full support for **Linux x86_64** (unified CPU + CUDA 12, `glibc >= 2.17`, `x86-64-v3`, Volta `sm_70` through Blackwell `sm_120`), **macOS Apple Silicon (`osx-arm64`, Clang + OpenMP)**, and **Windows x86_64 (`win-64`, static standalone MinGW-w64 UCRT64 executable)** via Conda (`malab` channel), unified single-image Docker (`pingluzhang/supermuscle`), and GitHub Actions CI.
- Device-aware batch sizing and memory budgeting based on SM count, L2 cache size, and available device memory.
- Large-scale Super5 improvements: length-normalized k-mer retrieval, sparse clustering, guide-tree linkage, shared-column refinement, and streaming FASTA projection.
- SIMD Pair-HMM computation, blocked sparse consistency, and wavefront progressive joins (with clean ARM64/Clang scalar fallbacks when x86 SIMD is disabled).
- Streaming `-maxcc` selection from a newline-delimited list of `.afa` paths (in addition to in-memory `.efa` ensembles).
- CLI short aliases `-o`/`-out` (for `-output`), `-t` (for `-threads`), and `-gpu-device` (for `-gpu_device`), clear compressed-FASTA magic-byte diagnostics, `supermuscle`-prefixed errors/warnings, and single-line `--version` output.
- Bundled minimal protein example (`examples/demo.fa`), `make test-gpu` validation target, portable build option (`PORTABLE=1`), pure-CPU build (`CPU_ONLY=1`), optional `INSTALL_COMPAT_SYMLINK=1`, unified `Dockerfile`, and `CITATION.cff`.

### Compatibility and limitations

Prebuilt Linux x86_64 packages target `glibc >= 2.17` and `x86-64-v3` (AVX2/FMA) with static CUDA 12 covering Volta (`sm_70`) through Blackwell (`sm_120`); prebuilt macOS ARM64 packages target macOS 11+ (`osx-arm64`, CPU); prebuilt Windows packages provide static x86_64 CPU executables (Windows GPU users can use Docker Desktop or WSL2 + Conda). See [installation](docs/INSTALLATION.md) and [validation](docs/VALIDATION.md) for details.
