# Repo Stocktake - 2026-04-06

## Purpose

This document records the current state of the HS_Trident repository after the shift to a tooling-first mission for Penguin Aero.

The goal is to answer four questions clearly:

1. What do we actually have?
2. What is credible and working now?
3. What is incomplete, inconsistent, or misleading?
4. What must be done before moving ahead further?

## Executive Assessment

The repository contains a **real and meaningful X-Plane tooling foundation**, but it is not yet a fully coherent end-to-end aircraft production platform.

### Convergence Update

Later on 2026-04-06, Sandlin Goat was converged into a single repo-local benchmark package:

- `aircraft/Sandlin_Goat/Sandlin_Goat.acf`

After that convergence pass:

- `tools/spec_sync.py` passes against the canonical Sandlin package
- `tools/dependency_validator.py` passes with `42/42` dependencies found
- `tools/ci_pipeline.py run aircraft/Sandlin_Goat/sandlin_goat.yaml` passes repo-locally

The stocktake findings below remain useful as a record of the pre-convergence state, but Sandlin Goat should now be interpreted as the repo's first validation-passing Penguin Aero benchmark.

The strongest parts of the repo are:

- schema-aware ACF tooling
- dependency and manifest tooling
- geometry visualization
- a substantial Trident research archive
- Sandlin Goat as a rich proof-of-concept artifact set

The weakest parts of the repo are:

- mismatch between some aircraft specs and actual ACF state
- uneven integration between tools
- limited canonical status tracking for aircraft maturity
- a large amount of important work still uncommitted in Git
- historical documents that can still overwhelm the active guidance if read without context

## High-Level Inventory

At the time of this stocktake, the repo contains:

- `32` files under `tools/`
- `30` files under `docs/`
- `7` files under `research/`
- `34` files under `aircraft/`
- `6` plugin files under `plugins/`
- `20` files under `airfoils/`

Notable size concentrations:

- `Trident/` is about `467 MB` of reference material
- `tools/` is about `6.8 MB`
- `aircraft/Sandlin_Goat/` is about `6.9 MB`

## What Exists Today

## 1. Canonical Direction

The repo now has clear top-level guidance:

- `README.md`
- `PROJECT_STATUS.md`
- `docs/PROJECT_DIRECTION.md`
- `docs/PENGUIN_AERO_MVP_WORKFLOW.md`

These files now correctly frame the project as:

- tooling-first
- agent-native
- focused on building very good aircraft quickly
- using Sandlin Goat as proof of concept
- using Trident as the flagship scale target

This is a major improvement in project clarity.

## 2. Tooling Surface

There is a substantial tool suite already present. The strongest and most relevant tool areas are:

### ACF and schema tooling

- `tools/acf_schema_extractor.py`
- `tools/acf_validator.py`
- `tools/acf_patcher.py`
- `tools/acf_patcher_validated.py`
- `tools/acf_generator.py`
- `tools/acf_full_parser.py`
- `tools/acf_diff.py`
- `tools/acf_inspector.py`

### Validation and package integrity

- `tools/dependency_validator.py`
- `tools/dependency_graph.py`
- `tools/asset_manifest.py`
- `tools/obj_validator.py`
- `tools/spec_sync.py`
- `tools/ci_pipeline.py`

### Support tooling

- `tools/acf_visualizer.py`
- `tools/knowledge_base.py`
- `tools/naca_to_afl.py`
- `tools/blender_template.py`
- `tools/rebuild_sandlin.py`

### What this means

This is not an empty tooling vision. There is already enough here to justify calling HS_Trident a genuine tooling project rather than a concept repo.

## 3. Aircraft Workspaces

### Sandlin Goat

Sandlin Goat is currently the most developed aircraft workspace in the repo.

It contains:

- multiple ACF variants and backups
- OBJ files and textures
- aircraft-local airfoils
- blueprint JSON
- YAML spec
- changelog
- manifest
- dependency graph
- visualization output
- aircraft-specific guides and spec docs

This makes Sandlin Goat the strongest current proof point for Penguin Aero.

### Trident 2E

Trident 2E currently contains:

- YAML spec
- technical config docs
- Plane Maker guide
- generated values
- visualization output

It does **not** currently contain a working local ACF in the workspace.

### Trident variants

Directories exist for:

- `Trident_1E`
- `Trident_1C`
- `Trident_3B`
- `Trident_Super3B`

These are essentially placeholders right now.

## 4. Research Archive

The Trident research base is significant and credible:

- specifications
- systems architecture
- engine notes
- variants
- manuals catalog
- acquired primary source PDFs

This means the repo has strong raw material for a future complex-aircraft workflow.

## What Is Credible Right Now

## 1. Schema validation is real

`tools/acf_validator.py --stats` reports:

- `8848` property templates
- `8778` verified
- `69` observed
- `1` inferred

That is a meaningful schema basis for agent-safe editing.

## 2. Trident spec pipeline is partially real

`tools/ci_pipeline.py run aircraft/Trident_2E/trident_2e.yaml` passes in the current workspace.

What that pass actually means:

- validated patch generation works
- geometry visualization works
- schema-driven dry-run generation works

What it does **not** mean:

- there is a local Trident ACF
- artifact dependencies are validated
- the full package is build-complete

So Trident is a credible scaffold/spec target, but not yet a package-level proof point.

## 3. Sandlin dependency and manifest checks are real

The following checks succeed against the current local `Sandlin_Goat.acf`:

- `tools/dependency_validator.py`
- `tools/dependency_graph.py`
- `tools/asset_manifest.py validate`

This means the current ACF has a coherent dependency picture relative to what it actually references.

## 4. The repo already supports a multi-stage workflow

Even if the workflow is not yet fully normalized, the repo already supports:

- reference ingestion
- blueprint/spec files
- scaffold generation
- validation
- visualization
- dependency tracking

That is enough to treat Penguin Aero as an emerging process, not a hypothetical one.

## What Is Partial, Misleading, Or Inconsistent

## 1. Sandlin Goat is rich in artifacts but not yet internally converged

This is the most important finding in the stocktake.

The `Sandlin_Goat` directory looks highly complete, but the current local `Sandlin_Goat.acf` does **not** fully match its surrounding spec/governance documents.

Observed from the local ACF:

- `_obja/count 0`
- `acf/_Vne_kts 0.000000000`
- `acf/_Vso_kts 0.000000000`
- `acf/_is_glider 0`
- `acf/_num_engn 0`

The generated manifest also shows:

- `0` OBJ files
- `0` textures
- `2` airfoils

So the current ACF is much simpler than the broader Sandlin artifact set suggests.

## 2. Sandlin spec sync currently fails

`tools/spec_sync.py aircraft/Sandlin_Goat/sandlin_goat.yaml aircraft/Sandlin_Goat/Sandlin_Goat.acf` fails on:

- empty weight mismatch
- `vne_kts` mismatch
- `vs0_kts` mismatch
- `vno_kts` mismatch

This means the Sandlin proof-of-concept story is not yet aligned across:

- YAML spec
- blueprint JSON
- local ACF state

## 3. Sandlin pipeline fails in the current workspace

`tools/ci_pipeline.py run aircraft/Sandlin_Goat/sandlin_goat.yaml` fails immediately because the YAML points to:

`/xplane/x-plane/X-Plane12/Aircraft/HS_Trident/Sandlin_Goat/Sandlin_Goat.acf`

That path is outside the current workspace and is not present here.

This is a key distinction:

- the local ACF can be checked directly by some tools
- the canonical pipeline does not currently run cleanly from repo-local state

## 4. Knowledge base quality is uneven

The knowledge base works better for Trident than for Sandlin Goat.

Observed behavior:

- Trident queries return relevant material
- Sandlin Goat queries produce weak or irrelevant hits

This suggests the reference-grounding layer is not yet uniformly useful across aircraft programs.

## 5. Git state is far behind repo reality

Git history is only three commits deep:

- `0e16c98` establish Golden Master for Sandlin Goat
- `b72b177` add snapshot release script
- `03fb9e5` bundle default airfoils

Meanwhile, the working tree contains:

- modified top-level docs
- modified tools
- one deleted file
- many untracked docs
- many untracked Sandlin artifacts
- untracked workflow and governance files

This means the current repo reality is only partially captured in version control.

## 6. Historical documents still outnumber active guidance

The docs area contains strong material, but much of it is:

- post-mortem
- crisis analysis
- meeting transcript
- intervention or governance narrative

Those files are useful, but they still create interpretive noise for new agents unless the canonical reading order is followed.

## What We Actually Have By Maturity Level

## Mature or close to mature

- ACF schema foundation
- basic validation architecture
- dependency and manifest tooling
- geometry visualization
- top-level project direction

## Useful but partial

- Trident YAML/spec-driven workflow
- knowledge base workflows
- governance model
- Sandlin artifact set
- CI orchestration

## Early or not yet normalized

- aircraft status model
- standardized blueprint format across aircraft
- new-aircraft scaffold entry point
- clean release workflow
- consistent package-level proof across multiple aircraft

## What Must Be Done Before Moving Ahead

Before claiming the next phase of Penguin Aero, the repo should close the following gaps.

## 1. Converge Sandlin Goat into one truthful local state

This is the highest-priority technical cleanup.

We need one clearly designated Sandlin Goat source of truth where:

- YAML spec matches the ACF
- blueprint matches the aircraft class and key values
- manifest and dependency graph reflect the same package
- the canonical pipeline runs repo-locally

Without this, Sandlin Goat remains a promising but unstable proof point.

## 2. Define aircraft maturity/status markers

Every aircraft workspace should be clearly marked as one of:

- concept
- blueprint-defined
- scaffolded
- validation-passing
- flyable
- release-candidate

Right now that status must be inferred manually.

## 3. Normalize blueprint and path conventions

The repo needs one clear answer to:

- where the canonical ACF lives
- whether YAML paths are repo-local or X-Plane-install-local
- which artifact files are authoritative
- how aircraft-specific specs should be named and structured

## 4. Commit the real state of the project

The current working tree contains too much important material outside Git history.

Before larger architectural moves, the repo should capture:

- the new top-level direction docs
- the Sandlin governance and workflow artifacts worth keeping
- the current tool additions that are part of the platform

## 5. Tighten the workflow around one executable path

The MVP workflow now exists on paper. The next milestone is to make one end-to-end path truly executable from the repo:

- blueprint
- generate or load ACF
- validate
- visualize
- package
- status

## Recommended Next Step

The next best step is **not** to build more new tooling immediately.

The next best step is to perform a **Sandlin Goat convergence pass** and turn it into the first fully truthful Penguin Aero benchmark.

That means:

1. pick the authoritative ACF variant
2. align the YAML and blueprint to it, or fix the ACF to match them
3. make the pipeline run repo-locally
4. regenerate manifest and dependency graph from the authoritative package
5. label Sandlin Goat with an explicit maturity status

Only after that should we build the next layer of generalized Penguin Aero tooling.

## Bottom Line

HS_Trident is no longer just a promising idea. It already contains a real tooling base and a believable proof-of-concept aircraft workspace.

But it is also not yet fully converged. The current state is best described as:

> **A strong emerging platform with one substantial proof point, but not yet a fully normalized and truthful end-to-end production workflow.**

That is a good place to be, as long as the next move is consolidation rather than drift.
