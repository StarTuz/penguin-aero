# Blender MCP Workflow

## Purpose

This document defines the current repo-local workflow for using Blender through `blender-mcp` from Codex.

It exists to make Blender-assisted work restart-safe, testable, and independent of chat memory.

## Current Status

As of 2026-04-06, Codex successfully completed a live smoke test against Blender through `blender-mcp`.

Verified capabilities:

- connect to Blender over MCP
- inspect the active scene
- create a mesh object
- read the scene again and confirm the object exists
- remove temporary test objects

Verified environment:

- Blender host: `127.0.0.1`
- Blender port: `9876`
- Blender version: `5.1.0`
- Blender MCP addon version: `2.1.0`

## Canonical Configuration

Codex MCP config:

- `/home/startux/.codex/config.toml`

Configured server:

```toml
[mcp_servers.blender-mcp]
command = "node"
args = ["/home/startux/Code/antigravity-blender-mcp/src/mcp-server/dist/index.js"]

[mcp_servers.blender-mcp.env]
BLENDER_HOST = "127.0.0.1"
BLENDER_PORT = "9876"
```

Supporting project:

- `/home/startux/Code/antigravity-blender-mcp`

## What This Workflow Is For

Use Blender MCP for fast visual iteration tasks that benefit from direct scene access, such as:

- creating rough aircraft geometry prototypes
- generating placeholders for visual package structure
- inspecting scene contents without switching tools
- applying repeatable scripted transforms or materials
- exporting or preparing future geometry automation workflows

Do not treat Blender MCP as the source of truth for aerodynamic correctness, aircraft configuration, or package validation.

Those remain grounded in:

- aircraft YAML specifications
- ACF tooling and validators
- dependency and asset validation tools
- X-Plane-specific export and validation workflow

## Minimal Smoke Test

Use this sequence after restarts or environment changes:

1. Check Blender MCP connectivity with the `status` tool.
2. Inspect the current scene with the `scene` tool.
3. Create a clearly named temporary object such as `CodexSmokeTestCube`.
4. Re-read the scene and confirm the object appears.
5. Remove the temporary object.

Success means the MCP round trip works for:

- connection
- read access
- write access
- cleanup

## Recommended Working Pattern

For normal repo work, use Blender MCP in this order:

1. Start with a non-destructive scene inspection.
2. Make the smallest useful change possible.
3. Verify the result from Blender, not just from intent.
4. Clean up obvious test artifacts immediately.
5. Record the workflow or script if the step is likely to repeat.

This keeps visual experimentation compatible with the repo's validation-first philosophy.

## Known Limitation

The `preview` helper currently fails in this environment because it tries to use a renderer enum that Blender `5.1.0` does not accept.

Implication:

- MCP connectivity is healthy
- scene read/write operations are healthy
- preview rendering needs compatibility work in the MCP project before it should be treated as reliable

## Relation To Penguin Aero MVP Workflow

Blender MCP fits primarily into Stage 5, "Fast Iteration To Flyable Quality", and secondarily into Stage 3, "Aircraft Skeleton Generation".

Best use cases right now:

- quick visual prototypes
- repeatable placeholder geometry
- workflow acceleration for aircraft asset iteration

Not yet a replacement for:

- X-Plane export validation
- package dependency checking
- aircraft spec governance

## Next Recommended Steps

1. Keep using the smoke test after restarts until the setup has proven stable over time.
2. Fix the `preview` compatibility issue in the Blender MCP project.
3. Execute the first repo-native geometry prototype task for Sandlin Goat as defined in `aircraft/Sandlin_Goat/BLENDER_MCP_PROTOTYPE.md`.
4. Decide how Blender-generated assets should be stored, validated, and exported within aircraft directories.
