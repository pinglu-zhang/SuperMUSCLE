# CUDA GPU Acceleration Guide

CPU execution is the default. A CUDA-enabled `supermuscle` executable accepts `-gpu` for `-align` and `-super5`.

---

## 1. Enabling GPU Acceleration

```bash
# Default GPU (device 0)
supermuscle -super5 superfamily.fa -threads 32 -gpu -output aligned.afa

# Explicit GPU index on multi-GPU servers
supermuscle -super5 superfamily.fa -threads 32 -gpu -gpu_device 2 -output aligned.afa

# Alternative: restrict visible GPU via environment variable
CUDA_VISIBLE_DEVICES=2 supermuscle -super5 superfamily.fa -threads 32 -gpu -output aligned.afa
```

### CPU execution

The Linux unified build links `libcudart_static` and defers CUDA initialization through
`gpu/on_demand.ld`. For ordinary `-align` and `-super5` runs without `-gpu`,
`gpu/dispatch.cpp` selects the CPU path before runtime activation. CPU execution
does not require an NVIDIA GPU. Use `CPU_ONLY=1` to build without the CUDA Toolkit.

---

## 2. Understanding GPU Startup Messages

`-gpu_device N` requires `-gpu`. The CUDA build reports requested and selected backends to stderr and `-log`. With `-quiet`, check the log for dispatch and any subsequent stage fallback.

| Startup Message | Meaning |
| :--- | :--- |
| `Backend requested=CUDA selected=CUDA device 0 (...)` | Device validated for eligible stages. |
| `Backend requested=CUDA selected=CPU (workload below GPU threshold)` | Workload below dispatch threshold. |
| `Backend requested=CUDA selected=CPU (-mega profile input)` | Profile input uses CPU. |
| `Backend requested=CUDA selected=CPU for <stage> (<reason>)` | Stage fallback. Inspect the reason in the log. |

---

## 3. Device memory planning

The backend uses the device's multiprocessor count to plan concurrency, L2 cache
capacity to size consistency slices and free memory to size batches and workspaces.
`MUSCLE_CUDA_VRAM_CAP_MIB` limits the planning budget. Other processes can still
change the available memory during a run.

```bash
MUSCLE_CUDA_VRAM_CAP_MIB=16384 supermuscle -super5 superfamily.fa -threads 16 -gpu -output aligned.afa
```

---

## 4. Multi-GPU Parallelism for Perturbation Ensembles

Each `supermuscle -gpu` process targets one device. The example runs four seeds concurrently, one per GPU.

```bash
#!/usr/bin/env bash
set -euo pipefail
mkdir -p reps

# Run 4 perturbation seeds concurrently across GPUs 0, 1, 2, 3
for gpu in 0 1 2 3; do
    seed=$((gpu + 1))
    supermuscle -super5 superfamily.fa -perm all -perturb "$seed" \
        -threads 16 -gpu -gpu_device "$gpu" -log "reps/seed_${seed}.log" \
        -output "reps/@.afa" &
done
wait
```

To schedule the default 25 replicates with checkpoints, use `superphylo run -i superfamily.fa -o out --gpus 0,1,2,3 -t 16`.

---

## 5. Inspecting Detailed GPU Telemetry (`-log`)

Pass `-log run.log` to record per-stage GPU execution counts, banded Pair-HMM retries, consistency passes, and total `H2D` / `D2H` PCIe transfer volume:

```bash
supermuscle -super5 test_data/rdrp/rdrp.fa -threads 16 -gpu -log rdrp_gpu.log -output rdrp.afa
grep "^CUDA" rdrp_gpu.log
```

---

## 6. Checking CPU and CUDA outputs

Follow the [validation procedure](VALIDATION.md) to compare FASTA bytes and confirm
that the device processed sequence pairs. The following variables control additional
checks and logging.

| Variable | Effect |
| :--- | :--- |
| `MUSCLE_CUDA_VERIFY=1` | Enables CPU comparisons for supported CUDA operations on eligible inputs. |
| `MUSCLE_CUDA_VERIFY_CONS=1` | Cross-checks sparse consistency iterations only. |
| `MUSCLE_CUDA_TIMING=1` | Logs per-batch kernel, packing, and transfer timings. |
| `MUSCLE_CUDA_VRAM_CAP_MIB=<MiB>` | Caps the VRAM budget used by runtime planners. |

For low-level CUDA kernel layout and build internals, see [`gpu/README.md`](../gpu/README.md).
