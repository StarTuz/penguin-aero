# Emergency Team Meeting - Plane Maker Still Empty

**Date**: 2026-01-08  
**Issue**: ACF loads but shows NO geometry in Plane Maker visualization

![Plane Maker Screenshot](/home/startux/.gemini/antigravity/brain/1e31136c-9e3a-4786-b913-b5877b2fc469/planemaker_empty_screenshot.png)

---

## Evidence

- File loads: `Aircraft/HS_Trident/Sandlin_Goat/Sandlin_Goat.acf` ✅
- Shows "ground attitude: 1.93 deg, 2.93 ft" ✅  
- Visualization pane: **COMPLETELY EMPTY** ❌
- Dependency validation: 42/42 valid ✅

---

## Dr. Jaana Dogan (Architecture)

> "This proves what I suspected. We validated FILES exist, but we never validated GEOMETRY exists. The ACF can reference valid OBJ files, but if no native Plane Maker geometry is defined, nothing renders.
>
> **Root cause**: OBJ files are visual overlays. They attach TO geometry. If there's no geometry to attach to, they're orphans.
>
> We need something I'd call a **Geometry Validator** - not just file dependencies."

---

## Ellie Marchetti (Plane Maker)

> "Looking at this screenshot... the ACF has no native wings or bodies drawn in Plane Maker.
>
> When you open Plane Maker and go to **Standard → Wings**, there should be wing sections defined. Same for **Standard → Bodies**.
>
> Our ACF was cloned from Aerolite. The Aerolite HAS native geometry. But somehow the Sandlin copy doesn't, or it's at zero scale.
>
> **What I need**: A tool that can inspect ACF and tell me:
>
> 1. Are wings defined with non-zero spans?
> 2. Are bodies defined with non-zero dimensions?
> 3. Where is the geometry positioned?"

---

## Viktor Schulz (Blender)

> "The OBJ files are 1.5KB each. But even that should render SOMETHING if attached correctly.
>
> **Question**: Are the OBJs attached to valid positions? The attachment properties like `_v10_att_x_acf_prt_ref` might be pointing to coordinates that don't exist.
>
> Also - the Visualization button shows nothing. But what does Plane Maker's **Expert → Wings** tab show? That would tell us if native wing geometry exists."

---

## Kelsey Hightower (DevOps)

> "We built validators for file dependencies. But X-Plane aircraft have TWO types of content:
>
> 1. **Files** (OBJ, PNG, AFL) - we validate these ✅
> 2. **Native geometry** (Plane Maker properties) - we DON'T validate these ❌
>
> Maybe we need a **Plane Maker Simulator**. Not the full app, but something that:
>
> - Reads the wing/body properties from ACF
> - Computes what dimensions they define
> - Renders a preview image
>
> The `acf_visualizer.py` does this from YAML. But can it do it from ACF?"

---

## Alex Stamos (Governance)

> "This is a fundamental gap in our validation pipeline. We declared 'PASSED' on an aircraft that doesn't render.
>
> **Process failure**: Our definition of 'valid' was wrong. Valid meant 'files exist'. It should mean 'aircraft is functional'.
>
> **New requirement**: Before calling an aircraft 'valid', we need proof it renders geometry."

---

## Marcus Chen (Systems)

> "From a systems perspective, we're missing observability. We can't see what X-Plane sees.
>
> **Proposal**: Create an 'AI Plane Maker' - a headless renderer that:
>
> 1. Parses ACF native geometry (wings, bodies)
> 2. Generates a 3D preview
> 3. Outputs an image AI can verify
>
> This is like how we have `acf_visualizer.py` but for the ACTUAL ACF, not just YAML config."

---

## Proposal: ACF Geometry Renderer

Build a tool that:

1. Parses wing/body properties from ACF
2. Calculates 3D surfaces from Plane Maker conventions
3. Renders preview image (like headless Plane Maker)
4. Validates geometry is non-zero and visible

**This would let AI "see" what should render before testing in real Plane Maker.**

---

## Open Question

Should we:

**A)** Enhance `acf_visualizer.py` to parse ACF geometry directly?  
**B)** Create a new headless renderer using matplotlib/trimesh?  
**C)** Try a different approach (e.g., automate Plane Maker via CLI)?

Awaiting team decision.
