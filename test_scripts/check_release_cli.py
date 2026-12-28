# SPDX-License-Identifier: GPL-3.0-only
"""Run on Linux with the built SuperMUSCLE executable as the first argument."""

import re
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    binary = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)

        def run(*args, fail=False):
            result = subprocess.run([binary, *args], cwd=root, capture_output=True, text=True, timeout=60)
            if (result.returncode <= 0 if fail else result.returncode != 0):
                raise AssertionError((args, result.returncode, result.stderr))
            return result

        for flag in ("--version", "-version"):
            version = run(flag)
            assert not version.stderr and len(version.stdout.splitlines()) == 1, version
            assert version.stdout.startswith("SuperMUSCLE 1.0.0 (based on MUSCLE 5.3)"), version
        for flag in ("--help", "-h"):
            usage = run(flag)
            assert not usage.stderr and "supermuscle --version" in usage.stdout, usage
            assert "supermuscle -align" in usage.stdout and "supermuscle -super5" in usage.stdout, usage
        assert run("--invalid-option", fail=True).stderr.startswith("supermuscle: error:")

        msa = (">A\nMKT-LVGGHQARTGTPDSKIVY\n>B\nMKTPLVGGHQARTGTPDSKIVY\n"
               ">C\nMKTPLVGGHKARTGTPDSKIVY\n>D\nMKTPLIGGHQARTGTPDSKIVY\n")
        ref = root / "ref.afa"
        ref.write_text(msa)
        efa = root / "test.efa"
        efa.write_text("<one\n" + msa + "<two\n" + msa)
        for args in ((), ("-threads", "4")):
            error = run(*args, fail=True).stderr
            assert error.startswith("supermuscle: error:") and "command" in error, error
        raw = root / "seqs.fa"
        raw.write_text(msa.replace("-", ""))
        assert "-gpu_device" in run("-align", raw, "-gpu_device", "0", "-output", "-",
                                    fail=True).stderr
        assert "-gpu_device" in run("-align", raw, "-gpu-device", "0", "-o", "-",
                                    fail=True).stderr
        for args in (("-align", raw, "-amino", "-log", "align.log"), ("-super5", raw),
                     ("-maxcc", efa), ("-letterconf", efa, "-ref", ref)):
            out = run(*args, "-threads", "1", "-quiet", "-output", "-")
            assert out.stdout.startswith(">") and not out.stderr, out
            assert not (root / "-").exists()
        for out_flag in ("-o", "-out"):
            out = run("-super5", raw, "-t", "1", "-quiet", out_flag, "-")
            assert out.stdout.startswith(">") and not out.stderr, out

        # -gpu without a visible GPU (or in a CPU_ONLY build) must fall back cleanly to CPU
        env_nogpu = dict(**__import__("os").environ, CUDA_VISIBLE_DEVICES="")
        fb = subprocess.run([binary, "-align", raw, "-gpu", "-threads", "1", "-output", "-"],
                            cwd=root, env=env_nogpu, capture_output=True, text=True, timeout=60)
        assert fb.returncode == 0 and fb.stdout.startswith(">"), (fb.returncode, fb.stderr)
        assert "selected=CPU" in fb.stderr, fb.stderr

        gz_fa = root / "seqs.fa.gz"
        gz_fa.write_bytes(b"\x1f\x8b\x08\x00dummy")
        gz_err = run("-super5", gz_fa, "-o", "-", fail=True).stderr
        assert "gzip-compressed" in gz_err and "decompress" in gz_err, gz_err
        log = (root / "align.log").read_text()
        assert "supermuscle: warning:" in log and "only apply to -super5" in log, log
        disp = run("-disperse", efa, "-quiet", "-log", "disperse.log")
        assert disp.stdout.startswith("@disperse ") and not disp.stderr
        assert len(disp.stdout.splitlines()) == 1
        assert disp.stdout.strip() in (root / "disperse.log").read_text()
        run("-letterconf", efa, "-ref", ref, "-output", "conf.fa",
            "-html", "view.html", "-jalview", "view.features")
        conf = (root / "conf.fa").read_text()
        assert "999-999" in conf and all(re.fullmatch("[0-9-]+", row) for row in conf.splitlines()
                                       if not row.startswith(">")), conf
        html = (root / "view.html").read_text()
        assert '<title>SuperMUSCLE alignment confidence</title>' in html and 'class="Style9"' in html
        features = (root / "view.features").read_text()
        for marker in ("STARTGROUP", "ENDGROUP"):
            assert f"{marker}\tSuperMUSCLE_LetterConfs\n" in features
        assert [line.split("\t")[0] for line in features.splitlines()[:10]] == [f"LC{i}" for i in range(10)]
        assert "\tLC9" in features and not re.search(r"\tLC[^0-9]", features), features
        for flag in ("-max_gap_fract", "-maxgapfract"):
            run("-resample", efa, flag, "0.5", "-replicates", "1", "-output", "sample.efa")
            assert (root / "sample.efa").stat().st_size > 0

        for command in ("-align", "-super5", "-maxcc"):
            path = efa if command == "-maxcc" else ref
            original = path.read_bytes()
            assert "supermuscle: error:" in run(command, path, "-output", path, fail=True).stderr
            assert path.read_bytes() == original
        run("-letterconf", efa, "-ref", ref, "-html", ref, fail=True)
        assert ref.read_text() == msa
        if Path("/dev/full").exists():
            for option in ("-output", "-html", "-jalview"):
                run("-letterconf", efa, "-ref", ref, option, "/dev/full", fail=True)

        run("-efa_explode", efa, "-suffix", ".afa")
        assert (root / "one.afa").is_file()
        (root / "one.afa").write_text("preserve")
        run("-efa_explode", efa, "-suffix", ".afa", fail=True)
        assert (root / "one.afa").read_text() == "preserve"
        (root / "sub").mkdir()
        for names in (("../escape", "ok"), (str(root / "absolute"), "ok"), ("dup", "dup"), ("test.efa", "ok")):
            content = "".join(f"<{name}\n{msa}" for name in names)
            efa.write_text(content)
            prefix = ["-prefix", "sub/"] if names[0] == "../escape" else []
            run("-efa_explode", efa, *prefix, fail=True)
            assert not (root / "escape").exists()
            assert efa.read_text() == content
            assert not (root / "dup").exists() and not (root / "absolute").exists()


if __name__ == "__main__":
    main()
