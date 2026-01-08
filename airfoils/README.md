# Trident 2E Airfoil Configuration

## Wing Airfoils

Based on research indicating NACA 230-series and 66-series airfoils were used on the Trident.

### Primary Wing Section: NACA 23012

| Parameter | Value |
|-----------|-------|
| **Series** | NACA 5-digit (230 camber line) |
| **Max Thickness** | 12% chord |
| **Max Camber** | ~2% at 15% chord |
| **Design Cl** | 0.3 |

**Aerodynamic Characteristics (Re = 6M):**

| Alpha (°) | Cl | Cd | Cm |
|-----------|------|--------|--------|
| -4 | -0.20 | 0.0080 | -0.010 |
| -2 | 0.05 | 0.0070 | -0.012 |
| 0 | 0.30 | 0.0065 | -0.014 |
| 2 | 0.55 | 0.0070 | -0.016 |
| 4 | 0.80 | 0.0080 | -0.018 |
| 6 | 1.02 | 0.0095 | -0.020 |
| 8 | 1.22 | 0.0120 | -0.022 |
| 10 | 1.40 | 0.0160 | -0.025 |
| 12 | 1.52 | 0.0220 | -0.030 |
| 14 | 1.58 | 0.0350 | -0.040 |
| 16 | 1.45 | 0.0650 | -0.080 | (stall)

**Cl max** ≈ 1.58 at α ≈ 14°

---

## Airfoil Files Required

### For X-Plane Airfoil Maker

1. **trident_wing_root.afl** - NACA 23012 (12% thick)
2. **trident_wing_mid.afl** - NACA 23010 (10% thick, transition)
3. **trident_wing_tip.afl** - NACA 23009 (9% thick)

### Key Parameters for AFL Files

```
Reynolds Numbers: 3e6, 6e6, 9e6, 12e6
Thickness Ratio: 0.12 (root), 0.10 (mid), 0.09 (tip)
Drag Divergence Mach: 0.82-0.85
```

---

## High-Speed Considerations

The Trident's 35° sweep increases effective thickness seen by airflow:

- Effective thickness = thickness / cos(sweep)
- 12% / cos(35°) ≈ 14.6% effective

This explains the Mach 0.88 cruise capability despite relatively thick airfoil.

---

## Transonic Effects

| Parameter | Value |
|-----------|-------|
| **Critical Mach** | 0.93 |
| **Cruise Mach** | 0.88 |
| **Drag Divergence Mach** | ~0.85 |

Configuration for X-Plane:

- Enable transonic drag rise modeling
- Set Mcrit appropriately for each wing section
