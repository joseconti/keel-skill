# DECISIONS — Keel (the skill itself)

> Append-only. One entry per decision. Never re-litigated by the assistant on its own initiative;
> an explicit later instruction from the user supersedes an entry and is recorded as a new one.

## D-001 — This repository keeps living state, and it is a maintenance project

- Date: 2026-07-30
- Context: The repository that authors Keel had no `docs/PROGRESS.md` and no `docs/decisions.md` — the two files Keel requires of every project it manages. Sessions working on the skill re-derived its position from git history and from whatever the user remembered.
- Decision: Create both files and run this repository in Keel's **maintenance** mode rather than as a greenfield project. Phases 1–4 are recorded `n/a`: the skill exists, is released and has an installed base, so a discovery phase would be fiction. Each version is a change set gated by `python3 tests/lint-release.py`.
- Alternatives considered: (a) a full adoption pass producing `docs/01/02/03` as-built — rejected: for a Markdown instruction set, `SKILL.md` and `MANIFEST.md` already ARE the spec and the parity list, and reconstructing them into as-built docs would create a second source of truth that immediately drifts. (b) Leaving the repo stateless — rejected: the skill that makes state mandatory cannot be the one project without it.
- Consequence: The state files are maintained at the moment of change, like any Keel project. `Keel baseline:` always equals the version being authored, because this repo writes the version it runs.

## D-002 — `develop` integrates; `main` is the user's

- Date: 2026-07-30
- Context: Recorded here as the project-level instance of the git-flow rule introduced skill-side in v5.5.0 (SKILL.md, "Git flow").
- Decision: Work branches start from `develop`. The assistant merges work branches into `develop` and pushes, **without asking**. The assistant **never** merges `develop` into `main`, never tags, and never publishes a release on its own initiative — those are the user's acts, performed only on an explicit instruction in the conversation.
- Alternatives considered: committing straight to `main` — rejected: the skill has an installed base that pulls from tags, so `main` moving unreviewed would ship unreviewed instruction changes to real projects.
- Consequence: Control over what reaches users sits at the `develop` → `main` merge, not at the push. When `develop` holds work ready for release, PROGRESS.md says so under "Ready for `main`" and the assistant stops there.

## D-003 — Pushing is the assistant's job, not the user's

- Date: 2026-07-30
- Context: Work was accumulating as local commits waiting for a human to push them, which is a queue nobody owns: the user has to remember, and a session that ends leaves work invisible to every other checkout.
- Decision: The assistant pushes its own work. No commit is left local "for the human to review and push". Review happens at the `develop` → `main` merge (D-002), not by withholding a push.
- Consequence: `Autonomy:` on the project card records **automatic**, which is what makes pushing the assistant's duty here (D-004). Consequently `Bash(git push *)` is NOT in the `ask` list of `.claude/settings.local.json` — an earlier draft of v5.5.0 put it there and it was removed as directly contradicting this decision.

## D-004 — Automatic mode is the user's question; the file that implements it is not

- Date: 2026-07-30
- Context: v5.5.0 went through two reversals here. It was first drafted with the permission mode as a question; a relayed instruction then said Keel should write `.claude/settings.local.json` on its own initiative without asking; the user finally settled it: **the person defines the mode when asked, and everything else hangs off that answer.**
- Decision: The setup batch asks **three** questions, and automatic mode is the first because it is the hinge. Answer yes → Keel writes or merges that file itself and announces it in one line (the MODE was the question; the file implementing it is not a second one), asks nothing further, and performs every merge to the integration branch and every push. Answer no → no file is written, Keel asks every time and pushes only what was explicitly requested. Merging never removes or reorders a rule the user put there, and the committed `.claude/settings.json` is unaffected — it still requires explicit confirmation.
- Consequence: Three questions — automatic mode, forge-issue duty, notification channel — recorded on `Autonomy:` and `Notify:` and never re-asked. The regime is read from the card, never inferred per action. This entry supersedes both earlier drafts, per the rule that a later explicit instruction wins.

## D-005 — Out-of-band notification is protocol-first, and this machine has no channel

- Date: 2026-07-30
- Context: v5.5.0 adds `references/notifications.md` so a blocked session reaches the developer. The intended channel was email through the Gmail connector.
- Decision: Define the protocol around **delivery**, not around a specific vendor: a channel counts only if it actually delivers, the capability is probed every session, and a connector that can compose but not send is recorded as compose-only. The measured fact behind this: the available Gmail connector exposes draft creation, reading and labelling, and **no send operation** — so a draft would have been recorded as a notification while alerting nobody.
- Consequence: The protocol is vendor-neutral and probe-first. See D-007 for the channel actually adopted.

## D-006 — Keel's own version is never bumped without explicit instruction, and v5.5.0 was instructed

- Date: 2026-07-30
- Context: The skill's UNBREAKABLE version policy forbids touching `metadata.version`, the heading, `CHANGELOG.md` and the `MANIFEST.md` header without an explicit instruction in the current conversation.
- Decision: v5.4.1 → **v5.5.0** was authorised explicitly by the user ("Esto sería la 5.5"). All four locations plus `README.md` and the canonical lock stamp in `references/project-state.md` were updated together, and `MANIFEST.md` Tables 2 and 3 were updated for the release.
- Consequence: `python3 tests/lint-release.py` is the mechanical check that these stayed in sync; it passed at the gate. Released 2026-07-30 on the user's explicit instruction — `develop` merged to `main` (`94cea89`), tag `v5.5.0` pushed, and the `release` workflow published the GitHub release from the CHANGELOG section. Keel performed none of it until told to, per D-002.

## D-007 — The native harness notification is the default channel

- Date: 2026-07-30
- Context: D-005 left this repository with no channel, on the assumption that email was the route. The harness's own notification tool turned out to be available, and it needs no address, no credential, no server and no setup.
- Decision: Adopt the environment's native notification as the default channel, here and as the first-preference tier in `references/notifications.md`. Build nothing until it proves insufficient.
- Alternatives considered: an SMTP sender via a Google app password (`msmtp` or a small script) — deferred, not rejected: it is the correct escalation for absences the native channel cannot reach. A self-hosted Gmail MCP with a send scope — rejected as more ceremony than the SMTP path for the same result.
- Consequence: Two properties are recorded because both are easy to misread. **Reach:** desktop always, phone only while Remote Control is connected — so it covers "walked away from the desk" and not "out of the building". **Suppression:** it deliberately does not fire while the user is at the terminal and reports "not sent"; that is the anti-noise policy one layer down, so it counts as delivered-or-redundant and is never escalated to another channel or reported as a failure. Untested so far: the only honest test is one fired while the user is genuinely away, which has not happened yet.

## D-008 — Fan-out workers run under `auto`; `bypassPermissions` is never used again

- Date: 2026-07-30
- Context: Raised by a review that spotted v5.5.0 contradicting itself — the session-start step writes a `deny` block and the fan-out dispatched workers with `--permission-mode bypassPermissions`, which evaluates no rules at all. The user then supplied the decisive fact from practice: **`bypassPermissions` asks for confirmation every time**, so the premise it was chosen on ("it is what lets an unattended worker finish") was simply wrong.
- Decision: The dispatch uses `--permission-mode auto`, permanently. Recorded UNBREAKABLE in `references/project-state.md`. If workers stall on an action the allow-list does not cover, the fix is to extend the allow-list — never to bypass.
- Alternatives considered: keeping `bypassPermissions` and relying on the fan-out's other three preconditions (a person in the dispatching session, slices approved at the kickoff, worktrees of this repository) — rejected twice over: those were never a substitute for permission evaluation, and the flag does not even deliver the unattended run it was picked for.
- Consequence: `auto` is not a drop-in — a worker in `-p` mode cannot be asked, so an uncovered action is refused and the slice may fail. That is the correct failure direction: a refusal surfaces in the worker's report; an unattended `sudo` surfaces nowhere. A second hole found while verifying this one: `.claude/settings.local.json` is gitignored, so a worktree checkout does not carry it and the worker would fall back to user-level config regardless of the flag — the dispatch now copies it in before launching.

## D-009 — The launch is the script's job, and a fired launch is spent

- Date: 2026-07-30
- Context: The user showed a real close-out from another project (still on an older Keel) that opened five terminal windows and killed four of them by hand. Reading v5.5.1 against that transcript found the skill genuinely at fault in four places, not merely un-upgraded: nothing forbade a session from composing the launch itself when `scripts/keel-continue` was absent; the tool registry claimed the CLI "inherits `cwd`", which is false of the `osascript`+Terminal.app action it declares verified for `start`, since `do script` opens a login shell in `$HOME`; the never-retry rule was worded for "I cannot tell whether it opened" and so was read as permitting kill-and-relaunch when the window had opened wrong; and `phase-5-development.md` described the generated script as firing a URI, the `prefill` mechanism, for a tier that needs a visible CLI session.
- Decision: All four fixed in v5.5.2. The strongest of them is the first, and it is deliberately the same shape as the courier-checks rule from v5.3.0: **the session never composes the launch, it runs the script or it prints.** No script on the project means no chaining yet — the `off` behaviour — and regeneration is a later maintenance touch.
- Alternatives considered: teaching a session to compose the launch safely (the `cd`, the three quoting layers, the receipt) — rejected, because that is the same argument the courier checks already lost: an inline composition is written fresh, at the end of a session running out of context, with nothing testing it. And letting a wrong window be corrected by killing and re-firing — rejected: it is what produced four windows, and the mechanics of killing another session were already measured and rejected in v5.4.0 (no cleanup, lane never released, orphaned lock guaranteed).
- Consequence: `start` on a project whose `scripts/keel-continue` predates v5.5.2 will still open in `$HOME` — the script is a project artifact and no skill release can retrofit it, so the reconciliation row asks for a regeneration and the MANIFEST names the `cd` as the change that matters. Two claims that pointed the same way as the fixes are worth keeping visible: the courier checks never catch a session that lands in `$HOME`, because they run on a hand-off file that session never reads; and a launch's exit code has never been evidence that a window appeared, which is why printing is the answer to every uncertainty and firing again is the answer to none.

## D-010 — The work never lives only on the developer's machine, and nothing stays uncommitted

- Date: 2026-07-31
- Context: The user raised a gap in the development flow that Keel had never stated: a project can be started, planned, specified and half-built entirely inside one folder on one computer, with no repository and no off-machine copy. Everything Keel produces — discovery, decisions, specs, code — would then exist in exactly one place. The related half is the same failure one step later: a repository whose work sits in the working tree, uncommitted, is invisible to every other checkout and survives nothing.
- Decision: A new UNBREAKABLE cross-cutting section in `SKILL.md` — "Work never lives only on this machine" — plus **Question 0** of the session-start setup batch (now four questions), a `Durability:` project-card line, the check at Phase 1 step 0a *before anything is created*, the same at adoption step 2, and two `scripts/keel-verify` checks: a remoteless repo with no recorded decision FAILS instead of being skipped, and a dirty working tree fails and names the files. Two things satisfy the requirement — a Git repository with a remote, or a tree that replicates off the machine (Dropbox and equivalents, confirmed with the user, never inferred from a folder name). A repo with no remote is explicitly a partial answer, not a pass. Commits go to `develop` or to a work branch bound for it, and a repo carrying only `main`/`master` gets `develop` created first.
- Alternatives considered: making it a Phase 7 hygiene item — rejected, since the loss it prevents happens during the months of work before a release, not at it. Making it advisory prose in the Git-flow section — rejected under this skill's own rule that a trap closed by prose alone is still open, hence the two mechanical checks. Blocking the project outright when nothing covers it — rejected: the user may legitimately accept the risk, so it is declinable, but only as a recorded D-entry with the consequence written out, never as a silence.
- Consequence: The one real cost is a question at the very start of a project, and it is paid once — the ANSWER is never re-asked, while the two facts behind it are re-verified every session with two cheap commands, so a removed remote surfaces the day it happens instead of the day it matters. Automatic mode is deliberately untouched: Keel performs `git init`, the first commit, the creation of `develop` and every commit and push itself without asking; only choosing WHERE the work is published stays the person's, because it is theirs to own. This change set is unreleased — the version, the `CHANGELOG` entry and `MANIFEST` Tables 2 and 3 wait for the user's explicit instruction per D-006 and the UNBREAKABLE version policy.

## D-011 — v5.6.0 was instructed, and the repo-root working notes were deleted

- Date: 2026-07-31
- Context: D-010's change set sat unreleased on `develop` with the version untouched, per the UNBREAKABLE policy and D-006. The user then instructed the merge to `main` and the publication of a new version, immediately after the assistant proposed **v5.6.0** with its reasoning (a new behavioural rule carrying a reconciliation delta for existing projects). In the same instruction they asked for the leftover files that could create noise to be removed.
- Decision: Release **v5.6.0**. All five governed version points updated together (frontmatter, SKILL.md heading, MANIFEST header, README version line, canonical lock stamp), with the CHANGELOG entry and MANIFEST Tables 2 and 3. Delete the five repo-root working notes — `ENCARGO-autonomia-2026-07-30.md`, `INFORME-v5.4.0.md`, `PROMPT-v5.4.0-implementacion.md`, `PROMPT-v5.4.0-orquestacion.md`, `VERIFICACION-v5.3.0.md` — plus the stale `keel-v5.1.0.tar.gz` and a `.DS_Store`, closing the deferred hygiene item that had been open since v5.5.2.
- Alternatives considered: moving the notes under `docs/old/` instead of deleting them — rejected on the user's explicit instruction, and cheap to reverse: every one of them is in git history, recoverable by path at any commit before this release. Publishing as v5.5.3 — rejected: a patch number would tell a project reconciling from an older baseline that nothing was required of it, which is false here.
- Consequence: **The lock block changed in substance, not only in stamp** (item 4 gains the never-leave-work-uncommitted duty and the no-remote warning), so every existing Keel project needs a real content refresh of `CLAUDE.md` and `AGENTS.md` at its next lock-freshness check — the first time since v5.3.0 that the refresh is not a one-line restamp. `python3 tests/lint-release.py` passed at the gate; `main` and `develop` are level at the release commit.

## D-012 — The continuation file is written at every sprint close, and kept current afterwards

- Date: 2026-07-31
- Context: The user asked whether the continuation prompt is actually produced at every sprint close, and stated the reason plainly: they want to shut the laptop when a sprint ends and know that a new chat, opened by hand later, needs only "read the continuation md". Reading the skill against that: the duty existed (Phase 5 §5 step 11) but was framed throughout as a SESSION-END artifact — "whenever the session is ending", "any session ending mid-work produced a continuation prompt", and the lock block's item 5 in the same words. In automatic mode a session normally carries straight on into the next sprint, so the close was precisely the case the wording did not compel.
- Decision: Make the sprint-close write UNCONDITIONAL and say so in the four places a session actually reads — `SKILL.md`, `references/project-state.md` (the file's own section, the template intro and the definition of done), `references/phase-5-development.md` (step 11 and the phase's definition of done), and the portability lock's item 5. It holds whatever `Autonomy:` and `Chaining:` say: chaining decides whether a next chat is OPENED, never whether the hand-off EXISTS.
- Alternatives considered: writing it only when the session actually stops — rejected, that is the status quo and it fails the exact case the user named. Committing the file so any machine can pick it up — rejected: it is per-machine ephemeral state whose freshness header is checked against THIS checkout, and v5.3.0 gitignored it for that reason.
- Consequence: The second half is what makes the first half true, and it is the part that was missing entirely. **A hand-off that is not current is worse than none**: the courier checks compare `Commit` and `Tree` against the repository, so a file written at a close and then left behind by three more slices returns `VERDICT: STOP` — it looks like insurance right up to the moment it is needed. A session that carries on therefore regenerates it at every commit point, and always before ending. The cost is one small overwrite per test point, against a reconstruction the mechanism exists to eliminate. **The lock block changed in substance for the second release running**, so `CLAUDE.md` and `AGENTS.md` need a real content refresh, not a restamp.

## D-013 — Reading the hand-off is the FIRST thing a resuming session does

- Date: 2026-07-31
- Context: D-012 guaranteed the file is always written and always current. The user pointed at the other half of the loop: for a bare "continua" to be enough, the arriving session has to READ it early, on its own, without being told where to look. Until now the fixed session-start order began at `docs/PROGRESS.md` and the hand-off was only consumed when someone pointed a session at it — which works when a chat is chained or the user pastes the instruction, and fails in exactly the case that matters, a chat opened by hand days later with a one-word prompt.
- Decision: `docs/continuation-prompt.md` is checked BEFORE the state files, in the Resume entry mode (`SKILL.md`), in the fixed session-start reading order (`references/project-state.md`) and in item 2 of the portability lock, so it holds for an assistant that opens the repo without the skill installed. If it exists, the session runs `scripts/keel-handoff-verify` and obeys the verdict; if it is absent, that is ordinary — it is gitignored, so a fresh clone has none — and the normal order proceeds.
- Alternatives considered: leaving it to the continuation prompt's own instructions — rejected, that is circular: the prompt cannot tell a session to read a file the session has not read. Making it an authority so the fresh chat could act on it alone — rejected, and the distinction is now written into all three places: the hand-off is a COURIER, `docs/PROGRESS.md` is the authority, and where they disagree the committed state wins.
- Consequence: One clarification was needed to make this safe rather than merely convenient. **`STOP` costs the FILE its authority, not the SESSION its work:** a stale or foreign hand-off is discarded, the session says so in one line and resumes from the committed state — the courier table already said this, but "the session stops on a `VERDICT: STOP`" was the phrasing carried in `SKILL.md`, and read alone it says the opposite. A session must never be paralysed by a courier it was free to ignore. Net effect: "continua" now boots the maintenance block, the setup, the hand-off and the state files in that order, and the work resumes at the exact position with no recap.

## D-014 — v5.7.0 was instructed

- Date: 2026-07-31
- Context: D-012 and D-013 sat unreleased on `develop`. The assistant proposed **v5.7.0** rather than a patch, on the ground that the two together add behaviour at session start (the hand-off is read before the state files) and not only a correction; the user instructed the merge and the release in those terms.
- Decision: Release **v5.7.0** — all five governed version points, the CHANGELOG entry, MANIFEST Tables 2 and 3, then `develop` merged to `main` with a tag.
- Alternatives considered: v5.6.1 — rejected once D-013 joined the change set: a patch number tells a project reconciling from an older baseline that nothing is required of it, and here the lock block changed in substance and the session-start order changed with it.
- Consequence: **The lock block changed in substance for the SECOND release running** (v5.6.0 item 4, v5.7.0 items 2 and 5), so every existing Keel project needs a real content refresh of `CLAUDE.md` and `AGENTS.md` at its next lock-freshness check — a project that skipped v5.6.0's refresh needs one pass, not two, since the block is rewritten whole. `python3 tests/lint-release.py` passed at the gate.

## D-015 — The forge sweep guards BOTH edges of a sprint, gated by a recorded interval

- Date: 2026-07-31
- Context: The after-sprint issue duty (v5.5.0) fires at the close and only at the close. Sprints are not adjacent in real life: days pass between one ending and the next being planned, and everything that arrives in that gap — a new report, or the comment on an `awaiting reporter` issue that decides whether it closes or reopens — waits for the NEXT close to be read. The sprint in between gets planned as if none of it existed, which is the most expensive moment to be uninformed.
- Decision: Add the same inbound sweep to the **sprint kickoff**, as step 1, ahead of plan mode and the re-validation, gated on freshness rather than run blindly: `docs/issues.md` gains a `Last inbound sweep:` header line stamped whenever any inbound sweep finishes (close or maintenance touch), and the project card's `Autonomy:` line gains `Issue sweep interval:` (default 24h, asked with the duty in the session-start setup batch). Missing or older than the interval → sweep before planning; within it → one line and move on.
- Alternatives considered: sweeping at every kickoff unconditionally — rejected, a sprint chained seconds after a close would re-read the forge for nothing, and a rule that visibly wastes work is a rule sessions start skipping. A fixed 24h with no card line — rejected: a project with a busy forge wants hours, a quiet one wants days, and the setup batch already asks the issue question, so the interval costs nothing to ask there. Making the kickoff sweep replace the close sweep — rejected: the close is where the outbound half (fix-landed comments, deploy notifications) belongs, and it is not symmetric with the kickoff.
- Consequence: The freshness stamp is what makes this mechanical instead of a memory of whether someone looked, and it is also what makes the chained case free. Existing projects add one card value and one header line; nothing migrates and the lock block is untouched, so v5.8.0 is the first release in three that needs only a stamp refresh of `CLAUDE.md` and `AGENTS.md`. Two structural defects in `MANIFEST.md` were found and fixed while placing the delta row — v5.7.0's Table 3 row had landed inside Table 2, and a blank line had split Table 3 since v5.4.1 — both of which broke a file that is read mechanically after every update.

## D-016 — v5.8.0 was instructed

- Date: 2026-07-31
- Context: D-015 sat unreleased on `develop`; the user instructed the review and the release as v5.8.0.
- Decision: Release **v5.8.0** — all five governed version points plus the canonical lock stamp, the CHANGELOG entry, MANIFEST Tables 1, 2 and 3, then `develop` merged to `main` with a tag and a GitHub release.
- Alternatives considered: v5.7.1 — rejected: the change adds a card line, a file header line and a new step to the sprint kickoff, so a project reconciling from an older baseline has real actions to take, which is exactly what a minor bump signals and a patch denies.
- Consequence: `python3 tests/lint-release.py` passed at the gate. The lock block did not change, so existing projects need only the stamp refresh; the substantive work is the two new fields and the kickoff step.

## D-017 — The lane is released at the close-out, because "on exit" is a moment a session never reaches

- Date: 2026-07-31
- Context: Reported from a real project running `Chaining: start`. The closing session fired `scripts/keel-continue`, the launched window opened correctly, ran `scripts/keel-handoff-verify` as its first act, and stopped: `carril: OCUPADO`, the holder a live PID — the previous chat, sitting idle in its Terminal window, still holding the lane it had finished with. Every guard behaved exactly as specified. The chain did not fork, it deadlocked at link one, deterministically, and the only way out was the user closing a window nobody had told them to close. The single-lane lock said "the holder releases it on exit — every exit, including the failing ones", which cannot be performed by the party it names: the holder is a SESSION, and a session gets no callback when it ends; the PROCESS outlives it for as long as the window is open, which under `start` is forever.
- Decision: Release the lane at the **close-out** — a moment the session can act on — through `scripts/keel-handoff-verify --release`, which frees it only if the calling session is the recorded owner. Three enforcement points: `scripts/keel-continue` releases immediately BEFORE firing (contract point 7 — after the fire is a race the chain loses); the close-out runs it as its last act on EVERY path, `off` and `prefill` and blocked hand-offs included; and a BATON covers what neither can — `keel-continue` records its own PID in the launch receipt, so an arriving session that finds the lane held by the PID recorded as THIS hand-off's launcher takes it instead of stopping. Plus a busy-lane `STOP` that names the holder's PID, its start time and how to clear it.
- Alternatives considered: **Have the arriving session recover any live lane older than N minutes** — rejected: an age threshold is a guess about another session's state, and the case it would mis-handle is two sessions genuinely working in one tree, which is the outage the lane exists to prevent. **Have `keel-continue` take the lane and hand it over** — rejected: it re-introduces the exact self-block `--no-lane` was added to fix, and it puts the lock in the hands of the party the contract says can never know who else is in flight. **Have the closing session kill its own process after firing** — rejected outright: killing a process to free a lane is already forbidden for cause ("One launch per hand-off"), no cleanup runs, and it would destroy the user's window under them. **Only fix the `start` path** — rejected: the same wall stands in front of a chat the user opens by hand ten seconds after a close on an `off` project, which is the commonest continuation there is.
- Consequence: Two generated scripts change on every project whose card is not `Chaining: off`, at its next maintenance touch, and the close-out gains a final step everywhere. No new file, no card line, and the lock block is untouched — a stamp-only refresh. A lane already stuck on a project not yet regenerated is cleared by closing the previous chat's window or running `scripts/keel-handoff-verify --release` in it. The general lesson is worth more than the fix: **a duty written against a moment the actor never reaches reads as satisfied and is never performed** — "on exit" passed review three times because it sounds like diligence.

## D-018 — v5.8.1 was instructed

- Date: 2026-07-31
- Context: The user reported the deadlock with both transcripts and instructed, in the same message, that if it were fixed it should ship as v5.8.1.
- Decision: Release **v5.8.1** — all five governed version points plus the canonical lock stamp, the CHANGELOG entry, MANIFEST Tables 1, 2 and 3, then `develop` merged to `main` with a tag.
- Alternatives considered: v5.9.0 — rejected, and the user's number was already explicit: nothing is added, no card line and no new artifact appear, and the lock block is unchanged. A project reconciling from v5.8.0 regenerates two scripts it already has, which is what a patch signals.
- Consequence: `python3 tests/lint-release.py` passed at the gate.

## D-019 — The recommended `Chaining:` value follows `Autonomy:` instead of being fixed at `off`

- Date: 2026-08-01
- Context: The user restated the standing autonomy rule: in automatic mode Keel must never stop while it can continue, must produce the continuation prompt AND open the continuation window, and stops only when a person's intervention is genuinely required. The stop rule and the hand-off contract already said all of this. What did not match was the recommendation attached to `Chaining:`, fixed at `off` on every project regardless of the card's `Autonomy:` line — so the ordinary automatic-mode setup ended each session by writing `docs/continuation-prompt.md`, showing it, and waiting for a person who by definition is not there. A hand-off nobody opens is a stop wearing the shape of a completed procedure.
- Decision: Make the recommendation conditional on `Autonomy:`. On `Autonomy: automatic` the recommended value is the maximum tier the project's gates allow — `start` where the four requirements are met, `prefill` otherwise; everywhere else it stays `off`. Recorded in `keel/SKILL.md`, `keel/references/project-state.md` (card line, `Chaining:` table, gating paragraph, question block) and `keel/references/phase-1-discovery.md` (card line, step 0a question).
- Alternatives considered: **Force `start` in automatic mode** — rejected: `start` moves development to CLI sessions and removes the only participant supervising the chain, and both facts belong to a decision the user makes per project, not to a default. **Relax one of the four gates so automatic projects reach `start` more often** — rejected: the gates were each written from a measured failure (a forked chain, a headless launch that opens nothing, a permission prompt at every link, a missing binary), and a recommendation is not a reason to un-learn them. **Leave it and rely on the stop rule alone** — rejected: that is the state that produced the gap; the stop rule governs what happens inside a session and says nothing about whether a next one opens.
- Consequence: No new file, no new card line, no migration, and the lock block changes only its stamp. One per-project action, only where it applies: on an existing project whose card says `Autonomy: automatic` and `Chaining: off`, re-ask the chaining question once with the new recommendation. This repository is itself such a project — its card says `Autonomy: automatic` and `Chaining: off` — and the question is put to the user rather than answered on their behalf, because "asked, never selected silently" applies to the author's own repo first.

## D-020 — This change ships as v5.10.0

- Date: 2026-08-01
- Context: The user instructed that the fix be committed and released under whichever number fits it.
- Decision: Release **v5.10.0** — all five governed version points plus the canonical lock stamp, the CHANGELOG entry, and MANIFEST Tables 1, 2 and 3, then `develop` merged to `main` with a tag and a GitHub release.
- Alternatives considered: **v5.9.1** — rejected: a patch signals a defect repaired inside behaviour already specified, and this changes what Keel recommends at a decision point on every automatic-mode project, which a reconciling project must be told about. **v6.0.0** — rejected: nothing breaks, no artifact or card line is added or removed, and every existing value of `Chaining:` remains valid and keeps its exact meaning.
- Consequence: `python3 tests/lint-release.py` passed at the gate.

## D-021 — Git for this repository runs in the cloud clone, not over the device bridge

- Date: 2026-08-01
- Context: The v5.10.0 commit was first attempted directly in the mounted working copy on the user's machine. Every git command that writes a ref left a `.lock` file the mount cannot unlink ("Operation not permitted"), so `index.lock`, `HEAD.lock`, `ORIG_HEAD.lock` and `refs/heads/develop.lock` accumulated, the merge into `develop` aborted mid-way, and the index went permanently stale (`git status` reporting modifications that `git diff HEAD` showed did not exist).
- Decision: Do the git half of a release in a fresh clone made from `origin` in the session's own container, authenticated with the environment's GitHub token, and let the user's working copy catch up with a plain `git fetch` + `git reset --hard origin/<branch>`. The bridge stays what it is good at: reading and writing files.
- Alternatives considered: **Keep clearing the locks between commands** — rejected after it worked intermittently: the unlink failure is a property of the mount, so the workaround has to be repeated before every single git invocation and still loses races. **Ask the user to run the git commands themselves** — rejected: it is exactly the "the AI drives, the user does not" rule, and the operation is fully mechanical.
- Consequence: One extra clone per release and no bridge-induced lock debris. The lesson generalises to any repository reached over the bridge.

## D-022 — What may stop a chain is a closed list, and the close-out never asks permission to chain

- Date: 2026-08-02
- Context: A second project, already on `Chaining: start` with every gate satisfied, closed a session by printing the continuation prompt instead of firing `scripts/keel-continue` — and then asked the user whether to fire it. The assistant's own account named the cause: the project card carried a note reading "the end-to-end chain has never actually fired on this project — the pieces are tested, the launch is not; the first real close that chains is its own evidence", and it read that as a prohibition. The note says the opposite. Its own diagnosis was that Keel had no gap and the fault was its reading; that is half right — a rule a careful reader inverts under pressure is a rule stated in a form that invites the inversion, and the second half of the failure, asking permission at the close, had no textual excuse at all.
- Decision: State the stop conditions as a CLOSED list of four — blocked hand-off, failed gate on the card's tier, missing `scripts/keel-continue`, or the script's own answers (receipt claimed, lane busy, breaker tripped) — with everything else resolving to FIRE and a session that does not chain naming the entry, by number. Add the two rules the closed list makes enforceable: an unexercised mechanism is not a blocked one (a card note about history is never a veto, and prose recording one says what is missing and what unblocks it rather than a bare "unverified"), and the close-out never asks the user for permission to chain, because the card's `Chaining:` value IS that permission, given once at Phase 1 with the full warning. Recorded in `keel/SKILL.md`, `keel/references/project-state.md` (new subsection under chat chaining) and `keel/references/phase-5-development.md` §5 step 11.
- Alternatives considered: **Treat it as an isolated misreading and change nothing** — rejected, and it is the reporting session's own conclusion: the same conservative reading has now cost two closes, and "read it more carefully" is not a mechanism. **Forbid history notes on the project card** — rejected: the note is genuinely useful, and the fix is that a note cannot veto, not that facts go unrecorded. **Make the close ask only the first time a project chains** — rejected: the first close of a chain is precisely the one nobody is watching, so a first-time confirmation is a stop dressed as prudence.
- Consequence: No new file, no card line, no migration; the rules live in files every session reads in full, so every project picks them up as soon as its copy is current.

## D-023 — This fix ships as v5.10.1

- Date: 2026-08-02
- Context: v5.10.0 was released and pushed while this fix was being written, so folding the two into one number was no longer available.
- Decision: Release **v5.10.1** — the five governed version points plus the canonical lock stamp, the CHANGELOG entry, and MANIFEST Tables 2 and 3.
- Alternatives considered: **v5.11.0** — rejected: nothing is added. The three rules restate an obligation the chaining contract already carried, in a form that cannot be read as its opposite, which is what a patch is for and is the same reasoning that made the deadlock fix v5.8.1. **Amend v5.10.0** — rejected: the tag and both branches were already on the remote, and rewriting a published release to hide that it shipped incomplete is exactly the history the changelog exists to keep honest.
- Consequence: `python3 tests/lint-release.py` passed at the gate.

## D-024 — Whether to chain is decided by the script, never by the session, and the closed list moves fully mechanical

- Date: 2026-08-02
- Context: v5.10.1 (D-022) fixed the measured incident but left the mechanism asking for the same kind of judgment that produced it: "the session fires `scripts/keel-continue` UNLESS one of four things is true" still requires the session to read the hand-off's `Handover:` line and weigh the card's gates BEFORE deciding to invoke the script — an LLM interpreting prose at exactly the moment (context near full, nobody watching under `start`) it is worst at doing so reliably. Auditing the mechanism found two further facts: (a) `scripts/keel-continue`'s own contract already re-checks `Handover:` (point 3) and the tool tier (points 4–5) independently, so the session's pre-check was pure duplication of a check the script was going to run anyway — the two were never reconciled, so the skill effectively specified the same gate twice, once in prose for the session and once in code for the script, and only one of the two copies was corrected in D-022; (b) `claude` on PATH — one of the four `start` gates — was checked ONLY once, at Phase 1, and never re-verified at the close, so a PATH that changed between Phase 1 and this close-out (a common shell/reinstall event) would still be treated as satisfied and the fired launch would open a Terminal window running a command that does not exist, with nobody there to read the error. Separately, `tests/evals/scenarios.md` — which the file's own preamble says exists to cover "mechanisms Keel's own changelog documents as field-fragile" — had zero coverage of chain close-out, despite it being the single most field-fragile mechanism in the skill (a forked chain, a deadlock at v5.8.1/D-017-018, and this misread veto at v5.10.1/D-022, three measured incidents in the same subsystem).
- Decision: Make the session's role at close exactly two mechanical steps — write the hand-off, then run `scripts/keel-continue` whenever `Chaining:` is `prefill`/`start`, unconditionally, whether the hand-off is `clean` or `blocked` — and relay whatever the script printed. The session's only remaining judgment call is a single `[ -x scripts/keel-continue ]` test (it cannot run what does not exist). Everything that can stop a chain now lives entirely inside the script's own contract, re-verified live on every run rather than recalled from the card: `Handover:` (point 3, unchanged), the tool-tier registry probe (points 4–5, unchanged), and a NEW point 5a — `command -v claude` re-checked immediately before a `start` fire, never trusted from the Phase 1 preflight. Added `tests/evals/scenarios.md` E7, covering both the clean-fire path (the card's history note is never read as a blocker, no permission asked) and the blocked path (the script refuses and prints, in its own words — not the session's paraphrase of a refusal it decided on its own). Updated `keel/references/project-state.md` ("What may stop a chain — decided by the script, not the session"), its `scripts/keel-continue` contract, `keel/references/phase-5-development.md` §5 step 11, and `keel/SKILL.md`.
- Alternatives considered: **Leave D-022's closed list as session-side prose and just word it more carefully** — rejected: this is the third measured incident in the same subsystem after two prior "word it more carefully" fixes (D-017/018, D-022 itself); the pattern is the mechanism, not the wording. **Add the E7 eval without touching the mechanism** — rejected: an eval catches a regression in a manually-run transcript days or releases later, after the mechanism has already had another chance to fail on a real project; moving the check into code removes the failure mode at its source, and the eval is kept anyway as the regression guard for the code. **Re-verify all four `start` gates live in the script, including the single-lane lock and the allow-list entry** — partially deferred: the lock is inherently re-verified every run because `scripts/keel-handoff-verify` cannot claim a lane that is not implemented, and a missing allow-list entry surfaces as a permission dialog on the very next command either way (safe-but-not-silent); `claude` on PATH was the one gate that could fail completely silently (a fired, empty launch), so it is the one added now.
- Consequence: No card line changes, no migration on existing projects — the next session that reads the current files picks up the new contract automatically, same as D-022. `docs/PROGRESS.md`'s `Chaining: off — pending re-ask` line for this repository is unaffected; this project does not chain itself.

## D-025 — Art direction is absorbed into Keel as a Phase 8 gate, not delegated to an external skill

- Date: 2026-08-04
- Context: the user reported that every website Keel produces looks like the previous one, and pointed at `taste-skill` (Leonxlnx, MIT) as a possible fix, asking whether Keel should recommend installing it whenever a site needs design. Reading Phase 8 against that skill found the problem was structural and had three compounding causes, none of them a mistake anyone made. (a) `phase-8-design-direction.md` is 78 lines of which five of seven sections are logistics (vanilla, fonts, screenshots, imagery, accessibility, host constraints); the entire aesthetic load travelled in "§2 Tone / personality — one or two lines", and an adjective is a pointer to the average of everything it has ever described, so the brief asked for the mean by construction. (b) Keel contributed no visual vetoes of its own: `grep -i cliché` across the whole skill returned exactly one line, in `phase-1-discovery.md`, where Keel asks the USER what to ban. (c) Keel has project memory and class memory but no cross-project memory, so two similar briefs MUST produce the same site because nothing knows the other exists — which is the cause that produces the complaint as voiced. Underneath all three is a real tension: Keel is a machine for not inventing ("never invent silently", "divergence is a Design Request, never a creative choice"), and originality and invention are the same operation seen from two sides, so at the one step where inventing is the job the process had nothing to offer and returned the model's default.
- Decision: Absorb the mechanisms into Keel as `references/phase-8-art-direction.md`, gated the way Keel gates everything else — a phase reference with a definition of done checked item by item, a required conditional handoff artifact (`SPEC/art-direction.md`), and a catalogued trap with its self-audit question — rather than recommending an external skill. Eight steps: the Design Read; four dials (`LAYOUT_VARIANCE`, `VISUAL_DENSITY`, `MOTION_INTENSITY`, and `EVIDENCE_RATIO`, which is Keel's own and measures how much of the page is checkable rather than atmospheric); the anti-repetition ledger; the divergence round; signature elements; the literal blacklist; the self-critique pass; record and close. Scope is websites only (Phase 8), per the user's explicit choice; the blacklist is generic rather than carrying the user's own recorded brand clichés, since Keel is published; the ledger is machine-local at `~/.keel/art-ledger.md` and constrains against the last three sites; and the em-dash ban applies to strings visible on the built site only, never to Keel's own documents. Released as v5.12.0 on the user's explicit instruction in the same conversation.
- Alternatives considered: **Recommend installing `taste-skill` from Phase 8, blinded so it is never skipped** (the user's own opening proposal) — rejected on four grounds, the first fatal: that skill targets React, Next.js, Tailwind v4 and Motion and its section 2 prescribes installing official npm design-system packages, all of which Phase 8's vanilla rule forbids outright, so it would sit next to Phase 8 as a second and contradicting authority, and a contradiction between two references is resolved by whichever the assistant finds convenient (anti-pattern 8). Second, a recommendation is the weakest gate available: it depends on whether the skill is installed on that machine and on whether a third party's file still says the same thing tomorrow. Third, Phase 8 exists in its current form precisely because the standalone `keel-web` skill was absorbed to remove cross-skill dependency, so reintroducing one reverses a decision already taken. Fourth and deepest, that skill is largely a blacklist, and a blacklist does not produce originality: prohibiting sixty clichés produces sites that all avoid the same sixty and converge again somewhere new. Its mechanisms are worth adapting (MIT, attributed); its architecture is not portable here. **Build it as a standalone skill for the user's marketplace with a hook from Keel** — rejected by the user in favour of Keel-native, on the reasoning that it can always be extracted later once proven on real projects. **Ship the blacklist and dials without the divergence round** — rejected: those two narrow, they do not generate, and the field-tested lever for originality is three divergent named directions on one section; without it the change would move the average rather than escape it. **Version the ledger in this repository** — rejected: it would make every website built anywhere touch this repo and would publish the user's visual decision history with the skill.
- Consequence: Website projects only and not retroactive; no site already built is revisited and the ledger starts empty, so the first site after the update runs with no constraint and writes the first entry at its close. One new reference, one new conditional `SPEC/` artifact, one machine-local file; no migration, no project-card line, and the lock block unchanged in substance (stamp-only rewrite, applied here as release hygiene). `python3 tests/lint-release.py` passed at the gate.

## D-026 — Sprints are the ledger of all work, on by default, off only by the user's explicit word

- Date: 2026-09-15
- Context: the user reported that sessions were not creating sprints, and that asking "what is left and how long" got "starting the audit" back. Reading `SKILL.md`, `phase-5-development.md`, `project-state.md`, `maintenance.md`, `adoption.md`, `estimation-budget.md` and the lock block found five causes: sprints existed only at Phase 5 §0; no rule made them mandatory or recorded an opt-out; the slice schema had estimated hours but no actuals and no remaining figure; the status question had no defined answer; and nothing mechanical — `keel-verify`, the stop hook, the lock — looked at whether finished work had been recorded.
- Decision: a cross-cutting UNBREAKABLE section in `SKILL.md` plus an operating principle; card line `Sprints: on|off` (on by default and never asked, off only on the user's explicit statement with a D-entry); `actual_hours` per slice and `remaining_hours`/deviation in `plan.json`; a fixed answer shape for the status question, which never starts work; `keel-verify` ancestry check (newest non-bookkeeping commit contained in newest plan commit) plus actuals and position checks; a fourth state in stop-hook rule 1 that cedes like uncommitted work; the rule in the lock block; application at the maintenance, adoption and Phase 5 slice entry points; anti-pattern 12w, self-audit 17m, eval E22. Released as v5.21.0 on the user's explicit instruction in this conversation, with full mechanical control chosen over prose-only and over leaving the stop hook out.
- Alternatives considered: **prose only** — rejected by the user; the skill's own history (12o, the continuation-prompt rule) shows an UNBREAKABLE paragraph with no check is skipped. **Keel-verify without the stop hook** — offered because the hook is the most fragile piece; rejected by the user in favour of full control, mitigated by making the new state cede under concurrency exactly like rule 1's existing uncommitted-work state and by fingerprinting only the two commits it names (12m). **Counting any commit without a plan change** — rejected: bookkeeping-only commits (PROGRESS, token ledger) would trip it constantly and teach sessions to make empty plan edits. **Asking the sprint question in the session-start batch** — rejected: the user stated sprints are not optional, so asking frames it as a choice; the default is written, and only an explicit statement changes it.
- Not checked: whether the ancestry test misfires on merge commits from worktree fan-out where a worker's slice report lands before the main tree's plan update — the contract says the main tree writes the plan after each merge, which should keep the merge commit itself as the newest plan commit, but this was not reproduced in a fixture.
- Consequence: every existing project gets a Table 3 action (card line, plan creation where missing, regenerated `keel-verify` and stop hook, lock refresh with a text change). This repository itself has no `docs/sprints/`; that is recorded as an open item rather than silently exempted.

## D-027 — Sessions are timed by a script reading the clock; tests are scoped to the change at push and run whole at release

- Date: 2026-09-16
- Context: the user asked for absolute control of time: note the time at the start and end of every session, state what is left with its hours at the start, and at the end report what was done against the time it should have taken, so any deviation is visible — built on the sprints that already exist. In the same request: tests keep growing, and on a large project running all of them on every push is a nightmare of time; every test must still be written, but a push must run only the tests its change involves, and the entire suite must run only when a release is created.
- Decision: (1) a cross-cutting UNBREAKABLE section in `SKILL.md` plus `scripts/keel-time` as the ONLY reader of the clock, a committed `docs/sessions.md` row per session, a gitignored `docs/.keel/clock.jsonl` for raw events, measured cumulative `actual_hours` written by the script with `actual_source: measured|estimated`, a fixed start block and a fixed end report, `keel-close` step 0, and three `keel-verify` rows. (2) `references/test-automation.md` "Which tests run when": `scripts/keel-affected-tests` (four inclusions, a closed widening list, an empty selection for a source diff is a failure), `.githooks/pre-push`, card line `Push test scope: affected|full`, the sprint close on the sprint's cumulative selection, and the entire suite mandatory at the Phase 7 gate with `scope: full — M of M` recorded.
- Alternatives considered: **the session reads `date` itself, no script** — rejected as the primary route: every boundary becomes a procedure walked by hand, which this skill has measured being skipped (SKILL.md, "A procedure a session walks by hand is a procedure that gets skipped"); kept only as the fallback before the reconciliation generates the script. **Commit the raw clock log** — rejected: each boundary would dirty the tree between commits and trip the clean-tree check and the stop hook; the committed facts ride the commits that already exist. **Extend `docs/token-ledger.md` with the time columns** — rejected: it is created at Phase 1 close while sessions start at step 0a, and its row already carries seven columns about tokens. **Keep the full suite at sprint close** — rejected: the user's instruction is that the whole suite runs only at a release; the sprint's cumulative selection includes reverse dependencies, which is what catches a sprint-3 regression over sprint-1 code. **No widening, pure file mapping** — rejected: a lockfile or a test bootstrap reaches every test and maps to none, and a selector that selects nothing for them turns the rule into a hole.
- Not checked: whether every stack's native impact tool follows transitive dependencies to the same depth (Jest's `--findRelatedTests` does; path conventions plus a grep, as for PHPUnit, follow only what the grep pattern names) — the script contract requires transitivity, but it was not verified against a real project of each stack in this release.
- Consequence: a MAJOR version (D-028). Every existing project gets a Table 3 action: three scripts and a hook to generate, one file to create, one to gitignore, one card line, existing actuals relabelled `estimated`, `keel-close` and `keel-verify` regenerated, and the lock block refreshed with changed text.

## D-028 — This change ships as v6.0.0

- Date: 2026-09-16
- Context: the user named the version explicitly: "Esto será la v6 de Keel", and instructed that the release be published by the assistant.
- Decision: release **v6.0.0** — the governed version points, the canonical lock stamp, the CHANGELOG entry, and MANIFEST Tables 1, 2 and 3.
- Alternatives considered: **v5.22.0** — not open: the version was the user's explicit instruction, and it is also warranted on its own terms, since what every session does at its start and end and what a push costs both change for every existing project.
- Consequence: `python3 tests/lint-release.py` passed at the gate.

## D-029 — The tool registry is data, one row file per assistant, and a session edits only its own row

- Date: 2026-09-18
- Context: The user works `new-gymai` with Claude Code and OpenAI Codex against the same checkout. Each assistant needs its own commands when a session closes and when the next one opens, and those commands lived inside the single shared `scripts/keel-continue` as per-tool branches (`if [ "$TOOL" = "codex" ]`), alongside a `claude agents` probe and a rule about which model may be passed to whom. A session repairing its own tool edited lines belonging to the other, and a Keel update regenerated the file from the template and took both sets of repairs with it. `references/project-state.md` already forbade per-tool branches — the registry it pointed at was prose, and prose cannot be sourced, so the only way to act on it was to compile it into code by hand.
- Decision: The registry gets a container. One file per accepted assistant, `scripts/keel-tools/<tool>.sh`, holding every per-tool fact as a field (`EVIDENCE`, `VERIFIED_ON`, `TIER`, `CLI`, `PASS_MODEL`, `STOP_HOOK`, `LIVE_QUERY`, `keel_tool_detect`, `keel_tool_launch`). The shared scripts source the detected tool's row and carry no tool name on an executable line. A session may create or edit ONLY the row of the tool it is itself running in. Three `scripts/keel-verify` rows enforce it, the third being the one that fails when a tool name reappears in a shared script.
- Alternatives considered: (a) **one script per assistant** — the user's own first proposal, and rejected on the merits: it multiplies the surface by the number of tools for every future change to the launcher, guarantees the copies drift, and throws away what makes the mechanism testable today (one artifact, one contract, one smoke test). (b) **JSON rows read with `jq` or node** — rejected: the scripts are dependency-light shell by contract, and a row that needs a parser installed is a row that cannot be read on the machine that needs it. (c) **Leaving it as prose and restating the no-branches rule more firmly** — rejected: the rule was already written, already emphatic, and already broken by the generator that read it; a rule whose only enforcement is prose is the trap this skill names in its own catalogue.
- Consequence: Adding an assistant is adding a file and cannot touch the assistants already there; removing one is deleting it. At a Keel update the shared scripts are regenerated freely while the rows, which are the project's, survive. The card's `Chain verified:` line now carries the fired row's checksum too, so editing a row un-proves the chain exactly as editing the launcher does.

## D-030 — This change ships as v6.1.0

- Date: 2026-09-18
- Context: The user asked for the work and for a tagged release in the same instruction: *"Si, y etiquétalo y crea release como 6.1.0"*.
- Decision: Release the tool-registry change as **v6.1.0** — MINOR. It adds a generated artifact and a new UNBREAKABLE rule, and it changes how the shared scripts are written, but it removes nothing a project depends on and needs no change at all on a project whose card is `Chaining: off` or `supervised`.
- Alternatives considered: shipping it inside a later feature release — rejected: projects running two assistants are hitting the defect now, and the delta is self-contained.
- Consequence: `MANIFEST.md` Table 3 carries the v6.1.0 reconciliation delta. Chaining projects regenerate their shared scripts against the rows and re-run `keel-chain-check --smoke`; everyone else restamps the lock version and continues. This repository's `Keel baseline:` becomes v6.1.0.

## D-031 — The hook registration is checked against its row, and the check names which way to repair it

- Date: 2026-09-18
- Context: The user hit the live half of D-029's defect in Codex: `.codex/hooks.json` registered `scripts/keel-stop-hook`, whose JSON is deliberately Claude Code's `Stop` schema, so Codex rejected it with `invalid stop hook JSON output` and ended the very turn the hook exists to keep open. D-029 made that fact a field (`KEEL_TOOL_STOP_HOOK`), but nothing verified it — a rule living only in prose, which is exactly what this skill's own catalogue calls an open trap.
- Decision: Add `KEEL_TOOL_HOOK_FILE` to the row and a fourth `scripts/keel-verify` row: a tool's hook container mentions `scripts/keel-stop-hook` if and only if its `KEEL_TOOL_STOP_HOOK` is `yes`. The check reads the container FROM the row, never from a hardcoded `.codex/hooks.json` — a check that knows one tool's path is anti-pattern 12z inside the detector. Its message names the remedy: remove the registration from the tool that rejects the payload; never change the hook's output.
- Alternatives considered: (a) **relying on the field alone** — rejected: that is what this version already shipped, and the user's own session found the defect by reading a comment in the script, which is not a mechanism. (b) **making the hook's output tool-agnostic** — rejected, and it is the trap rather than an option: no single payload satisfies two private contracts, and the attempt breaks the one integration that is proven, in an assistant that is not running, while the session's own tool stops complaining and the change reads as a success.
- Consequence: A project registering the hook where its row forbids it now fails its own gate with the correct repair named. `new-gymai` carries the live instance and will fail the check at its v6.1.0 reconciliation, which is the intended outcome.

## D-032 — The security audit adapts Cloudflare's method, not its skill, and hunts with Keel's own profiles

- Date: 2026-09-23
- Context: the user asked for an active, optional security-audit phase inspired by Cloudflare's open-source `security-audit-skill` (MIT), fitted to Keel's stack (WordPress/WooCommerce, MCP servers, web apps) and without its heavy infrastructure. Until now Keel's security was the per-type profile, a checklist walked by the session that wrote the code: it shows the rules were considered, not that the result holds against someone trying to break it.
- Decision: a new `keel/references/security-audit.md` with six steps: reconnaissance reusing the project's recorded state; a coverage plan whose hunting modules are the sections of the existing `references/security/*.md` profiles plus a "Declared controls" module over the threat model's `IN PLACE` rows; active hunters with a candidate gate; a fresh verifier per candidate that never sees the hunter's reasoning; a small `findings.json`; and `SECURITY-AUDIT.md` derived only from `confirmed` records. Optional, triggered on request. Hooked into Phase 7, and into Phase 8 through its reuse of Phase 7. Never at Phase 5. The profiles are not edited.
- Alternatives considered:
  - (a) **Vendor Cloudflare's skill as is.** Rejected. Its execution rules require an OS-enforced sandbox (no network, empty environment, read-only mounts, CPU/memory/process limits) and a descriptor-level artifact-promotion procedure that no environment Keel runs in provides. Its own rules then forbid executing anything, so every run degrades to source-only while carrying the whole procedure's weight. Its full schema, validators (Node) and multi-wave critic budget are sized for large heterogeneous codebases, not for a plugin or an MCP server.
  - (b) **Reuse its hunting modules.** Rejected. Memory safety, kernel, desktop/mobile IPC and cloud control planes do not describe the attack surface of a WordPress plugin or an MCP server, while Keel's profiles already do, and they are what the project was built against. A hunter reading a module the project never met produces noise; a hunter reading the project's own profile tests the promises the project made.
  - (c) **Make the Phase 5 checklist "more active".** Rejected. It would run on every slice at audit cost, and it stays a self-review; the value of the method is the independent verifier.
- Consequence: Cloudflare's sandbox is replaced by the project's playground plus explicit boundaries (seed data only, smallest observable effect, never production, and `needs_validation` with an owner-observed check for deployment facts). What is knowingly lost is OS-level isolation of target code, which is stated in the reference. The method is credited in `keel/NOTICE`; no text or code is copied.

## D-033 — Audit output stays out of Git while findings are open; a derived card line gates critical projects; inline verification is disclosed

- Date: 2026-09-23
- Context: three design questions put to the user before any file was written. All three recommended options were chosen: the report under `docs/` and gitignored until the findings are fixed; an inline verifier fallback, marked; and a gate on critical projects, where the audit is run or declined on record.
- Decision:
  - (1) Runs are written to `docs/security-audit/<date>-<sha>/`, which is gitignored. Only the counts-only log `docs/security-audit.md` is committed, and a finding gains its title only once its fix ships. A private repository may commit the runs with a D-entry.
  - (2) Where no subagents exist, verification runs inline from the candidate cards and a fresh disk read. Each record carries `verified_by: inline` and the report's first line discloses it. Where subagents exist, an inline `confirmed` is not acceptable.
  - (3) New card line `Security audit: required — <criterion> | optional | declined (D-0XX)`, derived at Phase 2 §4c. It is `required` when money moves, personal data is held, or a programmatic surface is reachable from outside. On `required` the Phase 7 gate needs an audit covering the candidate with no confirmed finding open, or a D-entry declining it.
- Alternatives considered:
  - Committing reports always. Rejected: in a public repository that publishes open vulnerabilities.
  - Report as an artifact only. Rejected: it loses the project-local trace.
  - Capping inline runs at `needs_validation`. Rejected: the reports would be useless in single-agent environments.
  - Requiring subagents. Rejected: Keel never depends on an environment capability.
  - A plain recommendation at Phase 7. Rejected: for payments and personal data that is the gap that matters.
- Consequence: a recorded exception to "the work never lives only on this machine", accepted because the raw run is reproducible at its commit and the log survives. The trigger in SKILL.md now reads "a security review/audit of a Keel project" and routes a whole-project audit to the new flow, while a single change stays with the profile and `security-auditor`.

## D-034 — This change ships as v6.3.0

- Date: 2026-09-23
- Context: the user asked for a version bump, changelog, commit and tag without push, and answered "v6.3.0" to the explicit version question.
- Decision: **v6.3.0**, MINOR. It adds an optional reference, one derived card line and one conditional Phase 7 gate; it removes nothing a project depends on and needs no change on an `optional` project beyond the card line and the lock restamp. Committed and tagged on `develop`, like v6.2.0. Not pushed, on the user's instruction; publishing and the merge to `main` are the user's.
- Consequence: `MANIFEST.md` Tables 1, 2 and 3 carry the release; `python3 tests/lint-release.py` passed.


## D-035 — Mandatory close report and cumulative remaining-time projection; v6.4.0 minor

- Date: 2026-10-02
- Context: the user requested actual vs planned session time, remaining planned hours and remaining
  hours adjusted by the deviation observed so far, then explicitly asked to make it mandatory and
  label the change a minor update.
- Decision: v6.4.0, MINOR. Every session close reports active hours, planned hours, like-for-like
  finished-work deviation and both remaining-time figures. The projection uses total measured
  actual divided by estimated hours on completed slices, once per slice across sessions, and is
  labelled "if the observed pace continues". Missing data stays explicit; the original plan stays
  visible. New derived fields and ledger columns have verification and legacy migration rules.
- Consequence: existing projects regenerate their timing and verification scripts and plan output,
  extend the session ledger and restamp their lock. The user subsequently authorised the commit and push to develop and the v6.4.0 release AFTER
  their merge to main. The merge remains the user's action.


## D-036 — Browsers stop multiplying per session; v6.5.0 minor

- Date: 2026-10-05
- Context: four concurrent sessions exhausted the user's 32 GB laptop. The user asked Keel to carry
  the browser MCP guidelines (project-level registration, `--headless --isolated`, one shared
  browser over `--cdp-endpoint`, `browser_close`, orphan cleanup). Inspection on the machine then
  showed no MCP registered anywhere: the memory was a running e2e suite. The user then asked for
  v6.5.0, since v6.4.0 was already released.
- Decision: v6.5.0, MINOR. The guidelines go into `references/test-automation.md`, and because a
  rule that already failed is not fixed by stronger wording, they become three advisory
  `keel-doctor` rows. Local Playwright workers are capped from the config. `--fix` kills only
  orphans; `pkill -f ms-playwright` is documented as the blunt tool for when no session is driving.
- Consequence: projects with a browser surface cap their workers, register any browser MCP at
  project level with its flags, regenerate their doctor and restamp the lock. Advisory rows never
  block a gate.

## D-037 — Parallel development uses one coordinator, isolated workers and rolling integration; v7.0.0 major

- Date: 2026-10-07
- Context: the user found Keel's development path unnecessarily linear and asked SOL to assess the
  architecture, Astra to verify that assessment and produce an unambiguous action plan, then instructed
  this session to implement the whole plan and explicitly named the result v7.0.0.
- Decision: keep the ordinary project session as the only coordinator; run approved independent slices
  through a dependency-aware rolling queue; give every writing worker a validated Git worktree and
  assignment; keep aggregate state, reviews, integration and pushes coordinator-owned; and unlock
  dependants only after successful integration verification. Capability is probed per session, with native
  isolated writing first, a verified unattended CLI second, and an explicit serial fallback otherwise.
  The deterministic helper is standard-library Python and never calls a model, merges or grants permission.
- Alternatives considered: a second director chat (rejected for context/state duplication); shared-checkout
  native writers (rejected because messaging is not filesystem isolation); batch fan-out (rejected because
  it leaves free capacity idle); tool-name-specific launch flags (rejected because capability is runtime
  evidence); and a hosted orchestrator/daemon (rejected as a new dependency outside Keel's scope).
- Consequence: this is a major contract and schema change, while serial projects remain compatible.
  Existing projects opt in once, migrate only their active sprint and scaffold the helper. Deterministic
  behavior is verified in this release; no real writing backend was exercised during bootstrap, so backend
  acceptance stays unverified rather than being inferred from the fixture suite.

## D-038 — The playground is reachable from outside through a tunnel, and new behaviour is driven live; v7.2.0 minor

- Date: 2026-10-13
- Context: in the Redsys gateway project a Cloudflare quick tunnel, opened by a script, let the
  Redsys sandbox deliver its payment notification to a local wp-env playground: without it the
  order stayed pending, through it the order was paid. The user asked for that tunnel to become
  part of Keel for anything that needs external notifications, so that nothing has to be deployed
  to an online server to receive them, and named the release 7.2. While the work was in progress
  the user added that, beyond the end-to-end suites, new functionality must always be tried for
  real in Playwright against that reachable playground, because end-to-end tests sometimes deceive.
- Decision: a new cross-cutting reference, `references/inbound-tunnel.md`, with the inbound-call
  inventory at Phase 2, `scripts/playground-tunnel` generated at the Phase 5 scaffold (open and
  wait, `--url`, `--restore`), Cloudflare quick tunnel as the default, exposure rules and
  negative-control evidence. A new section of `references/test-automation.md`, "The live drive",
  makes the assistant exercise every slice's new or changed behaviour in a real browser with
  nothing mocked, beside the committed tests.
- Alternatives considered: a section inside `playground-recipes.md` (rejected: the need cuts across
  every project type, and the recipes file is a catalogue); shipping one tunnel script inside the
  skill (rejected: pointing the application at the tunnel is stack-specific, so the script is
  generated per project like the other `scripts/keel-*` helpers); making the tunnel mandatory for
  every project (rejected: a project with no inbound call gains only exposure); a new delegation
  tag for a session that may not open an ingress (rejected: the partial `NO-EXECUTION` case already
  describes it, and the tag list stays at eight).
- Consequence: one conditional Table 1 row, no card line, no lock change beyond the stamp. The
  contract generalises one measured case. The Cloudflare limits it cites were not re-verified in
  this session and the reference says to re-check them at Phase 2.

## D-039 — Claude Code agent teams always on, and parallel development at full capacity; v7.3.0 minor

- Date: 2026-10-16
- Context: Claude Code gained agent teams, an experimental native orchestration enabled by
  `CLAUDE_CODE_EXPERIMENTAL_AGENTS_TEAMS=1` in its settings. The user asked that Keel always add it
  whenever Claude is used. In the same session the user noted that parallel development launched only
  two workers by default and asked that it always launch the maximum possible — 2, 4, 6 or 8 — to
  speed development as much as possible. The user named the release 7.3.0.
- Decision: the session-start setup merges the flag into `.claude/settings.local.json` whenever
  Claude Code is in use, independent of the automatic-mode answer, because the key grants no
  permission and the file is machine-local and gitignored. The card default becomes
  `Parallel development: auto; max_workers: max`; each kickoff resolves the effective cap to the
  largest number the observed limits allow and names that limit. A number survives only as a user
  ceiling recorded in a D-entry.
- Alternatives considered: writing the flag to the committed `.claude/settings.json` (rejected: it
  binds everyone who opens the repo and needs explicit confirmation per project); writing it only on
  "yes" to automatic mode (rejected: the user asked for always, and the key is not a permission);
  raising the fixed default from 2 to a larger number (rejected: any fixed number is wrong on some
  session; the real limits decide).
- Consequence: no new file and no card line; Table 3 v7.3.0 migrates an undecided `max_workers: 2`.
  The flag makes agent teams available, not verified: real writing-backend acceptance from v7.0.0
  remains pending (D-037). Machine resource limits (browsers, test databases) still lower the cap.
- Addendum (same day): the user ruled that a reconciliation must always run after an update, and
  that after this update and every later one Keel must make sure, where Claude Code is used, that the
  agent teams flag is set — not as an option — and check whether development is capped at two
  workers instead of the maximum. Decision: the post-update reconciliation becomes mandatory (it runs,
  it is never offered; only a production hotfix already under way goes first), and it gains two
  standing checks that run in every reconciliation regardless of the versions crossed, cannot be
  declined, and block `Keel baseline:` until they pass. Alternative rejected: carrying the checks only
  in Table 3's v7.3.0 row, which a project already past v7.3.0 would never re-run.

## D-040 — The session clock measures parallel development (2026-10-16)
- Context: a downstream project on Keel 7.3.0 with `Parallel development: auto; max_workers: 6`
  reported that `keel-time slice-start` closed every other open slice before opening the new one. With
  six writer agents, 22 finished slices estimated at 48.25 h were measured at 2.92 h (−94 %) inside a
  4.86 h session; the deviation and the pace projection were wrong with them.
- Decision: slice intervals may overlap, always. `slice-start` never closes another slice and
  `slice-end` closes only its own; single-writer behaviour stays available as an explicit exclusive
  mode (card `Parallel development: off`, or a sprint whose effective cap is 1), which writes the
  other slices' `slice-end` lines so the log says what happened. A worker's slice is recorded at
  integration from the worker's own `started_at`/`finished_at`/`paused_seconds` (`slice-record`),
  never from dispatch. The report shows wall-clock and summed slice hours apart, with maximum
  concurrency and throughput; the projection uses cumulative throughput (Σ Est. h ÷ Σ Active h over
  sessions with concurrency above 1) when work runs in parallel and the effort pace otherwise, naming
  the basis. The arithmetic ships as `keel/scripts/keel_clock.py`, copied to `scripts/keel-clock`,
  with `tests/test_session_clock.py` and release-linter check 16.
- Alternatives considered: concurrency only under `Parallel development: auto` with the old implicit
  close otherwise (rejected: an implicit close is the defect's mechanism; the explicit exclusive mode
  gives the same numbers and an honest log); summing slice hours and dividing by the cap (rejected:
  the cap is not the observed concurrency); leaving the arithmetic as prose for each project to
  re-derive (rejected: that is how the defect reached a project).
- Consequence: version, CHANGELOG, MANIFEST Table 2 version cells and the Table 3 migration row
  (regenerate `scripts/keel-time`, add `scripts/keel-clock`, add the four `docs/sessions.md` columns)
  wait for the user's explicit version instruction. `keel/scripts/keel_clock.py` is listed in Table 2
  at the current version only so the linter's parity holds until then.

## D-041 — Parallel workers develop; the full suite runs once per batch (2026-10-18)
- Context: the user reported that with parallel development every worker ran its tests — Playwright
  suites included — and the coordinator re-ran affected tests at every integration. Ten workers meant
  ten suites at once: RAM and CPU saturated, everything slowed down, sessions failed or stopped, and
  the sprint ended later than serial work would have.
- Decision: workers develop and run only cheap static checks over their own paths (lint, syntax,
  types); they still write the tests their criteria need. Integration runs the cheap checks over the
  combination and unlocks dependants. When no worker is in flight, the coordinator runs the full
  verification ONCE on the integration head (`keel-parallel verify-batch`, refusing while workers are
  in flight), through a per-repository test lane that never runs two suites at once. A failure is
  fixed by the coordinator when faster, or by fix slices in a new run, then the batch runs again. A
  sprint closes only on `batch.state: verified`.
- Alternatives considered: keep per-slice suites but lower `max_workers` (rejected: it trades the
  speed parallel development exists for, and the suites still overlap); per-slice suites serialized
  through the lane (rejected: N full runs instead of one, and workers would wait on the lane).
- Consequence: a slice built on an integrated but not yet verified dependency can inherit its
  defect; the batch catches it and an intermediate batch is allowed for a doubtful slice with many
  dependants. Released as v7.3.2 on the user's instruction ("lo lanzas como versión de arreglo menor").

## D-042 — Parallels is the playground host where available; worktrees are retired (2026-10-31)
- Context: the user's disk filled up with per-project VMs and Docker stacks. Measured on that Mac:
  695 GB used, of which 191 GB were 222 worktrees left by parallel development, 96 GB a Go build
  cache, 131 GB VMs (87 GB in one) and 63 GB Docker. `keel-parallel` had no retirement command.
- Decision: where `prlctl` works, a project that passes the hosting test gets a site on one shared
  `keel-development` VM; the rest get linked clones. Reconciliation (standing check 3) proposes the
  migration per project; Docker resources are deleted only after verification, only the project's
  own, never with a global prune. New `keel-parallel reap-worktrees`, dry by default. Docker stays
  the full path without Parallels.
- Alternatives considered: one VM per project (rejected: repeats the stack); migration inside the
  reconciliation (rejected: it would block all work on a long task); a machine-level preference file
  (rejected: detection is enough, and each project gets its own OK).
- Consequence: `scripts/keel-site` is a contract, like `scripts/keel-doctor`. Pilot run 2026-10-31
  on `woo-redsys-gateway-light`, two sites on `keel-development`, same tree on Docker for comparison:
  floor 41 unit, 410 integration, 67/67 e2e; ceiling 41, 410, 63/67, the same 4 a11y failures on
  Docker. API + licence manager + client updated through the real updater with isolation intact,
  after the user warned that isolation must not cut sites off. The public tunnel was then measured with the
  user's OK: forged notification refused, URL restored, tunnel closed. Host-browser access to named
  sites stays unmeasured and the reference says so. Linked clones are evidenced only by SupportAI's script. The user then ordered v7.4.0 ("publicamos a un
  7.4") and asked that no dead traces be left, which became a SKILL.md rule after 253 worktrees were
  retired for 113 GB.

## D-043 — Cleanup is a contract clause; a machine-wide sweep is only the safety net (2026-11-01)

- Decision: whoever creates a worktree, machine, clone, site or tunnel removes it as soon as its use ends, in the same session. The clause lives in the lock block, SKILL.md, the integration transaction and the machines contract, which covers Parallels and Docker alike. `keel-parallel sweep` covers sessions that die first.
- Why: the user found 40 abandoned worktrees in one project after the dead-traces rule existed, and that session called its answer "a permanent rule" although nothing outside its chat changed. The rule fired at sprint close, which a dead session never reaches.
- Sweep limits: removes only clean, idle worktrees with no live process and commits held by a branch, because the commits survive. Machines are never deleted by a script: every machine without a valid lease is reported until the user decides.
- Alternatives considered: an idle threshold for VMs (rejected: on this machine it flagged none, and it lets test machines accumulate); launchd (rejected: session-start runs where sessions run, and can tell the session what it found).
- Consequence: the lock block changed, so projects refresh it through lock freshness. No version bump or changelog entry: none was ordered. Docker reporting is tested with fakes only; the daemon was stopped.

## D-044 — An idle queue rests; every machine keeps a rebuild recipe (2026-11-10)

- Context: issue #30 measured ten chained sessions in 3.5 h, nine finishing nothing, because every pending slice waited on a person and the launcher had no verdict for "nothing to do" (`Handover: blocked` even degraded to a fire). Separately the user asked that a VM or Docker stack lost to a system reinstall be rebuildable quickly by an assistant, and that the recipe be mandatory and kept current.
- Decision: REST becomes the third launcher verdict. The launcher reads `queue.workable` from `docs/.keel/plan.json` (slices gain `waiting_on`), falling back to `Handover: blocked|idle` with no plan; an idle-link breaker rests after two fires from sessions that committed only bookkeeping. The launch uses `exec claude`. Every project that uses a machine keeps `docs/machines/recipe.md`; keel-verify fails a machine-definition commit the recipe does not contain; reconciliation standing check 4 writes it from the running machine where missing (not declinable). Correction the same day, on the user's instruction: everything lives in each repository under `docs/machines/` (recipe, configuration files, provisioning scripts, and the shared VM's base layer at its `keel-base-rev`); nothing a machine depends on may sit in a temporary directory or only beside the VM. Machine disks stay in the host's persistent directory (`~/Parallels/`, Docker's data directory).
- Alternatives considered: trusting the hand-off label alone (rejected: labels were the measured failure, `blocked` was already mislabelled often enough to be degraded); closing finished windows from a script (rejected earlier, "Designs measured and rejected"); one recipe per project including the whole shared VM (rejected: N copies of one VM drift apart).
- Consequence: released as v7.6.0 on the user's instruction ("creas la release 7.6.0", 2026-11-10), with the Table 3 row. The REST path is specified and linted, not yet run on a real chain.

## D-045 — PHP 8.2–8.5, merged branches deleted, bot PRs swept every 24 hours (2026-11-25)

- Context: the user set three standing rules: all PHP must run at least on 8.2 through 8.5; a branch merged and no longer needed is deleted, never accumulated (this repo held five merged local branches); and pull requests opened by forge bots (Dependabot on GitHub) are merged so they do not pile up, checked at session start but only when 24 hours have passed since the last check, so chained sessions do not repeat it.
- Decision: SKILL.md gains "PHP compatibility" (floor 8.2, ceiling 8.5, never narrower without a D-entry; declared in headers and `composer.json` with `config.platform.php` 8.2; PHPCompatibility `testVersion 8.2-` and tests on both ends) and a Git-flow bullet on deleting merged branches. `references/keel-maintenance.md` gains the bot-PR sweep (stamp `.keel-bot-prs-check`, an unconditional `.gitignore` entry) and the branch-hygiene pass. The lock block carries the branch and PHP lines. `tests/lint-release.py` check 20 guards all of it.
- Correction the same day, on the user's instruction: 8.2–8.5 is the default for distributed code, not a fixed floor. The range is asked in Phase 1 and recorded on a new card line `PHP range:`; wider (down to 7.x) is welcome, and code for one client may target only that server's version.
- Bot PRs never reach `main`: one targeting `main`/`master` is retargeted to `develop`, and `dependabot.yml` gets `target-branch: "develop"`, because the Git-flow rule leaves `main` to the user. Red or conflicted PRs are not merged; they are reported.
- Alternatives considered: one stamp shared with `.keel-update-check` (rejected: that stamp is defined as one line); deleting unmerged stale branches by age (rejected: it can destroy work; they are reported instead).
- Consequence: no version bump or changelog entry, none ordered. The lock-block text changed under the v7.6.0 stamp, so projects only pick it up at the next release's lock refresh; that release needs a MANIFEST Table 3 row (gitignore entry, `target-branch`, the `PHP range:` card line asked where missing, lock refresh).

## D-046 — Housekeeping: delete what can be rebuilt, report what the user must judge (2026-11-25)

- Context: asked what else accumulates, measurement on the user's Mac found 3.7 GB of Playwright browsers (14 builds), an 8 GB npm cache, 4 GB of Claude Code session history, eight release zips in `dist/`, and the forge's automatic deletion of merged branches turned off here. The user ordered all of the proposals in ("Pues mete todo").
- Decision: `references/keel-maintenance.md` gains a housekeeping pass in the bot-PR 24-hour window. Rebuildable things are deleted (unused Playwright builds, package caches past 2 GB, earlier `dist/` artifacts); things that may hold work or need judgment are reported (PRs idle 14 days, stashes, orphan processes, one-off scheduled tasks, unused dependencies, dead code). Assistant history is only proposed, never deleted. `keel-verify` fails `docs/PROGRESS.md` above 200 lines; earlier release records move to `docs/archive/releases/`. Released in v7.7.0 with D-045 (linter check 21).
- Alternatives considered: deleting stashes and idle PRs by age (rejected: both can hold unintegrated work); a global `docker system prune`-style cache wipe (rejected: it hits other projects' live state, D-042).
- Correction 2026-11-26, measured: with "Automatically delete head branches" on, merging the v7.7.0 release PR (#32, head `develop`) deleted `develop` on GitHub. It was re-pushed from the local copy (same commit `dce59b3`), the setting turned off, and the rule now enables it only where `develop` and `main` are protected; Phase 7 checks `develop` exists after the release PR merges. The tag waits for this fix to reach `main`, so v7.7.0 never ships the destructive version.

## D-047 — One generated status file, and a push that refuses to leave it stale (2026-12-27)

- Context: the user reported that asking which version is in progress or whether a release is due takes the agent a long time, asked for one file that answers it, approved the proposal, and added that it must be locked so it is always current. They will also open one agent at the root of all their repositories and ask for the state of each.
- Decision: `docs/STATUS.md` is generated by `scripts/keel-status` (canonical `keel/scripts/keel_status.py`) from tags, commits, sprints, `docs/PROGRESS.md` and the changelog, so staleness is a comparison. Five barriers: the `pre-push` hook, `keel-close`, `keel-verify`, the stop hook, and session start with standing check 5. The printed output is always computed live. `--all <dir>` gives one row per repository.
- It is written on the integration branch only, because every parallel branch would otherwise conflict on it.
- A wait stops blocking a release only with the literal mark `accepted (D-0XX)`, which records the user's own acceptance. The first version accepted any cited decision; run over the user's repositories, many waits cite one to say the item must be fixed, so it would have answered YES wrongly.
- The user approved the layout in Spanish, so this repository sets `Status language: Spanish`; the default stays the docs language.
- Alternatives considered: a file the agent maintains (rejected: that is what drifts); refreshing it in a commit hook (rejected: a commit cannot contain its own entry, and amending from a hook breaks rebases); a CI check only (rejected: it reports after the stale file is already published).
- Consequence: no version bump or changelog entry, none ordered. The lock-block text changed under the v7.7.0 stamp, so projects pick it up at the next release, which needs its `MANIFEST.md` Table 3 row. This repository's own verdict is NO until the user decides on S-011.
- Not checked: Windows; the barriers in `keel-close`, `keel-verify` and the stop hook are contracts each project generates, and only the script and the `pre-push` hook were run here.

## D-048 — Three old pending items accepted as not blocking; v7.8.0 ordered (2026-12-27)

- Context: the first generated status of this repository said NO for three items open across several releases: S-011 (parallel-development acceptance, open since v7.0.0), its real writing-backend smoke run, and host-browser access to named sites on `keel-development`. The user was asked whether to accept the three so they do not block, and to prepare v7.8.0, and answered yes.
- Decision: the three stay open and carry the mark `accepted (D-048)`. The next version is v7.8.0, minor: a new required file, script and hook, compatible with existing projects.
- Alternatives considered: closing S-011 (rejected: its acceptance has not been run); holding the release until it is (not chosen by the user).
- Consequence: the acceptance covers these three items only. Capability-gated serial fallback for model writing stays as D-037 left it.

## D-049 — Two measured defects in v7.8.0's status file, fixed; a third was retracted at source
- Date / phase: 2026-12-31 · maintenance, sprint 10 / S-016
- Decision: fix `keel/scripts/keel_status.py` so that (1) the integration branch is found by its REAL
  name whatever its case, with `git config keel.integrationBranch` honoured first, and (2) any
  `docs/sprints/sprint-*.md` is read, not only numbered ones. **No version bump and no changelog
  entry:** the user ordered the fix on 2026-12-31; publishing it is a separate order he has not given.
- Why: found by using v7.8.0 on his own MCP Content Manager repository the day after it shipped, and
  measured there (that project's D-446, D-447, L-156). The first defect is the serious one and it
  fails toward green: probing `refs/heads/develop` in lower case RESOLVES against a branch named
  `Develop` on a case-insensitive filesystem, so the function returned a string that never equalled
  the branch the repository was on, and `--commit` refused while `--check` and `--pre-push` exited 0
  — four of the five barriers the release advertises reporting success while protecting nothing. The
  second silently empties "In progress" and the unfinished-slice blockers wherever sprints are not
  numbered (measured: 0 of 30+ files matched), leaving the verdict resting on `Release blockers:`
  alone. Neither is visible in THIS repository, which is why the fixtures never caught them: the
  branch here is `develop` and the sprints are numbered.
- Alternatives rejected (and why): matching the candidate with an exact `for-each-ref` pattern alone
  — on a case-sensitive filesystem `develop` would simply miss and the search would fall through to
  `main`, writing the status file on the RELEASE branch, which is worse than refusing; patching the
  copy in the reporting project — Table 1 row 3 requires it byte for byte and the patch would be lost
  at the next update.
- Not checked: no mutant was run against the green (the three reds were each observed first, which
  is the evidence the rule asks for); the case-sensitive-filesystem reasoning is argued from the
  source and not executed on such a machine; `--all <dir>` was not exercised over a repository whose
  branch is `Develop`; and the rest of the file was not audited — the defects came from using it.
- One papercut reported and NOT fixed here, because it is outside what was ordered: running
  `python3 -m unittest discover -s tests` writes `keel/scripts/__pycache__`, and
  `tests/lint-release.py` then FAILS the tree as unreleasable over exactly those two `.pyc` files.
  Running with `-B` (or `PYTHONDONTWRITEBYTECODE=1`) avoids it, and the caches this session created
  were deleted. A one-line change to however the suite is invoked would close it for good.
- Supersedes: none

## D-050 — The stop hook counts the plan's queue, as the launcher does
- Date / phase: 2027-01-02 · maintenance, sprint 11 / S-017
- Decision: rule 2 of `scripts/keel-stop-hook` reads `queue` from `docs/.keel/plan.json`, and
  `## Open items` only where there is no readable plan. Chain-check row 7d and a linter check hold it.
  **No version bump and no changelog entry:** the user ordered the fix, and a release is his order.
- Why: two lists for one question. In SupportAI the launcher rested and the hook then blocked the same
  session, whose remedy (a close-out) had just been completed.
- Alternatives rejected (and why): marking each question to the user in `## Open items` with a parked
  phrase — it depends on the wording of every bullet, and the contradiction would come back.
- Not checked: the hook is generated in each project, so existing projects keep theirs until they
  reconcile to a release that carries this; only SupportAI's was changed and tested.
- Supersedes: the "nothing else" clause of the v5.15.2 queue rule, for projects with a plan.
