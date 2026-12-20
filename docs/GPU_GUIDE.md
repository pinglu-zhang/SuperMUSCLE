# CUDA GPU Acceleration Guide

SuperMUSCLE embeds an opt-in CUDA backend directly inside the single `bin/supermuscle` binary while keeping CPU execution as the zero-dependency default.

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

### Zero Driver Dependency for CPU Runs
When `-gpu` is **not** passed, SuperMUSCLE never initializes the CUDA runtime or touches NVIDIA drivers (enforced at link time by `gpu/on_demand.ld`). The exact same unified executable runs cleanly on CPU-only compute nodes.

---

## 2. Understanding GPU Startup Messages

`-gpu_device N` requires `-gpu`. The CUDA build reports requested and selected backends to stderr and `-log`. With `-quiet`, check the log for dispatch and any subsequent stage fallback.

`-align` detects the alphabet automatically. Only `-super5` accepts explicit `-nt` or `-amino`. With `-minsuper N`, an input of at least N sequences switches to Super5, which rejects `-stratified`, `-diversified` and `-replicates`. Use `-super5 -perm all` with `@` in the output pattern to generate four files.

For `-align`, `-stratified -replicates N` gives 4 × N alignments, except that `-replicates 1` takes the single-alignment branch. `-diversified` cycles permutations by `RepIndex % 4` and uses the zero-based index as the seed. `-consiters` defaults to 2, or 3 for protein sets of at most 500 sequences without `-mega` or `-hmmin`. `-threads` is capped by `omp_get_max_threads()`.

| Startup Message | Meaning |
| :--- | :--- |
| `Backend requested=CUDA selected=CUDA device 0 (...)` | Device validated for eligible stages. |
| `Backend requested=CUDA selected=CPU (workload below GPU threshold)` | Workload below dispatch threshold. |
| `Backend requested=CUDA selected=CPU (-mega profile input)` | Profile input uses CPU. |
| `Backend requested=CUDA selected=CPU for <stage> (<reason>)` | Stage fallback. Inspect the reason in the log. |

---

## 3. Hardware-Adaptive Runtime Planning

Once active, the GPU backend queries live hardware properties from the selected device:
- **Streaming Multiprocessor (SM) count** → scales concurrent worker streams and kernel launch grids.
- **L2 cache capacity** → sizes sparse consistency bridge slices to ~75% of L2 to minimize DRAM thrashing.
- **Live free VRAM (`cudaMemGetInfo`)** → dynamically scales batch sizes, Pair-HMM workspaces, and memory pool release thresholds across consumer (`8–24 GiB`) and datacenter (`40–96+ GiB`) GPUs.

If you share a GPU with other jobs and want to cap the VRAM budget SuperMUSCLE plans for:

```bash
MUSCLE_CUDA_VRAM_CAP_MIB=16384 supermuscle -super5 superfamily.fa -threads 16 -gpu -output aligned.afa
```

---

## 4. Multi-GPU Parallelism for Perturbation Ensembles

Each `supermuscle -gpu` process targets one GPU (`-gpu_device N`). To saturate a 4-GPU or 8-GPU node when running perturbation ensembles (e.g., 25 replicates), launch one replicate per GPU in parallel:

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

Or use **`superphylo run -i superfamily.fa -o out --gpus 0,1,2,3 -t 16`** to schedule all 25 replicates automatically across your GPUs with checkpointing and resume.

---

## 5. Inspecting Detailed GPU Telemetry (`-log`)

Pass `-log run.log` to record per-stage GPU execution counts, banded Pair-HMM retries, consistency passes, and total `H2D` / `D2H` PCIe transfer volume:

```bash
supermuscle -super5 test_data/rdrp/rdrp.fa -threads 16 -gpu -log rdrp_gpu.log -output rdrp.afa
grep "^CUDA" rdrp_gpu.log
```

---

## 6. Auditing Bit-for-Bit CPU/GPU Reproducibility

Use the comparison below to check output equality for a specific input, compiler and device. Keep the command, build versions and hashes with the run log.

The historical report `runs/gpu-parity-astra63-20261213/SPEEDUP_REPORT.zh.md`, section 1, records matching SHA-256 comparisons for the original 90 cases on CPU revision `6089cd9` and GPU variants v7 and v8. Two additional MIX cases at 10K and 15K lacked a complete three-way comparison. On the same Blackwell device, one run per variant took 11.94 s and 8.42 s for rrm, and 23.15 s and 23.90 s for gtp. These are observations for those builds and inputs. The external report has SHA-256 `070334d3a44a84fa3e2e6ecacf3797eb427a0c4332c9c147301b377be1ead0c2`.

Compare a new build with `test_scripts/check_cuda_protein.py`. It checks FASTA bytes for the supplied case and requires device work when requested.

```bash
# Build independent pure-CPU and unified CUDA binaries
make -j16 CPU_ONLY=1 PORTABLE=1 TARGET=bin/supermuscle_cpu
make -j16 PORTABLE=1 TARGET=bin/supermuscle

# Run 3-way check: CPU_ONLY vs -gpu vs MUSCLE_CUDA_VERIFY=1
CUDA_VISIBLE_DEVICES=0 python3 test_scripts/check_cuda_protein.py \
    ./bin/supermuscle_cpu ./bin/supermuscle super5 test_data/rdrp/rdrp.fa \
    --threads 16 --require-device-work
```

Developer diagnostic environment variables (only for benchmarking/regression auditing, not needed for production runs):

| Variable | Effect |
| :--- | :--- |
| `MUSCLE_CUDA_VERIFY=1` | Forces GPU kernels on eligible sizes and cross-checks every posterior matrix, k-mer ranking, consistency pass, profile join, and projection against the host CPU reference. |
| `MUSCLE_CUDA_VERIFY_CONS=1` | Cross-checks sparse consistency iterations only. |
| `MUSCLE_CUDA_TIMING=1` | Logs per-batch kernel, packing, and transfer timings. |
| `MUSCLE_CUDA_VRAM_CAP_MIB=<MiB>` | Caps the VRAM budget used by runtime planners. |

For low-level CUDA kernel layout and build internals, see [`gpu/README.md`](../gpu/README.md).
