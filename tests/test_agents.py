import pytest

from agentforge.core.agents import (
    AgentRole,
    AgentSpec,
    DEFAULT_AGENT_TEAM,
    get_agent_spec,
)


def test_default_team_contains_expected_specialists():
    roles = {agent.role for agent in DEFAULT_AGENT_TEAM}
    assert AgentRole.ARCHITECT in roles
    assert AgentRole.SECURITY_REVIEWER in roles
    assert AgentRole.QA_ENGINEER in roles
    assert len(roles) == len(DEFAULT_AGENT_TEAM)


def test_agent_spec_rejects_blank_mission():
    with pytest.raises(ValueError, match="required"):
        AgentSpec(AgentRole.ARCHITECT, "Architect", " ", frozenset())


def test_lookup_returns_architect_spec():
    spec = get_agent_spec(AgentRole.ARCHITECT)
    assert "interfaces" in spec.mission
