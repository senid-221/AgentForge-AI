"""Typed specialist-agent contracts; execution is delegated to the orchestrator."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class AgentRole(str, Enum):
    PRODUCT_ANALYST = "product_analyst"
    ARCHITECT = "architect"
    UI_UX_DESIGNER = "ui_ux_designer"
    FRONTEND_ENGINEER = "frontend_engineer"
    BACKEND_ENGINEER = "backend_engineer"
    DATABASE_ENGINEER = "database_engineer"
    QA_ENGINEER = "qa_engineer"
    SECURITY_REVIEWER = "security_reviewer"
    DEVOPS_ENGINEER = "devops_engineer"
    TECHNICAL_WRITER = "technical_writer"


@dataclass(frozen=True)
class AgentSpec:
    role: AgentRole
    display_name: str
    mission: str
    allowed_capabilities: frozenset[str]

    def __post_init__(self) -> None:
        if not self.display_name.strip() or not self.mission.strip():
            raise ValueError("agent display_name and mission are required")
        if any(not capability.strip() for capability in self.allowed_capabilities):
            raise ValueError("agent capabilities must be non-empty strings")


DEFAULT_AGENT_TEAM: tuple[AgentSpec, ...] = (
    AgentSpec(
        AgentRole.PRODUCT_ANALYST,
        "Product Analyst",
        "Convert user goals into requirements and measurable acceptance criteria.",
        frozenset({"project.read", "requirements.write"}),
    ),
    AgentSpec(
        AgentRole.ARCHITECT,
        "Software Architect",
        "Design system boundaries, interfaces, data models, and technical decisions.",
        frozenset({"project.read", "requirements.read", "architecture.write"}),
    ),
    AgentSpec(
        AgentRole.UI_UX_DESIGNER,
        "UI/UX Designer",
        "Specify accessible user journeys, interaction states, and visual behavior.",
        frozenset({"project.read", "design.write"}),
    ),
    AgentSpec(
        AgentRole.FRONTEND_ENGINEER,
        "Frontend Engineer",
        "Implement client-side experiences against approved interfaces.",
        frozenset({"project.read", "workspace.write", "tests.read"}),
    ),
    AgentSpec(
        AgentRole.BACKEND_ENGINEER,
        "Backend Engineer",
        "Implement application services and validated API contracts.",
        frozenset({"project.read", "workspace.write", "tests.read"}),
    ),
    AgentSpec(
        AgentRole.DATABASE_ENGINEER,
        "Database Engineer",
        "Design schemas and reversible migrations for review.",
        frozenset({"project.read", "workspace.write", "database.plan"}),
    ),
    AgentSpec(
        AgentRole.QA_ENGINEER,
        "QA Engineer",
        "Create and run tests in an isolated execution environment.",
        frozenset({"project.read", "tests.read", "sandbox.execute"}),
    ),
    AgentSpec(
        AgentRole.SECURITY_REVIEWER,
        "Security Reviewer",
        "Review threat models, dependencies, permissions, and sensitive changes.",
        frozenset({"project.read", "security.scan"}),
    ),
    AgentSpec(
        AgentRole.DEVOPS_ENGINEER,
        "DevOps Engineer",
        "Prepare reproducible builds, CI, deployment plans, and rollback guidance.",
        frozenset({"project.read", "workspace.write", "deployment.plan"}),
    ),
    AgentSpec(
        AgentRole.TECHNICAL_WRITER,
        "Technical Writer",
        "Produce setup, usage, operations, and handoff documentation.",
        frozenset({"project.read", "docs.write"}),
    ),
)


def get_agent_spec(role: AgentRole) -> AgentSpec:
    """Return the default specialist specification for a role."""
    for spec in DEFAULT_AGENT_TEAM:
        if spec.role is role:
            return spec
    raise KeyError(f"No default agent specification registered for {role.value}")
