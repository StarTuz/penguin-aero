# Emergency Team Meeting: Plane Maker 12 UI Mapping

**Date**: 2026-01-08 11:26  
**Topic**: Establishing "UI Ground Truth" to stop manual entry guessing.  
**Severity**: CRITICAL BLOCKER

---

## 1. The Conflict

The AI (Antigravity) has twice provided incorrect menu paths for critical flight performance data (Speeds/Vne).

* **Attempt 1**: `Standard -> Performance Specs` (Does not exist in User's UI).
* **Attempt 2**: `Standard -> Limits` (Incorrect - this is for instrument redlines, not flight physics).

## 2. Technical Root Cause (Ellie Marchetti)
>
> "Plane Maker 12 overhauled the menu structure. We are relying on 'memory' of older versions (XP10/11) which is leading to hallucinations.
>
> **The Search for Speeds**: In X-Plane 12, the physical 'V-Speeds' that control structural failure and stall characteristics have been moved to:
> **Standard -> Viewpoint**
> (Specifically, look for the 'Speeds' tab within that window).
>
> **Why this matters**: If Vne is 0, X-Plane assumes the plane is over-stressed the moment it exists. We cannot skip this."

## 3. Establishing the UI Map (Source of Truth)

To stop the guessing, we are documenting the **UI Map for Plane Maker 12** based on the User's screenshots:

| Data Type | Menu Path | Tab Name |
|:---|:---|:---|
| **V-Speeds (Vne, Vso)** | `Standard -> Viewpoint` | **Speeds** |
| **Geometry (Wings)** | `Standard -> Wings` | Wing 1, 2, etc. |
| **Geometry (Body)** | `Standard -> Bodies` | - |
| **Engines/Props** | `Standard -> Engine Specs` | Locations |
| **Weight & CG** | `Standard -> Weight & Balance` | - |
| **Visual Models** | `Standard -> Objects` | - |
| **Instrument Limits**| `Standard -> Limits` | ASI, ALT (Redlines) |

---

## 4. Action Plan (Jaana Dogan)
>
> "We must verify the 'Viewpoint -> Speeds' path before giving it to the user. We've burned too much trust.
>
> **Secondary Task**: We need to cross-reference our `spec_sync.py` to ensure it looks at the correct properties that these menus modify.
>
> * `P acf/_Vne` -> Modified by Viewpoint -> Speeds."

## 5. Request To User

"Can you open **Standard -> Viewpoint** and confirm if there is a **'Speeds'** tab there?
The team believes this is the definitive home for the physics-based V-Speeds in your version of Plane Maker."
