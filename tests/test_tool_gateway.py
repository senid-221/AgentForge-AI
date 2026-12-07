from datetime import datetime, timedelta, timezone

import pytest

from agentforge.core.permissions import ToolRequest
from agentforge.tools.gateway import (
    ApprovalGrant,
    ApprovalRequired,
    ToolGateway,
)


def future_expiry():
    return (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat()


def test_allowed_capability_dispatches_registered_handler():
    gateway = ToolGateway()
    gateway.register("architecture.write", lambda request, payload: payload)
    request = ToolRequest("a1", "architecture.write", "architect", "docs/design.md")
    assert gateway.execute(request, "architecture") == "architecture"


def test_workspace_write_requires_exact_request_approval():
    gateway = ToolGateway()
    gateway.register("workspace.write", lambda request, payload: payload)
    request = ToolRequest("w1", "workspace.write", "frontend_engineer", "src/App.tsx")
    with pytest.raises(ApprovalRequired):
        gateway.execute(request, "source")

    grant = ApprovalGrant.for_request(
        request, approved_by="project-owner", expires_at=future_expiry()
    )
    assert gateway.execute(request, "source", approval=grant) == "source"


def test_approval_cannot_be_reused_for_different_target():
    gateway = ToolGateway()
    gateway.register("workspace.write", lambda request, payload: payload)
    approved = ToolRequest("w2", "workspace.write", "backend_engineer", "src/api.py")
    other = ToolRequest("w2", "workspace.write", "backend_engineer", "src/auth.py")
    grant = ApprovalGrant.for_request(
        approved, approved_by="owner", expires_at=future_expiry()
    )
    with pytest.raises(ApprovalRequired):
        gateway.execute(other, "code", approval=grant)


def test_agent_role_cannot_escalate_capabilities():
    gateway = ToolGateway()
    gateway.register("workspace.write", lambda request, payload: payload)
    request = ToolRequest("e1", "workspace.write", "security_reviewer", "src/app.py")
    with pytest.raises(PermissionError, match="cannot use"):
        gateway.execute(request, "code")


def test_host_shell_is_not_registerable():
    gateway = ToolGateway()
    with pytest.raises(ValueError, match="unrecognized"):
        gateway.register("host.shell", lambda request, payload: None)
