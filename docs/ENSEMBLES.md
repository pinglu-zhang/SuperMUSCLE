# Perturbation Ensembles, MaxCC & Downstream Phylogenetics

A single multiple sequence alignment can mask deep alignment uncertainty and induce falsely overconfident phylogenetic splits. Like MUSCLE5, **SuperMUSCLE** generates **stratified perturbation ensembles** by systematically varying:

1. **Guide-tree joining permutations (`-perm`)**: `none`, `abc`, `acb`, `bca`
2. **Pair-HMM parameter perturbation seeds (`-perturb`)**: `0` (unperturbed), `1, 2, 3, ...`

---

## 1. Generating Ensembles with `-align` (Small to Medium Datasets)

### Stratified Ensemble (Default: `4 × 4 = 16` Replicates)

```bash
# Single combined Ensemble FASTA (.efa) file
supermuscle -align proteins.fa -stratified -threads 16 -gpu -output ensemble.efa

# Custom replicate count per permutation (e.g. 4 × 6 = 24 replicates)
supermuscle -align proteins.fa -stratified -replicates 6 -threads 16 -gpu -output ensemble_24.efa

# Write separate per-replicate .afa files using the '@' placeholder
mkdir -p reps
supermuscle -align proteins.fa -stratified -threads 16 -gpu -output reps/aln_@.afa
```

`-align -stratified -replicates 6` produces 24 alignments (four permutations × seeds `0..5`). SuperPhylo P25 starts with `none_0` and adds four permutations × seeds `1..6`.

`-align` detects the alphabet automatically. Only `-super5` accepts explicit `-nt` or `-amino`. With `-minsuper N`, an input of at least N sequences switches to Super5, which rejects `-stratified`, `-diversified` and `-replicates`. Use `-super5 -perm all` with `@` in the output pattern to generate four files.

For `-align`, `-stratified -replicates N` gives 4 × N alignments, except that `-replicates 1` takes the single-alignment branch. `-diversified` cycles permutations by `RepIndex % 4` and uses the zero-based index as the seed. `-consiters` defaults to 2, or 3 for protein sets of at most 500 sequences without `-mega` or `-hmmin`. `-threads` is capped by `omp_get_max_threads()`.

### Diversified ensemble (100 replicates by default)

```bash
supermuscle -align proteins.fa -diversified -replicates 100 -threads 16 -gpu -output diversified.efa
```

---

## 2. Generating Ensembles with `-super5`

`-super5` writes individual `.afa` files rather than `.efa` archives (keeping memory bounded on ultra-large datasets).

### Using `-perm all` (4 Replicates per Seed)

```bash
# Produces reps/aln_none.1.afa, aln_abc.1.afa, aln_acb.1.afa, aln_bca.1.afa
mkdir -p reps
supermuscle -super5 superfamily.fa -perm all -perturb 1 -threads 32 -gpu -output reps/aln_@.afa
```

### Standard 25-Replicate Stratified Ensemble (`p25`)

The standard 25-replicate stratified ensemble used in large-scale phylogenetic uncertainty audits consists of `none_0` (unperturbed) plus 4 permutations (`none`, `abc`, `acb`, `bca`) × 6 HMM seeds (`1..6`):

```bash
#!/usr/bin/env bash
set -euo pipefail
mkdir -p reps

# 1. Unperturbed baseline (none_0)
supermuscle -super5 superfamily.fa -perm none -perturb 0 -threads 32 -gpu -output reps/none_0.afa
printf '%s\n' reps/none_0.afa > replicate_paths.txt
for seed in 1 2 3 4 5 6; do
    supermuscle -super5 superfamily.fa -perm all -perturb "$seed" \
        -threads 32 -gpu -output "reps/@.afa"
done
for perm in none abc acb bca; do
    for seed in 1 2 3 4 5 6; do
        printf 'reps/%s.%s.afa\n' "$perm" "$seed" >> replicate_paths.txt
    done
done

# MaxCC reads the list. SuperPhylo takes individual alignment paths.
supermuscle -maxcc replicate_paths.txt -output maxcc.afa
mapfile -t paths < replicate_paths.txt
superphylo run --msa "${paths[@]}" -o phylo_out
```

> **Tip**: On a multi-GPU node, launch different seeds concurrently across GPUs with `-gpu_device 0`, `-gpu_device 1`, etc. (see [CUDA GPU Guide](GPU_GUIDE.md)).

---

## 3. Selecting the Best Alignment (`-maxcc`)

`-maxcc` loads EFA input into memory. A text list of paths streams alignments, one path per line. Both modes score up to 2,048 sequences selected by label hash. Nucleotide alignments use unit pair weights, proteins use positive BLOSUM62 weights.

```bash
# From an .efa archive (from -align)
supermuscle -maxcc ensemble.efa -threads 32 -output maxcc.afa

# From a file list of .afa paths (from -super5)
supermuscle -maxcc replicate_paths.txt -threads 32 -output maxcc.afa
```

Example terminal summary:

```text
CC min 0.9697, avg 0.9728, max 0.9744, best none.0
```

Pass a list of paths for individual FASTA files. A single FASTA supplied directly to `-maxcc` is interpreted as a list.

---

## 4. Evaluating Ensemble Uncertainty & Confidence

```bash
# Measure overall alignment dispersion across an EFA ensemble
supermuscle -disperse ensemble.efa

# Compute per-letter confidence (0..9) for a reference alignment against an EFA ensemble
supermuscle -letterconf ensemble.efa -ref maxcc.afa -threads 32 -output letterconf.afa

# Export color-coded HTML or Jalview feature annotations
supermuscle -letterconf ensemble.efa -ref maxcc.afa -html aln_lc.html -jalview aln_lc.features

# Add two column-confidence digit rows (00..++) to every replicate in an EFA
supermuscle -addconfseq ensemble.efa -output ensemble_cc.efa

# Resample columns with replacement (bootstrap-style ensemble)
supermuscle -resample ensemble.efa -max_gap_fract 0.5 -minconf 0.5 -output resampled.efa

# Convert between per-file FASTA and combined EFA
supermuscle -fa2efa replicate_paths.txt -output combined.efa
supermuscle -efa_explode ensemble.efa
```

---

## 5. Connecting to Downstream Phylogenetics (`SuperPhylo`)

[SuperPhylo](https://github.com/pinglu-zhang/SuperPhylo) can generate the alignments, infer replicate trees and report ensemble support in one run.

```bash
# End-to-end: FASTA -> 25x SuperMUSCLE -> streaming gap90 trim -> SuperFastTree -> SuperMRE (Proj20) -> EBC diagnostics & iTOL
superphylo run -i superfamily.fa -o phylo_out --gpus 0,1,2 -t 16 --tax taxonomy.tsv
```

### Confidence output and file safety

`-resample` accepts either `-max_gap_fract` or `-maxgapfract` (default 0.5). The cutoff applies to column resampling. Letter confidence uses all eligible reference columns. Its FASTA output uses digits 0 through 9, with 1.0 encoded as 9 and gaps as `-`. HTML and Jalview use the same ten levels.

Run `-efa_explode` with simple replicate names and an unused output prefix. It rejects path components, duplicate names and existing destinations.
