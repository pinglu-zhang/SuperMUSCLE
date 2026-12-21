# Super5 development tools

These Python scripts compare column refinements on saved Super5 alignments.
They run separately from `supermuscle` and are excluded from `make install`.
Use inputs small enough to generate a guide alignment with `-align` or MAFFT L-INS-i.

For a comparison, keep the input sequences, original alignment, guide and refinement
policy with the output. The default merge policy preserves existing residue pairs.
See [ensemble evaluation](ensemble_quality.md) for the additional measurements.

## Usage

### 1. Guide-Preserving Super5 Refinement (`super5_quality.py`)

Merge compatible Super5 columns guided by a standard `-align` output on the same sequences:

```bash
python3 tools/super5_quality/super5_quality.py \
  --base super5.afa \
  --guide align.afa \
  --output refined.afa
```

The `--policy pair` option additionally evaluates disagreement blocks across extra Super5 replicates passed via `--alternative file.afa`, retaining only merges that maintain or increase agreement with the guide. Supply raw FASTA with `--input`, `--muscle`, and `--threads` to generate alignments automatically.

### 2. Independent MAFFT-Guided Refinement (`independent_columns.py`)

Uses MAFFT L-INS-i as an independent guide and merges two columns only if no existing residue pair is separated and MAFFT supports every new pair:

```bash
python3 tools/super5_quality/independent_columns.py \
  --input proteins.fa \
  --mode super5 \
  --muscle /path/to/supermuscle \
  --threads 32 \
  --output refined.afa
```

To refine a saved alignment, replace `--mode super5` with `--base saved.afa`. Existing guides can also be applied directly with `refine.py base.afa guide.afa output.afa --unanimous` (optionally adding `--witness other.afa`).
