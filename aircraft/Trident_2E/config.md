# Hawker Siddeley Trident 2E - X-Plane 12 Configuration

## Aircraft Identity

- **Manufacturer**: Hawker Siddeley
- **Model**: HS.121 Trident 2E
- **ICAO Designator**: TRID
- **First Flight**: 1967
- **Crew**: 3 (Captain, First Officer, Flight Engineer)

---

## Dimensions

### Fuselage

| Parameter | Value | Imperial |
|-----------|-------|----------|
| Length | 34.98 m | 114 ft 9 in |
| Fuselage Diameter | ~3.4 m | ~11 ft 2 in |
| Height (overall) | 8.23 m | 27 ft |

### Wing

| Parameter | Value | Notes |
|-----------|-------|-------|
| Span | 29.9 m (98 ft) | Küchemann wingtips |
| Area | ~126 m² | Est. from variants |
| Sweep (1/4 chord) | 35° | |
| Aspect Ratio | ~7.1 | |
| Taper Ratio | ~0.3 | |
| Dihedral | ~3° | |
| Incidence (root) | 2° | |
| Incidence (tip) | 0° | Washout |

### Tail

| Parameter | Value |
|-----------|-------|
| Horizontal Span | ~11 m |
| Vertical Height | ~6 m |
| Configuration | T-tail |

---

## Weights

| Parameter | kg | lb |
|-----------|------|------|
| OEW (Operating Empty) | ~33,500 | ~73,850 |
| MTOW | 65,090 | 143,500 |
| MLW | ~57,000 | ~125,660 |
| MZFW | ~52,000 | ~114,640 |
| Max Fuel | ~22,700 | ~50,045 |
| Max Payload | ~14,000 | ~30,865 |

---

## Powerplant: Rolls-Royce Spey 512

| Parameter | Value |
|-----------|-------|
| **Engine Count** | 3 |
| **Model** | RB.163-25 Mk 512-5W |
| **Type** | Low-bypass turbofan |
| **Thrust (each)** | 53.2 kN (11,960 lbf) |
| **Bypass Ratio** | ~0.64 |
| **Overall Pressure Ratio** | ~21 |
| **SFC** | ~0.63 lb/(lbf·h) |
| **Dry Weight** | ~1,340 kg (2,954 lb) |

### Engine Positions

| Engine | Location |
|--------|----------|
| #1 | Left rear fuselage pod |
| #2 | Tailcone (S-duct intake) |
| #3 | Right rear fuselage pod |

---

## Performance Targets (1% Accuracy)

| Parameter | Value | Tolerance |
|-----------|-------|-----------|
| **Max Cruise Speed** | Mach 0.88 | ±0.009 |
| **Cruise Speed** | 937 km/h (506 kts) | ±5 kts |
| **Critical Mach** | 0.93 | |
| **Service Ceiling** | 36,000 ft | ±360 ft |
| **Range (max pax)** | 2,200 nm | ±22 nm |
| **Range (90 pax)** | 2,550 nm | ±26 nm |
| **Takeoff Distance** | ~2,400 m | ±24 m |
| **Landing Distance** | ~1,800 m | ±18 m |

### Climb Performance

| Parameter | Value |
|-----------|-------|
| Initial Climb Rate | 3,000-4,000 fpm |
| Time to FL350 | ~25 min (est.) |
| Normal Descent Rate | 4,500 fpm max |
| Emergency Descent | 10,000 fpm max |

---

## V-Speeds (Estimated - verify with manual)

| Speed | KIAS | Notes |
|-------|------|-------|
| V1 | ~135 | Decision speed |
| VR | ~145 | Rotation |
| V2 | ~155 | Takeoff safety |
| VS (clean) | ~150 | Stall, no flaps |
| VS (landing) | ~112 | Stall, full flaps |
| VFE | ~210 | Flaps extended |
| VLO | ~250 | Gear operating |
| VLE | ~280 | Gear extended (airbrake use) |
| VMO | ~350 | Max operating |
| MMO | 0.88 | Max Mach |

---

## Fuel System

| Tank | Capacity (Imp gal) | Capacity (L) |
|------|-------------------|--------------|
| Left Wing | ~1,800 | ~8,182 |
| Right Wing | ~1,800 | ~8,182 |
| Center | ~1,500 | ~6,818 |
| Fin Tank | 350 | 1,591 |
| **Total** | ~5,450 | ~24,773 |

---

## Control Surfaces

### Primary

| Surface | Type | Actuation |
|---------|------|-----------|
| Ailerons | Conventional | Hydraulic (HYD 1 & 2) |
| Elevators | T-tail mounted | Hydraulic (HYD 1 & 3) |
| Rudder | Single | Hydraulic (HYD 2 & 3) |

### Secondary

| Surface | Type | Notes |
|---------|------|-------|
| Leading Edge Slats | Full-span | Replace 1C droops |
| Trailing Edge Flaps | Double-slotted | 4 sections |
| Spoilers/Airbrakes | 4 panels per wing | Ground spoilers + flight |

---

## Landing Gear

| Parameter | Value |
|-----------|-------|
| Configuration | Tricycle, retractable |
| Main Gear | 4-wheel bogies |
| Nose Gear | Twin wheel |
| Track | ~7.4 m (24.3 ft) |
| Wheelbase | ~14 m (46 ft) |
| Special | Rotating axle during retraction |

---

## X-Plane Specific Configuration

### Blade Element Theory Parameters

```
Wing Sections: 10 per side minimum
Airfoil: NACA 23012 (root) → NACA 23009 (tip)
Sweep per section: 35° constant
Twist: 2° root to 0° tip (washout)
```

### Engine Configuration

```
Engine Type: Jet (turbofan)
Thrust: 53200 N per engine
TSFC: 0.018 kg/(N·s) [0.63 lb/(lbf·h)]
Bypass: 0.64
High Mach performance: Enable transonic drag
```

### Autopilot/Autoland

```
Autopilot Type: Custom (Smiths SEP5 simulation)
Autoland Capability: Cat IIIB
ILS Coupling: Triple redundant
```
