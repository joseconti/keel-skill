#!/usr/bin/env python3
"""Behavioral tests for docs/STATUS.md (keel_status.py), on real throwaway repositories."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HELPER = Path(__file__).resolve().parent.parent / "keel" / "scripts" / "keel_status.py"

PROGRESS = """# PROGRESS — Demo

- Docs language: English

## Current position
- Next action: write slice two

## Open items
- Release blockers: {blockers}
- Unverified external steps/assets: {unverified}
"""

SPRINT = """---
schema: keel.sprint/2
sprint: 1
goal: Ship it
status: {sprint}
slices:
  - id: S-001
    title: First slice
    status: {slice}            # not-started | in-progress | done | dropped
    waiting_on: {waiting}
---
"""


class StatusFile(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "repo"
        self.repo.mkdir()
        # Isolated from the developer's own git configuration and hook environment.
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                        GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
                        GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
        self.git("init", "-q", "-b", "develop")
        self.progress()
        self.write("CHANGELOG.md", "# Changelog\n\n## 1.0.0\n\n- **First | version.** Detail.\n")
        self.commit("feat: start", "app.py")
        self.git("tag", "-a", "v1.0.0", "-m", "v1.0.0")

    def git(self, *args, check=True):
        return subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=check,
                              capture_output=True, text=True)

    def write(self, path, text):
        target = self.repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def progress(self, blockers="none", unverified="none"):
        self.write("docs/PROGRESS.md", PROGRESS.format(blockers=blockers, unverified=unverified))

    def sprint(self, sprint="in-progress", slice="in-progress", waiting="null"):
        self.write("docs/sprints/sprint-1.md", SPRINT.format(sprint=sprint, slice=slice, waiting=waiting))

    def commit(self, message, path=None):
        if path:
            with (self.repo / path).open("a", encoding="utf-8") as handle:
                handle.write(message + "\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def run_status(self, *args, stdin=""):
        return subprocess.run([sys.executable, "-B", str(HELPER), *args], cwd=self.repo, env=self.env,
                              input=stdin, capture_output=True, text=True)

    def live(self):
        done = self.run_status("--offline")
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_verdicts(self):
        self.commit("docs: only words", "docs/notes.md")
        self.assertIn("NOTHING TO RELEASE", self.live())
        self.commit("fix: a bug", "app.py")
        out = self.live()
        self.assertIn("YES", out)
        self.assertIn("Proposed: v1.0.1 (patch, 1 change(s))", out)
        self.assertNotIn("only words", out)
        self.commit("feat: a thing", "app.py")
        self.assertIn("v1.1.0 (minor", self.live())
        self.commit("fix!: remove it", "app.py")
        self.assertIn("v2.0.0 (major", self.live())

    def test_unfinished_work_blocks_and_waiting_for_the_release_does_not(self):
        self.sprint()
        self.commit("fix: half", "app.py")
        out = self.live()
        self.assertIn("**NO.**", out)
        self.assertIn("- S-001 First slice (in progress)", out)
        self.sprint(waiting="Ana's answer on issue #30")
        self.assertIn("waiting on: Ana's answer on issue #30", self.live())
        self.sprint(waiting="everything ships, nothing is waived (D-295)")
        self.assertIn("**NO.**", self.live())
        self.sprint(waiting="a real backend, accepted (D-037)")
        self.assertIn("**YES", self.live())
        self.sprint(waiting=">-\n      Ana, who reads\n      the copy")
        self.assertIn("waiting on: Ana, who reads the copy", self.live())
        self.sprint(waiting="release of this version")
        self.assertIn("**YES", self.live())
        self.sprint("done", "done")
        self.assertIn("**YES", self.live())
        self.sprint()
        path = "docs/sprints/sprint-1.md"
        text = (self.repo / path).read_text(encoding="utf-8")
        self.write(path, text.replace("First slice", "Release 1.0.1"))
        self.assertIn("**YES", self.live())
        self.write(path, text.replace("status: in-progress   ", "status: done   ")
                   .replace("\n---\n", "\nchangelog:\n  - id: CP-1\n    reason: split\n---\n"))
        self.assertNotIn("CP-1", self.live())

    def test_recorded_blockers_and_unverified_items(self):
        self.commit("fix: a bug", "app.py")
        self.progress(blockers="store screenshots missing")
        self.assertIn("- store screenshots missing", self.live())
        self.progress(unverified="real payment\n  run; old browser, accepted (D-004)")
        out = self.live()
        self.assertIn("- unverified: real payment run", out)
        self.assertNotIn("old browser", out)

    def test_not_shipped_paths_do_not_count(self):
        self.write(".gitattributes", "/tools/ export-ignore\n/NOTES.md export-ignore\n")
        self.write("tools/sub/x.sh", "x\n")
        self.write("NOTES.md", "x\n")
        self.write("tests/test_x.py", "x\n")
        self.commit("chore: internal")
        self.assertIn("NOTHING TO RELEASE", self.live())

    def test_squash_merged_release_is_the_baseline(self):
        self.commit("feat: shipped in 1.1.0", "app.py")
        self.git("switch", "-q", "--orphan", "main")
        self.git("checkout", "develop", "--", ".")
        self.git("commit", "-q", "-m", "Release 1.1.0")
        self.git("tag", "-a", "v1.1.0", "-m", "v1.1.0")
        self.git("switch", "-q", "develop")
        self.assertIn("NOTHING TO RELEASE: no shippable change since v1.1.0", self.live())
        self.commit("fix: after", "app.py")
        out = self.live()
        self.assertIn("fix: after", out)
        self.assertNotIn("shipped in 1.1.0", out)

    def test_release_table_orders_numerically_and_escapes_pipes(self):
        for version in ("v1.9.0", "v1.10.0", "not-a-version"):
            self.git("tag", "-a", version, "-m", f"notes {version}")
        out = self.live()
        self.assertLess(out.index("| v1.10.0 |"), out.index("| v1.9.0 |"))
        self.assertIn(r"First \| version |", out)
        self.assertIn("(3)", out)
        self.assertNotIn("not-a-version", out)

    def test_commit_is_idempotent_and_touches_only_its_file(self):
        self.commit("fix: a bug", "app.py")
        self.assertEqual(self.run_status("--check").returncode, 1)
        self.write("app.py", "staged, not mine to commit\n")
        self.git("add", "app.py")
        self.assertEqual(self.run_status("--commit", "--offline").returncode, 0)
        names = self.git("show", "--name-only", "--format=", "HEAD").stdout.split()
        self.assertEqual(names, ["docs/STATUS.md"])
        self.assertEqual(self.git("diff", "--cached", "--name-only").stdout.split(), ["app.py"])
        self.assertEqual(self.run_status("--check").returncode, 0)
        head = self.git("rev-parse", "HEAD").stdout
        self.assertEqual(self.run_status("--commit", "--offline").returncode, 0)
        self.assertEqual(self.git("rev-parse", "HEAD").stdout, head)

    def test_every_kind_of_change_makes_it_stale(self):
        changes = {
            "commit": lambda: self.commit("fix: more", "app.py"),
            "sprint": lambda: (self.sprint(), self.commit("docs: plan")),
            "progress": lambda: (self.progress(blockers="x"), self.commit("docs: blocker")),
            "tag": lambda: self.git("tag", "-a", "v1.0.1", "-m", "v1.0.1"),
            "hand edit": lambda: (self.write("docs/STATUS.md", "all fine\n"), self.commit("docs: edit")),
            "deletion": lambda: (self.git("rm", "-q", "docs/STATUS.md"), self.commit("docs: gone")),
        }
        for name, change in changes.items():
            with self.subTest(name):
                self.run_status("--commit", "--offline")
                self.assertEqual(self.run_status("--check").returncode, 0)
                change()
                self.assertEqual(self.run_status("--check").returncode, 1)

    def test_push_gate(self):
        remote = Path(self.tmp.name) / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True, env=self.env)
        self.git("remote", "add", "origin", str(remote))
        hook = self.repo / ".git" / "hooks" / "pre-push"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text(f'#!/bin/sh\nexec "{sys.executable}" -B "{HELPER}" --pre-push\n')
        hook.chmod(0o755)
        self.commit("fix: a bug", "app.py")
        refused = self.git("push", "origin", "develop", check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("--commit", refused.stderr)
        self.git("push", "origin", "v1.0.0")
        self.git("push", "origin", "develop:refs/heads/feature")
        self.run_status("--commit", "--offline")
        self.git("push", "origin", "develop")

    def test_other_branches_never_write_it(self):
        self.git("switch", "-q", "-c", "feature")
        self.assertEqual(self.run_status("--commit", "--offline").returncode, 2)
        self.assertEqual(self.run_status("--check").returncode, 0)
        self.assertIn("NOTE on feature", self.live())

    def test_the_integration_branch_is_found_by_its_real_name_whatever_its_case(self):
        """A branch named `Develop` is the integration branch, and the file is written on it.

        Measured on a real project the day after v7.8.0 shipped: probing `refs/heads/develop` in
        lower case RESOLVES against `Develop` on a case-insensitive filesystem, so the function
        returned the string "develop", which never equals the branch the repository is actually on.
        Every mode then stood down with a SUCCESS code — `--commit` refusing while `--check` and
        `--pre-push` exited 0 — so four of the five barriers reported success and protected nothing.
        On a case-sensitive filesystem the same probe misses and the search falls through to `main`,
        the release branch, which is worse. This test fails for one of those two reasons on either
        kind of filesystem, which is why it is written as "the file exists afterwards".
        """
        # Two steps, because this is the very collision under test: on a case-insensitive
        # filesystem `git branch -m develop Develop` refuses with "a branch named 'Develop'
        # already exists", which is the ref store telling us the two names are one entry.
        self.git("branch", "-m", "develop", "keel-tmp-rename")
        self.git("branch", "-m", "keel-tmp-rename", "Develop")
        self.commit("fix: a bug", "app.py")
        done = self.run_status("--commit", "--offline")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue((self.repo / "docs" / "STATUS.md").is_file(),
                        "docs/STATUS.md was not written on Develop: " + done.stdout + done.stderr)
        self.assertEqual(self.run_status("--check").returncode, 0, "committed file should be current")
        self.commit("feat: more", "app.py")
        self.assertEqual(self.run_status("--check").returncode, 1,
                         "--check must now see the file as stale, not answer N/A")

    def test_the_configured_integration_branch_wins(self):
        """`keel.integrationBranch` is the knob a generated `scripts/keel-close` already reads."""
        self.git("branch", "-m", "develop", "Trunk")  # no case collision here
        self.git("config", "keel.integrationBranch", "Trunk")
        self.commit("fix: a bug", "app.py")
        done = self.run_status("--commit", "--offline")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue((self.repo / "docs" / "STATUS.md").is_file(),
                        "docs/STATUS.md was not written on Trunk: " + done.stdout + done.stderr)

    def test_sprint_files_are_not_only_the_numbered_ones(self):
        """`sprint-R.md`, `sprint-v5.2.md`, `sprint-SEEDS.md` are sprint files too.

        Measured: 0 of 30+ sprint files matched in a real project, so no sprint was read at all —
        "In progress" was always empty and the unfinished-slice blockers were never derived.
        """
        self.write("docs/sprints/sprint-v5.2.md",
                   SPRINT.format(sprint="in-progress", slice="in-progress", waiting="null")
                   .replace("sprint: 1", "sprint: v5.2").replace("S-001", "R-515")
                   .replace("First slice", "Undo in one click"))
        self.commit("fix: half", "app.py")
        out = self.live()
        self.assertIn("**NO.**", out)
        self.assertIn("- R-515 Undo in one click (in progress)", out)

    def test_survey_of_several_repositories(self):
        self.commit("fix: a bug", "app.py")
        plain = Path(self.tmp.name) / "plain"
        subprocess.run(["git", "init", "-q", "-b", "trunk", str(plain)], check=True, env=self.env)
        (Path(self.tmp.name) / "not-a-repo").mkdir()
        done = self.run_status("--all", self.tmp.name, "--offline")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("| repo | YES | v1.0.0 | 1 | v1.0.1 |  |", done.stdout)
        self.assertIn("| plain | ERROR |", done.stdout)
        self.assertNotIn("not-a-repo", done.stdout)

    def test_changelog_ahead_of_the_last_tag(self):
        self.write("CHANGELOG.md", "# Changelog\n\n## 1.0.0\n\n- First.\n\n## 1.1.0\n\n- Second.\n")
        self.commit("feat: a thing", "app.py")
        out = self.live()
        self.assertIn("In the changelog without a tag: v1.1.0", out)
        self.assertNotIn("| v1.1.0 |", out)

    def test_spanish(self):
        text = (self.repo / "docs/PROGRESS.md").read_text(encoding="utf-8")
        self.write("docs/PROGRESS.md", text.replace("- Docs language: English", "- Docs language: English\n- Status language: Spanish"))
        self.assertIn("## ¿Se puede lanzar versión?", self.live())

    def test_repository_without_state_or_releases(self):
        self.git("tag", "-d", "v1.0.0")
        self.assertIn("CANNOT TELL", self.live())
        self.git("rm", "-q", "-r", "docs", "CHANGELOG.md")
        self.commit("chore: strip")
        self.assertIn("First release", self.live())


if __name__ == "__main__":
    unittest.main()
