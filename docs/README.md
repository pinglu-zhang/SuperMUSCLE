# SuperMUSCLE Documentation

| Guide | What You Will Learn |
| :--- | :--- |
| [Installation & Build Guide](INSTALLATION.md) | System requirements, compiling unified CPU+GPU / `PORTABLE=1` / `CPU_ONLY=1` binaries, Docker builds, and verifying installation. |
| [User Guide](USER_GUIDE.md) | Choosing `-align` vs `-super5`, protein and nucleotide (`-nt`) recipes, input/output rules, and CLI option reference. |
| [Perturbation Ensembles & MaxCC](ENSEMBLES.md) | Running stratified/diversified ensembles (`-align` and `-super5`), streaming `-maxcc`, `-letterconf`, `-disperse`, and feeding replicates into SuperPhylo. |
| [CUDA GPU Guide](GPU_GUIDE.md) | Opt-in `-gpu` / `-gpu_device`, multi-GPU job patterns, automatic workload gating, memory planning and dispatch logs. |
| [Validation](VALIDATION.md) | CLI checks, CPU/CUDA output comparisons and reference measurements. |
| [Troubleshooting & FAQ](TROUBLESHOOTING.md) | Thread/RAM tuning, HPC cluster portability (`PORTABLE=1`), diagnosing common errors, and frequently asked questions. |
| [GPU Backend Architecture (`gpu/README.md`)](../gpu/README.md) | Internal three-layer CUDA module design, zero-fuzz patch architecture, and developer diagnostics. |
| [Super5 development tools (`tools/super5_quality/`)](../tools/super5_quality/README.md) | Guide-based column refinement and evaluation. |

## Build and run an example on x86-64-v3

```bash
# 1. Build (add CPU_ONLY=1 if CUDA Toolkit is not installed)
make -j16 PORTABLE=1

# 2. Verify on bundled sample data
./bin/supermuscle -super5 test_data/rdrp/rdrp.fa -threads 16 -output rdrp.afa

# 3. Full CLI help
./bin/supermuscle --help
```
