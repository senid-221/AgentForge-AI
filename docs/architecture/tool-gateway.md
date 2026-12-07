# Tool gateway and workspace

## Authorization sequence

Every tool request contains a unique request ID, capability, actor role, and target. The gateway:

1. Resolves the actor against the registered specialist-agent team.
2. Checks the role's capability allowlist.
3. Requires a registered adapter for the requested capability.
4. Evaluates the global default-deny policy.
5. For approval-required actions, verifies that the approval grant matches the exact request fingerprint and has not expired.
6. Dispatches to the adapter only after authorization succeeds.

An approval for one target cannot be reused for a different path or capability. Prohibited capabilities remain denied even if a caller supplies an approval grant.

## Workspace

The initial workspace adapter confines relative paths to a configured root, rejects absolute and parent-traversal paths, checks resolved paths (including existing symlinks), and enforces a per-file size limit. It provides text read/write only; it does not expose shell execution, deletion, or network access.

## Important security limitations

- The Python `ApprovalGrant` object is a prototype contract, not a cryptographically signed authorization token. Only a trusted approval service/UI should issue grants in a production deployment.
- Path checks are not a substitute for an OS/container security boundary and may be vulnerable to time-of-check/time-of-use races if an attacker can mutate the workspace concurrently.
- Tool handlers must validate their own payloads and never interpolate untrusted input into shell commands or SQL.
- Generated code must still run in a separately isolated sandbox with resource limits, no host secrets, and network disabled by default.

The next implementation milestone is a real approval service and sandboxed tool adapter layer.
