"""Fail if the committed output has drifted from the generators.

Regenerates everything into a scratch tree and diffs it against what is in the
repo. Without this, an edit to a build script can land without the spinners it
produces, and the files people actually download go stale silently.

    python check.py
"""
import filecmp
import pathlib
import shutil
import subprocess
import sys
import tempfile

D = pathlib.Path(__file__).parent
TRACKED = ["index.html", "portal-harness.html", "spinners"]
SCRIPTS = ["build_svgs.py", "build_submission.py", "build_gallery.py",
           "build_harness.py"]


def snapshot(root):
    """Every generated file, relative to `root`, as {path: bytes}."""
    out = {}
    for name in TRACKED:
        target = root / name
        if target.is_file():
            out[name] = target.read_bytes()
        elif target.is_dir():
            for path in sorted(target.rglob("*")):
                if path.is_file():
                    out[str(path.relative_to(root)).replace("\\", "/")] = path.read_bytes()
    return out


def main():
    before = snapshot(D)
    if not before:
        sys.exit("nothing generated yet - run the build scripts first")

    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp) / "build"
        work.mkdir()
        for name in SCRIPTS + ["fonts"]:
            src = D / name
            if src.is_dir():
                shutil.copytree(src, work / name)
            else:
                shutil.copyfile(src, work / name)

        for script in SCRIPTS:
            result = subprocess.run([sys.executable, script], cwd=work,
                                    capture_output=True, text=True)
            if result.returncode:
                sys.exit("{} failed:\n{}".format(script, result.stderr))

        after = snapshot(work)

    stale = sorted(set(before) | set(after))
    bad = [f for f in stale if before.get(f) != after.get(f)]
    if bad:
        print("Committed output is out of date:")
        for f in bad:
            why = ("missing from the repo" if f not in before else
                   "no longer generated" if f not in after else "differs")
            print("  {:<44} {}".format(f, why))
        sys.exit("\nRe-run the build scripts and commit the result.")

    print("up to date - {} generated files match their sources".format(len(before)))


if __name__ == "__main__":
    main()
