# Changelog

SuperMUSCLE is a derivative work continuing development of [MUSCLE5](https://github.com/rcedgar/muscle) by Robert C. Edgar (branched from upstream commit [`29aa067`](https://github.com/rcedgar/muscle/commit/29aa0671d0e46c862457749c7f2d87f29007b8eb)), distributed under the GNU General Public License v3.0 (GPL-3.0).

## [1.0.0] - 2026-12-26

### Added

- Unified Linux `supermuscle` executable with CPU execution by default and optional CUDA acceleration via `-gpu` and `-gpu_device` (alias `-gpu-device`), statically linking `libcudart`.
- Device-aware batch sizing and memory budgeting based on SM count, L2 cache size, and available device memory.
- Large-scale Super5 improvements: length-normalized k-mer retrieval, sparse clustering, guide-tree linkage, shared-column refinement, and streaming FASTA projection.
- SIMD Pair-HMM computation, blocked sparse consistency, and wavefront progressive joins.
- Streaming `-maxcc` selection from a newline-delimited list of `.afa` paths (in addition to in-memory `.efa` ensembles).
- CLI short aliases `-o`/`-out` (for `-output`), `-t` (for `-threads`), and `-gpu-device` (for `-gpu_device`), clear compressed-FASTA magic-byte diagnostics, `supermuscle`-prefixed errors/warnings, and single-line `--version` output.
- Portable build option (`PORTABLE=1`), pure-CPU build (`CPU_ONLY=1`), optional `INSTALL_COMPAT_SYMLINK=1`, Dockerfile, `CITATION.cff`, Conda (`malab` channel), and Docker Hub (`pingluzhang/supermuscle`) distributions.

### Compatibility and limitations

Prebuilt Linux x86_64 binaries target `glibc >= 2.17` and `x86-64-v3` (AVX2/FMA), with CUDA builds supporting Volta (`sm_70`) through Blackwell (`sm_120`). See [installation](docs/INSTALLATION.md) and [validation](docs/VALIDATION.md) for details.
