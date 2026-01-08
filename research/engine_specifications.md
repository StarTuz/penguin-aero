# Rolls-Royce Spey Engine Family - X-Plane Configuration

## Overview

The Spey was a low-bypass turbofan used across all Trident variants.

---

## Spey 512 (Trident 2E, 3B)

### Basic Parameters

| Parameter | SI Units | Imperial |
|-----------|----------|----------|
| **Thrust (sea level, static)** | 53.2 kN | 11,960 lbf |
| **Dry Weight** | 1,340 kg | 2,954 lb |
| **Length** | ~3.1 m | ~10.2 ft |
| **Fan Diameter** | ~1.0 m | ~3.3 ft |
| **Bypass Ratio** | 0.64 | |
| **Overall Pressure Ratio** | 21:1 | |
| **Mass Flow** | ~91 kg/s | ~200 lb/s |

### Fuel Consumption

| Parameter | Value |
|-----------|-------|
| **TSFC (Cruise)** | 0.63 lb/(lbf·h) |
| **TSFC (SI)** | 17.9 g/(kN·s) |
| **Fuel Type** | Jet A/A-1 |

### Thrust Lapse

| Altitude | ISA | Thrust (% SL) |
|----------|-----|---------------|
| Sea Level | +0°C | 100% |
| 10,000 ft | +0°C | ~75% |
| 25,000 ft | +0°C | ~45% |
| 35,000 ft | +0°C | ~30% |

### X-Plane Engine Definition

```
# Spey 512 for X-Plane
engine_type = jet
num_engines = 3

# Per-engine parameters
thrust_static_N = 53200
bypass_ratio = 0.64
pressure_ratio = 21.0
tsfc_cruise = 0.63

# Thrust positions (X, Y, Z in meters from CG)
engine_1_pos = -2.5, 1.8, -14.5   # Left pod
engine_2_pos =  0.0, 3.5, -16.0   # Center (tailcone)
engine_3_pos =  2.5, 1.8, -14.5   # Right pod

# Inlet positions
inlet_1_pos = -2.5, 1.8, -12.0
inlet_2_pos =  0.0, 3.0, -10.0    # S-duct
inlet_3_pos =  2.5, 1.8, -12.0
```

---

## Spey 511 (Trident 1E)

| Parameter | Value |
|-----------|-------|
| **Thrust** | 50.7 kN (11,400 lbf) |
| **TSFC** | ~0.65 lb/(lbf·h) |

**Delta from 512:** -4.7% thrust, +3% SFC

---

## Spey 505 (Trident 1C)

| Parameter | Value |
|-----------|-------|
| **Thrust** | ~46.3 kN (~10,400 lbf) |
| **TSFC** | ~0.67 lb/(lbf·h) |

**Delta from 512:** -13% thrust, +6% SFC

---

## RB.162 Booster (Trident 3B Only)

| Parameter | Value |
|-----------|-------|
| **Thrust** | 23.4 kN (5,250 lbf) |
| **Type** | Pure turbojet (lightweight) |
| **Location** | Above #2 engine exhaust |
| **Usage** | Takeoff boost only |
| **Duration** | ~2 minutes max |

### X-Plane Configuration

```
# RB.162 Booster (Engine #4 - Trident 3B only)
engine_4_type = jet_booster
thrust_static_N = 23400
engine_4_pos = 0.0, 4.2, -16.5

# Control logic
booster_arm_altitude = 0        # Ground only
booster_max_altitude = 5000     # ft
booster_auto_cutoff = true
```

---

## Engine Comparison Table

| Variant | Engine | Thrust (kN) | Thrust (lbf) | Total Thrust |
|---------|--------|-------------|--------------|--------------|
| 1C | 3× Spey 505 | 46.3 | 10,400 | 31,200 lbf |
| 1E | 3× Spey 511 | 50.7 | 11,400 | 34,200 lbf |
| 2E | 3× Spey 512 | 53.2 | 11,960 | 35,880 lbf |
| 3B | 3× Spey 512 + RB.162 | 53.2 + 23.4 | 11,960 + 5,250 | 41,130 lbf |

---

## Reverse Thrust

| Parameter | Value |
|-----------|-------|
| **Reverser Type** | Target (cascade) |
| **Reverse Thrust %** | ~40% of forward |
| **Special (1C)** | Can engage in-flight before touchdown |
| **Minimum Speed** | No restriction (ground) |
