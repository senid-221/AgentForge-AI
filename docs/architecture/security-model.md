# AgentForge security model — foundation

## Policy principle

Tool access is independent from agent identity. A specialist's role or prompt does not grant permission to perform an action. Each tool adapter must ask the policy layer to authorize a specific capability.

The initial `ToolPolicy` is default-deny:
- Registered read and planning capabilities are allowed.
- Workspace writes, sandbox execution, Git pushes, production publication, database migrations, and network access require explicit approval.
- Host shell access, host filesystem writes, secret reads, purchases, and account permission changes are denied.
- Unknown capabilities are denied.

## Important limitation

The policy module only returns a decision. It does not itself secure a process, container, filesystem, network, Git credential, or database. Enforcement belongs in tool adapters and infrastructure. Generated code must run in an isolated sandbox with resource limits and no host secrets. Network access should be disabled unless a narrowly scoped, approved task needs it.

## Approval requirements

An approval should be bound to:
- A unique request ID.
- The exact capability and target resource.
- The proposed change or command.
- The approving human and timestamp.
- A single use or short expiry.

A generic approval must never authorize unrelated future actions. Production and destructive operations should require a fresh review of the exact proposed action.

## Next security milestones

1. Bind approvals to immutable request payload hashes and expiry.
2. Implement a tool gateway that enforces policy decisions.
3. Add isolated sandbox execution with CPU, memory, time, filesystem, and network controls.
4. Add secret redaction and audit events.
5. Add security tests for path traversal, prompt injection, tool escalation, and approval replay.
