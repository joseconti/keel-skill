# STATUS — Keel (the skill itself)

> Generado por scripts/keel-status. No se edita a mano: una copia desfasada se rechaza al hacer push.

## ¿Se puede lanzar versión?

**SÍ, no hay bloqueos conocidos.**
Propuesta: v7.8.1 (patch, cambios: 2). El número lo decide el usuario.

SÍ significa que se puede empezar la release; las comprobaciones completas se pasan igualmente antes de publicar.

## En qué se está trabajando

- Sprint 6: Keel v7.0.0 — safe rolling parallel development with isolated workers and serialized integration
  - S-011 Implement the approved parallel-development action plan and major-version migration: esperando: a real isolated writing backend to run the acceptance, accepted (D-048)

Siguiente: **publishing v7.8.1 is the user's order to give.** It would also carry the stop hook reading the plan's queue (S-017, D-050). The first downstream project to reconcile (MCP Content Manager, 2026-12-31) found two real defects in v7.8.0's status file and they are FIXED on `develop` (S-016, D-049): the integration branch is now found by its real name whatever its case, with `keel.integrationBranch` honoured first, and any `sprint-*.md` is read rather than numbered ones only. Until a release goes out, every project on v7.8.0 whose integration branch is not all lower case has a status file that **cannot be written while all three of its modes exit 0** — which is why this is worth a release rather than a wait. That project is holding its `Keel baseline:` at v7.7.0 and has the whole thing recorded in its D-446.

## Hecho y sin publicar (desde v7.8.0)

- f727946 · 2027-01-02 · fix(S-017): the stop hook counts the plan's queue, as the launcher does (D-050)
- 9beed64 · 2026-12-31 · fix(S-016): the status file finds the real branch name and reads every sprint file

## Versiones publicadas (79)

| Versión | Fecha | Resumen |
|---|---|---|
| v7.8.0 | 2026-12-27 | One generated file answers which version we are on and whether a release is due |
| v7.7.0 | 2026-11-26 | Every project that writes PHP has a declared PHP range |
| v7.6.0 | 2026-11-10 | REST, a third launcher verdict: chaining no longer loops on empty sessions |
| v7.5.0 | 2026-11-01 | Cleanup contract in the lock block |
| v7.4.0 | 2026-11-01 | Parallels as the playground host |
| v7.3.2 | 2026-10-18 | Parallel workers no longer run test suites |
| v7.3.1 | 2026-10-17 | The session clock measures parallel development |
| v7.3.0 | 2026-10-16 | Claude Code agent teams are always enabled |
| v7.2.0 | 2026-10-13 | Inbound tunnel (`references/inbound-tunnel.md`) |
| v7.1.0 | 2026-10-07 | Static-analysis runs that fail before analysing their target now have an explicit `BLOCKED — ENVIRONMENT`… |
| v7.0.0 | 2026-10-07 | Cross-worktree coordination now uses a shared POSIX file lock in the canonical Git common directory and a… |
| v6.6.0 | 2026-10-07 | Planning now distinguishes approved scope, current unbuilt scope and elapsed work |
| v6.5.0 | 2026-10-05 | A browser MCP costs one browser per session, so it is configured, shared and cleaned up by rule |
| v6.4.0 | 2026-10-02 | Mandatory remaining-time projection at every session close |
| v6.3.0 | 2026-09-23 | New `references/security-audit.md`: a six-step run |
| v6.2.0 | 2026-09-19 | The tool registry's Codex `start` row carries `--sandbox danger-full-access` |
| v6.1.0 | 2026-09-18 | New generated artifact: `scripts/keel-tools/<tool>.sh`, one row file per accepted assistant |
| v6.0.0 | 2026-09-16 | New cross-cutting UNBREAKABLE section in `SKILL.md`, "Session time — measured, never remembered", plus an… |
| v5.21.0 | 2026-09-15 | New cross-cutting UNBREAKABLE section in `SKILL.md`, "Sprints are the ledger of all work", plus an operating… |
| v5.20.0 | 2026-09-08 | One launch per SESSION, alongside one per hand-off |
| v5.19.2 | 2026-08-29 | The mtime probe PARSES the porcelain line instead of slicing it |
| v5.19.1 | 2026-08-29 | The option shown to the user now names one |
| v5.19.0 | 2026-08-23 | New universal anti-pattern 12s |
| v5.18.0 | 2026-08-22 | `scripts/keel-stop-hook`'s output is UNCHANGED |
| v5.17.0 | 2026-08-21 | `docs/sprints/sprint-<N>.md` gains YAML frontmatter as its data |
| v5.16.0 | 2026-08-18 | New project-card line `CI runs on:` |
| v5.15.2 | 2026-08-18 | Rule 2 cedes on the same condition rule 1 does |
| v5.15.1 | 2026-08-16 | The remedy the block offered is the thing this skill forbids |
| v5.15.0 | 2026-08-16 | `scripts/keel-stop-hook`, generated at the Phase 5 scaffold on EVERY project |
| v5.14.0 | sin tag | `scripts/keel-close`, generated at the Phase 5 scaffold on EVERY project |
| v5.13.0 | 2026-08-09 | scripts/keel-chain-check, generated at the Phase 5 scaffold on any project whose card is not Chaining… |
| v5.12.0 | 2026-08-04 | The aesthetic was requested in adjectives |
| v5.11.0 | 2026-08-04 | New project-card line `Test-first policy:`, asked ONCE at Phase 2 §4e |
| v5.10.3 | 2026-08-04 | New contract point 6a — the Terminal command is never an interpolated string |
| v5.10.2 | 2026-08-02 | The session's role at close is now exactly two mechanical steps |
| v5.10.1 | 2026-08-02 | The list of things that may stop a chain is CLOSED, and has four entries |
| v5.10.0 | 2026-08-01 | The recommendation is no longer fixed |
| v5.9.0 | 2026-07-31 | The recommended `.claude/settings.local.json` gains an `allow` block for the forge's conversational surface |
| v5.8.1 | 2026-07-31 | The lane is released at the CLOSE-OUT, not "on exit" (UNBREAKABLE) |
| v5.8.0 | 2026-07-31 | A sprint kickoff sweeps the forge before it plans anything |
| v5.7.0 | 2026-07-31 | The continuation file is written at EVERY sprint close, unconditionally (UNBREAKABLE) |
| v5.6.0 | 2026-07-31 | "Work never lives only on this machine" — a new UNBREAKABLE cross-cutting section in `SKILL.md`, and Question… |
| v5.5.2 | 2026-07-30 | A session NEVER composes the launch itself — it runs `scripts/keel-continue`, or it prints the prompt… |
| v5.5.1 | 2026-07-30 | Fan-out workers run under `--permission-mode auto`, never `bypassPermissions` (UNBREAKABLE) |
| v5.5.0 | 2026-07-30 | `references/notifications.md` — out-of-band notification, so a stop reaches a human |
| v5.4.1 | 2026-07-30 | The fan-out gains its dispatch command, which v5.4.0 specified everything around and never wrote |
| v5.4.0 | 2026-07-30 | The environment preflight probes the `claude` command instead of assuming it |
| v5.3.3 | 2026-07-30 | The conformance sweep was reading its own previous output |
| v5.3.2 | 2026-07-30 | `start` names the CLI as its fourth requirement |
| v5.3.1 | 2026-07-30 | `scripts/keel-handoff-verify` was required by the manifest and absent from the reference that builds it |
| v5.3.0 | 2026-07-29 | `docs/continuation-prompt.md` — the continuation file |
| v5.2.0 | 2026-07-29 | A canonical fan-out rule |
| v5.1.0 | 2026-07-29 | Video and trace are the evidence on every browser surface |
| v5.0.0 | 2026-07-28 | `references/test-automation.md` — the protocol that keeps the user out of the test-runner seat. It defines… |
| v4.0.0 | 2026-07-27 | `references/anti-patterns.md` — the known-traps catalogue, loaded at Phase 1 the moment the project type is… |
| v3.5.0 | 2026-07-27 | `SKILL.md` — the documentation principle now covers created, modified and removed surfaces |
| v3.4.0 | 2026-07-19 | `SKILL.md` — new cross-cutting contract "Build assets — source first, minified for production", plus its… |
| v3.3.0 | 2026-07-17 | `references/assistant-config.md` gains "Model binding — abstract roles, concrete models per project" |
| v3.2.1 | 2026-07-17 | Phase 7: a forge release that publishes downloadable assets is verified AFTER publishing, never assumed |
| v3.2.0 | 2026-07-17 | `references/guide-theme.md` — the complete consumption mechanism for the canonical theme (public repo… |
| v3.1.0 | 2026-07-16 | `guide-qa` — the eighth verifier subagent (`references/assistant-config.md`) |
| v3.0.0 | 2026-07-16 | The portability lock is dual, always (`references/project-state.md`) |
| v2.1.0 | 2026-07-16 | The handoff directory is exclusively Design's delivery — wholesale-replaceable, always (handoff contract, new… |
| v2.0.0 | 2026-07-16 | `references/keel-maintenance.md` — the update check, its 24-hour throttle, the lock-freshness check, version… |
| v1.13.0 | 2026-07-16 | Vague-idea onramp (Phase 1 step 1) — a vague idea is a valid entry |
| v1.12.1 | 2026-07-16 | Update-check throttle — at most one remote check per 24 hours per project |
| v1.12 | 2026-07-16 | `MANIFEST.md` — the parity manifest: one file that says what a Keel project must contain, and which skill… |
| v1.11.0 | 2026-07-16 | The `CLAUDE.md` lock now opens every session: step 1 is reading the FULL SKILL.md |
| v1.10.0 | 2026-07-16 | Native Claude Code project configuration — the optional Claude config package (`references/claude-config.md`) |
| v1.9.0 | 2026-07-15 | Confidential data never reaches Git (cross-cutting, UNBREAKABLE) |
| v1.8.0 | 2026-07-15 | Execution discipline in the `CLAUDE.md` lock |
| v1.7.0 | 2026-07-13 | Estimation & budget — AI-time based |
| v1.6.0 | 2026-07-10 | Token economy — everything Keel creates defaults to English (READ FIRST) |
| v1.5.0 | sin tag | Output language & internationalization contract (English by default, always) |
| v1.4.0 | 2026-07-05 | Real functional verification as a cross-cutting principle: whenever the project can be run, a runnable… |
| v1.3.0 | sin tag | New cross-cutting reference `references/project-state.md` — the living state system, created at the first… |
| v1.2.0 | 2026-07-03 | Accessibility as a cross-cutting, non-negotiable concern applied on every platform and designed in from the… |
| v1.1.0 | 2026-05-18 | Phase 8 Technical SEO & AEO: complete, verifiable spec for the full site-wide file set. - `robots.txt` with… |
| v1.0.0 | 2026-05-17 | Full idea-to-release multi-phase workflow with on-demand phase reference loading (progressive disclosure) |
