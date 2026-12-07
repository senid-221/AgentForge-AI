# Getting started

## Requirements

- Python 3.10 or newer.
- Git.
- No model API key is needed for the deterministic demo.

## Clone the repository and upstream sources

```bash
git clone --recurse-submodules https://github.com/senid-221/AgentForge-AI.git
cd AgentForge-AI
```

If you cloned without submodules, run `git submodule update --init --recursive`.

## Install

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1

python -m pip install -e ".[dev]"
```

## Run the deterministic demo

```bash
python -m agentforge demo
```

The demo creates a small workflow, executes deterministic placeholder handlers, and stores the run in `.agentforge/runs.sqlite3`. It does not call an LLM and does not generate a real application.

## Inspect a run

Use the workflow ID printed by the demo:

```bash
python -m agentforge inspect YOUR_WORKFLOW_ID
```

You can select a different SQLite path with `--db` and choose a stable demo ID with `--run-id`.

## Current maturity

The CLI is a development harness for the workflow engine. Real model-provider adapters, a production approval service, sandboxed code execution, project scaffolding, and end-to-end software delivery are still being built.
