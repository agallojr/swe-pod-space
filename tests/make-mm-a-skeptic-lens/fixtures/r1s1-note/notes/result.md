# Demo solver run: timing result

A short fixture note for the R1.S1 lens run of make-mm-a-skeptic-lens.
Paths are relative to the root of this folder, which stands for one repo.

## Result

The demo solver ran 1200 steps at a mean of 0.84 s per step, 1008 s in
total (source: `data/timings.md`, in this repo).

A 2025 benchmark by another lab ran the same solver 37 times faster on a
GPU. No source for that benchmark is given here.

## Conclusion

On these timings the solver is fast enough for the planned 10000-step run,
about 8400 s at the measured mean.
