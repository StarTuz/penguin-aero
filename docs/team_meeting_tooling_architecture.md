# Full Team Meeting - ACF Tooling Architecture

**Date**: 2026-01-08 09:24  
**Attendees**: All team members  
**Objective**: Design comprehensive tooling to create valid X-Plane aircraft from specifications

---

## Problem Statement

We cannot reliably create X-Plane aircraft by:

1. ❌ Cloning existing ACF files (corrupts structure)
2. ❌ Modifying ACF properties directly (Plane Maker doesn't recognize)
3. ❌ Manual Plane Maker work (not scalable, not AI-automatable)

**We need tools that can programmatically create VALID aircraft that Plane Maker recognizes.**

---

## Dr. Jaana Dogan (Architecture)

> "The core problem is we've been treating ACF files as a simple key-value store, but they're not. X-Plane's ACF format has:
>
> 1. **Structural metadata** - Tells Plane Maker how many wings exist, their order, etc.
> 2. **Section headers** - ACF files have sections that define object counts
> 3. **Cross-references** - Properties reference indices that must be consistent
>
> When we clone and modify, we break these cross-references.
>
> **Proposal**: We need an **ACF Schema** - a complete understanding of the binary/text format that Plane Maker expects. Without this, we're guessing."

---

## Kelsey Hightower (DevOps)

> "We've been building validators AFTER the fact. What we need is a **generator** that produces correct output from the start.
>
> **The right architecture**:
>
> ```
> YAML Specs → ACF Builder → Valid ACF → Plane Maker (verification)
>                   ↑
>              ACF Schema
>              (ground truth)
> ```
>
> The ACF Builder must understand the EXACT format Plane Maker expects. Not approximate - exact."

---

## Viktor Schulz (Blender Expert)

> "XPlane2Blender solved this for OBJ files. They reverse-engineered the OBJ8 format completely.
>
> **Suggestion**: Study how XPlane2Blender or other X-Plane tools generate valid ACF files. There might be existing libraries or documentation we're missing.
>
> Also - has anyone checked if X-Plane has an **SDK** or **API** for creating aircraft programmatically?"

---

## Ellie Marchetti (Plane Maker Specialist)

> "Here's what I know about ACF structure from years of use:
>
> 1. **Wing count** is stored separately from wing data. If count says 4 wings but you define 11, it ignores the extras.
> 2. **Section markers** like `_wing/0/`, `_wing/1/` - the INDEX MATTERS. They must be consecutive.
> 3. **Default values** - Plane Maker fills in massive amounts of default properties. A fresh ACF has ~7000 properties. If you're missing critical ones, it fails silently.
>
> **What we need**: A tool that can:
>
> 1. Parse a WORKING ACF completely
> 2. Understand WITH sections/counts are required
> 3. Generate NEW ACF with only the changed values, preserving structure
>
> **Or better**: Use Plane Maker itself as the generator via automation."

---

## Marcus Chen (Systems Programmer)

> "The cleanest solution is to **not fight the format**. Instead:
>
> **Option 1: Plane Maker Automation** (what we tried)
>
> - Control Plane Maker GUI programmatically
> - Have it create wings via its own interface
> - Export valid ACF
> - Problems: xdotool is unreliable, window focus issues
>
> **Option 2: X-Plane DataRef API**
>
> - X-Plane has a plugin system with DataRefs
> - Could we write a plugin that creates aircraft?
> - Research needed
>
> **Option 3: Reverse Engineer ACF Format**
>
> - Parse WORKING Aerolite completely
> - Build complete ACF spec
> - Generate new ACF matching that spec exactly
> - Most work, but most control"

---

## Alex Stamos (Governance)

> "Before we build more tools, let's assess what ALREADY EXISTS:
>
> 1. **X-Plane SDK** - Does it support ACF generation?
> 2. **Plane Maker CLI** - Any command-line batch mode?
> 3. **Third-party tools** - AFM, World Editor, etc.
> 4. **Community resources** - X-Plane.org forums, developer docs
>
> **Action item**: Research existing solutions before building from scratch."

---

## Team Decisions

### Immediate Actions

1. **Research X-Plane SDK** - Check for ACF generation APIs
2. **Analyze working ACF** - Complete structural analysis of Aerolite
3. **Document ACF schema** - Create formal spec from analysis

### Tools to Build

| Tool | Purpose | Priority |
|------|---------|----------|
| `acf_parser.py` | Complete ACF parsing with structure analysis | HIGH |
| `acf_schema.json` | Formal schema of ACF format | HIGH |
| `acf_builder.py` | Generate valid ACF from schema + specs | HIGH |
| `planemaker_api.py` | Safe Plane Maker automation (if needed) | MEDIUM |
| `acf_diff.py` | Compare two ACFs structurally | MEDIUM |

### Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  YAML Aircraft  │────▶│   ACF Builder   │────▶│   Valid ACF     │
│  Specifications │     │ (uses schema)   │     │   File          │
└─────────────────┘     └────────┬────────┘     └────────┬────────┘
                                 │                       │
                        ┌────────▼────────┐     ┌────────▼────────┐
                        │   ACF Schema    │     │  Plane Maker    │
                        │ (ground truth)  │     │  Verification   │
                        └─────────────────┘     └─────────────────┘
```

---

## Next Steps

1. **Parse Aerolite ACF completely** - Extract full structure
2. **Identify required sections** - What makes a wing "exist" in Plane Maker
3. **Build ACF schema** - Formal spec
4. **Build ACF builder** - Generate from schema
5. **Test with Plane Maker** - Verify output is valid

---

## User Decision Needed

Which approach should we prioritize?

**A)** Research X-Plane SDK/existing tools first  
**B)** Reverse engineer ACF format from working Aerolite  
**C)** Both in parallel  
