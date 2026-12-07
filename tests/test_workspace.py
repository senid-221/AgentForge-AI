import pytest

from agentforge.tools.workspace import Workspace, WorkspaceError


def test_workspace_reads_and_writes_relative_files(tmp_path):
    workspace = Workspace(tmp_path / "project")
    workspace.write_text("src/app.py", "print('hello')")
    assert workspace.read_text("src/app.py") == "print('hello')"


def test_workspace_rejects_parent_traversal(tmp_path):
    workspace = Workspace(tmp_path / "project")
    with pytest.raises(WorkspaceError, match="escapes"):
        workspace.write_text("../outside.txt", "no")


def test_workspace_rejects_absolute_paths(tmp_path):
    workspace = Workspace(tmp_path / "project")
    with pytest.raises(WorkspaceError, match="relative"):
        workspace.read_text(str(tmp_path / "outside.txt"))


def test_workspace_enforces_file_size_limit(tmp_path):
    workspace = Workspace(tmp_path / "project", max_file_bytes=4)
    with pytest.raises(WorkspaceError, match="size limit"):
        workspace.write_text("large.txt", "12345")
