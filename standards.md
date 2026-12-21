# Standards: proj:swe-pod

- surveyed: agallojr 2026-12-21T16:00Z

### S1 Writing
- removed: agallojr 2026-12-21T16:00Z

### S2 Python
- removed: agallojr 2026-12-21T16:00Z

### S3 Shell scripts
- area: code
- applies to: swe-pod
- source: swe-pod:docs/standards.md@e966434, section "Shell"
- check: for f in $(git ls-files '*.sh'); do sh -n "$f" || exit 1; done

### S4 Markdown docs and diagrams
- area: docs
- applies to: all
- source: verbatim, from the operator's guidance, best-practices.user.md "Deliverables & output formats" #60040c17875b
Notes are Markdown, not HTML. Standardize research notes and documents on
Markdown (`.md`) so they diff cleanly and render anywhere. Use LaTeX math
delimiters (`$…$` inline, `$$…$$` display) so equations render in a
Markdown previewer. Diagrams: use D2, not PlantUML. For new diagrams
(architecture cartoons, flow/box diagrams), author in D2 with the ELK
layout engine.

### S5 Markdown
- area: docs
- applies to: all
- source: swe-pod:docs/standards.md@e966434, section "Markdown"

### S6 Python
- area: code
- applies to: Python
- source: swe-pod:docs/standards.md@e966434, section "Python"

## Not found
- No linter, formatter, test-runner or contributor file in swe-pod. Its
  test is `tests/standards-test.sh`, run by hand; no runner config names it.
- agent-mesh's scripts are portable bash 3.2 and later, as their own
  headers say, with no config file. swe-pod's Shell standard (POSIX `sh`)
  is not entered for agent-mesh, as it would bind those scripts wrongly;
  no default is suggested until the human names one.
- agent-mesh's unit suite, `tests/unit/run.sh`, is its test runner; it is
  entered in `proj:agent-mesh`'s standards, not here, since verify already
  runs each repo's unit suite.
- S1 and S2 cited agent-mesh's base guidance, which is no level of the
  chain; S5 and S6 replace them from swe-pod's product standards. S3's
  earlier source, the operator's word at the survey, is now swe-pod's own
  Shell standard.
