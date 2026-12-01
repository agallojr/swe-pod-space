# Standards: proj:swe-pod

- surveyed: agallojr 2026-12-01T18:35Z

### S1 Writing
- area: docs
- applies to: all
- source: agent-mesh:guidance/best-practices.base.md@529f3f0, section "Writing & communication"
- status: found

### S2 Python
- area: code
- applies to: Python
- source: agent-mesh:guidance/best-practices.base.md@529f3f0, section "Python & code"
- status: found

### S3 Shell scripts
- area: code
- applies to: the repos' shell scripts
- source: verbatim, from the operator's word at the survey
- status: default, confirmed by agallojr
Portable POSIX `sh` that runs unchanged with BSD and GNU tools. ShellCheck
was suggested with it and is not confirmed.

### S4 Markdown docs and diagrams
- area: docs
- applies to: all
- source: verbatim, from the operator's guidance
- status: found
Notes are Markdown, not HTML. Standardize research notes and documents on
Markdown (`.md`) so they diff cleanly and render anywhere. Diagrams: use D2,
not PlantUML. For new diagrams (architecture cartoons, flow/box diagrams),
author in D2 with the ELK layout engine.

## Not found
- No linter, formatter or test-runner configuration in swe-pod or
  agent-mesh, and no contributor or style file in either beyond S1 and S2.
- No Markdown style or lint configuration; S1 and S4 cover the docs.
