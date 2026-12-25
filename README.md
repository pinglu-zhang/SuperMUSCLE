# SuperMUSCLE

[![CI](https://github.com/pinglu-zhang/SuperMUSCLE/actions/workflows/build_linux_x86.yml/badge.svg)](https://github.com/pinglu-zhang/SuperMUSCLE/actions/workflows/build_linux_x86.yml)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)

SuperMUSCLE is a multiple sequence alignment program based on MUSCLE 5.3
by Robert C. Edgar ([upstream source](https://github.com/rcedgar/muscle),
[starting commit](https://github.com/rcedgar/muscle/commit/29aa0671d0e46c862457749c7f2d87f29007b8eb)).
The `supermuscle` command reads protein or nucleotide sequences in FASTA
format and writes aligned FASTA.

```bash
supermuscle -align proteins.fa -output proteins.afa
supermuscle -super5 sequences.fa -nt -output sequences.afa
```

Use `-align` for all-pairs alignment and `-super5` for larger sequence sets.
Both modes detect the alphabet. Super5 also accepts `-nt` and `-amino`.
CPU execution is the default. CUDA-enabled builds accept `-gpu`.

Generate [perturbation ensembles](docs/ENSEMBLES.md) with `-perm` and `-perturb`.
Use `-maxcc` to select a replicate from an ensemble FASTA file or a list of
alignment paths, and `-letterconf` to compute residue confidence.

## Building from Source (Linux x86_64)

### Requirements

- **OS / CPU**: Linux x86_64 with `AVX2` and `FMA` support
- Host toolchain includes GCC 9.4+ (GCC 11+ for `PORTABLE=1`), `GNU Make`, `GNU ld`, `GNU patch`, `sed`
- **CUDA Toolchain** *(optional, for unified CPU+GPU binary)*: CUDA Toolkit 12.x (`nvcc` and `libcudart_static`)

### Build Commands

```bash
# Unified CPU + GPU executable (auto-detects local GPU arch via nvidia-smi)
make -j16 CUDA_HOME=/usr/local/cuda

# x86-64-v3 CPU and CUDA architectures supported by the installed nvcc
make -j16 PORTABLE=1

# CPU build without the CUDA Toolkit
make -j16 CPU_ONLY=1

# Install the existing bin/supermuscle build to /usr/local/bin
make install PREFIX=/usr/local

# Clean build artifacts
make clean
```

A multi-stage [`Dockerfile`](Dockerfile) is also provided for containerized CPU or CUDA builds.

---

## Check the build

```bash
./bin/supermuscle --version
./bin/supermuscle --help
./bin/supermuscle -align test_data/fa/BB11001 -threads 8 -output bb11001.afa
./bin/supermuscle -super5 test_data/rdrp/rdrp.fa -threads 16 -output rdrp.afa
```

See [validation](docs/VALIDATION.md) for CLI checks and CPU/CUDA comparisons.

## Usage

For a CUDA build, add `-gpu` and optionally `-gpu_device N` to offload eligible stages.

```bash
# Standard alignment (-align)
supermuscle -align proteins.fa -threads 32 -output aligned.afa
supermuscle -align proteins.fa -threads 32 -gpu -output aligned.afa

# Alignment of a large sequence set (-super5)
supermuscle -super5 superfamily.fa -threads 32 -gpu -output aligned.afa

mkdir -p reps
# Four Super5 permutations for one seed
supermuscle -super5 superfamily.fa -perm all -perturb 1 -threads 32 -gpu -output reps/aln_@.afa

# Nucleotide alignment (-nt) with explicit GPU selection (-gpu_device)
supermuscle -super5 sequences_nt.fa -nt -threads 32 -gpu -gpu_device 0 -output aligned_nt.afa

# Ensemble analysis from EFA or an ordered list of paths
supermuscle -align proteins.fa -stratified -threads 32 -gpu -output ensemble.efa
supermuscle -maxcc ensemble.efa -threads 32 -output maxcc.afa
supermuscle -maxcc replicate_paths.txt -threads 32 -output maxcc.afa
supermuscle -letterconf ensemble.efa -ref maxcc.afa -threads 32 -output letterconf.afa
```

The build creates a local `bin/muscle` symlink. A standalone `make install` reuses the existing binary, including a `CPU_ONLY=1` build. Use `make install INSTALL_COMPAT_SYMLINK=1` to install the link too. An existing regular `muscle` file blocks that option. Run `supermuscle --help` for the full CLI summary.

## Documentation

- [Installation](docs/INSTALLATION.md) covers CPU and CUDA builds and installation paths.
- [User guide](docs/USER_GUIDE.md) explains inputs, outputs and alignment options.
- [Ensembles](docs/ENSEMBLES.md) covers replicate generation, MaxCC and confidence measures.
- [CUDA guide](docs/GPU_GUIDE.md) covers device selection, memory planning and logs.
- [Troubleshooting](docs/TROUBLESHOOTING.md) covers CPU requirements, memory and input errors.
- [Backend architecture](gpu/README.md) describes the integration patches and developer diagnostics.
- [MUSCLE 5 manual](https://drive5.com/muscle5/manual) documents the upstream program.

The [Super5 development tools](tools/super5_quality/README.md) compare guide-based
column refinements on saved alignments. [SuperPhylo](https://github.com/pinglu-zhang/SuperPhylo)
can use replicate alignments for tree inference, consensus and diagnostics.

## License & Citation

This software is distributed under the **GNU General Public License v3.0** (see [`LICENSE`](LICENSE) and [`CHANGELOG.md`](CHANGELOG.md)).

When using SuperMUSCLE, please cite the upstream MUSCLE 5 paper.

> Edgar, R. C. (2022). Muscle5: High-accuracy alignment ensembles enable unbiased assessments of sequence homology and phylogeny. *Nature Communications*, **13**, 6968. https://doi.org/10.1038/s41467-022-34630-w
