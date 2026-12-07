import pytest

from agentforge.core.state import TaskState, TaskStateRecord


def test_task_can_move_through_approval_gate():
    task = TaskStateRecord("deploy")
    task.transition(TaskState.READY)
    task.transition(TaskState.RUNNING)
    task.transition(TaskState.NEEDS_APPROVAL, "production deployment")
    task.transition(TaskState.READY, "approved by operator")
    assert task.state is TaskState.READY
    assert len(task.events) == 4


def test_completed_task_cannot_be_reopened():
    task = TaskStateRecord("docs")
    task.transition(TaskState.READY)
    task.transition(TaskState.RUNNING)
    task.transition(TaskState.SUCCEEDED)
    with pytest.raises(ValueError, match="invalid task transition"):
        task.transition(TaskState.READY)
