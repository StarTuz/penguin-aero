# 🏔️ SANDLIN GOAT - COMPREHENSIVE FLIGHT SPECIFICATION (V3)

**Goal**: Full-spectrum configuration for a valid, flyable X-Plane 12 model.
**Rule**: Follow sections 1 through 6 in order. This clears all errors AND sets up flight physics.

---

## 1. Aircraft Identity (Standard -> Author)

* **Category/Class**: Select **"Glider"**.
* **Sub-Category**: **"Ultralight"**.
* *Note: This clears the 'Throttle' and 'Powered Flight' requirements.*

## 2. Engine Removal (Standard -> Engine Specs)

* **Tab: Locations**: Set **Number of Engines** to `0`.
* **Tab: Engines**: (Confirm everything is grayed out or zeroed).

## 3. Mass & Balance (Standard -> Weight & Balance)

* **Empty Weight**: `141.0` lbs
* **Max Weight**: `300.0` lbs
* **Radii of Gyration**:
  * Pitch: `4.5` ft | Roll: `5.0` ft | Yaw: `5.0` ft
* **Longitudinal CG**: Set the center slider to **-6.0** (matches the wing position).

## 4. Flight Envelope (Standard -> Viewpoint)

**Tab: 'Speeds' (Values in Knots)**

* **Vso (Stall)**: `19.0`
* **Vs (Clean)**: `19.0`
* **Vno (Cruise)**: `35.0`
* **Vne (NEVER EXCEED)**: `39.0`

## 5. Control Deflections (Standard -> Control Geometry)

**The Sandlin Goat requires these specific travels for pitch/roll/yaw:**

* **Elevator**: `25` deg Up / `20` deg Down
* **Ailerons**: `20` deg Up / `20` deg Down
* **Rudder**: `30` deg Left / `30` deg Right

## 6. Visual Attachment (Standard -> Objects)

**Add these 3 entries to the list:**

| Index | Object File | Location (long, lat, vert) | Lighting / Shadow |
|:---:|:---|:---|:---|
| **1** | `Sandlin_Goat_fuselage.obj` | `0.0`, `0.0`, `0.0` | `Outside` / `All` |
| **2** | `Sandlin_Goat_wing.obj` | `0.0`, `5.0`, `-6.0` | `Outside` / `All` |
| **3** | `Sandlin_Goat_tail.obj` | `0.0`, `0.0`, `0.0` | `Outside` / `All` |

---

## 7. Final Verification

**File -> Save**.
Then run: `python3 tools/spec_sync.py aircraft/Sandlin_Goat/sandlin_goat.yaml /path/to/Sandlin_Goat.acf`
