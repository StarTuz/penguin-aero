# Creating Custom Airfoils for the Trident

Guide for creating accurate NACA 23012 airfoils using X-Plane Airfoil Maker.

---

## Option 1: Use XFLR5 (Recommended)

XFLR5 is free software that can generate accurate airfoil polars.

### Step 1: Install XFLR5

```bash
# Ubuntu/Debian
sudo apt install xflr5

# Or download from: http://www.xflr5.tech/xflr5.htm
```

### Step 2: Import NACA 23012 Coordinates

1. Open XFLR5
2. Go to **File → Direct Foil Design**
3. Click **Foil → NACA Foils**
4. Enter: `23012`
5. Click OK - the airfoil shape appears

### Step 3: Generate Polars

1. Switch to **XFoil Direct Analysis** (menu at top)
2. Click **Analysis → Define an Analysis**
3. Set parameters:
   - Reynolds: `6000000` (6 million - typical cruise)
   - Mach: `0.3` (subsonic approximation)
   - NCrit: `9` (standard)
4. Click **Analyze** - runs through angle of attack range
5. Repeat for Re = 3M, 9M, 12M for different flight regimes

### Step 4: Export for Airfoil Maker

1. Go to **Polars → Export**
2. Save as CSV or text
3. Use this data in Airfoil Maker (see below)

---

## Option 2: Use Airfoil Maker Directly

### Step 1: Launch Airfoil Maker

```
X-Plane 12/Airfoil Maker (app)
```

### Step 2: Create New Airfoil

1. **File → New**
2. Save as `naca23012.afl`

### Step 3: Basic Parameters (coeff-20 tab)

| Parameter | Value | Notes |
|-----------|-------|-------|
| **Reynolds number** | 6000000 | Cruise conditions |
| **Thickness ratio** | 0.12 | 12% for NACA 23012 |
| **Drag divergence Mach** | 0.82 | When drag rises sharply |

### Step 4: Enter Coefficient Data

Using data from NACA reports or XFLR5:

**Lift Coefficient (Cl) curve:**

| Alpha (°) | Cl |
|-----------|----|
| -4 | -0.20 |
| 0 | 0.28 |
| 4 | 0.76 |
| 8 | 1.20 |
| 12 | 1.50 |
| 14 | 1.58 |
| 16 | 1.45 | (stall) |

**Drag Coefficient (Cd) curve:**

| Alpha (°) | Cd |
|-----------|------|
| -4 | 0.010 |
| 0 | 0.007 |
| 4 | 0.008 |
| 8 | 0.012 |
| 12 | 0.022 |
| 14 | 0.035 |
| 16 | 0.065 |

**Moment Coefficient (Cm):**

| Alpha (°) | Cm |
|-----------|----|
| 0 | -0.014 |
| 8 | -0.022 |
| 14 | -0.040 |

### Step 5: Adjust Graph Controls

Airfoil Maker uses sliders to shape the curves:

- **Alpha for Cl=0**: ~-2° (where lift curve crosses zero)
- **Cl curve slope**: ~6.0 per radian (typical)
- **Alpha for Cl max**: ~14°
- **Cl max**: ~1.58
- **Cd min**: ~0.007
- **Alpha for Cd min**: ~0°

### Step 6: Section Shape (Section tab)

1. Import coordinates from our `naca23012.dat` file
2. Or manually adjust the points to match the airfoil shape
3. This affects visual appearance in-sim

### Step 7: Save

Save to one of these locations:

```
X-Plane 12/Airfoils/naca23012.afl          (global)
Aircraft/HS_Trident/Trident_2E/airfoils/   (aircraft-specific)
```

---

## Option 3: polar2afl Tool

There are community tools that convert XFLR5 polars directly to `.afl`:

1. Generate polars in XFLR5
2. Export as text
3. Use `polar2afl` script (search X-Plane.org forums)
4. Produces ready-to-use `.afl` file

---

## NACA 23012 Reference Data

From NACA Report 530 (1935 wind tunnel tests):

### At Re = 6,000,000

| Alpha | Cl | Cd | L/D |
|-------|------|--------|------|
| -8 | -0.60 | 0.015 | -40 |
| -4 | -0.20 | 0.010 | -20 |
| 0 | 0.28 | 0.007 | 40 |
| 2 | 0.52 | 0.007 | 74 |
| 4 | 0.76 | 0.008 | 95 |
| 6 | 0.98 | 0.010 | 98 |
| 8 | 1.20 | 0.012 | 100 |
| 10 | 1.38 | 0.016 | 86 |
| 12 | 1.50 | 0.022 | 68 |
| 14 | 1.58 | 0.035 | 45 |
| 16 | 1.45 | 0.065 | 22 | (stall)

### Key Characteristics

| Parameter | Value |
|-----------|-------|
| **Cl max** | 1.58 |
| **Alpha at Cl max** | 14° |
| **Cd min** | 0.007 |
| **Cl at Cd min** | 0.3 |
| **Cm at α=0** | -0.014 |
| **Zero-lift alpha** | -1.5° |

---

## Airfoils Needed for Trident

| Location | Airfoil | Thickness |
|----------|---------|-----------|
| Wing root | NACA 23012 | 12% |
| Wing mid | NACA 23011 | 11% |
| Wing tip | NACA 23009 | 9% |
| H-stab | NACA 0012 | 12% (symmetric) |
| V-stab | NACA 0009 | 9% (symmetric) |

---

## Quick Start (Minimum Effort)

If you just want to get flying quickly:

1. Use **NACA 2412 (popular).afl** for wing (already in X-Plane)
2. Use **NACA 0012 (symmetrical).afl** for stabilizers
3. These are close enough for initial flight testing
4. Refine with custom airfoils later for 1% accuracy
