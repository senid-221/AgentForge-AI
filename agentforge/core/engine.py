"""Deterministic workflow execution with optional durable run storage."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Mapping, Protocol

from agentforge.core.state import TaskState, TaskStateRecord
from agentforge.core.workflow import Workflow, WorkflowTask


TaskHandler = Callable[[WorkflowTask, Mapping[str, str]], str]


@dataclass
class WorkflowRun:
    workflow_id: str
    states: dict[str, TaskStateRecord]
    artifacts: dict[str, str] = field(default_factory=dict)
    errors: dict[str, str] = field(default_factory=dict)
    awaiting_approval: list[str] = field(default_factory=list)
    blocked: list[str] = field(default_factory=list)

    @property
    def succeeded(self) -> bool:
        return all(record.state is TaskState.SUCCEEDED for record in self.states.values())


class RunStore(Protocol):
    """Storage contract implemented by durable run-store adapters."""

    def load(self, workflow_id: str) -> WorkflowRun | None: ...
    def save(self, run: WorkflowRun) -> None: ...


class WorkflowEngine:
    """Execute a validated DAG, pausing for approvals and persisting state if configured."""

    def __init__(self, store: RunStore | None = None) -> None:
        self._runs: dict[str, WorkflowRun] = {}
        self._store = store

    def _persist(self, run: WorkflowRun) -> None:
        if self._store is not None:
            self._store.save(run)

    def run(
        self,
        workflow: Workflow,
        handlers: Mapping[str, TaskHandler],
        *,
        approved_tasks: set[str] | None = None,
    ) -> WorkflowRun:
        workflow.validate()
        approved = approved_tasks or set()

        run = self._runs.get(workflow.workflow_id)
        if run is None and self._store is not None:
            run = self._store.load(workflow.workflow_id)
        if run is None:
            run = WorkflowRun(
                workflow_id=workflow.workflow_id,
                states={
                    task.task_id: TaskStateRecord(task.task_id)
                    for task in workflow.tasks
                },
            )
        elif set(run.states) != {task.task_id for task in workflow.tasks}:
            raise ValueError("workflow definition changed during an active run")

        # A process may have stopped while a handler was running. Never replay
        # a possibly non-idempotent handler automatically after a restart.
        for task_id, record in run.states.items():
            if record.state is TaskState.RUNNING:
                message = "Interrupted while running; manual review is required before retry."
                record.transition(TaskState.FAILED, message)
                run.errors[task_id] = message

        self._runs[workflow.workflow_id] = run
        run.awaiting_approval.clear()
        run.blocked.clear()
        self._persist(run)

        for task_id in workflow.topological_order():
            task = next(item for item in workflow.tasks if item.task_id == task_id)
            record = run.states[task_id]

            if record.state is TaskState.SUCCEEDED:
                continue
            if record.state in {TaskState.FAILED, TaskState.CANCELLED}:
                continue

            if not all(
                run.states[dependency].state is TaskState.SUCCEEDED
                for dependency in task.depends_on
            ):
                run.blocked.append(task_id)
                self._persist(run)
                continue

            if task_id not in handlers:
                run.errors[task_id] = "No task handler registered."
                if record.state is TaskState.PENDING:
                    record.transition(TaskState.READY)
                if record.state is TaskState.READY:
                    record.transition(TaskState.RUNNING)
                if record.state is TaskState.RUNNING:
                    record.transition(TaskState.FAILED, "missing task handler")
                self._persist(run)
                continue

            if record.state is TaskState.PENDING:
                record.transition(TaskState.READY)
                self._persist(run)

            if task.requires_approval and task_id not in approved:
                if record.state is TaskState.READY:
                    record.transition(
                        TaskState.NEEDS_APPROVAL,
                        "Human approval is required before this task can run.",
                    )
                    self._persist(run)
                if record.state is TaskState.NEEDS_APPROVAL:
                    run.awaiting_approval.append(task_id)
                    self._persist(run)
                    continue

            if record.state is TaskState.NEEDS_APPROVAL:
                record.transition(TaskState.READY, "Approval supplied by caller.")
                self._persist(run)

            if record.state is not TaskState.READY:
                continue

            record.transition(TaskState.RUNNING)
            self._persist(run)
            try:
                output = handlers[task_id](task, dict(run.artifacts))
                if not isinstance(output, str):
                    raise TypeError("task handlers must return a string artifact")
                run.artifacts[task_id] = output
                record.transition(TaskState.SUCCEEDED)
                run.errors.pop(task_id, None)
            except Exception as exc:  # task boundary: capture failure and continue independent tasks
                message = f"{type(exc).__name__}: {exc}"
                run.errors[task_id] = message
                record.transition(TaskState.FAILED, message)
            self._persist(run)

        return run
