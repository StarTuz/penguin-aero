# Sandlin Goat Blender MCP Prototype

## Purpose

This document defines the first small, repo-native Blender MCP modeling task for Sandlin Goat.

The goal is not to produce final art. The goal is to prove that Penguin Aero can turn structured aircraft data into a useful visual blockout with a short, repeatable agent-assisted workflow.

## Prototype Name

`Sandlin Goat Visual Blockout v0`

## Why This Is The Right Next Step

We have already proven that Codex can connect to Blender, inspect the scene, create geometry, and clean up through `blender-mcp`.

The next useful milestone is to convert that infrastructure into a concrete aircraft task with:

- repo-local inputs
- bounded scope
- visible output
- acceptance criteria

## Source Inputs

Use these files as the authoritative starting point:

- `aircraft/Sandlin_Goat/sandlin_goat.yaml`
- `aircraft/Sandlin_Goat/sandlin_goat_blueprint.json`
- `aircraft/Sandlin_Goat/sandlin_goat_blender_setup.py`

Key dimensions from the YAML:

- fuselage length: `5.21 m`
- fuselage diameter estimate: `0.6 m`
- main wing semi-span: `5.5 m`
- main wing root chord: `1.6 m`
- main wing tip chord: `1.3 m`
- horizontal stabilizer semi-span: `1.5 m`
- vertical stabilizer semi-span: `0.8 m`

## Scope

Build a simple visual blockout containing only:

- fuselage tube
- parasol main wing
- horizontal stabilizer
- vertical stabilizer
- wheel and skid placeholders
- optional seat or pilot reference marker

The prototype should be recognizable as a Sandlin Goat-style glider from overall proportions alone.

## Non-Goals

Do not spend time on:

- cockpit detail
- rigging wires
- fabric seams
- UV unwrap quality
- final textures
- X-Plane export optimization
- perfect structural fidelity

This is a shape-and-workflow prototype, not a production model.

## Artifact Layout

Use this layout for Blender-side work:

- `aircraft/Sandlin_Goat/models/`
- `aircraft/Sandlin_Goat/objects/`

Intended usage:

- `models/` stores `.blend` sources and helper notes
- `objects/` stores exported X-Plane-oriented assets when export work begins

## Recommended File Names

When the first blockout is created, prefer:

- `aircraft/Sandlin_Goat/models/sandlin_goat_blockout_v0.blend`
- `aircraft/Sandlin_Goat/models/README.md`

If intermediate exports are needed later, use names such as:

- `aircraft/Sandlin_Goat/objects/sandlin_goat_blockout_fuselage.obj`
- `aircraft/Sandlin_Goat/objects/sandlin_goat_blockout_wing.obj`

## Suggested MCP Execution Pattern

1. Inspect the scene and clear only if working in a disposable modeling scene.
2. Create the fuselage as a simple tube or elongated primitive using the YAML fuselage dimensions.
3. Create a single parasol wing blockout sized from span and chord values.
4. Add horizontal and vertical tail placeholders using the tail dimensions.
5. Add simple landing gear markers at the YAML positions.
6. Re-inspect the scene and confirm naming and object count.
7. Save the result into `aircraft/Sandlin_Goat/models/` when save/export handling is ready.

## Acceptance Criteria

The prototype is successful if:

- the scene contains named objects for the major external components
- the proportions roughly match the YAML dimensions
- the layout clearly reflects the parasol-wing glider configuration
- the task can be repeated from repo-local inputs without relying on memory
- the result is good enough to discuss asset structure and export strategy

## Follow-On Questions After v0

Once the blockout exists, decide:

1. Should Blender source files be treated as benchmark artifacts in the repo?
2. Should we generate geometry directly from YAML where possible?
3. What validation should exist between Blender assets and aircraft package structure?
4. How should X-Plane export naming map onto repo conventions?
