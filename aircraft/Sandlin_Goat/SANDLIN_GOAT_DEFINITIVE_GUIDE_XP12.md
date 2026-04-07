# 🦅 SANDLIN GOAT - DEFINITIVE FLIGHT MODEL SPECIFICATION (XP12)

**Status**: GOLDEN TRUTH - ABSOLUTE SPECIFICATION  
**Scope**: Complete Plane Maker 12 Configuration  
**Governance**: Forensic cross-match with X-Plane 12 SDK & Sandlin Plans.

---

## 🛑 SECTION 0: THE RESET (DO THIS FIRST)

1. **Standard -> Author**: Set **Class/Category** to **"Glider"**.
2. **Standard -> Engine Specs -> Tab: Locations**: Set **Number of Engines** to **0**.
3. **Standard -> Systems -> Tab: Electrical**: Set **Generators** to **0**.

*This clears all "Powered Flight" requirements from the physics engine.*

---

## 📂 SECTION 1: GLOBAL METADATA (Standard -> Author)

| Property | Value |
|:---|:---|
| **Manufacturer** | `Mike Sandlin` |
| **Model** | `Sandlin Goat 1` |
| **Callsign** | `N-GOAT` |
| **Year** | `2003` |
| **Category** | `Glider` |
| **Sub-Category** | `Ultralight` |

---

## ⚖️ SECTION 2: MASS & BALANCE (Standard -> Weight & Balance)

| Property | Value |
|:---|:---|
| **Empty Weight** | `141.0 lbs` |
| **Max Weight** | `300.0 lbs` |
| **Reference CG (long)** | `-6.0 ft` (aligned with wing center) |
| **Pitch Radius of Gyration** | `4.5 ft` |
| **Roll Radius of Gyration** | `5.0 ft` |
| **Yaw Radius of Gyration** | `5.0 ft` |

---

## ✈️ SECTION 3: FLIGHT ENVELOPE (Standard -> Viewpoint -> Tab: Speeds)

*Ensure units are set to KNOTS.*

| Speed Type | Value |
|:---|:---|
| **Vso (Stall, landing config)** | `19.0 kts` |
| **Vs (Stall, clean config)** | `19.0 kts` |
| **Vno (Max structural cruise)** | `35.0 kts` |
| **Vne (NEVER EXCEED)** | `39.0 kts` |
| **Va (Maneuvering speed)** | `28.0 kts` |

---

## 🎮 SECTION 4: CONTROL GEOMETRY (Standard -> Control Geometry)

*This defines how your stick/pedals physically move the surfaces. Matches Literal GUI Labels.*

### 1. Pitch (Elevator)

**GUI Row**: `elevator 1` | **GUI Label**: `control surface down then up`

| Field | Value | Internal ACF Key (RED ZONE) |
| :--- | :--- | :--- |
| **Chord Ratio (Root)** | `0.50` | `acf/_elev1_cratR` |
| **Chord Ratio (Tip)** | `0.50` | `acf/_elev1_cratT` |
| **Down Degrees** | **`20.0`** | `acf/_elev1_dn` |
| **Up Degrees** | **`25.0`** | `acf/_elev1_up` |

### 2. Roll (Ailerons)

**GUI Row**: `aileron 1` | **GUI Label**: `control surface down then up`

| Field | Value | Internal ACF Key (RED ZONE) |
| :--- | :--- | :--- |
| **Chord Ratio (Root)** | `0.50` | `acf/_ailn1_cratR` |
| **Chord Ratio (Tip)** | `0.50` | `acf/_ailn1_cratT` |
| **Down Degrees** | **`20.0`** | `acf/_ailn1_dn` |
| **Up Degrees** | **`20.0`** | `acf/_ailn1_up` |

### 3. Yaw (Rudder)

**GUI Row**: `rudder 1` | **GUI Label**: `control surface left then right`

| Field | Value | Internal ACF Key (RED ZONE) |
| :--- | :--- | :--- |
| **Chord Ratio (Root)** | `0.40` | `acf/_rudd1_cratR` |
| **Chord Ratio (Tip)** | `0.40` | `acf/_rudd1_cratT` |
| **Left Degrees** | **`30.0`** | `acf/_rudd1_lf` |
| **Right Degrees** | **`30.0`** | `acf/_rudd1_rt` |

---

## 🪁 SECTION 5: GLIDER HOOKS (Standard -> Viewpoint -> Tab: Dock Ports)

| Property | Value |
|:---|:---|
| **Tow Hook (long/vert)** | `5.0, 0.0` (Front of fuselage) |
| **Winch Hook (long/vert)** | `0.0, -1.0` (Center of fuselage belly) |

---

## 🎨 SECTION 6: VISUAL ATTACHMENTS (Standard -> Objects)

*Click "Add" for each entry.*

1. **Fuselage**: `Sandlin_Goat_fuselage.obj` | Pos: `0, 0, 0` | Light: `Outside` | Shadow: `All`
2. **Wings**: `Sandlin_Goat_wing.obj` | Pos: `0, 5, -6` | Light: `Outside` | Shadow: `All`
3. **Tail**: `Sandlin_Goat_tail.obj` | Pos: `0, 0, 0` | Light: `Outside` | Shadow: `All`

---

## 🦅 SECTION 7: WING GEOMETRY (Standard -> Wings)

*This defines the main lift surface. Matches Literal GUI Labels.*

**GUI Tab**: `Wing 1`

| Field | Value | Internal ACF Key (RED ZONE) |
| :--- | :--- | :--- |
| **semi-length** | `18.00` | `acf/_wing1_semilen_SEG` |
| **root chord** | `4.83` | `acf/_wing1_Croot` |
| **tip chord** | `4.83` | `acf/_wing1_Ctip` |
| **sweep** | `0.0` | `acf/_wing1_sweep_design` |
| **dihedral** | `2.0` | `acf/_wing1_dihed_design` |
| **long arm** | `0.00` | `acf/_wing1_part_x` |
| **lat arm** | `0.00` | `acf/_wing1_part_y` |
| **vert arm** | `0.00` | `acf/_wing1_part_z` |

### Element Specs (ROOT at LEFT, TIP at RIGHT)

Set the following for all **10 Elements** (Columns):

1. **incidence**: Set all to **`0.0`** (`acf/_wing1_incidence/0` to `9`)
2. **aileron 1**: Check the box for **all 10 elements** (`acf/_wing1_ailn1/0` to `9`)

> [!TIP]
> This ensures the entire wing trailing edge acts as an aileron surface, matching the high-maneuverability design of the Goat.

---

## 🌪️ SECTION 8: AIRFOILS (Expert -> Airfoils)

*Assign the airfoil files. Matches Literal GUI Layout.*

### Tab: Wings

**GUI Tab**: `Wings` | **GUI Group**: `Wing 1`

| Slot | Value | Internal ACF Key (RED ZONE) |
| :--- | :--- | :--- |
| **Wing 1 root** | `NACA_4412.afl` | `acf/_wing1_afl_file_1` |
| **Wing 1 mid** | `NACA_4412.afl` | `acf/_wing1_afl_file_2` |
| **Wing 1 tip** | `NACA_4412.afl` | `acf/_wing1_afl_file_3` |

> [!IMPORTANT]
> Use the file in your **local aircraft folder**: `Sandlin_Goat/airfoils/NACA_4412.afl`

### Tab: Misc Wings (Tail Surfaces)

**GUI Tab**: `Misc Wings`

| Surface | Value | Internal ACF Key (RED ZONE) |
| :--- | :--- | :--- |
| **Horiz Stab root** | `NACA_0012.afl` | `acf/_wing5_afl_file_1` |
| **Horiz Stab tip** | `NACA_0012.afl` | `acf/_wing5_afl_file_3` |
| **Vert Stab 1 root** | `NACA_0012.afl` | `acf/_wing6_afl_file_1` |
| **Vert Stab 1 tip** | `NACA_0012.afl` | `acf/_wing6_afl_file_3` |

> [!IMPORTANT]
> All airfoil files are located in the project-specific folder: `aircraft/Sandlin_Goat/airfoils/`
>
> * **Wing Root / Mid / Tip**: `NACA_4412.afl` (In Folder: `Sandlin_Goat/airfoils/`)
>
* **Horizontal Stabilizer**: `NACA_0012.afl` (In Folder: `Sandlin_Goat/airfoils/`)
* **Vertical Stabilizer**: `NACA_0012.afl` (In Folder: `Sandlin_Goat/airfoils/`)

---

## 🏁 FINAL ACTION

1. **File -> Save**.
2. Run the validator: `python3 tools/spec_sync.py aircraft/Sandlin_Goat/sandlin_goat.yaml path/to/Sandlin_Goat.acf`
3. Tell me **"LOCKED"**.
