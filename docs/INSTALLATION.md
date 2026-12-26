# Installation & Build Guide

SuperMUSCLE distributes prebuilt Linux x86_64 binaries via Conda and Docker, and can also be compiled from source into `bin/supermuscle` (with an optional local `bin/muscle` compatibility symlink).

---

## 1. Prebuilt Packages (Conda & Docker — Recommended)

Prebuilt packages target Linux x86_64 (`glibc >= 2.17`, `x86-64-v3`), with CUDA 12 builds covering NVIDIA Volta (`sm_70`) through Blackwell (`sm_120`).

### Conda

```bash
# Auto-selects CUDA 12 on GPU hosts, or pure CPU on CPU-only hosts
conda install -c malab -c conda-forge supermuscle

# Force the pure-CPU build on a GPU host
conda install -c malab -c conda-forge "supermuscle=1.0.0=cpu_*"
```

### Docker & Singularity / Apptainer

```bash
# CPU image
docker pull pingluzhang/supermuscle:1.0.0
docker run --rm -v "$PWD:/data" pingluzhang/supermuscle:1.0.0 \
  -align /data/proteins.fa -t 16 -o /data/proteins.afa

# Unified CPU + CUDA 12.8 image
docker pull pingluzhang/supermuscle:1.0.0-cuda
docker run --rm --gpus all -v "$PWD:/data" pingluzhang/supermuscle:1.0.0-cuda \
  -super5 /data/sequences.fa -t 16 -gpu -o /data/sequences.afa

# Singularity / Apptainer (HPC clusters)
singularity exec --nv docker://pingluzhang/supermuscle:1.0.0-cuda \
  supermuscle -super5 sequences.fa -t 16 -gpu -o sequences.afa
```

---

## 2. Building from Source

### System Requirements

| Component | Requirement |
| :--- | :--- |
| **Operating System** | Linux x86_64 |
| **CPU** | x86_64 with `AVX2` and `FMA` (Intel Haswell 2013+ / AMD Excavator 2015+) |
| **Host Build Tools** | `g++` (GCC 9.4+ for host CPU builds, GCC 11+ for `PORTABLE=1`), `make`, GNU `ld`, GNU `patch`, `sed` |
| **CUDA Toolkit** *(optional)* | CUDA Toolkit 12.x (`nvcc` + `libcudart_static.a`) for unified CPU+GPU builds |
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
