# AGENTS.md: kritva-mind

Guidance for AI coding agents and contributors. The program rules live in kritva-program (`AGENTS.md`, `v2/planning/ACCEPTANCE_STANDARD.md`); this file adds the rules for this repository.

## 1. Scope

Kritva Mind owns: the Mind request, context and result contract: inputs, context identity, output schema, uncertainty and error reporting, cancellation and deterministic validation. It does not own: sensing (kritva-sense), motion (kritva-motion), skill orchestration (kritva-skill), and the platform foundation (kritva-core). Respect these boundaries: depends on Core and Sense contract versions; must not import Sense internals.

## 2. Program rules that apply here

1. This repository reports facts; the program repository decides baseline, weights, approvals and gates. A commit here never creates credit.
2. Software acceptance (tests, simulation, mocks, versioned interfaces) is never described as hardware or safety validation.
3. No empty folders, no placeholder tasks, no invented owners or dates. Add `src/` and other folders only when a real task needs them.
4. Interfaces are contract-first and versioned. A breaking change needs a new MAJOR version, a changelog entry and an approved decision.

## 3. Commits and pull requests

- Commit header: `type(scope): summary` (feat, fix, docs, refactor, test, build, ci, chore, perf, revert, security), at most 90 characters; an optional `[KOS-MIND-NNN]` suffix must match the footer.
- Exactly one footer line, `Task: KOS-MIND-NNN` or `Tasks: KOS-MIND-NNN, KOS-MIND-NNN`; a docs or chore commit that implements no task uses `Tasks: None (reason)`. Check with `python3 scripts/security/check_commit_format.py --range origin/main..HEAD`.
- Merge method is a merge commit (kritva-program D-053). PRs use `.github/PULL_REQUEST_TEMPLATE.md`.
- Never add a `Claude-Session:` trailer or a claude.ai session link to a commit. `commit-message-check` blocks them.
- Open a PR; do not push to `main`. Required checks (the `main` ruleset, read 2026-12-22): secret-scan, commit-message-check, pr-acceptance-gate, readme-check and unit-tests. D-061 set the first three.

## 4. Secrets

Never commit credentials, tokens, keys or production data. If one is committed by mistake, tell the Security Owner at once; removing it later does not make it safe.

## 5. Tests

`make check`, `make lint`, `make test-unit`, `make test-integration`, `make test-regression`, `make docs-check`. An unimplemented target exits 3 (NOT_IMPLEMENTED); do not edit a target to exit 0 to make a gate pass. A fixed defect adds a regression test.

Before you push, run `git fetch origin` and `make preflight`. It runs `make check`, `make docs-check`, `make check-readme` and the README checker tests, the commit checks and the static PR gate over your branch commits, `make lint` and `make test-unit`, keeps going after a failure and lists every failed step. `make hooks-install` (once per clone) makes `git push` run it; `make preflight-hook-off` turns that off in a clone and `git push --no-verify` skips it once. It does not run `secret-scan` or the PR gate's remote rules, and it does not replace CI. Do not claim a check passed unless you ran it.

## 6. Tags and milestones

Release tags are annotated SemVer (`vMAJOR.MINOR.PATCH`), created only after the approved merge. A milestone closes only through an approved `COMPLETION_RECORD.md`; a tag or a merge does not close it.

## 7. README changes

Run `make check-readme` after editing README.md. It is a structural check only (metadata fields, topic headings, relative links, placeholders); it does not show that the content is accurate, so review the content against the repository as well.
