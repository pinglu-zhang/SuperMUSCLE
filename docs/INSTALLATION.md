# Installation & Build Guide

SuperMUSCLE distributes prebuilt packages via Conda (**Linux x86_64**, **macOS Apple Silicon `osx-arm64`**, and **Windows x86_64**) and Docker (Linux CPU & CUDA), and can also be compiled from source into `bin/supermuscle` (with an optional local `bin/muscle` compatibility symlink).

---

## 1. Prebuilt Packages (Conda & Docker — Single Unified Install)

Both Conda and Docker distribute a **single unified binary** (no separate CPU vs. GPU install). Execution uses **CPU by default**; pass `-gpu` to enable CUDA 12 acceleration, with automatic fallback to CPU if no compatible GPU is present.

Prebuilt Conda packages cover **Linux x86_64** (unified CPU + CUDA 12, `glibc >= 2.17`, `x86-64-v3`, Volta `sm_70` through Blackwell `sm_120`), **macOS Apple Silicon (`osx-arm64`)**, and **Windows x86_64 (`win-64`)**.

### Conda

```bash
conda install -c malab -c conda-forge supermuscle
```

### Docker & Singularity / Apptainer

```bash
# Single unified CPU + CUDA 12 image
docker pull pingluzhang/supermuscle:1.0.0

# CPU run (default)
docker run --rm -v "$PWD:/data" pingluzhang/supermuscle:1.0.0 \
  -align /data/proteins.fa -t 16 -o /data/proteins.afa

# CUDA GPU run (falls back to CPU if no compatible GPU is available)
docker run --rm --gpus all -v "$PWD:/data" pingluzhang/supermuscle:1.0.0 \
  -super5 /data/sequences.fa -t 16 -gpu -o /data/sequences.afa

# Singularity / Apptainer (HPC clusters)
singularity exec --nv docker://pingluzhang/supermuscle:1.0.0 \
  supermuscle -super5 sequences.fa -t 16 -gpu -o sequences.afa
```

---

## 2. Building from Source

### System Requirements

| Component | Requirement |
| :--- | :--- |
| **Operating System** | Linux x86_64 (CPU & CUDA), macOS Apple Silicon / Intel (CPU), or Windows x86_64 (CPU via MSYS2 UCRT64; GPU via WSL2 / Docker Desktop) |
| **CPU** | x86_64 (`AVX2` + `FMA` for SIMD acceleration) or Apple Silicon ARM64 (automatic scalar fallback) |
| **Host Build Tools** | Linux: `g++` (GCC 9.4+; GCC 11+ for `PORTABLE=1`), `make`, GNU `ld`, GNU `patch`, `sed`<br>macOS: Xcode Command Line Tools + Homebrew `libomp`<br>Windows: MSYS2 UCRT64 (`mingw-w64-ucrt-x86_64-gcc`, `mingw-w64-ucrt-x86_64-libgomp`, `make`, `sed`, `patch`) |
| **CUDA Toolkit** *(optional, Linux)* | CUDA Toolkit 12.x (`nvcc` + `libcudart_static.a`) for unified CPU+GPU builds |
| **NVIDIA Driver** *(runtime, optional)* | Required for CUDA execution; the unified build links `libcudart` statically |

```bash
git clone https://github.com/pinglu-zhang/SuperMUSCLE.git
cd SuperMUSCLE
```

### Build Modes

```bash
# Unified CPU + CUDA (auto-detects local GPU arch via nvidia-smi)
make -j"$(nproc)" CUDA_HOME=/usr/local/cuda

# Portable x86-64-v3 CPU + multi-arch CUDA fatbin (for HPC clusters)
make -j"$(nproc)" PORTABLE=1

# Pure CPU build (no CUDA Toolkit required)
make -j"$(nproc)" CPU_ONLY=1
make -j"$(nproc)" CPU_ONLY=1 PORTABLE=1

# Custom GPU architectures (e.g., V100=70, A100=80, L40/4090=89, H100=90, Blackwell=120)
make -j"$(nproc)" PORTABLE=1 CUDA_ARCHS="70 75 80 86 89 90 100 120"
```

See [gpu/README.md](../gpu/README.md) for all Makefile variables.

### macOS (Apple Silicon & Intel — CPU)

macOS builds default automatically to `CPU_ONLY=1` and detect Homebrew `libomp` (supporting macOS's built-in GNU Make 3.81):

```bash
brew install libomp
make -j"$(sysctl -n hw.ncpu)" CPU_ONLY=1 PORTABLE=1
make install PREFIX="$HOME/.local"
```

### Windows (x86_64 — Native CPU & WSL2/Docker GPU)

In an **MSYS2 UCRT64** shell, `make` produces a standalone static `bin/supermuscle.exe` with no external MinGW DLL dependencies:

```bash
pacman -S --needed mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-libgomp make sed patch
make -j"$(nproc)" CPU_ONLY=1 PORTABLE=1
./bin/supermuscle.exe --version
```

Copy `bin/supermuscle.exe` into any directory on your Windows `PATH` (or point `SUPERPHYLO_SUPERMUSCLE` to it). For NVIDIA GPU acceleration on Windows, use **Docker Desktop (`--gpus all`)** or install the Linux Conda build inside **WSL2**.

### Installing to `PATH`

A standalone `make install` copies the built executable, preserving its last build flags. Only `supermuscle` is installed by default; pass `INSTALL_COMPAT_SYMLINK=1` to also install a `muscle` symlink (existing regular files named `muscle` are never overwritten).

```bash
# User-local (no root required)
make install PREFIX="$HOME/.local"
export PATH="$HOME/.local/bin:$PATH"

# System-wide
sudo make install PREFIX=/usr/local
```

Clean build artifacts with `make clean`.

---

## 3. Building the Docker Image Locally

A multi-stage [`Dockerfile`](../Dockerfile) is included at the repository root:

```bash
# Pure-CPU portable image
docker build -t supermuscle:1.0.0 .

# Unified CPU + CUDA image
docker build \
  --build-arg BASE_IMAGE=nvidia/cuda:12.8.1-devel-ubuntu22.04 \
  --build-arg RUNTIME_IMAGE=nvidia/cuda:12.8.1-base-ubuntu22.04 \
  --build-arg BUILD_ARGS="PORTABLE=1" \
  -t supermuscle:1.0.0-cuda .
```

---

## 4. Verifying Your Installation

```bash
supermuscle --version
supermuscle -align test_data/fa/BB11001 -t 4 -o /tmp/bb11001.afa
supermuscle -super5 test_data/rdrp/rdrp.fa -t 16 -o /tmp/rdrp_cpu.afa
```

See [validation](VALIDATION.md) for CLI checks and CPU/CUDA byte-level parity verification. For installing the full three-tool phylogenetics suite (`SuperMUSCLE` + `SuperFastTree` + `SuperPhylo`), see the [SuperPhylo Installation Guide](https://github.com/pinglu-zhang/SuperPhylo/blob/main/docs/INSTALLATION.md).
