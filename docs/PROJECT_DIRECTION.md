# Project Direction

## Canonical Direction

This document is the explicit interpretation guide for the repository.

If older documentation conflicts with this file, `README.md`, or `PROJECT_STATUS.md`, treat the older material as historical context rather than current instruction.

For the canonical product/process view of how this repo is meant to produce aircraft, also see `docs/PENGUIN_AERO_MVP_WORKFLOW.md`.

## The Repo Is About Tooling

HS_Trident is a tooling and workflow project for X-Plane aircraft development.

The repo is not primarily a single-aircraft study-level simulation effort anymore. It may contain aircraft projects, research archives, and recovery artifacts, but those serve the tooling mission.

## Core Outcome We Want

We want a workflow that allows a small team using modern agents to produce:

- complex aircraft
- good overall quality
- manageable iteration loops
- strong validation
- months-scale development timelines

This is the practical target. Study-level fidelity is a possible extension, not the default requirement for success.

## How To Think About The Main Aircraft

### Sandlin Goat

Use Sandlin Goat as:

- a proof of concept
- a recovery/validation case
- a workflow benchmark
- a place to test guardrails, manifests, and dependency handling

Do not treat it as the only destination of the repo.

### Trident

Use Trident as:

- a flagship complex-aircraft target
- a demanding systems and geometry test case
- a research-heavy benchmark for the toolchain

Do not let the repo narrative collapse back into "Trident-only project."

## Preferred Development Style

Prefer work that is:

- reusable across aircraft
- explicit about assumptions
- safe for agents to operate on
- validated before merge
- fast to iterate
- grounded in references when available

Avoid work that is:

- one-off and not portable
- dependent on undocumented tribal knowledge
- impossible to validate automatically
- framed only around a single airframe

## Practical Product Areas

The platform should eventually cover:

1. Blueprint ingestion
   Convert manuals, specs, notes, and references into structured aircraft inputs.
2. Aircraft scaffolding
   Generate usable starting packages from those inputs.
3. Validation and governance
   Stop unsafe or hallucinated edits before they spread.
4. Artifact and dependency management
   Ensure ACF, OBJ, textures, airfoils, and related assets stay coherent.
5. Fast iteration tooling
   Support generate, validate, visualize, diff, and patch loops.
6. Quality scaling
   Make it possible to move from "good and flyable" toward deeper fidelity over time.

## Documentation Rules Going Forward

- Top-level docs define the current mission.
- Historical meeting notes and crisis documents should not be read as current strategy unless promoted into top-level guidance.
- New docs should clearly state whether they are:
  - active guidance
  - historical record
  - experiment notes
  - aircraft-specific reference

## Agent Guidance

When operating in this repo:

- assume the user wants progress on the tooling platform unless they explicitly narrow to one aircraft
- prefer generalized improvements over bespoke fixes when reasonable
- keep Sandlin Goat working as a proof point
- keep Trident useful as a flagship target
- reduce ambiguity for future agents through clear documentation and explicit status notes

## Current Direction In One Sentence

HS_Trident is building an agent-native tooling stack that makes X-Plane aircraft development dramatically faster while preserving enough structure, validation, and auditability to keep quality high.
