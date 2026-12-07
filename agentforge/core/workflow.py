"""Small deterministic workflow primitives for the AgentForge foundation.

This module deliberately does not execute tasks. It validates dependency graphs
and computes a safe execution order; scheduling and side effects are separate layers.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable


class TaskStatus(str, Enum):
    PENDING = "pending"
    READY = "ready"
    RUNNING = "running"
    BLOCKED = "blocked"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    NEEDS_APPROVAL = "needs_approval"


@dataclass(frozen=True)
class WorkflowTask:
    task_id: str
    title: str
    role: str
    depends_on: tuple[str, ...] = ()
    requires_approval: bool = False

    def __post_init__(self) -> None:
        if not self.task_id.strip():
            raise ValueError("task_id must not be empty")
        if not self.title.strip():
            raise ValueError("title must not be empty")
        if not self.role.strip():
            raise ValueError("role must not be empty")
        if self.task_id in self.depends_on:
            raise ValueError(f"task {self.task_id!r} cannot depend on itself")


@dataclass
class Workflow:
    workflow_id: str
    tasks: list[WorkflowTask] = field(default_factory=list)

    def validate(self) -> None:
        ids = [task.task_id for task in self.tasks]
        if len(ids) != len(set(ids)):
            raise ValueError("task IDs must be unique")
        known = set(ids)
        for task in self.tasks:
            missing = set(task.depends_on) - known
            if missing:
                raise ValueError(
                    f"task {task.task_id!r} has unknown dependencies: {sorted(missing)}"
                )
        self.topological_order()  # raises on cycles

    def topological_order(self) -> list[str]:
        """Return deterministic Kahn topological order or raise on a cycle."""
        by_id = {task.task_id: task for task in self.tasks}
        indegree = {task_id: 0 for task_id in by_id}
        followers: dict[str, list[str]] = {task_id: [] for task_id in by_id}

        for task in self.tasks:
            for dependency in task.depends_on:
                if dependency not in by_id:
                    raise ValueError(
                        f"task {task.task_id!r} depends on unknown task {dependency!r}"
                    )
                indegree[task.task_id] += 1
                followers[dependency].append(task.task_id)

        ready = [task.task_id for task in self.tasks if indegree[task.task_id] == 0]
        order: list[str] = []
        while ready:
            current = ready.pop(0)
            order.append(current)
            for follower in followers[current]:
                indegree[follower] -= 1
                if indegree[follower] == 0:
                    ready.append(follower)

        if len(order) != len(by_id):
            raise ValueError("workflow contains a dependency cycle")
        return order

    def ready_tasks(self, completed: Iterable[str]) -> list[WorkflowTask]:
        """Return tasks whose dependencies are complete, preserving declaration order."""
        done = set(completed)
        return [
            task
            for task in self.tasks
            if task.task_id not in done and set(task.depends_on).issubset(done)
        ]
