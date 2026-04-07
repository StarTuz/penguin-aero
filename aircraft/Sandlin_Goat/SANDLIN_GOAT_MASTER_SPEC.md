# 💎 SANDLIN GOAT - MASTER SPECIFICATION (X-PLANE 12 VALIDATED)

**Date**: 2026-01-08  
**Source**: Mike Sandlin / X-Plane 12 SDK Cross-Reference  
**Status**: GOLDEN TRUTH - DO NOT DEVIATE

---

## 1. Aircraft Classification (CRITICAL - DO THIS FIRST)

This tells Plane Maker that the aircraft does NOT require engines or a throttle.

* **Menu**: `Standard -> Author`
* **Setting**: `Class` (or `Category`)
* **Value**: Select **"Glider"** from the dropdown.
* **Result**: This will immediately disable the engine/throttle requirements and clear the error.

## 2. Engine & Systems (Pure Glider)

This must be done to ensure no rogue power systems exist.

### A. Engine Count

* **Menu**: `Standard -> Engine Specs`
* **Tab**: `Locations`
* **Number of Engines**: `0` (Confirm it is 0)

### B. Electrical Systems

* **Menu**: `Standard -> Systems`
* **Tab**: `Electrical`
* **Number of Generators**: `0`
* **Number of Batteries**: `1` (for radio)

---

## 3. Flight Performance Speeds

These define the structural and landing envelopes.

### V-Speeds

* **Menu**: `Standard -> Viewpoint`
* **Tab**: `Speeds`
* **Vso (dirty/landing)**: `19.0` kts
* **Vs (clean/stall)**: `19.0` kts
* **Vno (max structural cruise)**: `35.0` kts
* **Vne (never exceed)**: `39.0` kts

---

## 4. Physical Weights

Defines the mass-physics of the glider.

* **Menu**: `Standard -> Weight & Balance`
* **Empty Weight**: `141.0` lbs
* **Max Weight**: `300.0` lbs
* **Radii of Gyration** (Required for spin physics):
  * Pitch: `4.5` ft
  * Roll: `5.0` ft
  * Yaw: `5.0` ft

---

## 4. Visual Attachments (OBJ8)

Attaching the visual layers to the structural frame.

### Standard -> Objects (Add 3 Entries)

| Index | Object File | Location (long, lat, vert) | Lighting / Shadow |
|:---:|:---|:---|:---|
| **1** | `Sandlin_Goat_fuselage.obj` | `0.0`, `0.0`, `0.0` | `Outside` / `All` |
| **2** | `Sandlin_Goat_wing.obj` | `0.0`, `5.0`, `-6.0` | `Outside` / `All` |
| **3** | `Sandlin_Goat_tail.obj` | `0.0`, `0.0`, `0.0` | `Outside` / `All` |

---

## 5. Verification Check

Run the validator once saved:

```bash
python3 tools/spec_sync.py aircraft/Sandlin_Goat/sandlin_goat.yaml path/to/Sandlin_Goat.acf
```

**Goal**: `✅ SPEC_SYNC: ACF matches Golden Truth specification.`
