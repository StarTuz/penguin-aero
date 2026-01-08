# HS Trident X-Plane 12 Project

> **Mission**: Build a study-level Hawker Siddeley Trident 2E for X-Plane 12 with 1% accuracy to published performance data.

## Project Status: Architecture Pivot

**Date**: 2026-01-05

We are pivoting from ad-hoc Python scripting to a properly engineered, knowledge-grounded approach.

---

## Phase 1: What We Built (Completed)

### Automation Toolchain

| Tool | Purpose | Status |
|------|---------|--------|
| `acf_patcher.py` | YAML → ACF patching | ✅ Working, 1218 patches |
| `naca_to_afl.py` | Airfoil generation | ✅ Working |
| `dxf_parser.py` | Blueprint extraction | ✅ New |
| `acf_generator.py` | Plane Maker guide | ✅ Working |

### ACF Components Generated

- Fuselage: 10-section tube with nose/tail taper
- 3 Engine nacelles: Cylindrical bodies for Spey 512s
- 3 Wings: Main wing + T-tail (H-stab, V-stab)
- 3 Landing gear: Tricycle with bogies
- V-speeds, weights, fuel tanks

### Resources Acquired

- Blueprint SVG/DXF (the-blueprints.com)
- DH121 Technical Manuals (Vol 1-3, ~170MB)
- Flight Manual, Operations Manual
- Trident 2E brochure

### Lua Systems (Skeleton)

- `autoland_sep5.lua` - Smiths SEP5 autoland
- `electrical_system.lua` - Triplex electrical
- `doppler_nav.lua` - Doppler navigation
- `main.lua` - Plugin framework

---

## Phase 2: What Went Wrong (Lessons Learned)

### ❌ Problem 1: Hallucinated Property Names

We guessed ACF property names without validation:

- `_throtmax_FWD` → Wrong! Correct: `_thrust_max_limit`
- `_fuel/{i}/_tank_rat` → Wrong! Correct: `acf/_tank_rat/{i}`

**No guardrails** = AI can invent properties that don't exist.

### ❌ Problem 2: Coordinate System Confusion

Wing Y position set to **-0.5m** (negative) placed wings underground!

- X-Plane: Y+ = UP, Y- = DOWN
- We had no reference to validate against.

### ❌ Problem 3: No Ground Truth

We never fully parsed the ACF format. We grep'd fragments from example files but didn't build a complete understanding.

### ❌ Problem 4: Trial-and-Error Development

Workflow was:

1. Guess a property name
2. Patch ACF
3. Open Plane Maker
4. See if it worked
5. Debug when it didn't

This is fragile and doesn't scale.

---

## Phase 3: The New Vision

### Building an AI Aerospace Development System

```
┌─────────────────────────────────────────────────────────────┐
│                  KNOWLEDGE-GROUNDED ARCHITECTURE             │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  📚 KNOWLEDGE BASE (RAG)                                     │
│  ├── Complete X-Plane documentation                         │
│  ├── Parsed ACF schemas from working aircraft               │
│  ├── Trident technical manuals (indexed)                    │
│  ├── Dataref/command references                             │
│  └── Validated property lists                               │
│                                                              │
│  🛡️ GUARDRAILS                                               │
│  ├── Schema validation (reject unknown properties)          │
│  ├── Range checking (coordinate bounds)                     │
│  ├── Cross-reference against known-good aircraft            │
│  └── Diff tool to compare outputs                           │
│                                                              │
│  🤖 AI THAT QUERIES, NOT GUESSES                            │
│  └── Every property comes from knowledge base               │
│                                                              │
│  👤 USER-FRIENDLY                                            │
│  └── Non-coder can build aircraft with guidance             │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Phase 4: Next Steps

### Immediate (Schema Extraction)

- [ ] Parse Zibo 737 ACF → extract complete property schema
- [ ] Parse Cessna 172 ACF → validate schema
- [ ] Build typed schema definition
- [ ] Create property validator

### Short-term (RAG System)

- [ ] Index X-Plane documentation
- [ ] Index Trident technical manuals
- [ ] Build queryable knowledge base
- [ ] Create validation layer

### Medium-term (Proper Tools)

- [ ] Schema-validated ACF generator (Go or Rust)
- [ ] Diff tool (compare against known-good)
- [ ] Preview/visualization capability
- [ ] User-friendly CLI

---

## Repository Structure

```
/home/startux/Code/HS_Trident/
├── aircraft/Trident_2E/
│   ├── trident_2e.yaml      # Aircraft configuration
│   └── *.md                 # Guides
├── airfoils/
│   └── *.afl                # Generated airfoils
├── plugins/systems/
│   ├── main.lua             # Plugin framework
│   ├── autoland_sep5.lua    # Smiths autoland
│   ├── electrical_system.lua
│   └── doppler_nav.lua
├── research/
│   └── planemaker_reference.md
├── tools/
│   ├── acf_patcher.py       # Current patcher
│   ├── naca_to_afl.py       # Airfoil generator
│   ├── dxf_parser.py        # Blueprint parser
│   └── acf_generator.py     # Plane Maker guide
└── Trident/
    ├── DH121-*.pdf          # Technical manuals
    ├── *.svg, *.dxf         # Blueprints
    └── Flight manuals
```

---

## Key Insight

> "Why would I bring up Jaana Dogan?"

Because proper engineering means:

- **Knowledge-grounded** AI (RAG, not hallucination)
- **Validated schemas** (guardrails)
- **Clean architecture** (not ad-hoc scripts)
- **Developer experience** (works for non-coders)

We're pivoting to build this right.
