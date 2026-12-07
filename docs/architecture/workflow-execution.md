# Workflow execution lifecycle

## Task lifecycle

A task moves through guarded states:

`pending → ready → running → succeeded`

A task requiring human approval pauses at:

`pending → ready → needs_approval → ready → running`

Failures are recorded as `failed`; tasks whose dependencies have not succeeded are reported as blocked. A completed task cannot silently be reopened. Retrying failed work will be an explicit future operation with a retry policy and a new event trail.

## Engine boundary

The current `WorkflowEngine`:
- Validates dependency graphs before execution.
- Runs tasks in deterministic topological order.
- Injects task handlers instead of executing arbitrary commands.
- Passes prior task artifacts to downstream handlers.
- Pauses approval-required tasks until the caller explicitly approves the task ID.
- Records task state events and errors in the in-memory run object.
- Continues independent tasks after another task fails.

## Current limitations

Run state is in memory and will be lost when the process exits. Approval is task-ID scoped for this prototype and is not yet cryptographically bound to an immutable action payload. Production readiness requires persistent storage, request-hash-bound approvals, expiry, audit identity, and tool-adapter enforcement.

## Provider abstraction

The provider-neutral protocol in `agentforge/providers/base.py` keeps the orchestration layer independent from any single LLM vendor. Concrete adapters, credential management, token accounting, rate limits, and retry strategies are not implemented yet.
