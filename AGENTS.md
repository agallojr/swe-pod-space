# Agents: start here

This is the Project Space for `proj:swe-pod`. It holds each change's
docs and the blind tests. The code and user docs live in the code repos
`pod.yaml` names.

## Read order

1. `pod.yaml`: the code repos and their merge order. Then `standards.md`:
   the standards the work meets.
2. The process: `PROCESS.md` in the swe-pod checkout installed on this
   node, `MESH.md` beside it when roles run on the mesh, and the doc
   definitions in its `docs/`. This space keeps no copy and pins no
   version.
3. For the change you work on: its spec, then its plan, which holds every
   task and the progress of each. Trust the plan and the git logs over
   memory. Where things stand: the `swe-pod` skill, from the plans.
4. Your task's entry in the plan, and what your role definition says to
   read.

**Exception.** A test agent, which only writes blind tests, reads only the
spec, the design's Interface, the test plan, `standards.md` and its own
task's entry in the plan: no other part of the plan, no review, and no
code-repo diff or implementation body.

## Standing rules

- **No pod unless asked** ("start a pod", "a light pod for ...";
  `PROCESS.md` §2). Any other request is ordinary work, with no docs.
- **Spec first.** Nothing is built or tested for a change whose spec is not
  approved.
- **One branch.** This space has only `main`; work in flight is kept apart
  by folder, `changes/<id>/`. Code work happens only on `change/<id>` in the
  code repos the spec names.
- **Every write goes through the librarian.** `tests/` and
  `changes/archive/` change only at integrate.
- **Shareable profile.** Actors are handles or `<handle>/<role>`, machines
  are environment classes, paths are space-relative or URLs. No hostname,
  agent id, mesh task id, home path or credential name.
- **Code repos hold only code, unit tests and user docs.** Every other doc
  and the blind tests live here.
- **Record ids** are the category, the UTC minute and four hex digits, as
  in `note-20261027T2148Z-3c9e`. `STATUS.md` here is from the older forms
  and is not kept up to date; read the plans.
