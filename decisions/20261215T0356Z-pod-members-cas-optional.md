# Visible pod members only where the app is present

- by: agallojr 2026-12-15T03:56Z
- words: "in the product, we have to account for there being no CAS app -
  only use it if its there."
- follows: decisions/20261215T0339Z-pod-members-visible.md

## Decision

The lead runs pod members as visible sessions only when it runs inside the
CodeAgentSwarm app (CAS). It checks once per session with the app's
`check_active` tool: `active: true` is CAS, and a false result, a missing
tool or any error is no CAS. Without CAS, members run as subagents of the
lead's session, as before, and mesh dispatch is the same either way.

## Done

The "Not yet done" item of the earlier decision is made, as a direct edit
`pod-members-visible`, on the operator's word outside the pod, with no
spec, in the swe-pod product as `swe-pod-process@8`:

- `agents/swe-lead.md`, "Visible sessions": detection, one `spawn_session`
  per local task, shard and fix round after its dispatch line, done learned
  from the member's record at its path, never from its transcript.
- A local spec author in CAS works with the human first-hand, with no
  relay; the lead records approval only once the spec shows it and the
  human has said so to the lead.
- A send-back or fix round opens a new session of the same role.
- Every fence holds in both modes: the access grant, the git gate, the
  solver-run fence, the budget policy and the blind rule.

## Not yet done

This space still pins `swe-pod-process@6` in `pod.yaml`. Moving it to 8 is
for the operator's word.
