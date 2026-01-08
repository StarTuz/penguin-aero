# Plane Maker Setup Guide - Trident 2E

Step-by-step guide for creating the Trident 2E in X-Plane 12 Plane Maker.

---

## 1. Create New Aircraft

1. Launch **Plane Maker** (from X-Plane 12 folder)
2. File → New
3. Save immediately to: `X-Plane 12/Aircraft/HS_Trident/Trident_2E/Trident_2E.acf`

---

## 2. Standard → Author Tab

| Field | Value |
|-------|-------|
| Studio | HS_Trident Project |
| Manufacturer | Hawker Siddeley |
| Aircraft | Trident 2E |
| ICAO | TRID |
| Description | Study-level HS.121 Trident 2E |

---

## 3. Standard → Viewpoint Tab (General sub-tab)

Set pilot eye position in the **Viewpoints** section:

| Field | Value | Description |
|-------|-------|-------------|
| **long arm pilot's viewpoint** | -16.0 ft | Forward of CG (negative = ahead) |
| **lat arm pilot's viewpoint** | -1.5 ft | Left of centerline (negative = left) |
| **vert arm pilot's viewpoint** | 8.0 ft | Above ground |

### V-Speeds (Left column)

| Field | Value | Notes |
|-------|-------|-------|
| Vso | 098 | Stall dirty (kts) |
| Vs | 112 | Stall clean (kts) |
| Vfe-m | 210 | Full flaps extended |
| Vno | 320 | Normal operating |
| Vne | 380 | Never exceed |
| Mmo | 0.88 | Max Mach |

---

## 4. Standard → Weight & Balance (Weight/Bal sub-tab)

### Center of Gravity

| Field | Value | Notes |
|-------|-------|-------|
| **long CG** (forward) | -2.0 ft | Forward limit |
| **long CG** (empty craft) | 0.0 ft | Empty aircraft CG |
| **long CG** (aft limit) | 3.0 ft | Aft limit |
| **vert CG** | 5.0 ft | Vertical CG above gear |
| **left CG limit** | -0.5 ft | Left lateral limit |
| **right CG limit** | 0.5 ft | Right lateral limit |

### Weights

| Field | Value | Notes |
|-------|-------|-------|
| **empty weight** | 73850 lb | Operating empty |
| **fuel load** | 50045 lb | Max usable fuel |
| **maximum weight** | 143500 lb | MTOW |

> **Note**: CG values are in feet relative to aircraft datum (typically wing leading edge for airliners). Adjust based on flight testing for proper pitch stability.

---

## 5. Standard → Wings (Wing 1 sub-tab)

### Foil Specs - Main Wing

| Field | Value | Notes |
|-------|-------|-------|
| **semi-length** | 49.0 ft | Half-span along 25% chord |
| **root chord** | 20.0 ft | ~6.0 m |
| **tip chord** | 6.0 ft | ~1.8 m |
| **sweep** | 35.0 deg | Quarter-chord |
| **dihedral** | 3.0 deg | |
| **long arm** | 0.0 ft | Position (adjust for CG) |
| **lat arm** | 0.0 ft | Centerline |
| **vert arm** | 3.0 ft | Above ground datum |

### Wing 2 - Horizontal Stabilizer (Horiz Stab tab)

| Field | Value | Notes |
|-------|-------|-------|
| **semi-length** | 18.0 ft | T-tail configuration |
| **root chord** | 10.0 ft | |
| **tip chord** | 4.0 ft | |
| **sweep** | 30.0 deg | |
| **long arm** | -50.0 ft | Aft of CG |
| **vert arm** | 25.0 ft | Top of vertical (T-tail) |

### Vert Stab 1 - Vertical Stabilizer

| Field | Value | Notes |
|-------|-------|-------|
| **semi-length** | 20.0 ft | Height |
| **root chord** | 16.0 ft | |
| **tip chord** | 6.0 ft | |
| **sweep** | 40.0 deg | |
| **long arm** | -48.0 ft | Aft of CG |

---

## 6. Expert → Airfoils

Select appropriate NACA airfoils or create custom `.afl` files:

| Wing Section | Airfoil |
|--------------|---------|
| Wing root | NACA 23012 |
| Wing tip | NACA 23009 |
| Horizontal stab | NACA 0012 (symmetric) |
| Vertical stab | NACA 0010 (symmetric) |

---

## 6. Expert → Engines Tab

| Parameter | Value |
|-----------|-------|
| **Number of Engines** | 3 |
| **Engine Type** | Jet |
| **Thrust (each)** | 53,200 N |
| **TSFC** | 0.018 kg/(N·s) |

### Engine Positions (meters from CG)

| Engine | X (lateral) | Y (vertical) | Z (longitudinal) |
|--------|-------------|--------------|------------------|
| #1 | -2.5 | 1.8 | -14.5 |
| #2 | 0.0 | 3.5 | -16.0 |
| #3 | 2.5 | 1.8 | -14.5 |

---

## 7. Expert → Gear Tab

| Parameter | Value |
|-----------|-------|
| **Gear Type** | Tricycle, retractable |
| **Main Gear Track** | 7.4 m |
| **Wheelbase** | 14 m |
| **Main Tire Size** | Standard airliner |
| **Retraction** | Inward (with axle rotation) |

---

## 8. Expert → Systems Tab

### Electrical

- Enable 3 generators (linked to engines)
- Enable battery
- Enable APU

### Hydraulic

- Enable 3 hydraulic systems
- Link to respective engines

### Fuel

- Configure 4 tanks:
  - Left Wing: 8,182 L
  - Right Wing: 8,182 L
  - Center: 6,818 L
  - Fin: 1,591 L

---

## 9. Expert → Control Surfaces

### Ailerons

| Parameter | Value |
|-----------|-------|
| Span | 20-95% half-span |
| Chord | 15% |
| Deflection | ±25° |

### Elevators

| Parameter | Value |
|-----------|-------|
| Span | 15-95% of horizontal stab |
| Chord | 25% |
| Deflection | +15° / -25° |

### Rudder

| Parameter | Value |
|-----------|-------|
| Span | Full vertical |
| Chord | 25% |
| Deflection | ±25° |

### Flaps (double-slotted)

| Parameter | Value |
|-----------|-------|
| Settings | 0°, 10°, 20°, 35° |
| Speed Limit | 210 KIAS |

### Slats

| Parameter | Value |
|-----------|-------|
| Type | Leading edge |
| Span | Full |
| Auto-deploy | Speed-based |

---

## 10. Verification Checklist

Before first test flight:

- [ ] Weights match published data
- [ ] Wing geometry matches dimensions
- [ ] Engines produce correct thrust
- [ ] CG in correct range
- [ ] Control surfaces deflect properly
- [ ] Gear retracts correctly
- [ ] Fuel tanks configured

---

## Next Steps

After basic ACF creation:

1. Test fly for basic stability
2. Compare cruise speed to Mach 0.88 target
3. Adjust airfoil/wing as needed
4. Add custom systems via plugins
