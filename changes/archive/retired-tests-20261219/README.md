# Retired regression tests, 2026-12-19

These are the six regression suites that were in `tests/` (544 files):
`add-size-gauge`, `add-tech-writer-role`, `build-swe-pod`,
`make-mm-a-skeptic-lens`, `project-role-placement` and
`right-size-testing`.

They were retired on 2026-12-19, when swe-pod's `PROCESS.md` was
rewritten. Most of them check the wording of `PROCESS.md` and the other
process files, and the rewrite broke all of them. The new process keeps
blind project-level tests only for requirements marked at risk whose
expected result is numeric or physical, and never tests the wording of a
document or rule (`PROCESS.md` §8).

They are kept here for reference and are not run. The space's history
holds them under `tests/` up to commit `b759918`; recover any of them with
`git checkout b759918 -- tests/<suite>`.
