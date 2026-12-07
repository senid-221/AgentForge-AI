"""Illustrative workspace tool registration.

This example shows how a trusted application can wire the gateway to a workspace.
The write operation will pause unless the application supplies a matching,
unexpired ApprovalGrant after a human approves the exact request.
"""
from pathlib import Path

from agentforge.core.permissions import ToolRequest
from agentforge.tools.gateway import ApprovalGrant, ToolGateway
from agentforge.tools.workspace import Workspace


def build_gateway(root: str | Path) -> tuple[ToolGateway, Workspace]:
    workspace = Workspace(root)
    gateway = ToolGateway()
    gateway.register(
        "project.read",
        lambda request, payload: workspace.read_text(request.target),
    )
    gateway.register(
        "workspace.write",
        lambda request, payload: workspace.write_text(request.target, str(payload)),
    )
    return gateway, workspace


if __name__ == "__main__":
    tools, _ = build_gateway(".agentforge-workspace")
    read_request = ToolRequest(
        "read-001", "project.read", "frontend_engineer", "README.md"
    )
    print(tools.execute(read_request))
