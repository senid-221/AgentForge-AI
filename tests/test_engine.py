import pytest

from agentforge.core.engine import WorkflowEngine
from agentforge.core.state import TaskState
from agentforge.core.workflow import Workflow, WorkflowTask


def test_engine_executes_dependencies_in_order():
    workflow = Workflow(
        "school-app",
        [
            WorkflowTask("build", "Build app", "frontend", ("plan",)),
            WorkflowTask("plan", "Plan app", "architect"),
            WorkflowTask("test", "Test app", "qa", ("build",)),
        ],
    )
    seen = []
    handlers = {
        "plan": lambda task, artifacts: seen.append(task.task_id) or "plan artifact",
        "build": lambda task, artifacts: seen.append(
            (task.task_id, artifacts["plan"])
        ) or "build artifact",
        "test": lambda task, artifacts: seen.append(
            (task.task_id, artifacts["build"])
        ) or "tests passed",
    }
    run = WorkflowEngine().run(workflow, handlers)
    assert run.succeeded
    assert run.artifacts["test"] == "tests passed"
    assert seen[0] == "plan"
    assert seen[-1] == ("test", "build artifact")


def test_engine_pauses_until_approval_then_resumes():
    workflow = Workflow(
        "deploy-app",
        [WorkflowTask("deploy", "Deploy", "devops", requires_approval=True)],
    )
    engine = WorkflowEngine()
    called = []
    handlers = {"deploy": lambda task, artifacts: called.append(True) or "deployed"}

    first = engine.run(workflow, handlers)
    assert first.awaiting_approval == ["deploy"]
    assert called == []
    assert first.states["deploy"].state is TaskState.NEEDS_APPROVAL

    second = engine.run(workflow, handlers, approved_tasks={"deploy"})
    assert second.states["deploy"].state is TaskState.SUCCEEDED
    assert called == [True]


def test_engine_blocks_dependents_when_dependency_fails():
    workflow = Workflow(
        "broken",
        [
            WorkflowTask("build", "Build", "engineer"),
            WorkflowTask("test", "Test", "qa", ("build",)),
        ],
    )
    handlers = {
        "build": lambda task, artifacts: (_ for _ in ()).throw(RuntimeError("boom")),
        "test": lambda task, artifacts: "should not run",
    }
    run = WorkflowEngine().run(workflow, handlers)
    assert run.states["build"].state is TaskState.FAILED
    assert run.blocked == ["test"]
    assert "test" not in run.artifacts


def test_engine_rejects_handler_non_string_output():
    workflow = Workflow("bad-output", [WorkflowTask("x", "X", "agent")])
    run = WorkflowEngine().run(workflow, {"x": lambda task, artifacts: 123})
    assert run.states["x"].state is TaskState.FAILED
    assert "TypeError" in run.errors["x"]
