# Validation

## Compatibility and limitations

| Component | Release baseline | Scope |
| --- | --- | --- |
| `supermuscle` | SuperMUSCLE 1.0.0, based on MUSCLE 5.3 | Linux x86-64, GCC and OpenMP. The local `muscle` symlink is optional at install time. |
| CPU | `CPU_ONLY=1` | No CUDA Toolkit required. `PORTABLE=1` requires an x86-64-v3 CPU and a compiler supporting that target. |
| CUDA | Unified build with `-gpu` | The installed compiler determines available architectures. Small workloads can select CPU. |

## Release checks

From the repository root on a Linux x86-64-v3 host, use separate build directories to keep the reference executable available.

```bash
make -j4 CPU_ONLY=1 PORTABLE=1 BUILD=obj/cpu
python3 test_scripts/check_release_cli.py obj/cpu/supermuscle
python3 test_scripts/check_super5_insertion_columns.py obj/cpu/supermuscle
```

The [CLI checks](../test_scripts/check_release_cli.py) cover help, version, error handling, stdout, path conflicts, EFA extraction, and HTML and Jalview confidence output.

On a host with the CUDA Toolkit and a compatible NVIDIA GPU, compare the same input across both builds:

```bash
make -j4 PORTABLE=1 BUILD=obj/cuda
python3 test_scripts/check_release_cli.py obj/cuda/supermuscle
CUDA_VISIBLE_DEVICES=0 MUSCLE_CUDA_FORCE_BUILDPOST=1 \
  python3 test_scripts/check_cuda_protein.py obj/cpu/supermuscle obj/cuda/supermuscle \
  align test_data/fa/BB11005 --threads 2 --require-device-work
```

The [comparison script](../test_scripts/check_cuda_protein.py) verifies byte-identical aligned FASTA output across the CPU reference, `-gpu`, and `-gpu` with `MUSCLE_CUDA_VERIFY=1`. With `--require-device-work`, both CUDA runs must report processed pairs or center trials. The example uses a developer override for a small fixture; for performance measurements, omit overrides and record the selected backend from `-log`.
