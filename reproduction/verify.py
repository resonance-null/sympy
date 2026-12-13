"""Compare two pinned Git trees using a fresh Python process per tree.
Run with python3 -I reproduction/verify.py from the evidence checkout.
"""

import subprocess
import sys
import types
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
BASE = "0e56a08d97dfbf19efe1c788a0aabe71c7a2fc25"
FIX = "0fafa48f0fb8f8af441e7751517a49c0f2b0a1e9"
BEFORE = "--before" in sys.argv
NAME = "sympy"


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def setup(name):
    assert name == NAME
    rev = BASE if BEFORE else FIX
    print("base" if BEFORE else "patch", rev, flush=True)
    import io
    import tarfile

    # Export versioned source files only. The caller's working tree is untouched.
    payload = git("archive", "--format=tar", rev, NAME)
    target = Path(sys.argv[-1])
    with tarfile.open(fileobj=io.BytesIO(payload)) as archive:
        archive.extractall(target, filter="data")
    sys.path.insert(0, str(target))
    # Build metadata only, for the uninstalled source tree.
    info = types.ModuleType(NAME + "._version")
    info.__version__ = "1.15.dev0"
    info.__commit_id__ = rev
    sys.modules[info.__name__] = info
    pkg = __import__(NAME)
    assert Path(pkg.__file__).resolve().is_relative_to(target)
    return pkg


def report(label, outcomes):
    outcomes = list(outcomes)
    misses = sum(not ok for ok in outcomes)
    print(f"{label}: {misses} discrepancies / {len(outcomes)}")
    assert outcomes and (misses > 0 if BEFORE else misses == 0)


def symbols():
    s = setup("sympy")
    z = s.Symbol("z")
    print(
        "Image of i*z over C intersect R:",
        s.ImageSet(s.Lambda(z, s.I * z), s.S.Complexes).intersect(s.S.Reals),
    )

    f = s.Lambda(z, s.I * z)
    r = s.Symbol("r", real=True)
    assert f(-s.I * r) == r
    image = s.ImageSet(f, s.S.Complexes)
    assert image.intersect(s.S.Reals) == (
        s.FiniteSet(0) if BEFORE else s.Intersection(image, s.S.Reals, evaluate=False)
    )
    assert s.ImageSet(f, s.S.Reals).intersect(s.S.Reals) == s.FiniteSet(0)

    # For z = a + i*b, i*k*z + c is real iff a=0, then it is c-k*b.
    def cases():
        for k, c in product((-3, -2, -1, 1, 2, 3), range(-2, 3)):
            for a in range(-2, 3):
                domain = s.FiniteSet(*(a + s.I * b for b in (-2, -1, 1, 2)))
                result = s.ImageSet(s.Lambda(z, k * s.I * z + c), domain).intersect(
                    s.S.Reals
                )
                expected = (
                    s.FiniteSet(*(c - k * b for b in (-2, -1, 1, 2)))
                    if a == 0
                    else s.S.EmptySet
                )
                yield result == expected

    report("SymPy finite images", cases())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled")
    if len(sys.argv) == 1:
        if git("rev-parse", FIX + "^").decode().strip() != BASE:
            raise RuntimeError("The patch has a different base")
        for flag in ("--before", "--after"):
            with TemporaryDirectory() as work:
                subprocess.run([sys.executable, "-I", __file__, flag, work], check=True)
    elif len(sys.argv) == 3 and sys.argv[1] in ("--before", "--after"):
        symbols()
    else:
        raise SystemExit("Run without arguments")
