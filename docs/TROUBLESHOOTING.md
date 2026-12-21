# Troubleshooting & FAQ

---

## Common Issues & Fixes

### 1. `Illegal instruction (core dumped)` on another Linux server or HPC node
- **Cause**: The binary was compiled with the default `-march=native` on a newer CPU (e.g., AVX-512) and moved to a node that only supports AVX2.
- **Fix**: Rebuild with `PORTABLE=1` (sets `-march=x86-64-v3` + portable CUDA fatbin):
  ```bash
  make clean && make -j16 PORTABLE=1
  # or pure CPU:
  make clean && make -j16 CPU_ONLY=1 PORTABLE=1
  ```

### 2. `CUDA compiler not found at '/usr/local/cuda/bin/nvcc'`
- **Cause**: CUDA Toolkit is either not installed or installed in a non-default location (common with HPC `module load cuda`).
- **Fix**:
  - If you have CUDA: pass `CUDA_HOME=$(dirname $(dirname $(which nvcc)))` to `make`.
  - If you only need CPU execution: build with `make -j16 CPU_ONLY=1`.

### 3. `Backend requested=CUDA selected=CPU (workload below GPU threshold)`
The CPU backend may be selected for small inputs.
To check CUDA execution, follow the [comparison procedure](VALIDATION.md) and require device work.

### 4. `Invalid -gpu_device N (available CUDA devices: M)`
- CUDA device indices are zero-based and follow `CUDA_VISIBLE_DEVICES`.
- **Fix**: Check `nvidia-smi` and pass a valid index (`0 .. M-1`), or if `CUDA_VISIBLE_DEVICES=2` is already set, use `-gpu_device 0` (the first visible GPU).

### 5. `Duplicate label >...` in `-super5`
- **Cause**: Input FASTA contains two or more sequences with the exact same sequence ID (first whitespace-delimited token after `>`).
- Give each FASTA record a unique ID. SuperPhylo can quote unsafe IDs during a FASTA run, but it also rejects duplicate IDs.

### 6. `-maxcc` fails with `Cannot open >seq_name, errno=2 No such file or directory`
- **Cause**: `-maxcc` received a single plain `.afa` FASTA file instead of either (a) an `.efa` ensemble file (whose replicate headers begin with `<`), or (b) a text file containing one `.afa` filename per line.
- `-maxcc` loads EFA input into memory. A text list of paths streams alignments, one path per line. Both modes score up to 2,048 sequences selected by label hash. Nucleotide alignments use unit pair weights, proteins use positive BLOSUM62 weights.
- `-align -stratified -replicates 6` produces 24 alignments (four permutations × seeds `0..5`). SuperPhylo P25 starts with `none_0` and adds four permutations × seeds `1..6`. Use the [ordered file list example](ENSEMBLES.md).

### 7. `supermuscle: warning: ... GB allocated (>90% of physical RAM)`

The memory check runs on individual allocations larger than 1 GB. If memory use is high,
reduce `-threads` to limit scratch space. Consider `-super5` when all-pairs alignment exceeds available memory.

## Frequently asked questions

### How can I compare CPU and CUDA outputs?

Use the [comparison procedure](VALIDATION.md). Keep both hashes and verify that the GPU performed work.

### Can the unified binary run without an NVIDIA GPU?

Yes. CPU execution is the default. The Linux unified build defers CUDA initialization
until the GPU dispatch check. The target CPU must still support the build's instruction set.

### Why is there a `bin/muscle` symlink?

Existing scripts can invoke `muscle` via the local link to `supermuscle`.
Installation of this link is optional.

### What about Windows or macOS?
SuperMUSCLE currently targets **Linux x86_64** (AVX2/FMA + optional NVIDIA CUDA). On Windows, you can build and run SuperMUSCLE inside **WSL2 (Ubuntu)** or Docker.

### How does SuperMUSCLE relate to SuperPhylo?
SuperMUSCLE is a multiple sequence alignment program.
[SuperPhylo](https://github.com/pinglu-zhang/SuperPhylo) can schedule replicate alignments, run SuperFastTree, build a SuperMRE consensus and report split frequencies.
