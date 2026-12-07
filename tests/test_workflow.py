import pytest

from agentforge.core.workflow import Workflow, WorkflowTask


def test_topological_order_respects_dependencies():
    workflow = Workflow(
        "demo",
        [
            WorkflowTask("build", "Build", "engineer", ("design",)),
            WorkflowTask("design", "Design", "architect"),
            WorkflowTask("test", "Test", "qa", ("build",)),
        ],
    )
    order = workflow.topological_order()
    assert order.index("design") < order.index("build") < order.index("test")


def test_unknown_dependency_is_rejected():
    workflow = Workflow(
        "demo", [WorkflowTask("build", "Build", "engineer", ("missing",))]
    )
    with pytest.raises(ValueError, match="unknown"):
        workflow.validate()


def test_dependency_cycle_is_rejected():
    workflow = Workflow(
        "demo",
        [
            WorkflowTask("a", "A", "architect", ("b",)),
            WorkflowTask("b", "B", "engineer", ("a",)),
        ],
    )
    with pytest.raises(ValueError, match="cycle"):
        workflow.validate()


def test_ready_tasks_only_return_unblocked_tasks():
    workflow = Workflow(
        "demo",
        [
            WorkflowTask("plan", "Plan", "analyst"),
            WorkflowTask("code", "Code", "engineer", ("plan",)),
        ],
    )
    assert [task.task_id for task in workflow.ready_tasks([])] == ["plan"]
    assert [task.task_id for task in workflow.ready_tasks(["plan"])] == ["code"]
