# Sandlin Goat - Plane Maker Spec Sheet (v2)

**Goal**: Create a valid geometric "Golden Master" for the Sandlin Goat.

## 1. Preparation

1. Open Plane Maker.
2. **File -> New Aircraft**.
3. Select "Glider" if asked (or Generic).

## 2. Standard -> Bodies (The Fuselage)

The screenshot you shared is the correct screen!

* **number stations**: `03` (Keep default or set to 3)
* **number radii/side**: `05` (Keep default)
* **grid radius for body**: `00.50` (Change 5.00 to **0.50**)
  * *This makes the fuselage a thin tube (6-inch radius) instead of a massive 10ft cylinder.*
* Ensure **aircraft has Body 1** checkbox is checked (Green).

## 3. Standard -> Wings (The Main Geometry)

### Tab: Wing 1 (Main Wing)

* **Semi-Length**: `18.00` ft
* **Root Chord**: `5.25` ft
* **Tip Chord**: `4.25` ft
* **Sweep**: `0.0`
* **Dihedral**: `3.0`

* **Long Arm**: `-6.0` ft (Behind nose)
* **Lat Arm**: `0.00` ft
* **Vert Arm**: `5.00` ft (High Parasol wing)

### Tab: Horiz Stab

* **Semi-Length**: `5.00` ft
* **Root Chord**: `2.60` ft
* **Tip Chord**: `2.00` ft
* **Sweep**: `0.0`
* **Long Arm**: `-14.50` ft (At tail)
* **Vert Arm**: `3.00` ft

### Tab: Vert Stab 1

* **Semi-Length**: `2.60` ft
* **Root Chord**: `2.30` ft
* **Tip Chord**: `1.60` ft
* **Sweep**: `15.00`
* **Long Arm**: `-15.40` ft (Tail tip)
* **Vert Arm**: `4.00` ft

## 4. Save

1. **File -> Save As**
2. Location: `/home/startux/Code/HS_Trident/aircraft/Sandlin_Goat/`
3. Filename: `Sandlin_Goat.acf` (Overwrite/Replace old files)

## 5. Done

Reply "DONE" when saved.
Our automated tools will then run to verify the file is valid.
