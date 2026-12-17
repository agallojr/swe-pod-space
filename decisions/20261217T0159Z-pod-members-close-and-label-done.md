# Pod members close when done and carry their change's project: made

- by: agallojr 2026-12-17T01:59Z
- words: "things you can do you should do, e.g. 'so I'd change it after that
  change merges' - yes. that includes pushes, merges." and "projects will
  come and go. we need a way to mark them when they start being worked on -
  no need for fixed palettes right now, just per-project distinction, vs.
  tabs which are not in a project vs remote tab like the [node's] one."
- follows: decisions/20261217T0018Z-pod-members-close-and-label.md

## Done

The "Not yet done" item of the earlier decision is made, after
project-role-placement was integrated, as a direct edit
`pod-members-close-and-label`, on the operator's word outside the pod, with
no spec, in the swe-pod product as `swe-pod-process@10` (swe-pod f3208ee):

- `agents/swe-lead.md`, "Visible sessions": a new step 2 makes one CAS
  project per change, `pod: <id>`, at its first local spawn, with the icon
  `lucide:git-branch` and a colour whose hue is at least 30 degrees from
  every project the app has, so no palette is fixed; every member opens in
  it and keeps its `<id> T<n> <role>` title; a new step 5 closes a member's
  session once its record is checked and filed, or sent back, and leaves
  open one the human is talking to. The "Never" line on closing a session
  now forbids closing one before its record is filed.
- `PROCESS.md` section 11, the space template's `pod.yaml`, `README.md`
  and a `SPEC.md` change note say the same.

Tabs outside a pod change stay in the app's home project. A session opened
to work on a remote node goes in a `remote: <node>` project, a rule of the
operator's guidance, not of the pod.

This space's `pod.yaml` now pins `swe-pod-process@10`, swe-pod f3208ee and
agent-mesh 8408c8e, on the same word.
