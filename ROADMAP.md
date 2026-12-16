# ROADMAP — qwen-web-arwaky

Last Updated: 2026-12-16

## Progress Overview

All tracked product requirements (PR-QWA-001 through PR-QWA-012) are Done, backed by unit, integration, and acceptance suites across all modules. State vocabulary: **Ready** (specified, not started; blockers named), **In Progress** (active now), **In Review** (PR open, awaiting verification), **Done** (command + commit evidence; shipped releases carry release evidence).

## Roadmap Status

Feature detail stays in each feature's `BACKLOG.md`; per [`ARCHITECTURE.md`](ARCHITECTURE.md), `modules/shared` is the cross-feature contract/taxonomy member and its `modules/shared/templates` role-template package data, so neither is a feature directory. Entries are priority-ordered: all P0 first, then P1, then P2; the NNN counter is global and sequential.

### PR-QWA-001: Direct prompt execution — browser

| Aspect       | Detail                                                                                                    |
|--------------|----------------------------------------------------------------------------------------------------------|
| Priority     | P0                                                                                                        |
| State        | Done                                                                                                      |
| Next Action  | None                                                                                                      |
| Updated      | 2026-12-16                                                                                                |
| Spec         | [FRD](modules/prompt/FRD.md)                                                                             |
| Backlog      | [BACKLOG](modules/prompt/BACKLOG.md)                                                                     |

### PR-QWA-002: Prompt-file execution — cli

| Aspect       | Detail                                                                                                    |
|--------------|----------------------------------------------------------------------------------------------------------|
| Priority     | P0                                                                                                        |
| State        | Done                                                                                                      |
| Next Action  | None                                                                                                      |
| Updated      | 2026-12-16                                                                                                |
| Spec         | [FRD](modules/prompt/FRD.md)                                                                             |
| Backlog      | [BACKLOG](modules/prompt/BACKLOG.md)                                                                     |

### PR-QWA-003: Prompt with document execution — config

| Aspect       | Detail                                                                                                    |
|--------------|----------------------------------------------------------------------------------------------------------|
| Priority     | P0                                                                                                        |
| State        | Done                                                                                                      |
| Next Action  | None                                                                                                      |
| Updated      | 2026-12-16                                                                                                |
| Spec         | [FRD](modules/prompt/FRD.md)                                                                             |
| Backlog      | [BACKLOG](modules/prompt/BACKLOG.md)                                                                     |

### PR-QWA-004: Authenticated session handling — jobs

| Aspect       | Detail                                                                                                    |
|--------------|----------------------------------------------------------------------------------------------------------|
| Priority     | P0                                                                                                        |
| State        | Done                                                                                                      |
| Next Action  | None                                                                                                      |
| Updated      | 2026-12-16                                                                                                |
| Spec         | [FRD](modules/session/FRD.md)                                                                            |
| Backlog      | [BACKLOG](modules/session/BACKLOG.md)                                                                    |

### PR-QWA-005: Isolated conversation context — logging

| Aspect       | Detail                                                                                                    |
|--------------|----------------------------------------------------------------------------------------------------------|
| Priority     | P0                                                                                                        |
| State        | Done                                                                                                      |
| Next Action  | None                                                                                                      |
| Updated      | 2026-12-16                                                                                                |
| Spec         | [FRD](modules/prompt/FRD.md)                                                                             |
| Backlog      | [BACKLOG](modules/prompt/BACKLOG.md)                                                                     |

### PR-QWA-006: Complete response detection — mcp

| Aspect       | Detail                                                                                                    |
|--------------|----------------------------------------------------------------------------------------------------------|
| Priority     | P0                                                                                                        |
| State        | Done                                                                                                      |
| Next Action  | None                                                                                                      |
| Updated      | 2026-12-16                                                                                                |
| Spec         | [FRD](modules/prompt/FRD.md)                                                                             |
| Backlog      | [BACKLOG](modules/prompt/BACKLOG.md)                                                                     |

### PR-QWA-007: Durable local results — prompt

| Aspect       | Detail                                                                                                    |
|--------------|----------------------------------------------------------------------------------------------------------|
| Priority     | P0                                                                                                        |
| State        | Done                                                                                                      |
| Next Action  | None                                                                                                      |
| Updated      | 2026-12-16                                                                                                |
| Spec         | [FRD](modules/prompt/FRD.md)                                                                             |
| Backlog      | [BACKLOG](modules/prompt/BACKLOG.md)                                                                     |

### PR-QWA-008: prompt_runtime

| Aspect       | Detail                                                                                                    |
|--------------|----------------------------------------------------------------------------------------------------------|
| Priority     | P0                                                                                                        |
| State        | Done                                                                                                      |
| Next Action  | None                                                                                                      |
| Updated      | 2026-12-16                                                                                                |
| Spec         | [FRD](modules/prompt_runtime/FRD.md)                                                                                     |
| Backlog      | [BACKLOG](modules/prompt_runtime/BACKLOG.md)                                                                               |

### PR-QWA-009: session management

| Aspect       | Detail                                                                                                    |
|--------------|----------------------------------------------------------------------------------------------------------|
| Priority     | P1                                                                                                        |
| State        | Done                                                                                                      |
| Next Action  | None                                                                                                      |
| Updated      | 2026-12-16                                                                                                |
| Spec         | [FRD](modules/session/FRD.md)                                                                                |
| Backlog      | [BACKLOG](modules/session/BACKLOG.md)                                                                        |

### PR-QWA-010: Concurrent-run isolation — swarm

| Aspect       | Detail                                                                                                    |
|--------------|----------------------------------------------------------------------------------------------------------|
| Priority     | P1                                                                                                        |
| State        | Done                                                                                                      |
| Next Action  | None                                                                                                      |
| Updated      | 2026-12-16                                                                                                |
| Spec         | [FRD](modules/swarm/FRD.md)                                                                               |
| Backlog      | [BACKLOG](modules/swarm/BACKLOG.md)                                                                      |

### PR-QWA-011: tui

| Aspect       | Detail                                                                                                    |
|--------------|----------------------------------------------------------------------------------------------------------|
| Priority     | P1                                                                                                        |
| State        | Done                                                                                                      |
| Next Action  | None                                                                                                      |
| Updated      | 2026-12-16                                                                                                |
| Spec         | [DESIGN](modules/tui/DESIGN.md)                                                                           |
| Backlog      | [BACKLOG](modules/tui/BACKLOG.md)                                                                         |

### PR-QWA-012: Workspace readiness diagnostics — update

| Aspect       | Detail                                                                                                    |
|--------------|----------------------------------------------------------------------------------------------------------|
| Priority     | P1                                                                                                        |
| State        | Done                                                                                                      |
| Next Action  | None                                                                                                      |
| Updated      | 2026-12-16                                                                                                |
| Spec         | [FRD](modules/update/FRD.md)                                                                              |
| Backlog      | [BACKLOG](modules/update/BACKLOG.md)                                                                      |


---


## Reference

- PRD: [PRD.md](PRD.md)
- ROADMAP: [ROADMAP.md](ROADMAP.md)
- ARCHITECTURE: [ARCHITECTURE.md](ARCHITECTURE.md)
