---
schema: keel.sprint/2
sprint: 10
goal: >-
  Make the v7.8.0 status file work on the repositories it was shipped for: an integration branch
  whose name is not all lower case, and sprint files whose names are not numbers.
status: done
slices:
  - id: S-016
    title: "The status file reads the real branch name and every sprint file"
    status: done
    original_hours: 1
    residual_hours: 0
    change_kind: added
    parent_slice: null
    owns: [status-file-branch-and-sprints]
    estimate_changes: []
    actual_hours: 0.6
    actual_source: estimated
    depends_on: []
    waiting_on: null
    criteria: >-
      Found by using v7.8.0 on a real project (MCP Content Manager, 2026-12-31) and reported there as
      D-446/D-447/L-156. TWO defects, both measured in that repository, both in
      `keel/scripts/keel_status.py`:
      (1) `integration_branch()` probes `refs/heads/develop` in LOWER CASE. On a case-insensitive
      filesystem that probe resolves against a branch named `Develop`, so the function returns the
      string `"develop"`, which never equals `current_branch()`'s `"Develop"` — and every mode then
      stands down with a SUCCESS code: `--commit` refuses with `ERROR docs/STATUS.md is written on
      develop only`, `--check` answers `N/A` and exits 0, `--pre-push` exits 0 without looking. Four
      of the five barriers the version advertises report success and protect nothing, which is the
      worst direction a defect can fail in. And on a case-SENSITIVE filesystem the same probe simply
      misses and the function falls through to `main` — the release branch — which would be worse
      still. Fix: enumerate the real branch names once with `for-each-ref` and match the candidates
      against them case-insensitively, returning THE REAL NAME; and honour
      `git config keel.integrationBranch` first, which `scripts/keel-close` in a generated project
      already reads, so the knob exists and only this script ignored it.
      (2) Sprint files are matched with `^docs/sprints/sprint-(\d+)\.md$` — numbers only. A project
      naming them `sprint-R.md`, `sprint-v5.2.md`, `sprint-SEEDS.md` has ZERO matches, so no sprint
      is read at all: "In progress" is always empty and the unfinished-slice blockers are never
      derived, leaving the verdict resting on the `Release blockers:` line alone. Measured: 0 of 30+
      sprint files matched in that project. Fix: match any label, and sort numbered sprints first,
      then the rest by name.
      A third defect was reported there and is NOT real: the paths are safe, because this script's
      own `git()` wrapper sets `core.quotepath=off`. Retracted at source in that project's D-448 and
      recorded here so nobody goes looking for it.
      **Bug fix, so the reproduction tests come FIRST and are observed failing**, one per defect,
      both portable across case-sensitive and case-insensitive filesystems. No version bump and no
      changelog entry: the user ordered the FIX, and the release is a separate order (version policy).
      **DONE. Three reds observed first, each naming the real absence and not a broken import:**
      `ERROR docs/STATUS.md is written on develop only` on a branch called `Develop`;
      `ERROR no develop, main or master branch here` with `keel.integrationBranch` set and honoured by
      nobody; and `**NO.**` absent from a verdict that said `YES, no known blockers` while an
      in-progress slice sat in `sprint-v5.2.md`. Green after: **17 of 17** in
      `tests/test_status_file.py`, **85 of 85** across the whole `tests/` tree, and
      `tests/lint-release.py` "All checks passed. Releasable."
      **A fourth red was the harness and is recorded because it is evidence for the defect itself:**
      `git branch -m develop Develop` exits 128 with "a branch named 'Develop' already exists" — the
      ref store saying out loud that the two names are ONE entry on this filesystem, which is exactly
      what the probe was tripping over. The test renames in two steps and says so.
      **NOT a version bump and NOT a changelog entry** (version policy): the user ordered the fix.
      Publishing v7.8.1 is his separate order, and until it is published the project that reported
      this keeps the v7.8.0 copy with the defect recorded and the status file blocked.
      **Not verified:** mutation testing of each half separately (the individual reds were observed,
      which is the evidence the rule asks for, but no mutant was run against the green); behaviour on
      a case-SENSITIVE filesystem, where the reasoning says the old code fell through to `main` —
      argued from the source, not run; and `--all <dir>` over a repository whose branch is `Develop`.
    execution:
      write_paths: [keel/scripts/keel_status.py, tests/test_status_file.py, docs/]
      contracts:
        reads: [release-status]
        writes: []
      exclusive_resources: []
      parallel: serial
      serial_reason: one file, one behaviour
---

# Sprint 10 — the status file on real repositories

- Origin: using v7.8.0 on the user's own MCP Content Manager repository the day after it shipped.
  Reported there as D-446, D-447 and L-156; the user ordered the upstream fix on 2026-12-31.
- Both defects are invisible on this repository, which is why the fixtures never caught them: the
  integration branch here is `develop` in lower case and the sprint files are numbered.
