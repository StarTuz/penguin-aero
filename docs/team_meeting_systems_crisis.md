# Emergency Team Meeting: Sandlin Goat Systems Crisis

**Date**: 2026-01-08 10:50
**Trigger**: User STOP. Requirements failure. Pre-analysis missed critical conflicts.

## 1. The Core Conflict

**Ellie Marchetti (Plane Maker Specialist)**:
> "We just spent an hour building a **Golden Master GLIDER** (`Sandlin_Goat.acf`).
> Now we are telling the user to bolt a **Rotax 447 engine** onto it.
>
> **The Issue**: X-Plane's 'New Aircraft -> Glider' template often *locks out* or fundamentally misconfigures engine properties.
>
> * Does a Glider base even *have* fuel tank properties initialized?
> * Is the 'Engine' tab largely ignored by the flight model if the base type is 'Glider'?
> * The CG (Center of Gravity) of a glider is vastly different from a powered pusher."

**Dr. Jaana Dogan (Architecture)**:
> "We are attempting a **hot-swap of aircraft class**.
> Our `manual_spec_sheet.md` assumes a blank canvas. But we created a specific 'Glider' canvas.
> If the user follows our specs, they might find:
>
> 1. Engine controls don't work.
> 2. Fuel gauges read zero forever.
> 3. The prop doesn't spin because the 'Clutch' logic (which gliders don't have) is missing."

---

## 2. The "Hidden" Data Problem

**Marcus Chen (Systems)**:
> "Look at the `manual_systems_spec.md` we just wrote.
>
> * `Fuel Tank 1 Capacity: 30.0 lbs`
> * `Fuel Tank 1 Arm: -3.5 ft`
>
> In a default Glider ACF, the property `P acf/_fuel_tank_selector` might be set to **NONE**.
> The user will type the numbers, save, and X-Plane will **ignore them** because the plumbing isn't turned on."

**Kelsey Hightower (DevOps)**:
> "We declared victory on 'Ground Truth' because the WINGS rendered.
> But an aircraft is more than wings.
> By selecting 'Glider' at the start, we may have poisoned the dependency graph for the Engine/Systems subsystems.
>
> **Verification Failure**: We verified *Geometry*, not *System Capability*."

---

## 3. The Risk of Hybridization

**Viktor Schulz (Asset Lead)**:
> "The Sandlin Goat is a **Motor Glider** (or Powered Glider).
> In X-Plane, this is a specific category.
> If we built a 'Pure Glider', converting it to 'Powered' is harder than starting as 'General Aviation' and removing weight.
>
> **Critical Question**: Did the user select 'Glider' or 'General Aviation' when they clicked New?
> Our instructions said: `Select "Glider" if asked (or Generic).` <--- **This might be the fatal flaw.**"

---

## 4. Proposed Solution Analysis

**Option A: The "Patch" Approach (Risky)**

* Try to enable engines on the Glider file.
* Risk: Hidden flags (like `_glider_tow_hook_equipped`) interfering with engine logic.

**Option B: The Correct "Ground Truth" (Restart)**

* **Admit the definitions error.**
* Start `File -> New Aircraft` again.
* Select **"General Aviation"** (or similar powered ultralight category if available).
* Re-enter the Wing Spec (which is valid).
* Enter Engine Spec *immediately* to confirm valid powered flight model.

**Alex Stamos (Governance)**:
> "We cannot proceed until we verify if the current `Sandlin_Goat.acf` can actually accept an engine.
> **Action Item**: We need the user to check one specific thing in Plane Maker NOW."

---

## 5. Information Request

**To the User**:
Open the current `Sandlin_Goat.acf` in Plane Maker.
Go to **Standard -> Engine Specs -> Description**.
Can you successfully change `Number of Engines` to `1` and set Type to `Reciprocating`?
**Do the tabs for 'Transmission' and 'SFC/Fuel' appear and let you edit them?**

* **IF YES**: We might be okay, but need to be careful.
* **IF NO/GREYED OUT**: The 'Glider' base is locked. We MUST restart as 'General Aviation'.
