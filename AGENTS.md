# Agents: start here

This is the Project Space for `proj:swe-pod`. It holds the specs, plans,
records and project-level tests. Code and other deliverables live in the code
repos `pod.yaml` names. The process is `PROCESS.md` in the installed swe-pod
checkout; this space keeps no copy of it and pins no version.

Read in this order:

1. `STATUS.md`: where each change stands.
2. `pod.yaml`: the code repos and their merge order.
3. For the change you work on: `changes/<id>/spec.md`, then `plan.md`, then
   `ledger.md`.
4. Your task's brief, if you have one: `changes/<id>/tasks/T<n>-brief.md`.

**Exception.** A test-writing agent reads only its brief and `spec.md`.
While it writes project-level tests it skips the read order above: no
`STATUS.md`, `plan.md` or `ledger.md`, no other brief, report or review, and
no code-repo diff or implementation body.

Standing rules:

- No pod unless asked. The pod runs only when the operator asks for one
  ("start a pod", "a light pod for ..."; PROCESS.md §2). Any other request
  is ordinary work, done directly with no spec or records.
- Specs first. Nothing is planned, built or tested for a change whose spec has
  no `approved:` line.
- This space has one branch, `main`. Code work happens only on `change/<id>`
  in the code repos the change's spec names.
- Every write to this space goes through its librarian.
- Records here are shareable: no hostnames, agent ids, mesh task ids,
  home-directory paths, credential names, or citations of private records.
- New record ids are collision-free: the category, the UTC minute and four hex
  digits, as in `note-20261027T2148Z-3c9e`. Inside a change the UTC comes
  last: `T<n>-report-<UTC>.md`, `T<n>-review-<UTC>.md`, `ev-<UTC>.md`, the
  minute the file is written, or the next free minute.
