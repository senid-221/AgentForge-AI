"""Tool gateway with role checks and request-bound human approvals."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Mapping

from agentforge.core.agents import AgentRole, DEFAULT_AGENT_TEAM
from agentforge.core.permissions import Authorization, ToolPolicy, ToolRequest


class ApprovalRequired(PermissionError):
    """Raised when an action is valid but needs a human approval grant."""


def request_fingerprint(request: ToolRequest) -> str:
    """Create a stable digest binding approval to one exact tool request."""
    payload = {
        "request_id": request.request_id,
        "capability": request.capability,
        "actor_role": request.actor_role,
        "target": request.target,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class ApprovalGrant:
    request_fingerprint: str
    approved_by: str
    expires_at: str

    @classmethod
    def for_request(
        cls, request: ToolRequest, *, approved_by: str, expires_at: str
    ) -> "ApprovalGrant":
        """Construct a grant after the trusted UI records a human approval."""
        if not approved_by.strip():
            raise ValueError("approved_by is required")
        expiry = datetime.fromisoformat(expires_at)
        if expiry.tzinfo is None:
            raise ValueError("expires_at must include a timezone")
        return cls(request_fingerprint(request), approved_by, expires_at)

    def is_valid_for(
        self, request: ToolRequest, *, now: datetime | None = None
    ) -> bool:
        if not self.approved_by.strip():
            return False
        if self.request_fingerprint != request_fingerprint(request):
            return False
        expiry = datetime.fromisoformat(self.expires_at)
        if expiry.tzinfo is None:
            return False
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            raise ValueError("now must include a timezone")
        return current < expiry


ToolHandler = Callable[[ToolRequest, object], object]


class ToolGateway:
    """Authorize each tool invocation before dispatching to a registered adapter."""

    def __init__(self, policy: ToolPolicy | None = None) -> None:
        self.policy = policy or ToolPolicy()
        self._handlers: dict[str, ToolHandler] = {}
        self._agents = {spec.role.value: spec for spec in DEFAULT_AGENT_TEAM}

    def register(self, capability: str, handler: ToolHandler) -> None:
        known = (
            self.policy.allowed_capabilities
            | self.policy.approval_capabilities
        )
        if capability not in known:
            raise ValueError(f"Cannot register unrecognized capability: {capability}")
        if capability in self.policy.denied_capabilities:
            raise ValueError(f"Cannot register prohibited capability: {capability}")
        if capability in self._handlers:
            raise ValueError(f"Handler already registered for {capability}")
        self._handlers[capability] = handler

    def execute(
        self,
        request: ToolRequest,
        payload: object = None,
        *,
        approval: ApprovalGrant | None = None,
    ) -> object:
        agent = self._agents.get(request.actor_role)
        if agent is None:
            raise PermissionError(f"Unknown agent role: {request.actor_role}")
        if request.capability not in agent.allowed_capabilities:
            raise PermissionError(
                f"Agent role {request.actor_role!r} cannot use "
                f"{request.capability!r}."
            )

        handler = self._handlers.get(request.capability)
        if handler is None:
            raise LookupError(
                f"No tool handler registered for {request.capability!r}."
            )

        approved = approval is not None and approval.is_valid_for(request)
        decision = self.policy.authorize(request, approved=approved)
        if decision.result is Authorization.DENY:
            raise PermissionError(decision.reason)
        if decision.result is Authorization.REQUIRE_APPROVAL:
            raise ApprovalRequired(decision.reason)

        return handler(request, payload)
