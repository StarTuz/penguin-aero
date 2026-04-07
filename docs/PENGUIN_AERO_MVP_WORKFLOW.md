# Penguin Aero MVP Workflow

## Purpose

This document defines the first repeatable aircraft-production workflow for **Penguin Aero**.

It exists so the repo can be operated as a product system rather than a loose collection of tools. If Sandlin Goat becomes a successful proof point, this workflow is the process we should be able to point to and say:

> this is how Penguin Aero creates very good X-Plane aircraft in months instead of years.

## Scope

This is the **MVP workflow**, not the final ideal platform.

It is designed for:

- X-Plane aircraft packages
- agent-assisted development
- small-team execution
- strong validation and auditability
- high-quality but not necessarily study-level output

## Product Promise

Penguin Aero should be able to take an aircraft from source materials to a strong flyable package through a staged pipeline that is:

- faster than traditional aircraft development
- more structured than ad-hoc scripting
- safer for agentic workflows
- repeatable across more than one airframe

## Workflow Overview

The MVP workflow has six stages:

1. Reference ingestion
2. Structured blueprint creation
3. Aircraft skeleton generation
4. Validation and dependency control
5. Fast iteration to flyable quality
6. Release candidate packaging

Each stage should produce concrete artifacts that the next stage can consume.

## Stage 1: Reference Ingestion

### Goal

Turn scattered source material into usable project inputs.

### Typical Inputs

- manuals
- brochures
- public specifications
- blueprints
- existing aircraft examples
- user notes and constraints

### Outputs

- aircraft-specific research notes
- normalized values and terminology
- variant notes
- source traceability for important dimensions/performance data

### Current Repo Support

- `research/`
- `Trident/`
- `tools/knowledge_base.py`
- `tools/knowledge_base.json`

### Success Criteria

- the team can answer basic geometry/performance/system questions from organized repo artifacts
- important assumptions are explicit
- the next stage does not depend on memory or chat history

## Stage 2: Structured Blueprint Creation

### Goal

Convert references into a machine-usable aircraft definition.

### Typical Outputs

- YAML aircraft spec
- optional blueprint/governance JSON
- aircraft-level constraints and classification
- target ACF path and package layout expectations

### Current Repo Support

- aircraft YAML files such as `aircraft/Sandlin_Goat/sandlin_goat.yaml`
- blueprint JSON such as `aircraft/Sandlin_Goat/sandlin_goat_blueprint.json`
- governance-aware validation in `tools/acf_validator.py`
- spec checking in `tools/spec_sync.py`

### Success Criteria

- aircraft identity, class, geometry, speeds, and major package expectations are explicit
- future agents can work from the blueprint without reinterpretation
- unsafe ambiguity is pushed out of the workflow early

## Stage 3: Aircraft Skeleton Generation

### Goal

Produce a workable starting aircraft package quickly.

### Typical Outputs

- base ACF or ACF patch set
- generated Plane Maker values or guide
- placeholder or initial airfoils
- initial asset layout
- initial plugin/system stubs where needed

### Current Repo Support

- `tools/acf_generator.py`
- `tools/acf_patcher.py`
- `tools/acf_patcher_validated.py`
- `tools/rebuild_sandlin.py`
- `tools/naca_to_afl.py`
- `docs/BLENDER_MCP_WORKFLOW.md`
- aircraft-specific guides under `aircraft/`

### Success Criteria

- the aircraft can be scaffolded quickly from structured inputs
- the output is good enough to start validation and iteration
- the process is not dependent on bespoke one-off manual heroics

## Stage 4: Validation And Dependency Control

### Goal

Make agent speed safe by catching bad edits early.

### Validation Areas

- schema validity
- governance zone compliance
- dependency completeness
- transitive asset integrity
- spec agreement
- OBJ and geometry sanity checks

### Current Repo Support

- `tools/acf_validator.py`
- `tools/dependency_validator.py`
- `tools/dependency_graph.py`
- `tools/asset_manifest.py`
- `tools/spec_sync.py`
- `tools/obj_validator.py`
- `tools/ci_pipeline.py`

### Success Criteria

- invalid references are detected automatically
- hallucinated or out-of-bounds edits are blocked
- aircraft package health can be checked with a short repeatable command sequence
- failures are legible enough for an agent or teammate to recover quickly

## Stage 5: Fast Iteration To Flyable Quality

### Goal

Move from “valid package” to “very good aircraft” with short iteration loops.

### Activities

- refine geometry
- tune weights and speeds
- improve assets
- improve systems behavior
- visualize and diff changes
- re-run validation after every meaningful step

### Current Repo Support

- `tools/acf_visualizer.py`
- `tools/acf_diff.py`
- `tools/ci_pipeline.py`
- `docs/BLENDER_MCP_WORKFLOW.md`
- plugin experiments under `plugins/`
- aircraft testbeds under `aircraft/`

### Success Criteria

- iteration cycles are short enough to support frequent improvement
- the aircraft becomes coherent and enjoyable, not merely technically valid
- progress can continue without collapsing into undocumented manual debugging

## Stage 6: Release Candidate Packaging

### Goal

Turn a flyable aircraft into a shippable package and a reusable benchmark.

### Typical Outputs

- validated aircraft directory
- manifest and dependency graph
- changelog
- release snapshot
- benchmark notes on build time, workflow quality, and remaining gaps

### Current Repo Support

- `tools/asset_manifest.py`
- `tools/dependency_graph.py`
- `tools/snapshot_release.sh`
- aircraft-local changelogs and manifests

### Success Criteria

- package integrity is known
- required assets are present
- the aircraft can be handed off, archived, or demonstrated cleanly
- lessons feed back into the tooling platform

## Sandlin Goat In This Workflow

Sandlin Goat is the first meaningful proof point for Penguin Aero.

Its role is to demonstrate that the workflow can:

- recover from messy starting conditions
- impose governance and validation
- manage artifacts and dependencies
- produce a coherent aircraft package quickly

Sandlin Goat does **not** need to be perfect to succeed strategically. It needs to be strong enough that we can honestly say:

> Penguin Aero used this workflow to build a credible aircraft package quickly and with a small team.

## Trident In This Workflow

Trident is the demanding next benchmark.

Its role is to test whether the platform can scale from proof of concept to a more complex aircraft with heavier systems, research, and geometry demands.

If Sandlin Goat proves the workflow exists, Trident helps prove the workflow scales.

## What “MVP Complete” Means

The Penguin Aero MVP is complete when all of the following are true:

- one aircraft can be built through a documented, repeatable workflow
- the workflow is tool-assisted rather than chat-memory-driven
- validation catches the common high-cost failure modes
- package integrity can be checked quickly
- the delivered aircraft is clearly good, coherent, and demoable
- the process is reusable for the next aircraft

## Immediate Gaps To Close

Based on the current repo, the next gaps most likely to matter are:

1. a cleaner normalized blueprint format across aircraft
2. a more explicit “new aircraft scaffold” entry point
3. a simpler single-command validation path for contributors
4. clearer aircraft status markers such as concept, scaffolded, valid, flyable, and release candidate
5. tighter documentation around how tools fit together in practice

## Recommended Execution Order From Here

1. Use Sandlin Goat to complete one credible end-to-end workflow pass
2. Tighten the tooling interfaces around that real workflow
3. Reduce ambiguity in blueprint/spec formats
4. Add a scaffold command or scripted aircraft bootstrap
5. Prepare Trident as the next serious benchmark for scale

## Canonical One-Sentence Summary

Penguin Aero’s MVP workflow is a validation-first, agent-native process for turning aircraft references into very good X-Plane aircraft packages on a months-scale timeline.
