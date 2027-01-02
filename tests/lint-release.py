#!/usr/bin/env python3
"""Keel release linter.

Mechanically verifies everything the release hygiene rules promise, so version
drift and packaging regressions are caught BEFORE a tag instead of in the field.

Run from anywhere: paths resolve relative to this file. Exit code 0 = clean,
1 = at least one failure. CI runs this on every tag; run it locally before
proposing any release.

Checks:
  1. Version sync: SKILL.md frontmatter == SKILL.md heading == last CHANGELOG
     entry == MANIFEST.md header == README.md version line.
  2. NOTICE carries no version line of its own (by design since v2.0.0).
  3. Frontmatter description fits the 1024-character installer limit.
  4. CHANGELOG versions are strictly ascending (oldest -> newest).
  5. Reference parity: every keel/references/**/*.md is mentioned in SKILL.md,
     and every references/*.md mentioned in SKILL.md exists on disk.
  6. MANIFEST Table 2 parity: its rows match the keel/ tree exactly.
  7. Canonical lock-block stamp in references/project-state.md equals the
     current version.
  8. No stray literal version strings in SKILL.md outside the two governed
     spots (frontmatter and heading).
  9. Every MANIFEST Table 1 row required AT A PHASE is named by that phase's own
     reference — the shape v5.3.1 and v5.4.0 both had to fix: a requirement
     recorded in the index with no phase reference telling anyone to create it.
10. Packaged executable helpers are executable, no Python bytecode is present,
     and repository-only implementation plans are excluded from release archives.
11. Static-analysis evidence distinguishes a blocked tool launch from an analysed
    target, and the release gate preserves that distinction.
12. The inbound-tunnel contract and the live-drive rule are present, and the
    phase references that must apply them say so.
13. The Claude Code agent teams flag is always written to
    .claude/settings.local.json, independently of the automatic-mode answer.
14. Parallel development defaults to the maximum sustainable worker count,
    never a small fixed number.
15. The post-update reconciliation is mandatory and carries the two standing
    checks (agent teams flag, full-capacity parallel development), and the
    lock never merely offers it. Standing checks 3 and 4 are checked by 12b and 19.
16. The session clock measures overlapping slices (see the check itself).
17. Parallel workers never run test suites; one full run per batch.
18. An idle queue RESTS: the launcher reads plan.json's workable count and
    keeps an idle-link breaker, so chaining never loops on empty sessions.
19. Every project that uses a machine keeps docs/machines/ (recipe, files, scripts), current
    and checked, and the reconciliation writes it where it is missing.
22. docs/STATUS.md is generated, and every barrier that keeps it current is
    named where it is installed.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEEL = ROOT / "keel"

failures = []
def ok(msg):
    print(f"OK    {msg}")
def fail(msg):
    failures.append(msg)
    print(f"FAIL  {msg}")

def semver_key(v):
    return tuple(int(p) for p in v.split("."))

# ---- Load files -----------------------------------------------------------
skill = (KEEL / "SKILL.md").read_text(encoding="utf-8")
manifest = (KEEL / "MANIFEST.md").read_text(encoding="utf-8")
changelog = (KEEL / "CHANGELOG.md").read_text(encoding="utf-8")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
notice = (KEEL / "NOTICE").read_text(encoding="utf-8")
project_state = (KEEL / "references" / "project-state.md").read_text(encoding="utf-8")

# ---- 1. Version sync ------------------------------------------------------
m = re.search(r"^\s+version:\s*([0-9]+\.[0-9]+\.[0-9]+)\s*$", skill, re.M)
if not m:
    fail("SKILL.md frontmatter: metadata.version not found")
    sys.exit(1)
version = m.group(1)
ok(f"frontmatter version: {version}")

def expect(name, pattern, text, expected):
    mm = re.search(pattern, text, re.M)
    if not mm:
        fail(f"{name}: pattern not found ({pattern})")
    elif mm.group(1) != expected:
        fail(f"{name}: says {mm.group(1)}, frontmatter says {expected}")
    else:
        ok(f"{name}: {mm.group(1)}")

expect("SKILL.md heading", r"^\*\*Keel v([0-9]+\.[0-9]+\.[0-9]+)\*\*", skill, version)
expect("MANIFEST.md header", r"^# Keel Manifest — v([0-9]+\.[0-9]+\.[0-9]+)", manifest, version)
expect("README.md version line", r"^- \*\*Version:\*\* ([0-9]+\.[0-9]+\.[0-9]+)", readme, version)

# ---- 2. NOTICE has no version line ---------------------------------------
if re.search(r"^Version [0-9]", notice, re.M):
    fail("NOTICE: carries a version line (it must not — the frontmatter is the source of truth)")
else:
    ok("NOTICE: no version line (as designed)")

# ---- 3. Description length ------------------------------------------------
m = re.search(r"^description: (.+)$", skill, re.M)
if not m:
    fail("SKILL.md frontmatter: description not found")
else:
    n = len(m.group(1))
    if n > 1024:
        fail(f"description: {n} characters (limit 1024 enforced by skill installers)")
    else:
        ok(f"description: {n} characters (limit 1024)")

# ---- 4. CHANGELOG order + last entry --------------------------------------
versions = re.findall(r"^## ([0-9]+\.[0-9]+\.[0-9]+)\s*$", changelog, re.M)
if not versions:
    fail("CHANGELOG.md: no version headings found")
else:
    keys = [semver_key(v) for v in versions]
    if keys != sorted(keys):
        fail(f"CHANGELOG.md: versions not in ascending order: {versions}")
    else:
        ok(f"CHANGELOG.md: {len(versions)} entries, ascending")
    if versions[-1] != version:
        fail(f"CHANGELOG.md: last entry is {versions[-1]}, frontmatter says {version}")
    else:
        ok(f"CHANGELOG.md: last entry matches {version}")

# ---- 5. Reference parity ---------------------------------------------------
disk_refs = {
    str(p.relative_to(KEEL)).replace("\\", "/")
    for p in (KEEL / "references").rglob("*.md")
}
mentioned = set(re.findall(r"references/[A-Za-z0-9/_-]+\.md", skill))
missing_on_disk = sorted(mentioned - disk_refs)
missing_in_skill = sorted(disk_refs - mentioned)
if missing_on_disk:
    fail(f"SKILL.md mentions references that do not exist: {missing_on_disk}")
else:
    ok("every reference mentioned in SKILL.md exists on disk")
if missing_in_skill:
    fail(f"references on disk never mentioned in SKILL.md (orphans): {missing_in_skill}")
else:
    ok(f"every reference on disk is mentioned in SKILL.md ({len(disk_refs)} files)")

# ---- 6. MANIFEST Table 2 parity -------------------------------------------
table2 = re.findall(r"^\| `([^`]+)` \| v([0-9]+\.[0-9]+\.[0-9]+) \|", manifest, re.M)
table2_paths = {p for p, _ in table2}
tree = {
    str(p.relative_to(KEEL)).replace("\\", "/")
    for p in KEEL.rglob("*")
    if p.is_file() and not p.name.startswith(".")
}
not_in_tree = sorted(table2_paths - tree)
not_in_table = sorted(tree - table2_paths)
if not_in_tree:
    fail(f"MANIFEST Table 2 lists files missing from keel/: {not_in_tree}")
else:
    ok("every MANIFEST Table 2 row exists in the tree")
if not_in_table:
    fail(f"files in keel/ missing from MANIFEST Table 2: {not_in_table}")
else:
    ok(f"every keel/ file has its MANIFEST Table 2 row ({len(tree)} files)")
stale = [f"{p} -> v{v}" for p, v in table2 if semver_key(v) > semver_key(version)]
if stale:
    fail(f"MANIFEST Table 2 rows newer than the release itself: {stale}")

# ---- 7. Canonical lock stamp ----------------------------------------------
m = re.search(r"KEEL:BEGIN — v([0-9]+\.[0-9]+\.[0-9]+) do not remove", project_state)
if not m:
    fail("project-state.md: canonical KEEL:BEGIN stamp not found")
elif m.group(1) != version:
    fail(f"project-state.md canonical lock stamp is v{m.group(1)}, release is v{version} — restamp it")
else:
    ok(f"canonical lock stamp: v{version}")

# ---- 8. No stray version literals in SKILL.md ------------------------------
stray = []
for i, line in enumerate(skill.splitlines(), 1):
    if re.match(r"^\s+version:", line) or line.startswith("**Keel v"):
        continue
    for hit in re.findall(r"\bv?[0-9]+\.[0-9]+\.[0-9]+\b", line):
        stray.append(f"line {i}: {hit}")
if stray:
    fail(f"SKILL.md carries version-shaped literals outside the governed spots: {stray}")
else:
    ok("SKILL.md: no stray version literals")

# ---- 9. Every phase-required Table 1 row is created by that phase's reference --
# The manifest's authority rule says the phase references are the contract. A row
# no phase reference names is therefore never created on a new project — only the
# reconciliation produces it, which is the inversion v5.3.1 had to fix, and which
# recurred in v5.4.0 before release. Prose did not stop it twice; this does.
t1 = manifest.split("## Table 1")[1].split("## Table 2")[0]
ref_text = {p.name: p.read_text(encoding="utf-8") for p in (KEEL / "references").rglob("*.md")}

# Rows the phase reference creates THROUGH a named delegated reference. One line
# per exemption, with its reason, so adding one is a visible act in this file.
# Deliberately a list and not a generic two-hop rule: the two-hop version lets the
# v5.3.0 defect through, because phase-5-development.md already cited
# project-state.md for unrelated reasons.
DELEGATED = {
    (".claude/rules/", "2"):           "phase-2 §4a materializes them from assistant-config.md",
    (".claude/agents/", "2"):          "phase-2 §4a materializes them from assistant-config.md",
    (".github/workflows/ci.yml", "5"): "phase-5 scaffold materializes it from assistant-config.md",
}

t1_checked = t1_out_of_scope = 0
for row in [r for r in t1.splitlines() if r.startswith("|") and not r.startswith("|---")][1:]:
    # Escaped pipes inside a cell (`VERDICT: CONTINUE\|STOP`) must not split it.
    cells = [c.replace("\0", "\\|").strip()
             for c in row.replace("\\|", "\0").strip().strip("|").split("|")]
    if len(cells) < 4:
        continue
    m = re.search(r"Phase (\d)", cells[2])          # the "Required from" column
    if not m:
        # KNOWN GAP, stated rather than silently unhandled: rows whose "Required
        # from" is an EVENT ("First forge contact", "Adoption step 5", "When
        # archiving starts") have no owning phase reference to check against.
        # Closing it means deciding which reference owns an event, which is not
        # mechanical today. Such a row can still ship with no creator named.
        t1_out_of_scope += 1
        continue
    phase = m.group(1)
    owners = [n for n in ref_text if n.startswith(f"phase-{phase}-")]
    if not owners:
        continue
    tokens = [re.sub(r"<[^>]+>.*$", "", t) for t in re.findall(r"`([^`]+)`", cells[0])]
    # A basename counts only when it is a FILEname. A bare directory name is an
    # ordinary English word: "slices" matched Phase 5's vertical slices and let
    # docs/.keel/slices/ pass on prose that had nothing to do with the row.
    tokens += [b for b in (t.rstrip("/").split("/")[-1] for t in tokens) if "." in b]
    tokens = [t for t in tokens if len(t) > 3]
    if not tokens or (tokens[0], phase) in DELEGATED:
        continue
    t1_checked += 1
    if not any(t in ref_text[n] for n in owners for t in tokens):
        elsewhere = sorted(n for n in ref_text if any(t in ref_text[n] for t in tokens))
        where = f"named only in {', '.join(elsewhere)}" if elsewhere else "named by NO reference"
        fail(f"MANIFEST Table 1: {tokens[0]} (Phase {phase}) — {where}; "
             f"no phase-{phase} reference says who creates it")
if not any(f.startswith("MANIFEST Table 1:") for f in failures):
    ok(f"every phase-required Table 1 row is named by its phase reference "
       f"({t1_checked} checked, {len(DELEGATED)} delegated, {t1_out_of_scope} event-based rows out of scope)")

# ---- Markdown tables: no unescaped pipe inside a cell -----------------------
# A literal "|" in a cell splits the row into an extra column. It renders as a
# mangled table and, worse, it is invisible in the source: this exact bug
# ("Issue capture: on|off" in a Table 3 row) shipped in the vendored MANIFEST.md
# and survived several releases, because nothing looked. A row's pipe count is a
# mechanical fact, so it gets a mechanical check.
table_rows_checked = 0
for md in sorted(ROOT.rglob("*.md")):
    if any(part in {".git", "node_modules"} for part in md.parts):
        continue
    lines = md.read_text(encoding="utf-8").split("\n")
    rel = md.relative_to(ROOT)
    i, fenced = 0, False
    while i < len(lines):
        if lines[i].lstrip().startswith("```"):
            fenced = not fenced
        if not fenced and lines[i].startswith("|"):
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            block = lines[i:j]
            counts = [len(re.findall(r"(?<!\\)\|", b)) for b in block]
            expected = max(set(counts), key=counts.count)
            table_rows_checked += len(block)
            for k, (row, c) in enumerate(zip(block, counts)):
                if c != expected:
                    fail(f"{rel}:{i + k + 1}: markdown table row has {c} unescaped "
                         f"pipes, the table uses {expected} — escape the literal "
                         f"one as \\| ({row[:70]}...)")
            i = j
        else:
            i += 1
if not any("markdown table row" in f for f in failures):
    ok(f"markdown tables: no unescaped pipe inside a cell ({table_rows_checked} rows)")

# ---- 10. Script and archive packaging hygiene ------------------------------
parallel_helper = KEEL / "scripts" / "keel_parallel.py"
if not parallel_helper.is_file():
    fail("parallel helper is missing from the packaged skill")
elif not parallel_helper.stat().st_mode & 0o111:
    fail("keel/scripts/keel_parallel.py is not executable")
else:
    ok("parallel helper is present and executable")

bytecode = sorted(
    str(p.relative_to(ROOT)) for p in KEEL.rglob("*")
    if p.name == "__pycache__" or p.suffix in {".pyc", ".pyo"}
)
if bytecode:
    fail(f"Python bytecode/cache present in packaged skill: {bytecode}")
else:
    ok("packaged skill contains no Python bytecode/cache")

attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8")
plan_rule = "/docs/parallel-development-action-plan.md export-ignore"
if plan_rule not in attributes:
    fail("repository-only parallel implementation plan is not export-ignored")
else:
    ok("parallel implementation plan is excluded from release archives")

# ---- 11. Static-analysis evidence contract --------------------------------
test_automation = (KEEL / "references" / "test-automation.md").read_text(encoding="utf-8")
phase7 = (KEEL / "references" / "phase-7-release.md").read_text(encoding="utf-8")
required_static_contract = (
    "**PASS**",
    "**FINDINGS**",
    "**BLOCKED — ENVIRONMENT**",
    "canonical invocation into PASS",
)
missing_static_contract = [phrase for phrase in required_static_contract if phrase not in test_automation]
if missing_static_contract:
    fail("static-analysis evidence contract is incomplete in test-automation.md: "
         f"missing {missing_static_contract}")
elif "Classify every static check before accepting it." not in phase7:
    fail("Phase 7 release gate does not require static-check classification")
else:
    ok("static-analysis evidence contract and release gate are present")

# ---- 12. Inbound tunnel and live drive -------------------------------------
inbound_path = KEEL / "references" / "inbound-tunnel.md"
inbound = inbound_path.read_text(encoding="utf-8") if inbound_path.is_file() else ""
phase2 = ref_text.get("phase-2-functional-spec.md", "")
phase5 = ref_text.get("phase-5-development.md", "")
tunnel_problems = [
    what for what, present in (
        ("inbound-tunnel.md: the three script modes", all(s in inbound for s in ("`scripts/playground-tunnel`", "--url <https-url>", "--restore"))),
        ("inbound-tunnel.md: restore on every exit path", "Restore on every exit path." in inbound),
        ("inbound-tunnel.md: the negative control", "The negative control" in inbound),
        ("inbound-tunnel.md: only the synthetic playground is tunnelled", "Only the synthetic playground is ever tunnelled." in inbound),
        ("phase-2: the Inbound calls inventory", "Inbound calls (per references/inbound-tunnel.md" in phase2),
        ("phase-5: the scaffold generates scripts/playground-tunnel", "scripts/playground-tunnel" in phase5),
        ("test-automation.md: the live-drive section", "## The live drive" in test_automation and "Nothing mocked." in test_automation),
        ("phase-5: the per-slice live drive", "Live drive, beside the tests." in phase5),
    ) if not present
]
if tunnel_problems:
    fail(f"inbound-tunnel / live-drive contract is incomplete: {tunnel_problems}")
else:
    ok("inbound-tunnel contract and live-drive rule are present")

# ---- 12b. Parallels host and dead traces ------------------------------------
host = ref_text.get("parallels-development.md", "")
host_problems = [
    what for what, present in (
        ("SKILL.md: the dead-traces rule", "Leave no dead traces (UNBREAKABLE)" in skill),
        ("parallels-development.md: Docker stays the path without Parallels", "Docker stays a complete, supported path" in host),
        ("parallels-development.md: default sharing closed", "--shared-cloud off" in host),
        ("parallels-development.md: never a global prune", "Never `docker system prune`" in host),
        ("parallels-development.md: connected sites", "## Sites that talk to each other" in host),
        ("parallel-development.md: reap-worktrees documented", "reap-worktrees" in ref_text.get("parallel-development.md", "")),
        ("parallel-development.md: integration retires the worktree", "An integrated worktree that is still on disk means the integration is not finished" in ref_text.get("parallel-development.md", "")),
        ("parallel-development.md: sweep documented", "`sweep --root <dir>" in ref_text.get("parallel-development.md", "")),
        ("parallels-development.md: machine contract and lease", "**A machine is deleted as soon as it is no longer needed." in ref_text.get("parallels-development.md", "") and "keel-lease:" in ref_text.get("parallels-development.md", "")),
        ("project-state.md: cleanup contract in the lock block", "**Cleanup contract (UNBREAKABLE, every session and agent):**" in ref_text.get("project-state.md", "")),
        ("project-state.md: standing check 3", "**Playground host and disk.**" in project_state),
    ) if not present
]
if host_problems:
    fail(f"Parallels host contract is incomplete: {host_problems}")
else:
    ok("Parallels host contract and the dead-traces rule are present")

# ---- 13. Claude Code agent teams flag --------------------------------------
maintenance = ref_text.get("keel-maintenance.md", "")
parallel = ref_text.get("parallel-development.md", "")
flag = "CLAUDE_CODE_EXPERIMENTAL_AGENTS_TEAMS"
teams_problems = [
    what for what, present in (
        ("SKILL.md: the setup batch always ensures the flag", flag in skill and "whatever question 1 was answered" in skill),
        ("keel-maintenance.md: the Agent teams flag section", "### Agent teams flag — always, whenever Claude Code is in use" in maintenance),
        ("keel-maintenance.md: the settings.local.json example carries the flag", f'"{flag}": "1"' in maintenance),
        ("parallel-development.md: the flag is not the capability", flag in parallel and "does not verify them" in parallel),
    ) if not present
]
if teams_problems:
    fail(f"agent teams flag contract is incomplete: {teams_problems}")
else:
    ok("Claude Code agent teams flag is always written")

# ---- 14. Parallel development runs at maximum capacity ---------------------
project_state = ref_text.get("project-state.md", "")
max_problems = [
    what for what, present in (
        ("parallel-development.md: the card default is max", "`Parallel development: auto; max_workers: max`" in parallel),
        ("parallel-development.md: the cap resolves to the largest allowed", "LARGEST number of concurrent writers" in parallel),
        ("parallel-development.md: the old default 2 migrates to max", "is the old v7.x default, not a decision" in parallel),
        ("project-state.md: the card template defaults to max", "auto; max_workers: max" in project_state),
        ("no reference proposes max_workers: 2 as a default", not any("[auto; max_workers: 2" in t for t in ref_text.values())),
    ) if not present
]
if max_problems:
    fail(f"maximum-capacity parallel contract is incomplete: {max_problems}")
else:
    ok("parallel development defaults to maximum capacity")

# ---- 15. Mandatory reconciliation with standing checks ---------------------
standing_problems = [
    what for what, present in (
        ("project-state.md: reconciliation is mandatory", "It is mandatory, after EVERY update — it runs, it is not offered (UNBREAKABLE)." in project_state),
        ("project-state.md: the standing checks section", "### Standing checks — every reconciliation, from v7.3.0 on (NOT optional, NOT declinable)" in project_state),
        ("project-state.md: standing check 1 is the agent teams flag", "1. **Claude Code agent teams flag.**" in project_state),
        ("project-state.md: standing check 2 is full capacity", "2. **Parallel development at full capacity, never a leftover 2.**" in project_state),
        ("project-state.md: the procedure runs the standing checks", "**Then run the standing checks (below) — every reconciliation, whatever the versions involved.**" in project_state),
        ("project-state.md: nothing still offers the reconciliation", "offer the post-update reconciliation" not in project_state and "offer the\n   post-update reconciliation" not in project_state),
        ("MANIFEST.md: Table 1 carries both standing rows", manifest.count("never declinable") >= 2),
    ) if not present
]
if standing_problems:
    fail(f"mandatory reconciliation contract is incomplete: {standing_problems}")
else:
    ok("post-update reconciliation is mandatory with its standing checks")

# ---- 16. The session clock measures parallel development -------------------
# keel-time once closed every other open slice at each slice-start; under six
# parallel writers 48.25 estimated hours were measured as 2.92. The helper owns
# the arithmetic and its tests; these rows keep the contract from regressing.
clock_helper = KEEL / "scripts" / "keel_clock.py"
clock_problems = [
    what for what, present in (
        ("keel/scripts/keel_clock.py exists and is executable", clock_helper.is_file() and bool(clock_helper.stat().st_mode & 0o111)),
        ("tests/test_session_clock.py exists", (ROOT / "tests" / "test_session_clock.py").is_file()),
        ("project-state.md: slice intervals may overlap", "**Slice intervals may overlap (UNBREAKABLE).**" in project_state),
        ("project-state.md: slice-start leaves other slices open", "Opens an interval for the slice and leaves every other open slice open." in project_state),
        ("project-state.md: no slice-start closes the open slice first", "A slice already open in this session is closed first" not in project_state),
        ("project-state.md: worker intervals via slice-record", "`slice-record <id> --result <worker-result.json> --status <s>`" in project_state),
        ("project-state.md: the projection names its basis", "**The projection's basis is stated every time:**" in project_state),
        ("project-state.md: sessions.md carries the parallel columns", "| Slice h | Max concurrency | Throughput | Projection basis | Notes |" in project_state),
        ("project-state.md: keel-verify accepts overlap", "Overlapping slice intervals are VALID" in project_state),
        ("parallel-development.md: worker timing fields named", "`started_at` and `finished_at`" in parallel),
        ("MANIFEST.md: Table 1 row for scripts/keel-clock", "| `scripts/keel-clock` |" in manifest),
    ) if not present
]
if clock_problems:
    fail(f"parallel session-clock contract is incomplete: {clock_problems}")
else:
    ok("session clock measures overlapping slices and projects parallel work from throughput")

# ---- 17. Parallel workers never run test suites -----------------------------
# Every worker once ran its own suite, browsers included: N workers ran N suites
# at once, saturated the machine and made parallel sprints slower than serial.
parallel_helper_text = (KEEL / "scripts" / "keel_parallel.py").read_text(encoding="utf-8")
batch_problems = [
    what for what, present in (
        ("parallel-development.md: testing section", "## Testing: one full verification per batch" in parallel),
        ("parallel-development.md: workers never run suites", "**Workers develop; they never run test suites.**" in parallel),
        ("parallel-development.md: one test lane", "**One test lane per machine.**" in parallel),
        ("parallel-development.md: verify-batch documented", "`verify-batch --run <run.json>" in parallel),
        ("parallel-development.md: no per-slice affected tests at integration", "Run affected tests from the recorded previous integration head" not in parallel),
        ("phase-5-development.md: worker controls name no affected tests", "scope validation and affected tests still run" not in phase5),
        ("keel_parallel.py: verify-batch command", 'sub.add_parser("verify-batch")' in parallel_helper_text),
        ("keel_parallel.py: test lane lock", "def test_lane(" in parallel_helper_text),
    ) if not present
]
if batch_problems:
    fail(f"parallel test-batching contract is incomplete: {batch_problems}")
else:
    ok("parallel workers run no suites; the full suite runs once per batch in one test lane")

# ---- 18. An idle queue rests instead of chaining empty sessions ------------
# A project whose every slice waited on a person chained ten sessions in three
# and a half hours, nine of them finishing nothing (issue #30).
anti = ref_text.get("anti-patterns.md", "")
notif = ref_text.get("notifications.md", "")
idle_problems = [
    what for what, present in (
        ("project-state.md: the idle-queue section", "#### When the queue is idle — REST, never a loop of empty chats (UNBREAKABLE)" in project_state),
        ("project-state.md: the slice schema carries waiting_on", "    waiting_on: null" in project_state),
        ("project-state.md: plan.json carries the queue", '"queue": {"workable": N' in project_state),
        ("project-state.md: the hand-off has an idle value", "`idle: waiting on <one line>`" in project_state),
        ("project-state.md: REST rows in the closed table", "| Queue idle:" in project_state and "| Idle-link breaker:" in project_state),
        ("project-state.md: the launcher reads the queue (point 3a)", "3a. **Then read the queue, before claiming either brake**" in project_state),
        ("project-state.md: the idle-link breaker file", "idle-links-<repo-key>" in project_state),
        ("project-state.md: chain-check row 7c", "7c. **The launcher rests on an idle queue.**" in project_state),
        ("project-state.md: the stop hook reads the same queue (row 7d)", "7d. **The stop hook reads the same queue as the launcher.**" in project_state),
        ("project-state.md: the launch execs claude", "exec claude --model" in project_state),
        ("SKILL.md: the closed list has five reasons", "CLOSED list of five" in skill and "CLOSED list of four" not in skill),
        ("notifications.md: an idle rest is notified", "RESTED on an idle queue" in notif),
        ("anti-patterns.md: entry 12aa", "### 12aa. The continuation with nothing to continue" in anti),
    ) if not present
]
if idle_problems:
    fail(f"idle-queue chaining contract is incomplete: {idle_problems}")
else:
    ok("an idle queue rests instead of chaining empty sessions")

# ---- 19. Every machine has a rebuild recipe --------------------------------
# A reinstalled system must cost minutes of rebuilding, not days of remembering.
recipe_problems = [
    what for what, present in (
        ("parallels-development.md: the machine recipe section", "## The machine recipe — `docs/machines/` in every repository (UNBREAKABLE)" in host),
        ("parallels-development.md: nothing in temporary directories", "**Where things live — persistent, never temporary (UNBREAKABLE).**" in host),
        ("parallels-development.md: shared VM documents, never the VM, in every repository", "never the VM.**" in host and "keel-base-rev=" in host and "docs/machines/keel-development/" in host),
        ("parallels-development.md: Docker is not exempt", "Docker is not exempt" in host),
        ("parallels-development.md: kept current, checked by keel-verify", "**Kept current in the same session as the change (UNBREAKABLE).**" in host and "`scripts/keel-verify` fails when the newest commit touching a machine definition" in host),
        ("parallels-development.md: proven by rebuilding", "`never — unproven`" in host),
        ("project-state.md: standing check 4", "4. **The machine recipe.**" in project_state),
        ("phase-5-development.md: written at the scaffold", "**Write `docs/machines/recipe.md` in the same step**" in phase5),
        ("MANIFEST.md: Table 1 row", "| `docs/machines/` (" in manifest),
        ("anti-patterns.md: entry 12ab", "### 12ab. The machine that exists only as itself" in anti),
    ) if not present
]
if recipe_problems:
    fail(f"machine-recipe contract is incomplete: {recipe_problems}")
else:
    ok("every machine a project uses has a rebuild recipe, kept current")

# ---- 20. PHP range, branch hygiene and bot pull requests --------------------
# The user's standing rules (2026-11-25): PHP runs on 8.2 through 8.5, merged
# branches never accumulate, and bot pull requests are merged once per 24 hours.
maint = ref_text.get("keel-maintenance.md", "")
acfg = ref_text.get("assistant-config.md", "")
hygiene_problems = [
    what for what, present in (
        ("SKILL.md: the PHP compatibility section", "## PHP compatibility — a range asked at the start, 8.2 through 8.5 by default (cross-cutting, UNBREAKABLE)" in skill and "- PHP range: [" in project_state),
        ("SKILL.md: PHPCompatibility from the floor", "`testVersion <floor>-<ceiling>`" in skill),
        ("SKILL.md: merged branches are deleted", "**A merged branch that is no longer needed is deleted, in the same session (UNBREAKABLE).**" in skill),
        ("keel-maintenance.md: the bot pull-request sweep", "## Bot pull requests (start of a session, throttled to once per 24 hours)" in maint),
        ("keel-maintenance.md: bot PRs land on develop", "gh pr edit <n> --base develop" in maint),
        ("keel-maintenance.md: the branch-hygiene pass", "## Branch hygiene (start of every session, and after every merge)" in maint),
        ("project-state.md: the lock carries branches and PHP", "branches never accumulate." in project_state and "**PHP (UNBREAKABLE):**" in project_state),
        ("assistant-config.md: the bot-PR stamp is ignored", acfg.count("`.keel-bot-prs-check`") >= 2),
        ("MANIFEST.md: the bot-PR stamp is ignored", "`.keel-bot-prs-check`" in manifest),
    ) if not present
]
if hygiene_problems:
    fail(f"PHP range / branch hygiene / bot-PR contract is incomplete: {hygiene_problems}")
else:
    ok("PHP runs on 8.2-8.5, merged branches are deleted, bot PRs are swept every 24 hours")

# ---- 21. Housekeeping: nothing useless accumulates -------------------------
house_problems = [
    what for what, present in (
        ("keel-maintenance.md: the housekeeping section", "## Housekeeping (start of a session, in the bot-PR window)" in maint),
        ("keel-maintenance.md: old Playwright browsers", "ms-playwright/.links/" in maint),
        ("keel-maintenance.md: forge deletes merged branches, never develop", "delete_branch_on_merge=true" in maint and "but never `develop`" in maint),
        ("keel-maintenance.md: stashes reported, never dropped", "They are never dropped" in maint),
        ("keel-maintenance.md: assistant history only proposed", "a cleanup is PROPOSED to the user" in maint),
        ("phase-5-development.md: PROGRESS size gate", "More than 200 lines fails the run" in phase5),
        ("phase-7-release.md: old artifacts and records", "`docs/archive/releases/`" in phase7),
        ("SKILL.md: dead traces include processes and tasks", "Dev servers, watchers and one-off scheduled tasks" in skill),
    ) if not present
]
if house_problems:
    fail(f"housekeeping contract is incomplete: {house_problems}")
else:
    ok("housekeeping clears what can be rebuilt and reports what the user must judge")

# ---- 22. The release status file cannot go stale ----------------------------
status_helper = KEEL / "scripts" / "keel_status.py"
status_problems = [
    what for what, present in (
        ("keel/scripts/keel_status.py exists and is executable", status_helper.is_file() and bool(status_helper.stat().st_mode & 0o111)),
        ("tests/test_status_file.py exists", (ROOT / "tests" / "test_status_file.py").is_file()),
        ("SKILL.md: the release status section", "## Release status — one generated file, always current (cross-cutting, UNBREAKABLE)" in skill),
        ("project-state.md: the contract", "## `docs/STATUS.md` — released, in progress, releasable (UNBREAKABLE)" in project_state),
        ("project-state.md: the lock block carries it", "answer from it and stop. `docs/STATUS.md` is generated by that script" in project_state),
        ("project-state.md: keel-close refreshes it before the push", "run `scripts/keel-status --commit` there, and push**" in project_state),
        ("project-state.md: the stop hook checks it", "`scripts/keel-status --check` counts as unpushed work" in project_state),
        ("project-state.md: standing check 5", "5. **The status file.**" in project_state),
        ("phase-1-discovery.md: installed from the start", "scripts/keel-status --pre-push" in ref_text.get("phase-1-discovery.md", "")),
        ("adoption.md: installed on adoption", "scripts/keel-status" in ref_text.get("adoption.md", "")),
        ("phase-5-development.md: keel-verify checks it", "`scripts/keel-status --check` passes" in phase5),
        ("phase-7-release.md: refreshed after the tag", "a new tag makes `docs/STATUS.md` stale" in phase7),
        ("keel-maintenance.md: session start repairs it", "## Release status (start of every session in a Keel project)" in maint),
        ("keel_parallel.py: workers never write it", '"docs/STATUS.md"' in parallel_helper_text),
    ) if not present
]
if status_problems:
    fail(f"release status contract is incomplete: {status_problems}")
else:
    ok("docs/STATUS.md is generated and every barrier that keeps it current is in place")

# ---- Result ----------------------------------------------------------------
print()
if failures:
    print(f"{len(failures)} check(s) FAILED — this tree is not releasable.")
    sys.exit(1)
print("All checks passed. Releasable.")
