from agentforge.core.engine import WorkflowEngine, WorkflowRun
from agentforge.core.state import TaskState, TaskStateRecord
from agentforge.core.workflow import Workflow, WorkflowTask
from agentforge.storage.sqlite_store import SQLiteRunStore


def test_engine_resumes_approval_pause_after_restart(tmp_path):
    store = SQLiteRunStore(tmp_path / "runs.sqlite3")
    workflow = Workflow(
        "persistent-deploy",
        [WorkflowTask("deploy", "Deploy", "devops", requires_approval=True)],
    )
    calls = []
    handlers = {"deploy": lambda task, artifacts: calls.append("deploy") or "done"}

    first = WorkflowEngine(store=store).run(workflow, handlers)
    assert first.awaiting_approval == ["deploy"]
    assert calls == []

    resumed = WorkflowEngine(store=store).run(
        workflow, handlers, approved_tasks={"deploy"}
    )
    assert resumed.states["deploy"].state is TaskState.SUCCEEDED
    assert calls == ["deploy"]


def test_engine_does_not_replay_interrupted_running_task(tmp_path):
    store = SQLiteRunStore(tmp_path / "runs.sqlite3")
    running = TaskStateRecord("publish")
    running.transition(TaskState.READY)
    running.transition(TaskState.RUNNING)
    store.save(
        WorkflowRun(
            workflow_id="interrupted",
            states={"publish": running},
        )
    )
    workflow = Workflow(
        "interrupted",
        [WorkflowTask("publish", "Publish", "devops")],
    )
    calls = []
    run = WorkflowEngine(store=store).run(
        workflow,
        {"publish": lambda task, artifacts: calls.append(True) or "published"},
    )

    assert run.states["publish"].state is TaskState.FAILED
    assert calls == []
    assert "manual review" in run.errors["publish"]
