# Upstream ChatDev source repositories

AgentForge tracks the original ChatDev repositories as Git submodules so their complete source trees and histories remain attributable and are not flattened into the AgentForge codebase.

| Path | Upstream repository | Tracked ref |
|---|---|---|
| `upstream/chatdev-v2` | https://github.com/OpenBMB/ChatDev | `main` |
| `upstream/chatdev-v1` | https://github.com/OpenBMB/ChatDev | `chatdev1.0` |

## Clone with upstream source

```bash
git clone --recurse-submodules https://github.com/senid-221/AgentForge-AI.git
```

If you already cloned the repository:

```bash
git submodule update --init --recursive
```

The gitlinks currently pin these upstream commits:
- ChatDev 2.0: `464a681ba7bda869db97a50c5fa707c9a0fb57a0`
- ChatDev 1.0: `31fd994416a251ecdeb1f0a73c329271743bfb56`

Submodule updates are deliberate changes: update the submodule checkout, review the upstream diff and license/notice changes, then commit the new gitlink. Do not modify upstream repositories from AgentForge.

See [the research notes](../docs/research/upstream-projects.md) for architectural findings and the adaptation policy.
