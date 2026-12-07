# Upstream project research

Research date: 2026-12-07

## ChatDev 2.0 — current main branch

Source: https://github.com/OpenBMB/ChatDev/tree/main

The upstream README describes ChatDev 2.0 (DevAll) as a zero-code multi-agent orchestration platform. Its repository structure includes:
- `workflow/`: graph, graph context, graph manager, topology builder, cycle manager, executors, hooks, and workflow runtime.
- `runtime/`: runtime SDK plus bootstrap, edge, and node components.
- `server/`: application, routes, services, settings, state, and security-related modules.
- `frontend/`: web client.
- `tools/`, `functions/`, `entity/`, `schema_registry/`, and YAML templates/instances.

Architectural ideas worth evaluating: graph-based workflow composition, runtime nodes and edges, cycle management, typed configuration, server-side orchestration, and a configurable user-facing platform.

## ChatDev 1.0 — legacy branch

Source: https://github.com/OpenBMB/ChatDev/tree/chatdev1.0

The upstream README describes a virtual software company with specialist roles and staged collaboration. The `chatdev/` package contains:
- `chat_chain.py`: coordinates the configured development chain.
- `phase.py`: structured agent-to-agent phases.
- `composed_phase.py`: composes and repeats phases.
- `chat_env.py`: shared development environment and project context.
- `codes.py`: code extraction and project file handling.
- `roster.py`: agent role definitions and recruitment.

Architectural ideas worth evaluating: role specialization, structured handoffs, shared project context, iterative code review/testing, and staged software delivery.

## License and reuse policy

Both inspected branch LICENSE files identify Apache License 2.0. Before copying or adapting source code, AgentForge must:
1. Include a copy of the applicable Apache-2.0 license.
2. Retain relevant copyright, patent, trademark, and attribution notices.
3. Mark modified upstream files prominently.
4. Preserve any applicable NOTICE content.
5. Record the upstream source URL, original path, and modifications in this document or a per-file provenance record.

The current foundation commits are original AgentForge scaffolding and documentation; they do not copy ChatDev source files. A separate license decision for original AgentForge code remains pending.

## Architectural direction

AgentForge will combine the strongest concepts rather than mechanically merge two codebases:
- A durable, dependency-aware workflow engine inspired by 2.0's graph orchestration.
- Specialist software-engineering roles and explicit delivery phases informed by 1.0.
- A permission layer and isolated execution boundary.
- Artifact and event provenance, resumability, retries, budget controls, and approval gates.
- Automated validation and benchmark-driven evaluation.

Upstream projects are research references; neither repository is modified by this project.
