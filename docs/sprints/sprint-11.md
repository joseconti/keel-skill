---
schema: keel.sprint/2
sprint: 11
goal: >-
  The stop hook and the launcher answer "is there work left" from the same place.
status: done
slices:
  - id: S-017
    title: "The stop hook counts the plan's queue, as scripts/keel-continue does"
    status: done
    original_hours: 0.5
    residual_hours: 0
    change_kind: added
    parent_slice: null
    owns: [stop-hook-queue]
    estimate_changes: []
    actual_hours: 0.1
    actual_source: estimated
    depends_on: []
    waiting_on: null
    criteria: >-
      Measured in SupportAI on 2027-01-02: the launcher rested ("nothing workable") and the hook
      blocked the same session with "the queue is not empty", over questions for the user. Red first
      on that project's hook, in a throwaway clone: a plan with nothing workable was blocked. Green:
      workable 0 allows and says what the plan waits on, workable 1 blocks and names the slice, no
      plan counts Open items as before.
    execution:
      write_paths: [keel/references/project-state.md, tests/, docs/]
      contracts:
        reads: []
        writes: []
      exclusive_resources: []
      parallel: serial
      serial_reason: one contract
---

# Sprint 11 — one queue for the hook and the launcher

- Origin: SupportAI (its D-269, S-218), ordered by the user on 2027-01-02.
