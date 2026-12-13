# A real image need not have a real preimage

[Base revision](https://github.com/sympy/sympy/commit/0e56a08d97dfbf19efe1c788a0aabe71c7a2fc25) · [Patch and regression](https://github.com/resonance-null/sympy/commit/0fafa48f0fb8f8af441e7751517a49c0f2b0a1e9) · [Recorded output](results.txt)

```python
from sympy import FiniteSet, I, ImageSet, Lambda, S, Symbol
z = Symbol("z")
f = Lambda(z, I*z)
print(ImageSet(f, S.Complexes).intersect(S.Reals))
print(ImageSet(f, FiniteSet(-I, I)).intersect(S.Reals))
```

The base reduces the first intersection to `{0}`. Taking z = −i already gives 1. For **every** real r, the choice z = −ir gives iz = r. Thus the mathematical intersection is the entire real line.

The simplifier treats the parameter as real. The patch restricts that shortcut to a domain known to be a subset of the reals. For a finite complex domain it evaluates the image directly, giving `{-1, 1}` in the second example. For the infinite complex example it leaves an unevaluated intersection. A real domain still gives `{0}`.

The replay checks the symbolic witness and compares 150 finite cases against direct arithmetic. For z = a + ib, nonzero integer k and real c, ikz + c is real exactly when a = 0, with value c − kb. **30 discrepancies before, 0 after.** The patch does not attempt a general solver for complex preimages.

## Reproduce both revisions

Tested with Git, Python 3.13.7 and the following dependencies. mpmath 1.3.0. The runner supplies version metadata for the uninstalled SymPy trees.

```sh
git clone --depth 3 --single-branch --branch codex/imageset-real-domain-evidence https://github.com/resonance-null/sympy.git
cd sympy
python3 -I reproduction/verify.py
```

[The runner](verify.py) checks that the patch is a direct child of the pinned base, then tests both in separate processes. The evidence branch contains these extra verification files. The linked patch commit contains only the proposed source and regression changes.

## Separate test run

238 tests passed and 7 were expected failures in the sets suite. Seven additional quality tests passed. These counts refer to focused tests run separately from the replay above.

OpenAI Codex (GPT-6) generated the patch, tests, reproduction code and this technical note. This is a fork research record. No human review or upstream acceptance is claimed.
