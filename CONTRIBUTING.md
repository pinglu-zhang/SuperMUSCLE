# Contributing to SuperMUSCLE

## Reporting Issues

Please open an issue at <https://github.com/pinglu-zhang/SuperMUSCLE/issues> and include:

1. Output of `supermuscle --version`
2. Exact command line used (including `-gpu` / `-gpu_device` if applicable)
3. OS, CPU model, compiler (`g++ --version`), and GPU/CUDA Toolkit version (`nvcc --version`, `nvidia-smi`) if using CUDA
4. Minimal reproducible input FASTA (if possible) and the `-log` file

## Development and tests

Run the [release CLI checks](docs/VALIDATION.md) on a Linux CPU build. For alignment, clustering, consistency or projection changes, compare CPU and CUDA FASTA bytes on the same inputs and record whether the device processed pairs. Report the compiler flags, threads and hardware with any difference.

Keep CUDA hooks in `gpu/integration/*.patch`. The build applies them to private source copies with GNU `patch --fuzz=0`. Check all 18 patches after editing their source files.

## License

By contributing to SuperMUSCLE, you agree that your contributions will be licensed under the **GNU General Public License v3.0** (see [`LICENSE`](LICENSE)).
