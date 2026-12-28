# SuperMUSCLE

[![CI](https://github.com/pinglu-zhang/SuperMUSCLE/actions/workflows/build_linux_x86.yml/badge.svg)](https://github.com/pinglu-zhang/SuperMUSCLE/actions/workflows/build_linux_x86.yml)
[![Conda](https://img.shields.io/conda/vn/malab/supermuscle.svg)](https://anaconda.org/malab/supermuscle)
[![Conda Platforms](https://img.shields.io/conda/pn/malab/supermuscle.svg?label=conda%20platforms)](https://anaconda.org/malab/supermuscle)
[![Docker](https://img.shields.io/docker/v/pingluzhang/supermuscle?label=docker&sort=semver)](https://hub.docker.com/r/pingluzhang/supermuscle)
[![Platforms](https://img.shields.io/badge/Platforms-Linux%20%7C%20macOS%20%7C%20Windows-blue.svg)](docs/INSTALLATION.md)
[![glibc](https://img.shields.io/badge/glibc-%3E%3D%202.17-brightgreen.svg)](docs/INSTALLATION.md)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)

SuperMUSCLE 1.0.0 is a multiple sequence alignment program based on MUSCLE 5.3
by Robert C. Edgar ([upstream source](https://github.com/rcedgar/muscle),
[starting commit](https://github.com/rcedgar/muscle/commit/29aa0671d0e46c862457749c7f2d87f29007b8eb)).
The `supermuscle` command reads uncompressed protein or nucleotide FASTA files
and writes aligned FASTA.

```bash
supermuscle -align proteins.fa -t 16 -o proteins.afa
supermuscle -super5 sequences.fa -nt -t 16 -o sequences.afa
```

### Key Additions over Upstream MUSCLE 5.3

- **Optional CUDA GPU acceleration**: Unified Linux executable defaults to CPU and enables CUDA offload for `-align` and `-super5` via `-gpu` and `-gpu_device` (alias `-gpu-device`), with `CPU_ONLY=1` available when no CUDA Toolkit is installed.
- **Large-scale Super5 refinements**: Length-normalized k-mer retrieval, sparse clustering, wavefront progressive joins, and streaming FASTA projection for large sequence sets.
- **Streaming MaxCC selection**: `-maxcc` accepts either an `.efa` file or a newline-delimited list of `.afa` paths without loading the full ensemble into memory.
- **CLI ergonomics**: Supports short aliases `-o`/`-out` (for `-output`), `-t` (for `-threads`), and `-gpu-device` (for `-gpu_device`), plus clear diagnostics if compressed archives are passed directly.

### Ecosystem

SuperMUSCLE is part of a three-repository phylogenetics toolkit:

1. **SuperMUSCLE** *(this repository)* — multiple sequence alignment and perturbation ensembles (`supermuscle`).
2. **[SuperFastTree](https://github.com/pinglu-zhang/SuperFastTree)** — CPU/CUDA maximum-likelihood tree inference with discrete Gamma4 refinement (`superfasttree`).
3. **[SuperPhylo](https://github.com/pinglu-zhang/SuperPhylo)** — end-to-end 25-replicate perturbation workflow, `supermre` consensus, and depth-stratified diagnostics (`superphylo`).

---

## Quick Start

### 1. Install via Conda or Docker (Recommended — Single Unified Package)

SuperMUSCLE distributes a **single unified package** (no separate CPU vs. GPU build to choose). It runs on **CPU by default**; pass `-gpu` to enable CUDA 12 GPU acceleration, with automatic fallback to CPU if no compatible GPU or driver is available.

Prebuilt Conda packages cover **Linux x86_64** (unified CPU + CUDA 12, `glibc >= 2.17`, `x86-64-v3`, Volta `sm_70` through Blackwell `sm_120` — installs cleanly even on GPU-less HPC login nodes), **macOS Apple Silicon (`osx-arm64`)**, and **Windows x86_64 (`win-64`)**.

```bash
# Conda (single unified package for Linux, macOS Apple Silicon, and Windows)
conda install -c malab -c conda-forge supermuscle
```

```bash
# Docker — Single unified CPU + CUDA 12 image
docker pull pingluzhang/supermuscle:1.0.0

# CPU run (default; works without NVIDIA drivers)
docker run --rm -v "$PWD:/data" pingluzhang/supermuscle:1.0.0 \
  -align /data/proteins.fa -t 16 -o /data/proteins.afa

# CUDA GPU run (falls back to CPU if no compatible GPU is available)
docker run --rm --gpus all -v "$PWD:/data" pingluzhang/supermuscle:1.0.0 \
  -super5 /data/sequences.fa -t 16 -gpu -o /data/sequences.afa

# Singularity / Apptainer (HPC)
singularity exec --nv docker://pingluzhang/supermuscle:1.0.0 \
  supermuscle -super5 sequences.fa -t 16 -gpu -o sequences.afa
```

### 2. Run a Minimal Example

A tiny 6-sequence protein FASTA is bundled at [`examples/demo.fa`](examples/demo.fa) (< 1 second):

```bash
# If you installed via Conda/Docker without cloning the repo, download the example file first:
curl -fsSLO https://raw.githubusercontent.com/pinglu-zhang/SuperMUSCLE/main/examples/demo.fa
# (If running inside a cloned repo, pass examples/demo.fa directly.)

supermuscle -align demo.fa -t 4 -o demo_aligned.afa
# Optional CUDA GPU acceleration (falls back to CPU if no compatible GPU is available):
# supermuscle -align demo.fa -t 4 -gpu -o demo_aligned.afa
cat demo_aligned.afa
```

Using Docker instead of Conda:

```bash
docker run --rm -v "$PWD:/data" pingluzhang/supermuscle:1.0.0 \
  -align /data/demo.fa -t 4 -o /data/demo_aligned.afa
```

### 3. Build from Source (Linux, macOS, and Windows)

- **Linux x86_64 (CPU & optional CUDA)**: GCC 9.4+ (GCC 11+ for `PORTABLE=1`), `GNU Make`, `GNU ld`, `GNU patch`, `sed`, and optional CUDA Toolkit 12.x (`nvcc` + `libcudart_static`).
- **macOS (Apple Silicon ARM64 & Intel — CPU)**: Xcode Command Line Tools + Homebrew `libomp` (`brew install libomp`).
- **Windows (x86_64 — CPU)**: MSYS2 UCRT64 (`mingw-w64-ucrt-x86_64-gcc`, `mingw-w64-ucrt-x86_64-libgomp`, `make`, `sed`, `patch`). For NVIDIA GPU acceleration on Windows, use **Docker Desktop (`--gpus all`)** or **WSL2 + Conda**.

```bash
git clone https://github.com/pinglu-zhang/SuperMUSCLE.git muscle
cd muscle

# Linux: unified CPU + GPU executable (auto-detects local GPU arch via nvidia-smi)
make -j16 CUDA_HOME=/usr/local/cuda

# Linux: portable x86-64-v3 CPU + CUDA architectures supported by installed nvcc
make -j16 PORTABLE=1

# Linux: pure CPU build without the CUDA Toolkit
make -j16 CPU_ONLY=1

# macOS (Apple Silicon or Intel, CPU only)
brew install libomp
make -j"$(sysctl -n hw.ncpu)" CPU_ONLY=1 PORTABLE=1

# Windows (inside an MSYS2 UCRT64 shell — builds standalone static bin/supermuscle.exe)
pacman -S --needed mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-libgomp make sed patch
make -j"$(nproc)" CPU_ONLY=1 PORTABLE=1

# Install the built binary on Linux/macOS
make install PREFIX="$HOME/.local"
```

The build creates a local `bin/muscle` compatibility symlink. A standalone `make install` installs `supermuscle` only (pass `INSTALL_COMPAT_SYMLINK=1` to also install a `muscle` symlink; an existing regular `muscle` binary is never overwritten). A multi-stage [`Dockerfile`](Dockerfile) is also provided for CPU and CUDA container builds.

### 4. Verify the Build

```bash
./bin/supermuscle --version
./bin/supermuscle --help
./bin/supermuscle -align test_data/fa/BB11001 -t 8 -o bb11001.afa
./bin/supermuscle -super5 test_data/rdrp/rdrp.fa -t 16 -o rdrp.afa
```

See [docs/VALIDATION.md](docs/VALIDATION.md) for CLI regression checks and CPU/CUDA byte-level comparisons.

### 5. Common Usage

Use `-align` for all-pairs alignment and `-super5` for larger sequence sets. Both detect the alphabet automatically; `-super5` also accepts explicit `-nt` or `-amino`. Inputs must be uncompressed FASTA with unique sequence IDs (for `.gz`/`.zst` inputs, Newick-unsafe IDs, or deduplication, run via [SuperPhylo](https://github.com/pinglu-zhang/SuperPhylo)).

```bash
# Standard alignment (-align) on CPU or CUDA GPU
supermuscle -align proteins.fa -t 32 -o aligned.afa
supermuscle -align proteins.fa -t 32 -gpu -o aligned.afa

# Large sequence set (-super5) with CUDA acceleration
supermuscle -super5 superfamily.fa -t 32 -gpu -o aligned.afa

# Nucleotide alignment (-nt) targeting a specific GPU device
supermuscle -super5 sequences_nt.fa -nt -t 32 -gpu -gpu_device 0 -o aligned_nt.afa

# Four Super5 guide-tree permutations for one perturbation seed
mkdir -p reps
supermuscle -super5 superfamily.fa -perm all -perturb 1 -t 32 -gpu -o reps/aln_@.afa

# Ensemble analysis from EFA or a text list of alignment paths
supermuscle -align proteins.fa -stratified -t 32 -gpu -o ensemble.efa
supermuscle -maxcc ensemble.efa -t 32 -o maxcc.afa
supermuscle -maxcc replicate_paths.txt -t 32 -o maxcc.afa
supermuscle -letterconf ensemble.efa -ref maxcc.afa -t 32 -o letterconf.afa
```

Run `supermuscle --help` for the complete CLI summary.

---

## Documentation

- [Installation](docs/INSTALLATION.md) — CPU/CUDA build flags, installation targets, and Docker builds.
- [User guide](docs/USER_GUIDE.md) — inputs, outputs, `-align` vs `-super5`, and option reference.
- [Ensembles](docs/ENSEMBLES.md) — perturbation replicates, MaxCC selection, and letter confidence.
- [CUDA guide](docs/GPU_GUIDE.md) — GPU dispatch, device selection, memory budgets, and logs.
- [Validation](docs/VALIDATION.md) — CLI checks, CPU/CUDA parity checks, and historical records.
- [Troubleshooting](docs/TROUBLESHOOTING.md) — CPU targets, memory limits, and input errors.
- [Backend architecture](gpu/README.md) — integration patches and CUDA internals.
- [MUSCLE 5 manual](https://drive5.com/muscle5/manual) — upstream documentation.

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines and [CHANGELOG.md](CHANGELOG.md) for release notes.

## License & Citation

SuperMUSCLE is distributed under the **GNU General Public License v3.0** (`GPL-3.0-only`; see [LICENSE](LICENSE)).

Citation metadata is provided in [CITATION.cff](CITATION.cff) (accessible via GitHub's *Cite this repository* button). When using SuperMUSCLE, please cite this repository and the upstream MUSCLE 5 publication:

> Edgar, R. C. (2022). Muscle5: High-accuracy alignment ensembles enable unbiased assessments of sequence homology and phylogeny. *Nature Communications*, **13**, 6968. https://doi.org/10.1038/s41467-022-34630-w
