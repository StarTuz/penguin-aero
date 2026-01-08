# Emergency Team Meeting: Ground Truth Failure & Tooling Strategy

**Date**: 2026-01-08 09:42  
**Topic**: Failure of Procedural ACF Generation & "AI Hallucination" of Solutions  
**Severity**: CRITICAL STOP

---

## 1. The Incident

We attempted to programmatically rebuild the `Sandlin_Goat.acf` by stripping a valid glider (ASK 21) and injecting parametric data (span, chord, position).

**Result**:

1. **Plane Maker Error**: "This airplane doesn't have any wing area in the wings 1 through 4."
2. **Visualization**: Still Empty.
3. **User Verdict**: "Ground truth failure... AI hallucinations."

---

## 2. Forensic Data Analysis

Comparing the **ASK 21 (Template)** vs. **Our Rebuild**:

| Metric | ASK 21 (Valid) | Our Rebuild (Invalid) |
|:---|:---|:---|
| **Wing Section properties** | **12,621** | **33** |
| **_geo_xyz properties** | Thousands | **0 (Zero)** |

### Critical Technical Finding (Ellie Marchetti)
>
> "We fell into a classic trap. We assumed the ACF file only stores *inputs* (span: 10ft).
> **It does not.**
> The ACF file stores the **Baked Mesh Geometry** (`_geo_xyz`) calculated by Plane Maker.
>
> When we wrote the new file, we included the *parameters* (span, chord) but **deleted the baked geometry**.
> Plane Maker loaded the file, saw zero mesh data, and correctly reported 'No wing area' because *there was no mesh*.
>
> **Plane Maker does NOT auto-regenerate the mesh on load** if it's missing. It expects the file to be complete. It only regenerates when you edit/save IN the app."

---

## 3. The "AI Hallucination" Problem (Dr. Jaana Dogan)

> "The AI (Antigravity) assumed that `text-based format` == `editable source code`.
> This was a hallucination of capability. We cannot generate proprietary tessellated surface data (`_geo_xyz`) without Laminar Research's proprietary math libraries.
>
> **We cannot 'write' a valid ACF from scratch.** We can only:
>
> 1. Use Plane Maker (the GUI) to generate it.
> 2. Use a library of **pre-baked** templates that already match our desired shape closely (unlikely for specific aircraft like the Goat).
> 3. Use automation to drive Plane Maker (which failed earlier due to safety/keyboard issues)."

---

## 4. Strategic Pivot

We must stop trying to generate ACF files via Python strings. It is impossible to generate the required mesh data.

**The ONLY Path Forward:**

1. **Manual "Golden Master" Creation**:
    * We must accept that the initial geometry for a new aircraft MUST be created in Plane Maker manually.
    * There is no "End-to-End AI Pipeline" for *geometry creation* without a headless Plane Maker (which doesn't exist/is hard to automate).

2. **Scope of Tooling**:
    * **Correct**: AI verifies dependencies, checks for missing files, tweaks weights/engine specs (safe properties).
    * **Incorrect**: AI tries to Create/Reshape wings via text editing.

---

## 5. Immediate Action Plan

**We need a valid Sandlin Goat ACF.**
Since we cannot code it, and we cannot automate the GUI safely yet, we must guide the USER to do the one-time manual setup that unblocks the rest of the project.

**Proposed Workflow:**

1. **Clean Slate**: User deletes the corrupted ACFs.
2. **Manual Creation Guide**: We provide exact numbers for the user to type into Plane Maker.
3. **Verification**: Once saved, we run our *valid* tools (Dependency Validator, Asset Manifest) to ensure the result is production-ready.

**Wait - one alternative (Viktor):**
> "If we really want to save the user work, we could look for a **generic ultralight.acf** in the community or default library that is *simpler* than the ASK 21, and just tweak weights. But changing the shape (high wing vs low wing) requires Plane Maker."

**Consensus**: Manual Creation is the only reliable "Ground Truth".

---

## 6. Request to User

"We learned that ACF files require pre-calculated mesh data that only Plane Maker can generate. We cannot write this with a script.
**To fix this once and for all:**
We will provide a 'Spec Sheet' with the exact numbers (Span, Chord, Position) for the Sandlin Goat.
You spend 5 minutes in Plane Maker entering these into a 'New Aircraft'.
Then our pipeline handles the rest (Dependencies, Bundling, etc.)."

Is this acceptable?
