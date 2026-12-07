"""Deterministic, injectable workflow execution engine.

The engine does not execute shell commands or call an LLM itself. Task handlers
are injected by trusted adapters, and approval-required tasks pause until the
caller supplies explicit task-level approval.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Mapping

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


class WorkflowEngine:
    """Execute a validated DAG with explicit approval pauses and task-level events."""

    def __init__(self) -> None:
        self._runs: dict[str, WorkflowRun] = {}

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
        if run is None:
            run = WorkflowRun(
                workflow_id=workflow.workflow_id,
                states={
                    task.task_id: TaskStateRecord(task.task_id)
                    for task in workflow.tasks
                },
            )
            self._runs[workflow.workflow_id] = run
        elif set(run.states) != {task.task_id for task in workflow.tasks}:
            raise ValueError("workflow definition changed during an active run")

        run.awaiting_approval.clear()
        run.blocked.clear()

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
                continue

            if task_id not in handlers:
                run.errors[task_id] = "No task handler registered."
                if record.state is TaskState.PENDING:
                    record.transition(TaskState.READY)
                if record.state is TaskState.READY:
                    record.transition(TaskState.RUNNING)
                if record.state is TaskState.RUNNING:
                    record.transition(TaskState.FAILED, "missing task handler")
                continue

            if record.state is TaskState.PENDING:
                record.transition(TaskState.READY)

            if task.requires_approval and task_id not in approved:
                if record.state is TaskState.READY:
                    record.transition(
                        TaskState.NEEDS_APPROVAL,
                        "Human approval is required before this task can run.",
                    )
                if record.state is TaskState.NEEDS_APPROVAL:
                    run.awaiting_approval.append(task_id)
                    continue

            if record.state is TaskState.NEEDS_APPROVAL:
                record.transition(TaskState.READY, "Approval supplied by caller.")

            if record.state is not TaskState.READY:
                continue

            record.transition(TaskState.RUNNING)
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

        return run
