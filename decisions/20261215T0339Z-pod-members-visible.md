# Pod members run as visible sessions

- by: agallojr 2026-12-15T03:39Z
- words: "when i launch a swe-pod, i am going to want to see the members of
  the pod individually."

## Decision

When the operator launches a SWE Pod from a CodeAgentSwarm session, each pod
member the lead dispatches (spec, plan, build, doc, test, review) runs as its
own visible session (`spawn_session`), one tab per member, so the operator can
watch and talk to each one. Members are not run as headless subagents or as
built-in background agents in the lead's session.

## Consequence for the lead

A visible session's result does not flow back to the lead on its own. The
lead tracks members through the pod's records instead: each member files its
report, review or evidence into the space, and the lead reads the committed
records and the ledger (PROCESS.md, "Reading the ledger"), not the member's
transcript. A member's dispatch line still goes in the ledger before its brief
is sent.

## Not yet done

The `swe-lead` definition still dispatches through the agent tool. Changing it
to open visible sessions is a swe-pod product change, to be made when the
operator asks.
