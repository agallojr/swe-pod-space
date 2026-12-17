# Pod member sessions close when done and carry their change's label

- by: agallojr 2026-12-16
- words: "if the agent finishes the task and is truly done then the tab /
  session should close. i'm having to manually interrogate and close
  sessions." and "when we do launch CAS tabs, lets use the project info to
  somehow label them graphically - its hard to tell what agents belong to
  which project or to the base local session."
- follows: decisions/20261215T0356Z-pod-members-cas-optional.md

## Decision

In the CodeAgentSwarm app (CAS), the lead closes a member's session once
the member's record is at its path, checked and filed through the
librarian. A member whose record fails its check is closed too, and its
send-back opens a new session, as before. A session the human is talking
to is left open until the human is done with it.

Each member session opens in a CAS project made for its change, one per
change, with its own colour and icon, so its tab shows which change it
serves; the lead's own session stays in its home project. Its title is
`<id> T<n> <role>` and the member keeps that title.

## Consequence for the lead

The lead's "Never ... close it, unless the human asks" now has this ask
behind it for pod members. Closing a session stops it and keeps its
conversation and files.

## Not yet done

`agents/swe-lead.md` ("Visible sessions" and "Never") and `PROCESS.md` §11
in the swe-pod product still say the lead never closes a member's session
and name no per-change project. Changing them is a swe-pod product change,
for the operator's word, after project-role-placement, which edits the same
files, is integrated.
