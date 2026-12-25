# Changelog

SuperMUSCLE is a derivative work continuing development of [MUSCLE5](https://github.com/rcedgar/muscle) by Robert C. Edgar (branched from upstream commit [`29aa067`](https://github.com/rcedgar/muscle/commit/29aa0671d0e46c862457749c7f2d87f29007b8eb)), distributed under the GNU General Public License v3.0 (GPL-3.0).

## Unreleased

- Added magic-byte detection with a clear error message when compressed FASTA inputs (`.gz`/`.zst`/`.bz2`/`.xz`/`.zip`) are passed directly, and added `CITATION.cff`.
- Added command-line aliases `-o`/`-out` (for `-output`), `-t` (for `-threads`), and `-gpu-device` (for `-gpu_device`).
- Updated `--help` and the single-line `--version` output. Errors and warnings include the `supermuscle` command name.
- Updated the HTML title and Jalview group name for letter confidence. The feature keys remain `LC0` through `LC9`.
- Added [validation instructions](docs/VALIDATION.md) and documented the scope of the Super5 development tools.

## [1.0.0] - 2026-12-19

### Added

- A Linux `supermuscle` executable with CPU execution by default and optional CUDA dispatch via `-gpu` and `-gpu_device`. The unified build links the CUDA runtime statically.
- Device-aware batch sizes and memory budgets based on SM count, cache size and available device memory.
- Length-normalized k-mer retrieval, sparse clustering, guide-tree linkage, shared-column refinement and streaming FASTA projection for Super5.
- SIMD Pair-HMM computation, blocked sparse consistency and wavefront progressive joins.
- Streaming MaxCC selection from a list of alignment files. EFA input is loaded into memory.
- A portable build option, local `bin/muscle` compatibility link, container build files and Linux CI checks.

### Compatibility and limitations

The portable build requires x86-64-v3. CUDA targets depend on the installed compiler.
See [installation](docs/INSTALLATION.md) for build flags and [validation](docs/VALIDATION.md) for reference inputs.
