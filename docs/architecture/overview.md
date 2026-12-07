# AgentForge AI — initial architecture

## 1. Core execution model

A project request becomes a run. A run contains a directed acyclic graph (DAG) of tasks. Each task has an owner role, dependencies, inputs, outputs, state, retry policy, and approval requirements.

The orchestration layer validates the graph, schedules only tasks whose dependencies are complete, records transitions, and pauses when a human decision is required.

## 2. Main layers

1. **Product intake** — clarify goals, constraints, acceptance criteria, and delivery format.
2. **Planning** — produce architecture, milestones, task graph, risk register, and budget estimate.
3. **Agent team** — specialist agents execute bounded tasks and exchange structured artifacts.
4. **Tool gateway** — checks identity, permissions, scope, and approval before each external action.
5. **Sandbox** — runs generated code in an isolated container with resource, network, filesystem, and time limits.
6. **Verification** — unit/integration/e2e tests, lint, type checks, dependency and security scans.
7. **Delivery** — prepare patch/branch/PR, release notes, deployment plan, and handoff documentation.
8. **Memory and observability** — persist project decisions, artifacts, events, cost, and execution traces.

## 3. Specialist roles

- Product Analyst: requirements and acceptance criteria.
- Architect: system boundaries, data model, interfaces, and technical decisions.
- UI/UX Designer: interaction flows and visual specifications.
- Frontend Engineer: client implementation.
- Backend Engineer: APIs and business logic.
- Database Engineer: schema and migrations.
- QA Engineer: test strategy and regression checks.
- Security Reviewer: threat model, permissions, secrets, and dependency review.
- DevOps Engineer: CI, packaging, deployment and rollback plan.
- Technical Writer: setup, usage, and handoff documentation.

Roles are capabilities, not unrestricted permissions. Every tool call is separately authorized.

## 4. Safety and approval rules

- Never expose secrets to model prompts or generated source.
- Never execute generated code directly on the host.
- Default sandbox network access to disabled.
- Require explicit approval for destructive database operations, production deployments, publishing, purchases, and permission changes.
- Record tool inputs, outputs, actor, timestamp, and approval decision.
- Apply least privilege and per-run resource budgets.

## 5. Reliability

- Persist run and task state so work can resume after interruption.
- Make task outputs immutable and versioned.
- Use bounded retries with backoff; do not retry non-idempotent actions blindly.
- Validate task graph cycles before execution.
- Require acceptance criteria and tests before marking a software task delivered.

## 6. Initial milestones

- M0: repository foundation, architecture, core models, graph validation, tests.
- M1: scheduler and durable run state.
- M2: provider abstraction and structured agent contracts.
- M3: permissioned tools and isolated sandbox.
- M4: software delivery workflow with human approval gates.
- M5: benchmark suite and measured comparison against baseline workflows.
