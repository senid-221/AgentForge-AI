"""Command-line entry point for AgentForge."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from agentforge.core.engine import WorkflowEngine
from agentforge.core.workflow import Workflow, WorkflowTask
from agentforge.storage.sqlite_store import SQLiteRunStore


def _demo_workflow(run_id: str) -> tuple[Workflow, dict]:
    workflow = Workflow(
        workflow_id=run_id,
        tasks=[
            WorkflowTask("requirements", "Analyze requirements", "product_analyst"),
            WorkflowTask(
                "architecture", "Draft architecture", "architect",
                depends_on=("requirements",),
            ),
            WorkflowTask(
                "implementation_plan", "Prepare implementation plan",
                "backend_engineer", depends_on=("architecture",),
            ),
            WorkflowTask(
                "quality_plan", "Prepare quality plan", "qa_engineer",
                depends_on=("implementation_plan",),
            ),
        ],
    )

    def requirements(task, artifacts):
        return (
            "DEMO ONLY\n"
            "Goal: build a simple inventory management web application.\n"
            "Acceptance: add items, update quantities, search stock, and export a report."
        )

    def architecture(task, artifacts):
        return (
            "DEMO ONLY\n"
            "Frontend: responsive web client.\n"
            "Backend: REST API.\n"
            "Storage: relational database.\n"
            "Security: authenticated roles and audit history."
        )

    def implementation(task, artifacts):
        return (
            "DEMO ONLY\n"
            "1. Create repository and CI.\n"
            "2. Implement item and stock APIs.\n"
            "3. Build inventory screens.\n"
            "4. Add authentication and audit trail."
        )

    def quality(task, artifacts):
        return (
            "DEMO ONLY\n"
            "Unit tests: stock calculations and validation.\n"
            "Integration tests: item CRUD and authorization.\n"
            "Acceptance tests: inventory search and report export."
        )

    return workflow, {
        "requirements": requirements,
        "architecture": architecture,
        "implementation_plan": implementation,
        "quality_plan": quality,
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agentforge",
        description="AgentForge AI — multi-agent software engineering foundation",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    demo = subparsers.add_parser(
        "demo", help="run a deterministic workflow demo (no LLM calls)"
    )
    demo.add_argument("--db", default=".agentforge/runs.sqlite3")
    demo.add_argument("--run-id", default=None)

    inspect = subparsers.add_parser("inspect", help="inspect a saved workflow run")
    inspect.add_argument("run_id")
    inspect.add_argument("--db", default=".agentforge/runs.sqlite3")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    store = SQLiteRunStore(Path(args.db))

    if args.command == "demo":
        run_id = args.run_id or datetime.now(timezone.utc).strftime(
            "demo-%Y%m%dT%H%M%S-%fZ"
        )
        workflow, handlers = _demo_workflow(run_id)
        run = WorkflowEngine(store=store).run(workflow, handlers)
        print(f"Workflow: {run.workflow_id}")
        for task_id, record in run.states.items():
            print(f"- {task_id}: {record.state.value}")
        print("This was a deterministic demo; no model provider was called.")
        print(f"Saved run database: {args.db}")
        return 0 if run.succeeded else 1

    if args.command == "inspect":
        run = store.load(args.run_id)
        if run is None:
            print(f"Workflow run not found: {args.run_id}")
            return 2
        print(f"Workflow: {run.workflow_id}")
        for task_id, record in run.states.items():
            print(f"- {task_id}: {record.state.value} ({len(record.events)} events)")
        if run.errors:
            print("Errors:")
            for task_id, message in run.errors.items():
                print(f"- {task_id}: {message}")
        if run.awaiting_approval:
            print("Awaiting approval: " + ", ".join(run.awaiting_approval))
        if run.blocked:
            print("Blocked: " + ", ".join(run.blocked))
        return 0

    return 2
