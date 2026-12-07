"""SQLite persistence for workflow runs, task events, artifacts, and errors."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from threading import RLock

from agentforge.core.engine import WorkflowRun
from agentforge.core.state import StateEvent, TaskState, TaskStateRecord


class SQLiteRunStore:
    """Persist workflow run snapshots in a local SQLite database."""

    def __init__(self, database_path: str | Path) -> None:
        raw_path = str(database_path)
        self.database_path = (
            raw_path if raw_path == ":memory:" else str(Path(raw_path).expanduser())
        )
        if self.database_path != ":memory:":
            Path(self.database_path).resolve().parent.mkdir(
                parents=True, exist_ok=True
            )
        self._lock = RLock()
        self._connection = sqlite3.connect(
            self.database_path, timeout=10, check_same_thread=False
        )
        self._connection.execute("PRAGMA foreign_keys = ON")
        self.initialize()

    def _connect(self) -> sqlite3.Connection:
        return self._connection

    def initialize(self) -> None:
        with self._lock, self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS workflow_runs (
                    workflow_id TEXT PRIMARY KEY,
                    awaiting_approval_json TEXT NOT NULL,
                    blocked_json TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS task_records (
                    workflow_id TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    state TEXT NOT NULL,
                    events_json TEXT NOT NULL,
                    PRIMARY KEY (workflow_id, task_id),
                    FOREIGN KEY (workflow_id) REFERENCES workflow_runs(workflow_id)
                        ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS artifacts (
                    workflow_id TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    content TEXT NOT NULL,
                    PRIMARY KEY (workflow_id, task_id),
                    FOREIGN KEY (workflow_id) REFERENCES workflow_runs(workflow_id)
                        ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS run_errors (
                    workflow_id TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    message TEXT NOT NULL,
                    PRIMARY KEY (workflow_id, task_id),
                    FOREIGN KEY (workflow_id) REFERENCES workflow_runs(workflow_id)
                        ON DELETE CASCADE
                );
                """
            )

    def save(self, run: WorkflowRun) -> None:
        """Atomically replace the stored snapshot for a workflow run."""
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO workflow_runs (
                    workflow_id, awaiting_approval_json, blocked_json
                ) VALUES (?, ?, ?)
                ON CONFLICT(workflow_id) DO UPDATE SET
                    awaiting_approval_json = excluded.awaiting_approval_json,
                    blocked_json = excluded.blocked_json
                """,
                (
                    run.workflow_id,
                    json.dumps(run.awaiting_approval),
                    json.dumps(run.blocked),
                ),
            )
            for table in ("task_records", "artifacts", "run_errors"):
                connection.execute(
                    f"DELETE FROM {table} WHERE workflow_id = ?", (run.workflow_id,)
                )

            for task_id, record in run.states.items():
                events = [
                    {
                        "task_id": event.task_id,
                        "previous": event.previous.value,
                        "current": event.current.value,
                        "timestamp": event.timestamp,
                        "reason": event.reason,
                    }
                    for event in record.events
                ]
                connection.execute(
                    """
                    INSERT INTO task_records
                    (workflow_id, task_id, state, events_json)
                    VALUES (?, ?, ?, ?)
                    """,
                    (run.workflow_id, task_id, record.state.value, json.dumps(events)),
                )

            connection.executemany(
                "INSERT INTO artifacts (workflow_id, task_id, content) VALUES (?, ?, ?)",
                [
                    (run.workflow_id, task_id, content)
                    for task_id, content in run.artifacts.items()
                ],
            )
            connection.executemany(
                "INSERT INTO run_errors (workflow_id, task_id, message) VALUES (?, ?, ?)",
                [
                    (run.workflow_id, task_id, message)
                    for task_id, message in run.errors.items()
                ],
            )

    def load(self, workflow_id: str) -> WorkflowRun | None:
        """Load a complete run snapshot, or return None when it does not exist."""
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT awaiting_approval_json, blocked_json
                FROM workflow_runs WHERE workflow_id = ?
                """,
                (workflow_id,),
            ).fetchone()
            if row is None:
                return None

            states: dict[str, TaskStateRecord] = {}
            for task_id, state, events_json in connection.execute(
                """
                SELECT task_id, state, events_json FROM task_records
                WHERE workflow_id = ? ORDER BY task_id
                """,
                (workflow_id,),
            ):
                events = [
                    StateEvent(
                        task_id=item["task_id"],
                        previous=TaskState(item["previous"]),
                        current=TaskState(item["current"]),
                        timestamp=item["timestamp"],
                        reason=item["reason"],
                    )
                    for item in json.loads(events_json)
                ]
                states[task_id] = TaskStateRecord(
                    task_id=task_id, state=TaskState(state), events=events
                )

            artifacts = dict(
                connection.execute(
                    "SELECT task_id, content FROM artifacts WHERE workflow_id = ?",
                    (workflow_id,),
                ).fetchall()
            )
            errors = dict(
                connection.execute(
                    "SELECT task_id, message FROM run_errors WHERE workflow_id = ?",
                    (workflow_id,),
                ).fetchall()
            )

        return WorkflowRun(
            workflow_id=workflow_id,
            states=states,
            artifacts=artifacts,
            errors=errors,
            awaiting_approval=json.loads(row[0]),
            blocked=json.loads(row[1]),
        )
