# Restart Handoff - 2026-04-06

## Purpose

This note preserves the important project and environment state before restarting Codex/Antigravity so work can resume cleanly without re-discovery.

## Current Project Direction

HS_Trident is now being treated as a tooling-first X-Plane aircraft development platform under the Penguin Aero framing.

Canonical direction docs:

- `README.md`
- `PROJECT_STATUS.md`
- `docs/PROJECT_DIRECTION.md`
- `docs/PENGUIN_AERO_MVP_WORKFLOW.md`
- `docs/REPO_STOCKTAKE_2026-04-06.md`

## Sandlin Goat Status

Sandlin Goat is now the first repo-local Penguin Aero benchmark package.

Canonical package:

- `aircraft/Sandlin_Goat/Sandlin_Goat.acf`

Canonical spec:

- `aircraft/Sandlin_Goat/sandlin_goat.yaml`

Canonical blueprint:

- `aircraft/Sandlin_Goat/sandlin_goat_blueprint.json`

### Verified Before Restart

- `python3 tools/spec_sync.py aircraft/Sandlin_Goat/sandlin_goat.yaml aircraft/Sandlin_Goat/Sandlin_Goat.acf`
  - result: PASS
- `python3 tools/ci_pipeline.py run aircraft/Sandlin_Goat/sandlin_goat.yaml --quiet`
  - result: PASS

Sandlin Goat should now be treated as:

- validation-passing benchmark
- repo-local truth source
- first honest Penguin Aero proof point

## Blender MCP Status

Blender-side MCP connector is running in Blender on:

- `ws://127.0.0.1:9876`

The MCP project is located at:

- `/home/startux/Code/antigravity-blender-mcp`

Built server entry point:

- `/home/startux/Code/antigravity-blender-mcp/src/mcp-server/dist/index.js`

Blender addon source:

- `/home/startux/Code/antigravity-blender-mcp/src/blender-addon/mcp_connector_v2.py`

## Antigravity MCP Config

Antigravity already has `blender-mcp` configured in:

- `/home/startux/.gemini/antigravity/mcp_config.json`

Configured values:

- command: `node`
- args: `/home/startux/Code/antigravity-blender-mcp/src/mcp-server/dist/index.js`
- env:
  - `BLENDER_HOST=127.0.0.1`
  - `BLENDER_PORT=9876`

## Codex MCP Config

Codex now also has `blender-mcp` configured in:

- `/home/startux/.codex/config.toml`

Configured stanza:

```toml
[mcp_servers.blender-mcp]
command = "node"
args = ["/home/startux/Code/antigravity-blender-mcp/src/mcp-server/dist/index.js"]

[mcp_servers.blender-mcp.env]
BLENDER_HOST = "127.0.0.1"
BLENDER_PORT = "9876"
```

CLI verification before restart:

- `codex mcp list`
  - shows `blender-mcp` enabled
- `codex mcp get blender-mcp`
  - shows the expected command, args, and env

## Important Caveat

The active Codex session was started **before** the Blender MCP was registered in Codex config.

That means:

- the current conversation may still not see the MCP tool registry update
- a fresh Codex session or restart is expected before Blender MCP becomes usable here

## Immediate Post-Restart Checks

After restart, do these first:

1. Confirm Blender is still running the MCP server on `ws://127.0.0.1:9876`
2. Start a fresh Codex session in this repo
3. Ask Codex to check available MCP servers/resources
4. Try a simple Blender MCP action such as Blender status

## If Blender MCP Still Does Not Appear

Check in this order:

1. `codex mcp list`
   - confirm `blender-mcp` still shows as enabled
2. Blender MCP panel
   - confirm server still says running on `127.0.0.1:9876`
3. New session
   - ensure this is a session created after the config change
4. If still missing, investigate Codex session reload behavior rather than MCP project wiring

## Recommended Next Task After Restart

If Blender MCP is visible in the new session, the next high-value task is:

- verify Codex can successfully talk to Blender through `blender-mcp`
- then design how Penguin Aero should use Blender MCP for aircraft visual workflow acceleration

That should probably start with a minimal smoke test rather than a large modeling task.
