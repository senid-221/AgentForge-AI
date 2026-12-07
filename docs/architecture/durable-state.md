# Durable workflow state

AgentForge can persist workflow run snapshots in SQLite through `SQLiteRunStore`.

## Stored data

- Workflow ID and current approval/blocking queues.
- Per-task state and full state-transition event history.
- Task artifacts returned by handlers.
- Task error messages.

Writes replace a complete workflow snapshot inside a SQLite transaction. A new `WorkflowEngine` instance can load the stored run and continue from completed or approval-paused tasks.

## Crash behavior

If a process restarts and finds a task recorded as `running`, the engine marks it `failed` with a manual-review message. It does not automatically rerun the handler because the handler may have performed a non-idempotent side effect before the process stopped.

## Security and operations

The database may contain generated code, logs, and other project artifacts. Store it in a private application data directory, apply filesystem permissions, back it up securely, and do not place API keys or raw secrets in task artifacts. SQLite persistence is local to one application instance; multi-worker deployments will need a shared transactional store and concurrency controls.

The current store is an early durable-state implementation. It does not yet provide encryption at rest, multi-user tenancy, retention policies, or distributed locking.
