# HS_Trident Full Team Meeting - 2026-01-08

## EMERGENCY SESSION: Process Failure Analysis

**Full Team Roster**:

- **Viktor Schulz** - Blender/OBJ8 Expert
- **Eleanor "Ellie" Marchetti** - Plane Maker/Flight Model
- **Marcus Chen** - Systems Programmer (Lua/SASL)
- **Dr. Jaana Dogan** - Systems Architecture & Reliability
- **Alex Stamos** - Governance & Security
- **Kelsey Hightower** - DevOps & Automation

**Facilitator**: Project Lead  
**Topic**: CRITICAL PROCESS FAILURE - Missing OBJ Files Shipped

---

## Opening Statement

**Project Lead**: We have a critical failure. The Sandlin Goat ACF shipped with 14 missing OBJ file references. The previous meeting proposed "just copy Aerolite files" as a quick fix. That response was rejected as inadequate. We need the full team to analyze HOW this happened and what systemic changes prevent it from recurring.

---

## Dr. Jaana Dogan (Systems Architecture & Reliability)

> *[stands at whiteboard]*
>
> "Let me be direct: the proposed 'copy files' fix is exactly the kind of band-aid that creates technical debt. We're here to build AI that DOESN'T hallucinate, yet we just shipped an ACF pointing to non-existent files. That IS hallucination in artifact form.
>
> **Root Cause Analysis**:
>
> 1. **No dependency validation** - The ACF references 17 OBJ files but nobody checked they exist
> 2. **No schema enforcement** - We have 8,848 properties in our schema but OBJ paths aren't validated
> 3. **CI passed despite broken state** - Our pipeline said '✅ PASSED' on a non-functional aircraft
>
> The architecture is missing a fundamental layer:
>
> ```
> ┌─────────────────────────────────────────────────────────────┐
> │                    WHAT WE CLAIMED TO BUILD                 │
> ├─────────────────────────────────────────────────────────────┤
> │  📚 Knowledge Base → Schema Validation → Guardrails         │
> │                          ↓                                  │
> │           AI queries, doesn't hallucinate                   │
> └─────────────────────────────────────────────────────────────┘
>
> ┌─────────────────────────────────────────────────────────────┐
> │                     WHAT ACTUALLY HAPPENED                  │
> ├─────────────────────────────────────────────────────────────┤
> │  AI copied Aerolite ACF → Changed some paths → Shipped it   │
> │                          ↓                                  │
> │           Broken references, no validation                  │
> └─────────────────────────────────────────────────────────────┘
> ```
>
> **The PROJECT_STATUS.md promised knowledge-grounded AI with guardrails. We have neither.**"

---

## Alex Stamos (Governance & Security)

> *[reviewing the PROJECT_STATUS.md]*
>
> "I want to quote from our own documentation:
>
> > 'We guessed ACF property names without validation... No guardrails = AI can invent properties that don't exist.'
>
> We diagnosed this problem. We wrote it down. Then we repeated it with OBJ files instead of properties.
>
> **Governance Failure**:
>
> 1. No checksum/manifest for aircraft dependencies
> 2. No 'definition of done' that includes 'all referenced files exist'
> 3. No separation between 'template ACF' and 'production ACF'
>
> The Sandlin Goat ACF is a modified copy of Aerolite. That's not development, that's cargo-culting.
>
> **Question for the team**: Where is the RAG system that was supposed to prevent hallucination? I see `knowledge_base.json` at 3.16MB but is it actually being queried?"

---

## Kelsey Hightower (DevOps & Automation)

> "Let's look at what the CI pipeline actually checks:
>
> ```python
> # From ci_pipeline.py
> Step 1: Validate Config (schema check)
> Step 2: Visualize Geometry
> Step 3: Validate OBJ Files (only if they exist in directory)
> Step 4: Diff Against Reference
> ```
>
> See the problem? Step 3 validates OBJ files IF they exist. It doesn't check whether REFERENCED files exist in the ACF.
>
> The pipeline validated the 3 Sandlin OBJ files that DO exist. It never checked that the ACF references 14 MORE files that DON'T exist.
>
> **Missing CI Step**:
>
> ```
> Step 2.5: Validate ACF dependencies
>           - Parse all _obja/*/_v10_att_file_stl properties
>           - For each non-empty file reference, verify file exists
>           - FAIL if any referenced file is missing
> ```
>
> This is a 20-line addition to `acf_inspector.py`. But more importantly - why didn't we think of this earlier? Because we're building tools reactively instead of from requirements."

---

## Viktor Schulz (Blender Expert)

> *[quietly]*
>
> "I proposed the quick fix. I was wrong.
>
> The vertices don't lie - but I was trying to make them lie by copying someone else's geometry. That's not how professional aircraft development works.
>
> **What I should have said**:
>
> We need a proper asset pipeline:
>
> 1. **Asset manifest** - Every aircraft has a JSON listing required files
> 2. **Blender project templates** - Standard scene setup for X-Plane export
> 3. **Automated validation** - CI checks manifest against filesystem
> 4. **No borrowed geometry** - Each aircraft owns its OBJ files
>
> The Aerolite is a reference to STUDY, not to COPY."

---

## Ellie Marchetti (Plane Maker Expert)

> "I also got caught in quick-fix mode. Let me refocus on what we actually need:
>
> **The Real Question**: How do we create proper aircraft geometry?
>
> The answer isn't 'copy files'. The answer is:
>
> 1. **Define aircraft in Plane Maker first** - Native bodies and wings
> 2. **Export ACF as baseline** - This is your ground truth
> 3. **Extract the ACF structure** - Build knowledge base from it
> 4. **Create visuals in Blender** - OBJ files that match the geometry
> 5. **Validate dependencies** - CI checks all files exist
>
> We skipped steps 1-4 and jumped to hacking an existing ACF."

---

## Marcus Chen (Systems)

> "From a systems engineering perspective:
>
> We have failure modes we never tested:
>
> - What happens when an OBJ file is missing?
> - What happens when a texture is missing?
> - What happens when an airfoil .afl is missing?
>
> Our Lua systems are blocked, but even if they weren't - we'd hit the same class of error. A fuel system that references a non-existent dataref.
>
> **Systemic Fix**:
>
> Every artifact type needs dependency validation:
>
> | Artifact | Dependencies to Validate |
> |----------|-------------------------|
> | ACF | OBJ files, AFL files, PNG textures |
> | OBJ | Texture PNG files |
> | Lua | Datarefs, commands |
> | YAML config | Referenced ACF properties exist in schema |
>
> This is what the RAG/guardrail architecture was supposed to do."

---

## Dr. Jaana Dogan (Summary)

> "Let me synthesize what I'm hearing:
>
> **We built tools. We didn't build a system.**
>
> We have:
>
> - `acf_schema.json` (8,848 properties)
> - `knowledge_base.json` (3.16MB)
> - `acf_validator.py`
> - `obj_validator.py`
> - `ci_pipeline.py`
>
> But these tools aren't connected. The validator checks property NAMES against schema, not whether referenced FILES exist. The OBJ validator checks OBJ FORMAT, not whether the OBJ is REFERENCED correctly in an ACF.
>
> **What's missing is a DEPENDENCY GRAPH**:
>
> ```
> Aircraft Package
>     ├── Sandlin_Goat.acf
>     │   ├── requires: Sandlin_Goat_fuselage.obj ✅
>     │   ├── requires: Sandlin_Goat_wing.obj ✅
>     │   ├── requires: yoke.obj ❌ MISSING
>     │   └── requires: ... 13 more missing
>     ├── Sandlin_Goat_fuselage.obj
>     │   └── requires: Sandlin_Goat_fuselage_texture.png ✅
>     └── ...
> ```
>
> Until we build this graph and validate it, we will keep shipping broken packages."

---

## Decisions

### 1. REJECT Quick Fixes

**No copying Aerolite files. Period.**

The quick fix creates:

- False confidence ("it renders!")
- Hidden technical debt
- Unreproducible builds

### 2. BUILD Dependency Validation

**Extend `acf_inspector.py` to:**

- Parse all OBJ references from ACF
- Verify each file exists
- Report missing dependencies
- FAIL the CI pipeline if dependencies missing

### 3. CREATE Asset Manifest System

**Each aircraft folder must have:**

```json
{
  "aircraft": "Sandlin_Goat",
  "acf_file": "Sandlin_Goat.acf",
  "required_files": [
    "Sandlin_Goat_fuselage.obj",
    "Sandlin_Goat_wing.obj",
    "Sandlin_Goat_tail.obj"
  ],
  "textures": [
    "Sandlin_Goat_texture.png"
  ]
}
```

### 4. FIX the Sandlin Goat PROPERLY

**Two options, NEITHER involves copying:**

**Option A: Minimal Viable Aircraft**

- Remove all Aerolite references from ACF
- Keep only our 3 OBJ files
- Accept wireframe appearance for now
- Focus on flight dynamics testing

**Option B: Create Real Assets**

- Learn Blender + XPlane2Blender
- Build proper Sandlin Goat cockpit/interior
- Create textures
- Full professional asset pipeline

**Team consensus: Option A first (clean ACF), then Option B (proper assets)**

### 5. DOCUMENT Lessons Learned

Update `geometry_requirements.md` with:

- Dependency validation requirements
- Asset manifest specification  
- "Never copy another aircraft's OBJs" rule

---

## Action Items

| # | Action | Owner | Priority |
|---|--------|-------|----------|
| 1 | Add dependency validation to `acf_inspector.py` | Kelsey | CRITICAL |
| 2 | Integrate dependency check into CI pipeline | Kelsey | CRITICAL |
| 3 | Clean Sandlin ACF - remove all invalid refs | Ellie | HIGH |
| 4 | Create asset manifest spec | Jaana | HIGH |
| 5 | Document process failure in lessons learned | Stamos | HIGH |
| 6 | Research Blender workflow for Option B | Viktor | MEDIUM |

---

## Key Quotes

> **Jaana**: "We built tools. We didn't build a system."

> **Stamos**: "We diagnosed the problem, wrote it down, then repeated it."

> **Kelsey**: "The pipeline validated files that exist. It never checked files that should exist."

> **Viktor**: "I was trying to make the vertices lie. That's not how this works."

---

*Meeting adjourned. Next meeting after dependency validation is implemented.*
