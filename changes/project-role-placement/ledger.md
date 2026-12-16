# Ledger: project-role-placement

```
2026-12-16T21:58Z spec approved by agallojr
2026-12-16T21:58Z Ruling: base agent-mesh 13d5d5e, not edba396 as the spec's Base says; 13d5d5e is edba396
                  plus the ref queue and identity template work the spec's Open calls asked to land
                  before the build, and pod.yaml pins it on the operator's word; cost if wrong: the
                  branch carries one landed commit the spec did not name, which R6 edits around
2026-12-16T22:12Z filed changes/project-role-placement/spec.md, changes/project-role-placement/ledger.md,
                  changes/project-role-placement/plan.md
2026-12-16T22:12Z go by agallojr; branches change/project-role-placement: agent-mesh 13d5d5e, swe-pod 82a59fe
2026-12-16T22:12Z Ruling: new and changed mesh scripts are bash 3.2, as every script beside them is, and
                  check.sh stays POSIX sh; S3's portability to BSD and GNU tools binds both; why: the
                  plan's interface contract says bash 3.2 where S3 says POSIX sh; cost if wrong: a
                  rewording at review
2026-12-16T22:12Z dispatch T1 -> build (local, macos-laptop), base agent-mesh 13d5d5e, swe-pod 82a59fe
```
