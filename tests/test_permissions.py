from agentforge.core.permissions import (
    Authorization,
    ToolPolicy,
    ToolRequest,
)


def request(capability: str) -> ToolRequest:
    return ToolRequest("req-1", capability, "devops_engineer")


def test_read_capability_is_allowed():
    decision = ToolPolicy().authorize(request("project.read"))
    assert decision.result is Authorization.ALLOW


def test_unknown_capability_is_denied():
    decision = ToolPolicy().authorize(request("unknown.capability"))
    assert decision.result is Authorization.DENY


def test_prohibited_capability_is_denied_even_if_approved():
    decision = ToolPolicy().authorize(request("host.shell"), approved=True)
    assert decision.result is Authorization.DENY


def test_deployment_requires_explicit_approval():
    policy = ToolPolicy()
    assert policy.authorize(request("deployment.publish")).result is Authorization.REQUIRE_APPROVAL
    assert policy.authorize(
        request("deployment.publish"), approved=True
    ).result is Authorization.ALLOW
