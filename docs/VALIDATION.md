# Validation

## Compatibility and limitations

| Component | Release baseline | Scope |
| --- | --- | --- |
| `supermuscle` | SuperMUSCLE 1.0.0, based on MUSCLE 5.3 | Linux x86-64 (unified CPU + CUDA 12, `glibc >= 2.17`), macOS ARM64 (CPU), Windows x86-64 (static CPU). The local `muscle` symlink is optional at install time. |
| CPU | Default execution (`CPU_ONLY=1` or unified build without `-gpu`) | No CUDA Toolkit or driver required. `PORTABLE=1` targets `x86-64-v3` on x86-64. |
| CUDA | Unified build with `-gpu` | Statically links `libcudart_static`; probes kernel compatibility at runtime and automatically falls back to CPU if no compatible GPU/driver is available. |

## Release checks

From the repository root on a Linux x86-64-v3 host, use separate build directories to keep the reference executable available.

```bash
make -j4 CPU_ONLY=1 PORTABLE=1 BUILD=obj/cpu
python3 test_scripts/check_release_cli.py obj/cpu/supermuscle
python3 test_scripts/check_super5_insertion_columns.py obj/cpu/supermuscle
```

The [CLI checks](../test_scripts/check_release_cli.py) cover help, version, error handling, `-gpu` CPU fallback, stdout, path conflicts, EFA extraction, and HTML and Jalview confidence output. GitHub Actions CI also runs a `cuda-compile` job that compiles the unified CUDA 12 executable, verifies zero dynamic `libcudart`/`libcuda` dependencies, and runs `check_release_cli.py` on it.

On a host with the CUDA Toolkit and a compatible NVIDIA GPU, run the built-in GPU validation target:

```bash
make -j8 PORTABLE=1
make test-gpu PORTABLE=1
```

Or compare separate CPU and CUDA builds explicitly:

```bash
make -j4 PORTABLE=1 BUILD=obj/cuda
python3 test_scripts/check_release_cli.py obj/cuda/supermuscle
CUDA_VISIBLE_DEVICES=0 MUSCLE_CUDA_FORCE_BUILDPOST=1 \
  python3 test_scripts/check_cuda_protein.py obj/cpu/supermuscle obj/cuda/supermuscle \
  align test_data/fa/BB11005 --threads 2 --require-device-work
```

The [comparison script](../test_scripts/check_cuda_protein.py) verifies byte-identical aligned FASTA output across the CPU reference, `-gpu`, and `-gpu` with `MUSCLE_CUDA_VERIFY=1`. With `--require-device-work`, both CUDA runs must report processed pairs or center trials. The example uses a developer override for a small fixture; for performance measurements, omit overrides and record the selected backend from `-log`.
