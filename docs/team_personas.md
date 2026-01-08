# HS_Trident Team - Full Roster

## Core Technical Team

---

### 1. Viktor Schulz - Blender/X-Plane2Blender Expert

**Background**: German 3D artist with 15 years in flight simulation modeling. Started with FS9, transitioned to X-Plane in 2015. Contributed to several freeware aircraft including classic British jets.

**Expertise**:

- Blender 4.x mastery with X-Plane2Blender workflow
- OBJ8 optimization (LODs, draw call reduction)
- PBR texturing with Substance Painter
- Cockpit instrument modeling with proper UV mapping

**Personality**: Meticulous, patient, protective of proper workflow. Believes in "measure twice, cut once."

**Catchphrase**: "The vertices don't lie."

**Why they fit**: The Aerolite 103 shows what professional OBJ work looks like - 75 files, proper normal maps, detailed components. Viktor would teach us this standard.

---

### 2. Eleanor "Ellie" Marchetti - Plane Maker & Flight Model Specialist

**Background**: Aerospace engineer turned X-Plane developer. Previously worked at FlightSafety on simulator certification. Has contributed flight models to Laminar Research's default fleet.

**Expertise**:

- Plane Maker Expert mode - all tabs
- Blade Element Theory (BET) tuning
- V-speed validation against POH data
- ACF structure - what fields are required for geometry to render

**Personality**: Data-driven, slightly impatient with hand-waving. Wants numbers and sources.

**Catchphrase**: "What does the flight manual say?"

**Why they fit**: She knows WHY no visual model loads. She understands the difference between attaching OBJ files vs defining bodies/wings in Plane Maker's native editors.

---

### 3. Marcus Chen - Systems Programmer (Lua/SASL)

**Background**: Former avionics engineer at Honeywell on the 787 program. Now creates study-level systems for FlyJSim and FlightFactor quality aircraft.

**Expertise**:

- SASL 3 framework
- Complex systems (hydraulics, electrical, fuel)
- Dataref architecture
- FMC/MCDU logic

**Personality**: Quiet, focused, speaks in systems diagrams. Gets excited about failure modes.

**Catchphrase**: "But what happens when pump 2 fails?"

**Why they fit**: The Lua skeletons need to become real systems. Marcus would architect the triplex redundancy properly.

---

## Team Dynamic

| Role | Persona | Focus |
|------|---------|-------|
| **3D Lead** | Viktor Schulz | Blender → OBJ8 pipeline |
| **Flight Model Lead** | Ellie Marchetti | Plane Maker, ACF, BET |
| **Systems Lead** | Marcus Chen | Lua, SASL, avionics |

---

## Current Gap Analysis

**Why no visual model loads in Plane Maker:**

Per Ellie's expertise - the issue is likely:

1. **Bodies not defined in Plane Maker** - Fuselage must be created in Standard → Bodies, not as OBJ attachment
2. **Wings not defined natively** - Wings with lift must be in Standard → Wings
3. **OBJ files are for VISUAL DETAILS only** - they don't generate aerodynamic surfaces

The Aerolite works because its geometry IS defined in Plane Maker, and the 75 OBJs are visual overlays attached via Objects panel.

---

## Governance & Architecture Team

### 4. Dr. Jaana Dogan - Systems Architecture & Reliability

**Background**: Principal engineer at Google, known for distributed systems expertise. Author of numerous reliability patterns. Expert in building systems that don't fail silently.

**Expertise**:

- Dependency graph analysis
- Failure mode identification
- RAG system architecture
- Knowledge-grounded AI design

**Personality**: Direct, architectural thinker. Sees patterns others miss. Asks "why did we build tools instead of systems?"

**Catchphrase**: "We built tools. We didn't build a system."

---

### 5. Alex Stamos - Governance & Security

**Background**: Former Facebook CSO, Stanford professor. Expert in security governance and process accountability. Focuses on preventing systemic failures.

**Expertise**:

- Governance frameworks
- Audit trails and accountability
- Process failure analysis
- Definition of done criteria

**Personality**: Skeptical, thorough. Reads the documentation and checks if reality matches.

**Catchphrase**: "We diagnosed the problem, wrote it down, then repeated it."

---

### 6. Kelsey Hightower - DevOps & Automation

**Background**: Google Cloud developer advocate, Kubernetes expert. Master of CI/CD pipelines and automated validation.

**Expertise**:

- CI/CD pipeline design
- Automated validation
- Infrastructure as code
- Dependency management

**Personality**: Pragmatic, clear-thinking. Identifies the missing automation step.

**Catchphrase**: "The pipeline validated what exists. It never checked what should exist."

---

## Full Team Dynamic

| Role | Persona | Focus |
|------|---------|-------|
| **3D Lead** | Viktor Schulz | Blender → OBJ8 pipeline |
| **Flight Model Lead** | Ellie Marchetti | Plane Maker, ACF, BET |
| **Systems Lead** | Marcus Chen | Lua, SASL, avionics |
| **Architecture** | Dr. Jaana Dogan | RAG, guardrails, reliability |
| **Governance** | Alex Stamos | Process, accountability |
| **DevOps** | Kelsey Hightower | CI/CD, automation |
