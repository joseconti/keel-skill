# Keel v7.8.0

Ordered by the user on 2026-12-27 (D-048), on `develop`, based on v7.7.0. Minor release (D-047).

## Release notes

`docs/STATUS.md` answers on one page which version a project is on, what is in progress, what is done
and not released, and whether a release can start. A script generates it, and a push that would leave it
stale is refused. `keel_status.py --all <dir>` reports every repository in a folder. Accepted recipe
drift no longer blocks the close-out. Existing projects apply `MANIFEST.md` Table 3, v7.8.0.

## Verification

- `python3 tests/lint-release.py`: All checks passed. Releasable. New check 22.
- `python3 -B -m unittest discover -s tests -p 'test_*.py'`: Ran 82 tests in 30.359s, OK; scope: full.
- The `pre-push` hook refused a real push to `develop` with `docs/STATUS.md` missing, and let it through
  after `--commit` (2026-12-27).
- `keel_status.py` answers YES for this repository, with the three acceptances of D-048.

## Evidence boundaries

The script and the `pre-push` hook ran here and on the user's repositories (read-only). The changes to
`keel-close`, `keel-verify` and the stop hook are contracts that each project generates; no project has
regenerated them yet. Windows was not tried.

## Publication

Not published: it waits for the user's order.
