# ChatDev → AgentForge migration map

AgentForge now tracks the upstream source repositories under `upstream/` as Git submodules. This preserves full upstream history while keeping AgentForge's implementation independent.

## What we reuse as design input

| ChatDev source area | Architectural idea | AgentForge destination |
|---|---|---|
| ChatDev 2.0 `workflow/graph.py` | Graph execution and workflow context | `agentforge/core/workflow.py`, `agentforge/core/engine.py` |
| ChatDev 2.0 `workflow/topology_builder.py` | Topological ordering and graph validation | `agentforge/core/workflow.py` |
| ChatDev 2.0 `workflow/cycle_manager.py` | Bounded cycle management | Future retry/iteration policy |
| ChatDev 2.0 `runtime/sdk.py` | Programmatic workflow entry point | Future public AgentForge SDK |
| ChatDev 1.0 `chatdev/chat_chain.py` | Staged software-company process | Future software-delivery workflow |
| ChatDev 1.0 `chatdev/phase.py` | Role-based collaboration and handoffs | Agent contracts and structured task artifacts |
| ChatDev 1.0 `chatdev/chat_env.py` | Shared project environment | Future project workspace and durable run store |
| ChatDev 1.0 `chatdev/codes.py` | Extracting and managing generated files | Future patch/artifact manager |
| ChatDev 1.0 `CompanyConfig/Default/` | Configurable roles and phases | Future versioned AgentForge workflow templates |

## Why we do not copy the entire projects into the runtime

The upstream trees are large (hundreds to more than a thousand tracked entries across the inspected branches) and have different dependency assumptions and execution models. Blindly copying them would create duplicate implementations, unclear ownership, and dependency conflicts.

Instead:
1. Preserve the full upstream code and history as submodules.
2. Implement clean AgentForge-native interfaces and tests.
3. Adapt only a specific upstream component when it provides clear value.
4. Keep a provenance record for each adapted file, including source path, commit, license, and modifications.
5. Do not execute upstream-generated code outside the AgentForge sandbox.

## Important legacy safety finding

ChatDev 1.0's `chat_env.py` and `codes.py` include project-environment and generated-code handling. These are useful historical references, but generated code execution and dependency installation must be re-designed behind AgentForge's isolated sandbox and explicit tool authorization. Do not reuse legacy execution behavior as a trusted security boundary.

## Current status

- Upstream source references: added as Git submodules.
- AgentForge workflow primitives: implemented with tests.
- Specialist agent contracts: implemented with tests.
- Default-deny tool authorization: implemented as a policy decision primitive.
- Workflow execution: implemented with in-memory run state and approval pauses.
- Still needed: persistent state, provider adapters, enforced tool gateway, sandbox, project workspace, and full delivery workflow.
