"""Default-deny tool authorization decisions.

This is a policy primitive, not a complete security boundary. Tool adapters must
enforce the returned decision and sandbox generated code independently.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Authorization(str, Enum):
    ALLOW = "allow"
    REQUIRE_APPROVAL = "require_approval"
    DENY = "deny"


@dataclass(frozen=True)
class ToolRequest:
    request_id: str
    capability: str
    actor_role: str
    target: str = ""

    def __post_init__(self) -> None:
        if not self.request_id.strip():
            raise ValueError("request_id is required")
        if not self.capability.strip():
            raise ValueError("capability is required")
        if not self.actor_role.strip():
            raise ValueError("actor_role is required")


@dataclass(frozen=True)
class AuthorizationDecision:
    result: Authorization
    reason: str


@dataclass(frozen=True)
class ToolPolicy:
    """Explicit capability policy; unknown capabilities are denied by default."""

    allowed_capabilities: frozenset[str] = frozenset({
        "project.read",
        "requirements.read",
        "tests.read",
        "security.scan",
        "architecture.write",
        "design.write",
        "requirements.write",
        "docs.write",
        "deployment.plan",
        "database.plan",
    })
    approval_capabilities: frozenset[str] = frozenset({
        "workspace.write",
        "sandbox.execute",
        "git.push",
        "deployment.publish",
        "database.migrate",
        "external.network",
    })
    denied_capabilities: frozenset[str] = frozenset({
        "secrets.read",
        "host.shell",
        "host.filesystem.write",
        "billing.purchase",
        "account.permissions.change",
    })

    def authorize(
        self, request: ToolRequest, *, approved: bool = False
    ) -> AuthorizationDecision:
        capability = request.capability
        if capability in self.denied_capabilities:
            return AuthorizationDecision(
                Authorization.DENY,
                f"Capability {capability!r} is prohibited by the default policy.",
            )
        if capability in self.allowed_capabilities:
            return AuthorizationDecision(
                Authorization.ALLOW,
                f"Capability {capability!r} is permitted.",
            )
        if capability in self.approval_capabilities:
            if approved:
                return AuthorizationDecision(
                    Authorization.ALLOW,
                    f"Capability {capability!r} has explicit approval.",
                )
            return AuthorizationDecision(
                Authorization.REQUIRE_APPROVAL,
                f"Capability {capability!r} requires human approval.",
            )
        return AuthorizationDecision(
            Authorization.DENY,
            f"Capability {capability!r} is not registered in the policy.",
        )
