# kritva-mind

> Contract repository for the Mind request, context and result contract of the Kritva OS V2 plan. It holds the draft contract (contract version 0.1.0, PROPOSED: JSON Schemas and examples), a standard-library validator for it with a command line and unit tests (task KOS-MIND-002, in progress, not accepted), acceptance criteria, planning records and pull-request checks. There is no reasoning provider, memory backend or other runtime, and no stable release. The visibility class of this repository is PUBLIC (D-063).

| Property | Value |
|---|---|
| Project | KritvaOS (Kritva OS V2) |
| Repository | `KritvaOS/kritva-mind` |
| Repository Type | Capability (draft contract and its validator; no runtime) |
| Visibility Class | PUBLIC (owner decision D-063 in kritva-program; it is an exception to the D-039 recommendation of PRIVATE, and no release review is recorded) |
| GitHub Setting | PUBLIC, the same as the class (D-063 in kritva-program keeps this repository public and takes it out of the return-to-private plan); OWNER-ATTESTED: no independent check of the setting and no verification date is recorded here |
| Lifecycle Status | PLANNING (governance baseline, draft contract, validator in progress) |
| Repository Owner | Project owner (role; see section 15) |
| Security Owner | Security Owner role ([SECURITY.md](SECURITY.md)) |
| Architecture | Proposed only ([ARCHITECTURE.md](ARCHITECTURE.md) stays PROPOSED, not approved): the contract task KOS-MIND-001 was accepted by the owner on 2026-11-10 with seven criteria waived ([COMPLETION_RECORD.md](COMPLETION_RECORD.md)); acceptance is a repository statement and weight and credit are decided in kritva-program |
| Milestones | [planning/MILESTONE.md](planning/MILESTONE.md) and [planning/MILESTONE_STATUS.md](planning/MILESTONE_STATUS.md) |
| Tasks | [planning/TASKS.md](planning/TASKS.md) |
| Acceptance Criteria | [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) |
| Status Reporting | [status/status.json](status/status.json) (schema 2.0) and the generated progress view [status/STATUS.md](status/STATUS.md) (see section 10) |
| License | [LICENSE](LICENSE) (Apache License 2.0; see section 17 for an open question) |

This README follows the Kritva README standard ([`common/readme/README_STANDARD.md`](https://github.com/KritvaOS/kritva-standard/blob/main/common/readme/README_STANDARD.md) in [kritva-standard](https://github.com/KritvaOS/kritva-standard)). It is a navigation map; the documents it links own the detail.

## 1. Purpose and Scope

Kritva Mind is the part of Kritva OS V2 that will own the Mind request, context and result contract. Today this repository holds the draft contract and a validator for it; it runs no inference.

**This repository owns** (as planned): the Mind request, context and result contract: inputs, context identity, output schema, uncertainty and error reporting, cancellation and deterministic validation.

**This repository does not own**: sensing (kritva-sense), motion (kritva-motion), skill orchestration (kritva-skill), and the platform foundation (kritva-core).

**Implementation state.** IMPLEMENTED: the governance baseline: the planning records under [planning/](planning/), the acceptance criteria, the pull-request workflows and their scripts, the commit-message checker with its tests, and the `Makefile` structure check. ACCEPTED in this repository, with waivers: task KOS-MIND-001 (owner acceptance in chat, 2026-11-10, against [COMPLETION_RECORD.md](COMPLETION_RECORD.md); preview tag `v0.1.0`; see [planning/TASKS.md](planning/TASKS.md)). Its contract schemas under [contract/](contract/README.md) carry contract version 0.1.0, which is PROPOSED (a preview, not a stable interface) and the architecture ([ARCHITECTURE.md](ARCHITECTURE.md)) stays PROPOSED. IN PROGRESS, not accepted: a standard-library contract validator (`src/kritva_mind/`: a limited JSON Schema 2020-12 validator, the semantic rules of `contract/SEMANTICS.md`, strict JSON loading and the command line `python3 -m kritva_mind validate`) with unit tests under `tests/validator/` that `make test-unit` and the `unit-tests` workflow run, for task KOS-MIND-002, started on the owner's instruction before the KOS-MIND-001 completion record; it validates the draft contract and earns no credit. NOT YET IMPLEMENTED: integration and regression gates, a reasoning provider, a memory backend and any release. Source folders are added only when a real task needs them, so their absence is intended and is not a defect.

## 2. Position in the KritvaOS Ecosystem

Kritva Mind is one of the capability repositories planned for Kritva OS V2, next to the other capability repositories and above the platform foundation (kritva-core). It is planned and tracked from [kritva-program](https://github.com/KritvaOS/kritva-program). The roster, order and dependencies of repositories are owned by kritva-program (`v2/planning/repo-pipeline.json`), not by this README. Boundaries: sensing (kritva-sense), motion (kritva-motion), skill orchestration (kritva-skill), and the platform foundation (kritva-core).

## 3. Architecture

A design proposal exists in [ARCHITECTURE.md](ARCHITECTURE.md); it is not approved and is not an interface other repositories may rely on. The architecture and contract are the subject of task KOS-MIND-001, which the owner accepted on 2026-11-10 with seven criteria waived (see [COMPLETION_RECORD.md](COMPLETION_RECORD.md)); its criteria are in [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) section 3. The architecture document stays PROPOSED, contract 0.1.0 is a PROPOSED preview, and nothing in the planning files is an interface that other repositories may rely on. Interfaces are intended to be contract-first and versioned independently of program phases ([AGENTS.md](AGENTS.md)). Mind describes requests and results of inference; deterministic validation of a result schema is a software property and does not show that a result is correct, safe or fit to command a robot.

## 4. Documents to Read First

Role first, then the status the document declares. A label is a role, not an approval; where a document does not declare a status in its header, none is shown here.

| # | Document | Label, status | What it answers |
|---|---|---|---|
| 1 | [AGENTS.md](AGENTS.md) | AUTHORITATIVE for the rules for agents and contributors in this repository; in force | Scope, boundaries, commits, tests, tags |
| 2 | [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) | AUTHORITATIVE for the acceptance criteria of KOS-MIND-001; the task was accepted on 2026-11-10 with seven criteria waived ([COMPLETION_RECORD.md](COMPLETION_RECORD.md)); the file's own header still reads proposed and is not edited here; no weight or credit here | What the first task satisfied or had waived |
| 3 | [planning/TASKS.md](planning/TASKS.md) | AUTHORITATIVE for this repository's task inventory (proposed registry, PD-004) | Which tasks exist and their status |
| 4 | [planning/MILESTONE.md](planning/MILESTONE.md) | REFERENCE: generated from kritva-program; dates are proposed targets, not approved | Proposed milestones |
| 5 | [planning/MILESTONE_STATUS.md](planning/MILESTONE_STATUS.md) | REFERENCE: the repository's own record, as of the governance baseline commit | Milestone status and evidence |
| 6 | [planning/REVIEW_CHECKLIST.md](planning/REVIEW_CHECKLIST.md) | AUTHORITATIVE for the pull-request review list | What a reviewer checks |
| 7 | [planning/GIT_COMMIT_STEP.md](planning/GIT_COMMIT_STEP.md) | REFERENCE | How to branch, commit, check, merge and tag |
| 8 | [planning/CHANGELOG.md](planning/CHANGELOG.md) | REFERENCE | What changed |
| 9 | [CONTRIBUTING.md](CONTRIBUTING.md) | AUTHORITATIVE for contribution steps | How to contribute |
| 10 | [SECURITY.md](SECURITY.md) | AUTHORITATIVE for vulnerability reporting (route tested 18 October 2026, owner-attested) | How to report a vulnerability |
| 11 | [ARCHITECTURE.md](ARCHITECTURE.md) | PROPOSED: design proposal for KOS-MIND-001; not approved | Subsystems, data flow, open decisions |

## 5. Repository Structure and File Responsibilities

Labels: INPUT is edited by hand and read by a tool or review; GENERATED is written by a tool and never edited; EVIDENCE supports a claim; AUTHORITATIVE owns a rule; REFERENCE governs nothing. A label is a role, not an approval.

| Path | Content | Label, status | Notes |
|---|---|---|---|
| [planning/](planning/) | Tasks, milestones, milestone status, review checklist, commit step, changelog | MIXED: planning records | Governs execution and acceptance |
| [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) | Criteria and test gates for KOS-MIND-001 | AUTHORITATIVE; PROPOSED | Accepted criteria are never edited; a change is a new version |
| [scripts/](scripts/) | `docs_check.py` (link check), `pipeline/pr_gate.py` (PR gate), `security/` (commit checkers), `check_readme.py` (README check), `check_conflict_markers.py` (merge-conflict markers in changed files), `check_action_pins.py` (every workflow `uses:` pinned to a commit SHA) | INPUT; IMPLEMENTED | `pipeline/` and `security/` are protected paths of the gate |
| [tests/](tests/) | `commit_message_check/` (commit checker tests), `conflict_marker_check/` (conflict-marker checker tests), `action_pin_check/` (action pin checker tests), `gate_file/` (PR gate file tests), `readme_check/` (README checker tests) and `validator/` (validator unit tests) | EVIDENCE; IMPLEMENTED | `validator/` tests the draft contract validator (KOS-MIND-002); the others test the checkers and the gate file |
| [.github/](.github/) | CODEOWNERS, pull request template, `kritva-gate.json` and five workflows | AUTHORITATIVE | `kritva-gate.json` configures the PR gate |
| [Makefile](Makefile) | Check targets; unimplemented gates exit 3 | INPUT; IMPLEMENTED | See section 11 |
| [AGENTS.md](AGENTS.md), [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), [LICENSE](LICENSE) | Rules, contribution steps, security policy, licence | AUTHORITATIVE | |
| [contract/](contract/) | Proposed JSON Schemas for the request, context and result (contract version 0.1.0) | INPUT; PROPOSED | Not accepted; `make test-unit` checks them only through the draft validator and the examples |
| [src/kritva_mind/](src/kritva_mind/) | Contract validator: limited JSON Schema 2020-12 validator, semantic rules, command line | INPUT; IN PROGRESS (KOS-MIND-002) | Standard library only; `python3 -m kritva_mind validate <request\|context\|result> FILE` and `python3 -m kritva_mind check <request-context\|result-request\|context-transition\|cancel> FILE ...` (cross-document rules) with `PYTHONPATH=src`; observations are checked against the Sense pin in `contract/COMPATIBILITY.md` unless `--sense-contract-version` is given |
| [examples/](examples/README.md) | Synthetic valid and invalid documents and `manifest.json` | EVIDENCE; PROPOSED | Checked by `make test-unit`; not evidence that the contract is correct |
| `include/`, `docs/`, `status/` | Interfaces, documentation, status report | NOT YET IMPLEMENTED (absent) | Added only when a real task needs them |

## 6. Toolchain and Development Workflow

| Tool | Purpose | Version | Check |
|---|---|---|---|
| Python 3 | Check scripts, PR gate, tests (standard library only) | 3.12.16 in CI; the scripts use only the standard library | `python3 --version` |
| GNU make | Convenience wrapper | any | `make --version` |
| Git | Branching and the commit checker | any | `git --version` |

There is no build, compiler or package toolchain: the validator is standard-library Python run from `src/` with `PYTHONPATH=src`, and nothing is packaged. Work follows [planning/GIT_COMMIT_STEP.md](planning/GIT_COMMIT_STEP.md): branch from an up-to-date `main`, commit with the format in section 12, run the checks, open a pull request.

```bash
make check          # check: required planning files exist; commit-message checker tests pass
make docs-check     # check: every relative Markdown link points to an existing file
make check-readme   # check: structural check of this README only
```

## 7. Dependencies and Interfaces

| Dependency | Direction | Kind | Contract | State |
|---|---|---|---|---|
| kritva-core | upstream | planned contract use; no Git submodule, build or runtime link | approved platform contract (planned) | PLANNED: no contract version is pinned and no source link exists |
| kritva-sense | upstream | planned contract use; no Git submodule, build or runtime link | versioned Sense contract (planned) | PLANNED: Sense publishes an approved contract 0.1.0 (see [contract/COMPATIBILITY.md](contract/COMPATIBILITY.md)); pinned in [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) section 2 as Sense contract 0.1.0 (tag `v0.2.0`); still no source or build link |
| kritva-skill | downstream consumer | planned contract use; no Git submodule, build or runtime link | uses the versioned Mind contract | PLANNED: no consumer exists |

No dependency is established. The planned dependencies come from the repository's plan (kritva-core (approved contract), kritva-sense (versioned Sense contract)); exact versions or commit SHAs are to be recorded in [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) when the contracts they refer to are approved. Only the Sense contract 0.1.0 is pinned there (an owner decision, not an integration); no Core version is pinned. Five kinds of relationship are kept apart: program ordering, Git submodule, source or build dependency, runtime integration, and governance or status reporting. A PLANNED dependency is not an integration that exists.

## 8. Milestones and Implementation Plan

Proposed milestones, from [planning/MILESTONE.md](planning/MILESTONE.md) (generated from kritva-program `v2/planning/milestones.json`; edit them there) and the status recorded in [planning/MILESTONE_STATUS.md](planning/MILESTONE_STATUS.md):

| ID | Program milestone | Status recorded here | Outcome (proposed) |
|---|---|---|---|
| V2-M0-MIND-001 | V2-M0 FOUNDATION | PROPOSED in the program plan; baseline merged, no completion record | Repository governance baseline merged: acceptance criteria, CI checks, CODEOWNERS, AGENTS.md. |
| V2-M1-MIND-001 | V2-M1 STUDIO | PROPOSED in the program plan; completion record approved and merged; preview tag `v0.1.0` exists | Mind request, context and result contract (task 001) reviewed and tagged v0.1.0. |
| V2-M2-MIND-001 | V2-M2 BUILD & ARTIFACT | PROPOSED | Schema validation, cancellation and error-path tests pass; gates implemented. |
| V2-M5-MIND-001 | V2-M5 EXECUTION | PROPOSED | Mind results reproducible in simulated execution. |
| V2-M8-MIND-001 | V2-M8 PRODUCTION | PROPOSED | Release and security review complete. |

The target dates are in [planning/MILESTONE.md](planning/MILESTONE.md); they are proposed targets, not approved dates and not delivery commitments (program decision PD-001). The status table is "as of the governance baseline commit" and may lag the repository (it shows the governance baseline as IN_REVIEW although the baseline change has since been merged). A milestone closes only through an approved completion record; a tag or a merge does not close it. The only completion record is [COMPLETION_RECORD.md](COMPLETION_RECORD.md) for V2-M1-MIND-001, approved by the owner in chat on 2026-11-06 under the interim roles of program decision D-047 (not independent review). The program has no Mind status source, so its own state for the milestone is unchanged.

## 9. Tasks and Acceptance Criteria

- **Where tasks live.** [planning/TASKS.md](planning/TASKS.md) lists the tasks (registry type `repo-tasks-md`, prefix `KOS-MIND`); the proposed task registry is program decision PD-004. Tasks are planning inventory with no weight and no credit until a separately approved baseline amendment.
- **Acceptance.** [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) holds the criteria and test gates; KOS-MIND-001 was accepted by the owner on 2026-11-10 against them, with seven criteria waived in [COMPLETION_RECORD.md](COMPLETION_RECORD.md), and a later task needs its own approval. Unimplemented gates are reported as NOT_IMPLEMENTED and are never counted as a pass. [planning/REVIEW_CHECKLIST.md](planning/REVIEW_CHECKLIST.md) is the review list.
- Work is not accepted because a commit or merged pull request exists, a check is green or a milestone says it is proposed. Interface and boundary changes, safety and security behaviour and dependency changes need human review ([AGENTS.md](AGENTS.md)).

## 10. Status Reporting and Program Integration

**Progress view.** [status/STATUS.md](status/STATUS.md) is a generated progress view: a bar of accepted weight, with execution, evidence, acceptance and release readiness kept apart. `scripts/progress_report.py` renders it from the pinned snapshot `status/program_snapshot.json`, which kritva-program writes (`tools/publish_repo_progress.py`, decision D-120). The `progress-check` workflow runs on pull requests and on pushes to main, runs `python3 scripts/progress_report.py --check` (read-only), and fails when the report and the snapshot differ or when the snapshot is more than 60 days old (kritva-program D-165). The view is a derived snapshot of the program and can lag it; it records no acceptance, and its figures are not repeated in this README (README standard, rule 4).

A `status/` directory holds `status/status.json` (schema 2.0), which reports facts only; this repository has no generator for it. The program tracks its tasks through the registry named in `.github/kritva-gate.json` (`planning/TASKS.md`, type `repo-tasks-md`). This repository reports facts only and earns no program credit; nothing in it adds baseline weight (kritva-program decides baseline, weights, approvals and gates).

| Dimension | Source record | Authority |
|---|---|---|
| Execution | the task status in [planning/TASKS.md](planning/TASKS.md); KOS-MIND-001 is IN_PROGRESS | The task owner records it |
| Evidence | none recorded: no CI run, test result or review record is cited as task evidence | Evidence is recorded at acceptance, by the author, and checked by another reviewer |
| Acceptance | [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md), the review record and the central approvals in kritva-program | The independent reviewer and the owner, never a status report |
| Release readiness | no stable release exists; the completion record for V2-M1-MIND-001 is [COMPLETION_RECORD.md](COMPLETION_RECORD.md) and the first preview tag `v0.1.0` exists (a preview, not a stable release) | The owner, through the central gates |

## 11. Build, Test, Regression and Validation

CI runs five workflows. `make check` is a local command and is not the same as CI.

| Workflow | Trigger | What it runs |
|---|---|---|
| `commit-message-check` | pull requests | the commit checker's unit tests, and the checker on the pull request's commits (rejects AI-session trailers and links only); then the conflict-marker checker's unit tests, and `scripts/check_conflict_markers.py` on the text files the pull request adds, modifies or renames (fails on a line that starts with `<<<<<<<` or `>>>>>>>`, and on `=======` between them); then the action pin checker's unit tests, and `scripts/check_action_pins.py` (fails when a `uses:` reference in `.github/` or an `action.yml` is not pinned to a full commit SHA with a version comment); then `tests/gate_file/test_gate_file.py` (the gate file lists the required checks, each produced by a job here) |
| `pr-acceptance-gate` | pull requests | `scripts/pipeline/pr_gate.py static` against `.github/kritva-gate.json`: report-only rules R01 commit format, R02 task exists and is open, R03 acceptance criteria changed, R04 protected paths, R05 completion record, R06 required workflows, R07 required approvals, R08 dependencies. REJECT fails the check; NEEDS_HUMAN and APPROVE pass it; it posts or updates a report comment and approves and merges nothing |
| `readme-check` | pull requests; push to `main` | the README checker's unit tests, then `python3 scripts/check_readme.py README.md` (structure, metadata and local links only; a required check in the `main` ruleset, read 2026-12-22), then `make docs-check` (relative links in every Markdown file) |
| `secret-scan` | push to `main`; pull requests; manual dispatch | gitleaks over the git history |
| `unit-tests` | pull requests; push to `main` | `make test-unit`, then `make lint`, on Python 3.12.16; a required check in the `main` ruleset, read 2026-12-22 (kritva-program `repo-pipeline.json` does not list it yet; changing that needs an owner-approved kritva-program pipeline update) |

| Command | Effect | Notes |
|---|---|---|
| `make check` | check | required planning files exist; the commit-message checker's unit tests and the gate file tests run; it does not run `docs-check`, the PR gate or any contract test |
| `make docs-check` | check | every relative Markdown link points to an existing file (not an anchor check) |
| `make check-readme` | check | structural check of this README only (metadata, topics, relative links, placeholders); a PASS does not show the content is accurate; not part of `make check` or CI |
| `make preflight` | check | the CI checks run locally: `make check`, `make docs-check`, `make check-readme` and the README checker tests, the commit checks and the static PR gate over your branch commits, `make lint` and `make test-unit`; lists every failure; run `git fetch origin` first; it does not run `secret-scan` and does not replace CI |
| `make hooks-install`, `make preflight-hook-off` | modify | `hooks-install` makes `git push` run `make preflight` in this clone; `preflight-hook-off` turns that off (`git push --no-verify` skips it once) |
| `make test-unit` | check | runs the validator unit tests (`tests/validator/`, standard library only); a PASS shows the draft validator and examples agree, not that the contract is right or safe; not a required check |
| `make lint` | check | the linter's own tests, then `scripts/lint.py` over `src/`, `scripts/` and `tests/` (syntax, unused and wildcard imports, bare except, mutable defaults, whitespace, no print outside the command line and no network or third-party import in the library); standard library only; a PASS is not a type check or a review |
| `make test-integration`, `make test-regression`, `make test`, `make acceptance` | placeholder | print NOT_IMPLEMENTED and exit 3: they check nothing and are never a pass |
| `python3 scripts/security/check_commit_format.py --range origin/main..HEAD` | check | the commit format of the commits on a branch (the PR gate runs the same check as rule R01) |

There is nothing to build. The schemas under `contract/` are proposed, and the only test of them is the draft validator run by `make test-unit` (KOS-MIND-002, in progress). A passing `make check` shows only that the listed files exist, that the commit checker's own tests pass and that the gate file lists the required checks. It does not show that a design is right, that a gate is closed or that anything is safe. `.github/kritva-gate.json` declares the five checks the `main` ruleset requires (`secret-scan`, `commit-message-check`, `pr-acceptance-gate`, `readme-check` and `unit-tests`, read through the GitHub API on 2026-12-22); it is the kritva-program manifest export for this repository (kritva-program D-237), and `tests/gate_file/` checks the list. [AGENTS.md](AGENTS.md) and [CONTRIBUTING.md](CONTRIBUTING.md) name the same five. The owner decided that `pr-acceptance-gate` is a required check in the `main` ruleset (PD-018, D-061); the owner states that it has been added to the `main` ruleset (D-069); that is OWNER-ATTESTED and not independently verified from this README.

## 12. Git Workflow and Review

Controlling statement ([AGENTS.md](AGENTS.md) section 3, the D-053 form): header `type(scope): summary` (types feat, fix, docs, refactor, test, build, ci, chore, perf, revert, security; at most 90 characters; an optional `[KOS-MIND-NNN]` suffix must match the footer), exactly one `Task:` or `Tasks:` footer line, and `Tasks: None (reason)` only on a docs or chore commit that implements no task; merge by merge commit; pull requests use `.github/PULL_REQUEST_TEMPLATE.md`. [CONTRIBUTING.md](CONTRIBUTING.md) repeats the same rule. Enforcement: `commit-message-check` rejects only AI-session trailers and links; the format (rule R01) is checked by the `pr-acceptance-gate` report, whose `.github/kritva-gate.json` records the commit standard as adopted (the PR gate treats a missing footer as a failure). Work on a branch and open a pull request; do not push to `main`. Required checks and approvals are in section 11; the Code Owner reviews ([.github/CODEOWNERS](.github/CODEOWNERS)); with one owner the PR author cannot self-approve, so use the owner bypass or a second reviewer.

## 13. Safety and Security

No safety case exists at this planning stage: the only software here is the draft contract validator and the repository checks, which run no inference and drive no robot, there is no hardware, and the repository makes no safety claim. The planned contract can still influence what other software does, so its safety implications need human review when it is designed. The planning records state that any hardware-in-loop or physical validation claim stays gated on program milestone V2-M6 (HOLD) and that no architecture or safety reviewer was assigned when the criteria were written (program decision PD-007, since resolved on an interim basis by D-047: both roles are assigned to the owner). Software acceptance, tests, simulation and mocks are never described as hardware or safety validation. Mind describes requests and results of inference; deterministic validation of a result schema is a software property and does not show that a result is correct, safe or fit to command a robot.

**Reporting a vulnerability:** follow [SECURITY.md](SECURITY.md). It names GitHub private vulnerability reporting as the first route and gives a direct-contact fallback. The Security Owner reports having tested the reporting route on 18 October 2026 (D-068); that is ATTESTED, not independently verified, and nothing here promises a response time. Never put details of an unfixed vulnerability in a public issue, pull request or commit message.

- Never commit secrets, private keys, tokens, passwords or production data. The `secret-scan` workflow runs on pull requests and on pushes to `main`.
- If a secret is committed by mistake, tell the Security Owner at once; removing it in a later commit does not make it safe.

## 14. Release and Versioning

No stable release exists. The first preview tag `v0.1.0` was created after [COMPLETION_RECORD.md](COMPLETION_RECORD.md) was merged and its checks passed; it is a preview, not a stable release; git tags are the record of release state. The plan is annotated SemVer tags (`vMAJOR.MINOR.PATCH`) created only after the approved merge, with contracts versioned independently of program phases and a MAJOR version for a breaking contract change ([AGENTS.md](AGENTS.md) sections 2 and 6). A milestone closes only through an approved completion record. This README does not track release state.

## 15. Ownership and Escalation

| Role | Responsibility |
|---|---|
| Repository owner (Dinesh; `.github/CODEOWNERS`) | Directs the work, decides, approves and merges |
| Security Owner | Handles vulnerability reports and committed secrets |
| Architecture reviewer and safety reviewer | Both roles are assigned to the owner on an interim basis (D-047); that is not independent review, and the independence requirement remains unmet; the CODEOWNERS comments say the same (D-065) |
| Implementers (people and agents) | Implement approved scope, record evidence and follow `AGENTS.md` |

## 16. Related Repositories and References

| Repository | Relationship |
|---|---|
| [kritva-program](https://github.com/KritvaOS/kritva-program) | Program plan, baseline, decisions, repository pipeline, README standard |
| [kritva-core](https://github.com/KritvaOS/kritva-core) | Platform foundation (planned dependency) |
| [kritva-sense](https://github.com/KritvaOS/kritva-sense) | Sense contract (planned dependency) |

## 17. License

The [LICENSE](LICENSE) file is the Apache License 2.0. Copyright (c) 2026 Kritva Robotics Private Limited. The owner confirmed Apache-2.0 as the licence of this repository (program decision D-064, which closes PD-013), and [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) section 9 says the same.
