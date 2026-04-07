# SOP: Sandlin Goat "Sober Re-Entry" Protocol

This SOP defines the governance and verification workflow for all future modifications to the Sandlin Goat project in X-Plane 12.

## 1. The Governance Schema

All `.acf` data properties are categorized into three zones:

| Zone | Content | Authority | AI Permission |
| :--- | :--- | :--- | :--- |
| **RED** | Physical Geometry (`_geo_xyz`, `_wing_xyz`, etc.) | Plane Maker GUI | **READ-ONLY**. Never edit via script. |
| **YELLOW** | Weight, CoG, Airfoils, V-speeds | Ollama Auditor | **CONDITIONAL**. Validated against Blueprint. |
| **GREEN** | Payload, Instruments, Viewpoints | Engineering AI | **WRITE**. Safe to tune. |

## 2. Mandatory Verification Workflow

Before any change is committed to the aircraft:

1. **Generate Patch**: The AI proposes changes in a JSON patch format.
2. **Physicality Check**: Run `acf_validator.py`.

    ```bash
    python3 tools/acf_validator.py --schema tools/acf_schema.json --blueprint aircraft/Sandlin_Goat/sandlin_goat_blueprint.json --validate patches.json
    ```

    * **FAIL** if any RED zone property is altered.
    * **FAIL** if any engine/fuel property is present (Glider Hard-Null).
3. **Sober Audit (YELLOW Zone)**: If `acf_validator.py` flags YELLOW zone items, run `ollama_auditor.py`.

    ```bash
    python3 tools/ollama_auditor.py --blueprint aircraft/Sandlin_Goat/sandlin_goat_blueprint.json --patch patches.json
    ```

    * Uses `llama3.2:3b` to cross-reference against the **Immutable Blueprint**.
4. **Merge**: Only if both steps PASS.

## 3. The Glider Hard-Null

The project is locked as a **Pure Glider**. The following patterns are strictly forbidden and will be intercepted by the validator:

* `_engine`, `_fuel_tank`, `_prop`, `_pwr`, `_hp`, `_thrst`, `_ignit`, `_mixture`, `_carb`

## 4. Re-Opening the Hangar

When returning to the project after a hiatus:

1. **Flush Context**: Start a fresh session.
2. **Reference the Blueprint**: `sandlin_goat_blueprint.json` is the only physical ground truth.
3. **Verify Integrity**: Run the validator against the current ACF state to ensure no "Contextual Bleed" occurred in previous turns.

## 5. Protocol 5: The Literal Truth Mandate ("Anti-Panic")

**Trigger**: This protocol was enacted following the "Trust Crisis of 2026-01-08," where the agent initiated unauthorized global searches instead of answering a simple location query.

### 1. Zero-Assumption Rule

* **NEVER** assume a discrepancy is due to complex system issues (symlinks, hidden volumes) without first verifying the simplest explanation (wrong directory).
* **NEVER** initiate "hidden repairs" (e.g., `find /`, moving files) without first stating the discrepancy to the User.

### 2. The Absolute Path Requirement

* **QUERY**: If the User asks "Where is X?", the ONLY acceptable response is the `pwd` or absolute path.
* **PROHIBITION**: Do not provide relative paths if there is ambiguity about the Project Root.

### 3. Command discipline

* **STOP means STOP**: If the User issues a STOP command, the tool queue must be cleared immediately. No "finishing the thought."
* **Transparency**: Every file operation (create, move, delete) must be preceded by a statement of WHERE it is happening.
