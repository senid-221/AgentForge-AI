"""Guarded task state transitions for resumable AgentForge runs."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class TaskState(str, Enum):
    PENDING = "pending"
    READY = "ready"
    RUNNING = "running"
    NEEDS_APPROVAL = "needs_approval"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


_ALLOWED = {
    TaskState.PENDING: {TaskState.READY, TaskState.CANCELLED},
    TaskState.READY: {
        TaskState.RUNNING, TaskState.NEEDS_APPROVAL, TaskState.CANCELLED,
    },
    TaskState.RUNNING: {
        TaskState.NEEDS_APPROVAL, TaskState.SUCCEEDED, TaskState.FAILED,
        TaskState.CANCELLED,
    },
    TaskState.NEEDS_APPROVAL: {
        TaskState.READY, TaskState.CANCELLED,
    },
    TaskState.FAILED: {TaskState.READY, TaskState.CANCELLED},
    TaskState.SUCCEEDED: set(),
    TaskState.CANCELLED: set(),
}


@dataclass(frozen=True)
class StateEvent:
    task_id: str
    previous: TaskState
    current: TaskState
    timestamp: str
    reason: str = ""


@dataclass
class TaskStateRecord:
    task_id: str
    state: TaskState = TaskState.PENDING
    events: list[StateEvent] = field(default_factory=list)

    def transition(self, target: TaskState, reason: str = "") -> StateEvent:
        if target not in _ALLOWED[self.state]:
            raise ValueError(
                f"invalid task transition: {self.state.value} -> {target.value}"
            )
        event = StateEvent(
            task_id=self.task_id,
            previous=self.state,
            current=target,
            timestamp=datetime.now(timezone.utc).isoformat(),
            reason=reason,
        )
        self.state = target
        self.events.append(event)
        return event
