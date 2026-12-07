from agentforge.cli import main


def test_demo_command_runs_and_saves_workflow(tmp_path, capsys):
    database = tmp_path / "runs.sqlite3"
    result = main(["demo", "--db", str(database), "--run-id", "cli-test"])
    output = capsys.readouterr().out

    assert result == 0
    assert "Workflow: cli-test" in output
    assert "quality_plan: succeeded" in output
    assert "no model provider was called" in output
    assert database.exists()


def test_inspect_command_reads_saved_workflow(tmp_path, capsys):
    database = tmp_path / "runs.sqlite3"
    main(["demo", "--db", str(database), "--run-id", "inspect-test"])
    capsys.readouterr()

    result = main(["inspect", "inspect-test", "--db", str(database)])
    output = capsys.readouterr().out
    assert result == 0
    assert "Workflow: inspect-test" in output
    assert "requirements: succeeded" in output


def test_inspect_missing_run_returns_two(tmp_path, capsys):
    result = main(["inspect", "missing", "--db", str(tmp_path / "missing.sqlite3")])
    assert result == 2
    assert "not found" in capsys.readouterr().out
