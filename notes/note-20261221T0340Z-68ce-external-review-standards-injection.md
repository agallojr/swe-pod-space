---
id: note-20261221T0340Z-68ce
title: External review of the slimmed SWE Pod, with a check of each point (standards injection, sizes, roles, docs)
category: notes
provenance: agent
contexts: []
tags: [swe-pod, process-review, external-review, standards, sizing, roles, plan, spike]
related: [note-20261220T0415Z-5b59, note-20261220T0419Z-e5f9]
discovered_by: agallojr/operator
discovered_on: 2026-12-21
retention: until-superseded
---

# External review of the slimmed SWE Pod, checked

An outside reviewer read the SWE Pod after the slimming and reported on
standards injection, sizing, roles and doc purposes. The operator handed
the review over on 2026-12-21; this record holds it in summary, a check of
each point against swe-pod `8e24272` and the mounted Project Spaces, one
finding the review missed, and what was decided. The reviewer read another
node's checkout, so its view may be a little older than the one checked
here.

## The review, in summary

**Overall.** The process is in good shape. The three-place split (process,
roles, docs) is clean; each doc definition has Path, Written by, Read by,
Rules and Form; change state is read from the docs, not set by hand; the
§2 "only when asked" guard keeps the pod out of ordinary work. The weak spot
is standards injection: the mechanism exists but is a one-time snapshot
with no precedence rule, no amendment path and no enforcement.

**Standards injection.** Today the space's `standards.md` is surveyed once
by the lead, entries `S<n>` with area, applies to, source and status;
builders meet the entries for their repo, the reviewer cites them, the test
and doc agents read them. The definition lives inside `docs/code.md`.
Problems, by weight:

1. **Snapshot drift.** Operator guidance is copied verbatim at survey time
   and nothing surveys again; the only trigger is a missing `- surveyed:`
   line. The surveyed spaces each took a different cut of the same
   guidance. Fix: let an entry's `source:` name a shared operator standards
   record by path and sha, and have the lead at the go compare it with the
   current sha and say `standards stale: S<n> source moved` before
   dispatching. One shared record (a `python` standards record in core, say)
   makes one edit reach every space.
2. **No precedence rule.** When a repo's config says 100 characters and the
   guidance says 88, nothing says which wins. One sentence would do: the
   repo's own config, then operator guidance, then the community default, or
   another order.
3. **No enforcement.** `status: found` with a pyproject source makes no one
   run the linter; the reviewer checks standards by eye. Fix: allow
   `- check: <command>` on an entry and have verify run each such check like
   a `Q<n>`, its result under `quality:` in the review.
4. **No amendment path.** After the survey no one is told who adds `S7` or
   how. The old template said "it changes on the human's word"; `code.md`
   dropped that. Add the line and a Progress form such as
   `standard S<n> added: <title>; on <handle>'s word`.
5. **Findability.** Someone asking how to give the pod their coding
   standards must know to open `docs/code.md`. Give standards their own
   definition, `docs/standards.md`, with a row in the doc tables of
   `PROCESS.md` and the README.
6. **Missing or unfilled files.** One space holds the unfilled template,
   which cites a `PROCESS.md` §12 "Standards" section that no longer
   exists. Four spaces have no `standards.md` though their `AGENTS.md` says
   to read it. The survey trigger should say "no file, or no surveyed line".

**Sizing.** Clear: §3's table gives docs, agents, reviews and fix rounds per
size, the human owns the size, the spec author proposes one. Two notes:
light is still heavy for its name (spec, plan, test plan, a review with
many front-matter keys, worktrees, trailers, librarian commits), and the
README's "a light change starts two agents" hides the lead's own work; and
a spike's spec is underspecified, since requirements with scenarios do not
fit work whose aim is to learn.

**Roles.** Clear: each role file has Reads, Steps, Never and Returns, and
builder-reviewer independence is enforced by fresh contexts. To tighten:
the lead is outside the Independence paragraph (by default the human's
session is spec author, planner, lead and ruler of a light change; say so);
one role goes by three names (Writer, `doc`, tech writer; test agent, Test,
`swe-test`; spec author, Spec), so pick one word each; the lead is pinned
to the node holding the space's librarian role, so the heavier Linux node
cannot lead a pod, which the README should say; and `agents/swe-lead.md`
has a tools list as if it were a subagent while the skill has the human's
session act as lead, so say when a lead subagent is spawned.

**Doc purposes.** Clear. Two risks: `plan.md` is one shared mutable file
with a large line grammar, where every member appends its own lines in one
write, so two tab members finishing at once can clobber each other before
the librarian commits (either the lead appends every line from result
files, or each member writes a per-task result file the lead folds in); and
`decisions/`, `notes/` and `lore/` have no definition beyond the access
grant in §11.

**Recommendation.** Items 1 to 5 as one light pod change on swe-pod; the
rest as one-line edits to `PROCESS.md` and the README.

## Check of each point

Checked 2026-12-21T03:40Z against swe-pod `8e24272` and the spaces as
mounted in the bus.

| Point | Verdict | What was read |
|---|---|---|
| Std 1, snapshot drift | confirmed | `docs/code.md` Standards: verbatim copy, re-survey only with no `- surveyed:` line. proj:ch-improvements S4 to S6 are verbatim from guidance; proj:metautil has 8 entries, proj:swe-pod 4, proj:qc4pde 4 (the review missed qc4pde). proj:swe-pod S1 and S2 already cite the product's base best-practices by path and sha; the private overlay can only be copied. |
| Std 2, precedence | confirmed | only `agents/swe-doc.md` has a "docs standard of the space wins" line; nothing for code |
| Std 3, enforcement | confirmed | no `check:` field; verify runs no standard |
| Std 4, amendment | confirmed | proj:bookmark-catalog's old template says "it changes on the human's word"; `code.md` has no such line and the plan has no Progress form for it |
| Std 5, findability | fair | standards are a section of `docs/code.md` |
| Std 6, files | partly wrong | proj:agent-mesh, proj:aiaa-4q26 and proj:fvm-euler have no `standards.md`, but their `AGENTS.md` does not mention it; proj:solverfwq was not checked out. proj:bookmark-catalog holds the unfilled template, citing the old "PROCESS.md §12, Standards" heading; §12 is now "When things go wrong". |
| Light is heavy | true | a design choice |
| Spike spec | confirmed | `PROCESS.md` §3 gives a spike's output (a note, never merged); §5 and `docs/spec.md` still ask a scenario per requirement before a plan |
| Lead and Independence | confirmed | the §3 Independence paragraph names builder, reviewer, spec author and planner, not the lead |
| Three names | confirmed | §6 "Writer" and `swe-doc.md` "the tech writer"; "test agent"; "spec author" |
| Lead on the librarian node | confirmed | `agents/swe-lead.md` and `PROCESS.md` §11 Writers |
| swe-lead tools list | half right | its description already says when it runs as a subagent (spec author a subagent or mesh agent); the skill covers the human's-session case |
| plan.md clobber | real | `docs/plan.md`: a member appends its own lines in one write; on the mesh the lead appends from the result, but tab members share the space checkout |
| Space folders undefined | confirmed | only §11's access grant names `decisions/`, `notes/` and `lore/` |

## A finding the review missed

proj:bookmark-catalog's unfilled template carries the line
`- surveyed: <handle> <YYYY-MM-DDTHH:MMZ>` inside its HTML comment. A check
for "has a surveyed line" that greps the file finds it and treats the
template as surveyed, so the survey trigger never fires there. The trigger
should count a `- surveyed:` line only outside a comment, with a real
handle and UTC.

## Decided

On 2026-12-21 the operator asked for one light pod change on swe-pod for
standards injection: a `docs/standards.md` definition with a precedence
line, an optional `check:` field that verify runs, a source-sha staleness
check at the go, an amendment Progress form, a survey trigger that ignores
a commented or placeholder surveyed line and covers a missing file, and tab
members returning their plan lines for the lead to append instead of
writing `plan.md` themselves. The one-line edits (one role word each, the
lead in the Independence paragraph, a spike's spec, the lead on the
librarian node, definitions for `decisions/`, `notes/` and `lore/`) stay
outside that change, as hand edits.
