# AgentForge AI

**An AI software engineering team that plans, builds, tests, reviews, and delivers software.**

AgentForge AI is an independent, safety-first multi-agent software engineering platform. It studies proven ideas from ChatDev 1.0 and ChatDev 2.0 while building an original, modular engine with explicit task state, controlled tool access, reproducible execution, and human approval gates.

## Project status

**Phase 1 — Foundation and architecture.** The repository is being initialized. Core orchestration primitives and tests are being added before importing or adapting upstream implementations.

## Design goals

- Turn a user brief into a reviewed, testable software delivery plan.
- Coordinate specialist agents through a dependency-aware workflow.
- Keep task state, artifacts, decisions, and execution events traceable.
- Require approval before risky actions such as destructive changes, deployment, or external publication.
- Run generated code in an isolated sandbox; never execute model-generated shell commands on the host by default.
- Support multiple model providers behind a stable interface.
- Measure quality with tests, security checks, maintainability, cost, and task completion.

## Planned specialist roles

Product Analyst · Software Architect · UI/UX Designer · Frontend Engineer · Backend Engineer · Database Engineer · QA Engineer · Security Reviewer · DevOps Engineer · Technical Writer.

## Repository layout

```text
agentforge/
  core/          # task models, workflow graph, orchestration contracts
  agents/        # specialist agent definitions
  providers/     # model-provider adapters
  tools/         # permissioned tools
  sandbox/       # isolated execution interface
  memory/        # project memory and retrieval
docs/
  architecture/  # architecture decisions and system design
  research/      # upstream research and attribution
tests/
examples/
```

## Getting started

The runtime is under active development. The first milestone is a deterministic workflow engine that can validate dependencies and track task states without requiring an LLM API key.

## Upstream research and attribution

AgentForge AI is informed by:
- [OpenBMB/ChatDev — ChatDev 2.0](https://github.com/OpenBMB/ChatDev/tree/main)
- [OpenBMB/ChatDev — ChatDev 1.0 legacy branch](https://github.com/OpenBMB/ChatDev/tree/chatdev1.0)

The upstream projects remain separate and unchanged. Before adapting any upstream source files, we will preserve their license and notices, identify copied or modified files, and document the changes. See [docs/research/upstream-projects.md](docs/research/upstream-projects.md).

## Quality principles

AgentForge will not claim to be "better" based on agent count or marketing. Improvements will be evaluated using reproducible benchmark tasks, test pass rate, security findings, completion rate, cost, and elapsed time.

## License

The original AgentForge components will receive an explicit license once the initial source boundary and any upstream-derived code are settled. Do not assume that upstream ChatDev licensing automatically applies to original AgentForge code.
