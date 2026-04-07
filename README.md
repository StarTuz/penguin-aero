# HS_Trident

Tooling for accelerated X-Plane aircraft development with modern agentic workflows.

## What This Project Is

This repository is now primarily a **tooling platform** for building X-Plane aircraft faster, more safely, and with less manual trial-and-error.

The core objective is:

> **Create very good complex aircraft in months, not years, by combining structured blueprints, validation layers, and agent-friendly automation.**

This is **not** currently a study-level single-aircraft project, even though the repository began that way.

## Current Position

- **Primary product**: tooling, validation, generation, and workflow infrastructure
- **Primary domain**: X-Plane aircraft development
- **Primary workflow**: agent-assisted, reference-grounded, validation-first iteration
- **Quality target**: very good complex aircraft delivered quickly, with study-level fidelity as an optional later phase

## Role Of The Aircraft In This Repo

- **Sandlin Goat**: proof of concept for the workflow, validators, governance rules, and artifact handling
- **Trident**: flagship complex-aircraft target and research/reference case, not the sole identity of the repo
- **Future aircraft**: expected. The tools should generalize beyond any one airframe

## What We Are Building

The platform is converging on four capabilities:

1. **Blueprint to aircraft skeleton**
   Generate a safe starting package from structured inputs, references, and constraints.
2. **Agent-safe validation**
   Prevent hallucinated properties, bad dependencies, unsafe edits, and invalid asset layouts.
3. **Reference-grounded development**
   Turn manuals, specs, and existing aircraft data into structured, queryable build inputs.
4. **Fast iteration loops**
   Generate, validate, visualize, diff, and refine aircraft packages quickly.

## Repo Structure

```text
HS_Trident/
├── README.md
├── PROJECT_STATUS.md
├── docs/                     # Direction, process, post-mortems, meeting notes
├── tools/                    # Validators, generators, pipeline scripts, auditors
├── aircraft/                 # Proof-of-concept and target aircraft workspaces
│   ├── Sandlin_Goat/         # Workflow proof of concept
│   ├── Trident_2E/           # Complex-aircraft target and reference config
│   └── Aerolite_103/         # Supporting reference assets
├── airfoils/                 # Shared airfoil assets and conversion inputs
├── plugins/                  # Aircraft/system plugin experiments
├── research/                 # Extracted specifications and technical notes
└── Trident/                  # Acquired manuals and source reference material
```

## Important Reading Order

If you are returning to the repo after time away, start here:

1. `README.md`
2. `PROJECT_STATUS.md`
3. `docs/PROJECT_DIRECTION.md`
4. `docs/PENGUIN_AERO_MVP_WORKFLOW.md`

Then move into the specific tool or aircraft area you are working on.

If the task involves Blender-assisted visual work, also read:

5. `docs/BLENDER_MCP_WORKFLOW.md`

## Current Tooling Themes

- ACF schema extraction and validation
- Dependency validation for aircraft packages
- Governance rules for agent edits
- Geometry visualization
- Asset manifest and dependency graph support
- Knowledge-base driven reference workflows

## Guidance For Future Agents And Contributors

- Treat **tooling** as the main product.
- Treat aircraft directories as **testbeds, proofs of concept, and targets**.
- Do not silently steer the repo back into a single-aircraft-only identity.
- Prefer reusable workflows over one-off aircraft hacks.
- Preserve validation and auditability even when optimizing for speed.

## Penguin Aero

If Sandlin Goat succeeds as a credible shipped proof point, the operational identity behind this workflow is **Penguin Aero**.

The company/product thesis is:

> a small digital aviation company can create very good X-Plane aircraft in months by using an agent-native, validation-first development pipeline.

The canonical process definition for that thesis lives in `docs/PENGUIN_AERO_MVP_WORKFLOW.md`.

## Historical Context

Older documents may still speak in terms of a Trident-first or study-level-aircraft mission. Those files remain valuable as historical context, research material, or post-mortem evidence, but they should not override the current direction described in the top-level docs.
