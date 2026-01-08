# Team Plan Review Session - 2026-01-08

**Topic**: Implementation Plan for Dependency Validation System  
**Presenter**: Project Lead

---

## Plan Overview

**Problem**: Sandlin Goat ACF shipped with 14 missing OBJ references. CI passed anyway.

**Proposed Solution** (4 components):

1. Add `validate_dependencies()` to `acf_inspector.py`
2. Integrate into CI pipeline
3. Create asset manifest system
4. Clean Sandlin Goat ACF

---

## Team Feedback

### Dr. Jaana Dogan (Architecture)

> "I like the direction but I see gaps:
>
> **Missing from plan**:
>
> 1. **No RAG integration** - We have `knowledge_base.json` but this plan doesn't query it. The validator checks FILES exist, but should also check PROPERTIES are valid against schema.
>
> 2. **No dependency graph** - You're validating ACF → OBJ. What about OBJ → PNG textures? We need recursive validation.
>
> 3. **Component isolation** - Why is dependency validation in `acf_inspector.py`? Should be separate `dependency_validator.py` following single-responsibility.
>
> **Recommend**: Add Component 5: `dependency_graph.py` that builds full transitive dependency tree."

---

### Alex Stamos (Governance)

> "Process concerns:
>
> 1. **No rollback plan** - What if cleaning the ACF breaks something else we don't know about?
>
> 2. **No audit trail** - When we modify Sandlin_Goat.acf, do we log what changed and why?
>
> 3. **Definition of done is weak** - 'Verify wings render' is subjective. Need specific pass/fail criteria.
>
> **Recommend**:
>
> - Create ACF backup before modification
> - Add `--dry-run` flag to show what WOULD be removed
> - Define explicit test matrix with expected outcomes"

---

### Kelsey Hightower (DevOps)

> "CI integration looks good but:
>
> 1. **Where's the ACF file?** - The pipeline takes YAML config, but dependencies are in ACF. How do we locate the ACF from YAML?
>
> 2. **Error reporting** - Current plan says 'FAIL pipeline'. Need structured output - which files missing, where expected.
>
> 3. **Order matters** - Dependency check should be FIRST, before anything else. Why waste time visualizing broken geometry?
>
> **Recommend**:
>
> - Add `acf_path` field to YAML configs
> - JSON output for CI failure reports
> - Reorder pipeline: deps → schema → visualize → OBJ format"

---

### Viktor Schulz (Blender)

> "On Component 3 (Asset Manifest):
>
> 1. **OBJ → texture validation** - OBJ files reference textures via `TEXTURE` command. Manifest needs to parse this.
>
> 2. **Relative paths** - OBJs can reference `../textures/foo.png`. Path resolution is non-trivial.
>
> 3. **Missing from plan** - How do we CREATE valid OBJs? We're validating dependencies, but the Sandlin Goat OBJs are 1.5KB wireframes. Validation doesn't solve the content problem.
>
> **Recommend**: Add Component 6: `blender_template.py` to bootstrap proper OBJ creation workflow."

---

### Ellie Marchetti (Plane Maker)

> "On Component 4 (Clean ACF):
>
> 1. **Don't just remove references** - Understand WHY they were there. The Sandlin ACF was cloned from Aerolite. We should START FRESH from Plane Maker, not patch a bad clone.
>
> 2. **Wing definitions** - Both ACFs have 11 wings. Most are Aerolite-specific (misc wings 3-10). Sandlin only needs 3: main wing, H-stab, V-stab.
>
> 3. **What does the flight manual say?** - Sandlin Goat is a hang glider. Does it even NEED a cockpit OBJ?
>
> **Recommend**: Component 4 should be 'Rebuild Sandlin ACF from scratch in Plane Maker' not 'Clean existing ACF'."

---

### Marcus Chen (Systems)

> "Systemic concerns:
>
> 1. **Lua dependencies not covered** - Our Lua scripts reference datarefs. When do we validate those?
>
> 2. **Error propagation** - If ACF references missing OBJ, and OBJ references missing texture, which error shows first?
>
> 3. **Runtime vs build-time** - We're adding build-time checks. But X-Plane itself has runtime errors. Do we parse Log.txt?
>
> **Recommend**: Add future phase for Lua dataref validation."

---

## Revised Plan Components

Based on feedback:

| # | Component | Status | Owner |
|---|-----------|--------|-------|
| 1 | `dependency_validator.py` (new file, not in inspector) | Revised | Kelsey |
| 2 | CI pipeline integration (deps FIRST) | Approved | Kelsey |
| 3 | Asset manifest with texture parsing | Expanded | Viktor |
| 4 | Rebuild Sandlin ACF from scratch | REVISED | Ellie |
| 5 | Dependency graph (transitive deps) | NEW | Jaana |
| 6 | Blender template for OBJ creation | NEW | Viktor |
| 7 | Audit trail for ACF modifications | NEW | Stamos |

---

## Open Questions

1. **Jaana**: Should dependency graph be stored as JSON or computed on-demand?
2. **Viktor**: Blender template - do we target Blender 4.x only?
3. **Ellie**: Rebuild ACF - do we need the full 11 wings or just 3?
4. **Stamos**: Audit trail format - git commit? changelog? database?

---

## Next Steps

Awaiting user decision on revised plan before implementation.
