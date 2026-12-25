# User Guide

## 1. Choosing between `-align` and `-super5`

| Mode | Method | When to use it |
| --- | --- | --- |
| `-align` | All-pairs Pair-HMM posteriors, consistency and iterative refinement | Pairwise comparisons fit the time and memory budget |
| `-super5` | Sparse clustering, progressive cluster alignment and streaming projection | The sequence set is too large for all-pairs alignment |

`-align` detects the alphabet automatically. Only `-super5` accepts explicit `-nt` or `-amino`. With `-minsuper N`, an input of at least N sequences switches to Super5, which rejects `-stratified`, `-diversified` and `-replicates`. Use `-super5 -perm all` with `@` in the output pattern to generate four files.

For `-align`, `-stratified -replicates N` gives 4 × N alignments, except that `-replicates 1` takes the single-alignment branch. `-diversified` cycles permutations by `RepIndex % 4` and uses the zero-based index as the seed. `-consiters` defaults to 2, or 3 for protein sets of at most 500 sequences without `-mega` or `-hmmin`. `-threads` is capped by `omp_get_max_threads()`.

---

## 2. Core Alignment Recipes

### Standard Alignment (`-align`)

```bash
# CPU (default)
supermuscle -align proteins.fa -threads 16 -output aligned.afa

# With CUDA GPU acceleration
supermuscle -align proteins.fa -threads 16 -gpu -output aligned.afa
```

### Alignment of large sequence sets (`-super5`)

```bash
# CPU
supermuscle -super5 superfamily.fa -threads 32 -output aligned.afa

# With CUDA GPU acceleration
supermuscle -super5 superfamily.fa -threads 32 -gpu -output aligned.afa

# Select a specific GPU on a multi-GPU server
supermuscle -super5 superfamily.fa -threads 32 -gpu -gpu_device 1 -output aligned.afa
```

### Nucleotide Sequences (`-nt`)

For DNA or RNA, use automatic detection with `-align` or specify `-nt` with `-super5`.

```bash
supermuscle -align dna.fa -threads 16 -output dna_aligned.afa
supermuscle -super5 rna_16s.fa -nt -threads 32 -gpu -output rna_16s_aligned.afa
```

### Quiet Mode & Detailed Run Logs (`-quiet`, `-log`)

```bash
# Suppress progress bar and banner on stderr, write full stats to run.log
supermuscle -super5 superfamily.fa -threads 32 -gpu -quiet -log run.log -output aligned.afa
```

---

## 3. Input & Output Guidelines

### Input FASTA Requirements
- Standard multi-FASTA format (`>seq_id optional description` followed by sequence lines).
- **Unique sequence IDs**: `-super5` requires unique sequence labels (`Duplicate label` triggers a fatal error). Ensure all FASTA headers have unique first tokens before aligning.
- **Uncompressed FASTA**: SuperMUSCLE reads plain FASTA directly. If your input is `.gz` or `.zst`, decompress it first (or pipe via process substitution / temporary file).
- Duplicate sequences are restored in the aligned FASTA output. Each record still needs a unique ID.

### Output Format
- Aligned FASTA (`.afa`): Every sequence has identical aligned length, with `-` representing gaps.
- Sequence order defaults to tree/cluster order unless `-input_order` is requested where supported.
- Progress and warnings go to stderr. Use `-quiet` to suppress them and `-log` to retain diagnostics.

---

## 4. Key Command-Line Options Reference

### Main Commands

| Option | Description |
| :--- | :--- |
| `-align <FASTA>` | All-pairs consistency alignment |
| `-super5 <FASTA>` | Sparse clustering and progressive alignment for larger inputs |
| `-maxcc <EFA \| LIST>` | Select by pairwise consensus with protein or nucleotide weights |
| `-letterconf <EFA>` | Compute per-letter confidence (`0`–`9`) against `-ref <AFA>` |
| `-disperse <EFA>` | Measure dispersion across an alignment ensemble |
| `-resample <EFA>` | Resample columns with replacement from an EFA ensemble |
| `-addconfseq <EFA>` | Append 2-row column confidence digits (`00`–`++`) to each EFA replicate |
| `-efa_explode <EFA>` | Split an EFA file into individual `.afa` files |
| `-fa2efa <LIST>` | Combine `.afa` filenames listed in `<LIST>` into one `.efa` file |
| `--version`, `-version` | Print the version, upstream release, platform and build revision |
| `-h`, `--help` | Print command-line usage summary |

### Common Alignment & Runtime Options

| Option | Default | Description |
| :--- | :--- | :--- |
| `-output <FILE>` | Required for alignment | `-` writes to stdout. Aliases `-o`, `-out`. Use `@` for per-replicate files |
| `-threads <N>` | CPU cores | Limited by the OpenMP maximum (alias `-t`) |
| `-gpu` | Off (CPU) | Request CUDA acceleration (`-align` and `-super5`) |
| `-gpu_device <ID>` | `0` | Zero-based device, requires `-gpu` (alias `-gpu-device`) |
| `-nt` / `-amino` | Auto | Force nucleotide or protein for `-super5` only |
| `-perm <PERM>` | `none` | `none`, `abc`, `acb`, `bca`. Use `all` only with `-super5` and `@` |
| `-perturb <SEED>` | `0` | HMM parameter perturbation seed (`0` = unperturbed default; `1, 2, ...` = perturbed) |
| `-hmmin <FILE>` | Built-in | Custom Pair-HMM parameter file |
| `-stratified` | Off | `-align`, four permutations per seed unless N=1 |
| `-diversified` | Off | `-align`, cycle permutations with successive seeds |
| `-replicates <N>` | `4` / `100` | (`-align`) Replicate count for `-stratified` (per perm) or `-diversified` |
| `-consiters <N>` | `2` / `3` | Three for eligible small protein sets, two otherwise |
| `-refineiters <N>` | `100` | Maximum iterative refinement steps |
| `-log <FILE>` | None | Write detailed runtime, memory, and GPU transfer telemetry log |
| `-quiet` | Off | Suppress banner, progress bar, and non-fatal stderr output |

---

## 5. Choosing a thread count

Measure elapsed time and peak memory on a representative input. Compare thread counts
with the input, mode and CPU affinity fixed. For GPU jobs, allow CPU time for clustering,
traceback and output. Account for the total number of threads across concurrent
replicates. See [ensembles](ENSEMBLES.md) and the [CUDA guide](GPU_GUIDE.md).
