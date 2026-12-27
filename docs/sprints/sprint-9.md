---
schema: keel.sprint/2
sprint: 9
goal: One generated status file that is always current
status: in-progress
slices:
  - id: S-014
    title: docs/STATUS.md, scripts/keel-status with --all, and the barriers that keep it current
    status: done
    original_hours: 1
    residual_hours: 0
    change_kind: added
    parent_slice: null
    owns: [release-status]
    estimate_changes: []
    actual_hours: 0.2
    actual_source: estimated
    depends_on: []
    waiting_on: null
    criteria: []
    execution:
      write_paths: [keel/, tests/, docs/, README.md, INSTALL.md, .github/, .githooks/, .gitattributes]
      contracts:
        reads: [keel-project-workflow]
        writes: [release-status]
      exclusive_resources: []
      parallel: serial
      serial_reason: one contract change across the state reference, the phases and the linter
  - id: S-015
    title: Release v7.8.0
    status: in-progress
    original_hours: 0.5
    residual_hours: 0.25
    change_kind: added
    parent_slice: null
    owns: [release-v7.8.0]
    estimate_changes: []
    actual_hours: null
    actual_source: estimated
    depends_on: [S-014]
    waiting_on: release order from the user (merge to main, tag, publication)
    criteria: []
    execution:
      write_paths: [keel/, docs/, README.md]
      contracts:
        reads: [release-status]
        writes: []
      exclusive_resources: [release-metadata]
      parallel: serial
      serial_reason: release metadata has one writer
---

# Sprint 9 — release status

- Origin: the user's request of 2026-12-27 (D-047).
- Tried read-only on the user's real repositories: the survey exposed format problems the fixtures did
  not have, now covered by `tests/test_status_file.py`.
- Actual hours are estimated: the session clock was not run, and the slice was recorded at its end.
- v7.8.0 prepared on the user's order (D-048); publication is S-015.
