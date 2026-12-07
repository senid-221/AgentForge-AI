from agentforge.core.engine import WorkflowRun
from agentforge.core.state import TaskState, TaskStateRecord
from agentforge.storage.sqlite_store import SQLiteRunStore


def test_store_round_trips_run_state_events_and_artifacts(tmp_path):
    store = SQLiteRunStore(tmp_path / "runs.sqlite3")
    record = TaskStateRecord("design")
    record.transition(TaskState.READY)
    record.transition(TaskState.RUNNING)
    record.transition(TaskState.SUCCEEDED, "design complete")
    run = WorkflowRun(
        workflow_id="persist-demo",
        states={"design": record},
        artifacts={"design": "# Architecture"},
        errors={"optional": "not run"},
        awaiting_approval=[],
        blocked=["deploy"],
    )

    store.save(run)
    loaded = store.load("persist-demo")

    assert loaded is not None
    assert loaded.states["design"].state is TaskState.SUCCEEDED
    assert len(loaded.states["design"].events) == 3
    assert loaded.artifacts == {"design": "# Architecture"}
    assert loaded.errors == {"optional": "not run"}
    assert loaded.blocked == ["deploy"]


def test_store_returns_none_for_unknown_run(tmp_path):
    store = SQLiteRunStore(tmp_path / "runs.sqlite3")
    assert store.load("missing") is None


def test_in_memory_store_keeps_data_between_operations():
    store = SQLiteRunStore(":memory:")
    record = TaskStateRecord("task")
    record.transition(TaskState.READY)
    run = WorkflowRun(workflow_id="memory-demo", states={"task": record})
    store.save(run)
    loaded = store.load("memory-demo")
    assert loaded is not None
    assert loaded.states["task"].state is TaskState.READY
