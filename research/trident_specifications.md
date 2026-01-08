# Hawker Siddeley Trident - Technical Research Document

> **Project Goal**: Create a study-level Hawker Siddeley Trident for X-Plane 12, covering all variants from the first production example (1C) to the 3B, achieving within 1% accuracy of published performance data.

---

## 1. Aircraft Overview

| Attribute | Value |
|-----------|-------|
| **Manufacturer** | de Havilland → Hawker Siddeley |
| **First Flight** | January 9, 1962 (G-ARPA prototype) |
| **Service Entry** | March 11, 1964 (BEA) |
| **Total Production** | 117 aircraft |
| **Production End** | 1978 |
| **Final Retirement** | 1995 (CAAC, China) |
| **Notable Firsts** | World's first trijet, first automatic blind landing (1966) |

### 1.1 Variant Summary

| Variant | Units Built | Engines | Key Features |
|---------|-------------|---------|--------------|
| **Trident 1C** | 24 | 3× Spey 505 | Initial production, leading-edge droops |
| **Trident 1E** | 15 | 3× Spey 511 | Export version, leading-edge slats, extended range |
| **Trident 2E** | 50 | 3× Spey 512 | Longer range, Küchemann wingtips |
| **Trident 3B** | 26 | 3× Spey 512 + RB.162 | Stretched fuselage, booster engine |
| **Super 3B** | 2 | 3× Spey 512 + RB.162 | Extended range for CAAC |

---

## 2. Variant Specifications

### 2.1 Trident 1E Specifications

| Parameter | Value |
|-----------|-------|
| **Engines** | 3× Rolls-Royce Spey 511 |
| **Thrust (each)** | 11,400 lbf (50.7 kN) |
| **Wingspan** | 95 ft (28.96 m) |
| **Length** | 114 ft 9 in (34.98 m) |
| **MTOW** | 128,000 lb (58,000 kg) |
| **Passenger Capacity** | 103-139 pax |
| **Range** | 1,910 nm (3,540 km) |
| **Key Features** | Leading-edge slats, increased fuel |

### 2.2 Trident 2E Specifications

| Parameter | Value |
|-----------|-------|
| **Engines** | 3× Rolls-Royce Spey 512 |
| **Thrust (each)** | 11,960 lbf (53.2 kN) |
| **Wingspan** | 98 ft (29.9 m) |
| **Length** | 114 ft 9 in (34.98 m) |
| **MTOW** | 143,500 lb (64,636 kg) |
| **Cruise Speed** | Mach 0.88 / 937 km/h (582 mph) |
| **Range** | 2,200-2,550 nm (4,075-4,720 km) |
| **Passenger Capacity** | 97-149 pax |
| **Fuel Tank** | +350 gal in vertical stabilizer |

### 2.3 Trident 3B Specifications

| Parameter | Value |
|-----------|-------|
| **Main Engines** | 3× Rolls-Royce Spey 512 @ 11,960 lbf each |
| **Booster Engine** | 1× Rolls-Royce RB.162 @ 5,250 lbf |
| **Wingspan** | 98 ft (29.87 m) |
| **Length** | 131 ft 2 in (39.98 m) |
| **Fuselage Stretch** | +16 ft 5 in (5 m) |
| **MTOW** | 150,000 lb (68,040-70,300 kg) |
| **Cruise Speed** | Mach 0.88 / 936-967 km/h |
| **Range** | 1,300 nm (2,408 km) |
| **Passenger Capacity** | 136-180 pax |
| **Fuel Capacity** | 5,620 Imperial gallons (25,597 L) |

### 2.4 Super 3B Specifications

| Parameter | Value |
|-----------|-------|
| **Based On** | Trident 3B |
| **Range** | 1,825 nm (3,380 km) at max payload |
| **Modifications** | Additional fuel capacity |
| **Operator** | CAAC (China) |

---

## 3. Powerplant Details

### 3.1 Rolls-Royce Spey Family

| Variant | Engine | Thrust | Aircraft |
|---------|--------|--------|----------|
| Spey 505 | Mk 505 | ~10,400 lbf | Trident 1C |
| Spey 511 | RB.163-1 Mk 511 | 11,400 lbf (50.7 kN) | Trident 1E |
| Spey 512 | RB.163-25 Mk 512 | 11,960 lbf (53.2 kN) | Trident 2E, 3B |

**Engine Characteristics:**

- Type: Low-bypass turbofan
- Specific Fuel Consumption: ~0.63 lb/(lbf·h) at military thrust
- Configuration: Rear-mounted (2 in fuselage pods, 1 in tailcone)

### 3.2 RB.162 Booster Engine (Trident 3B Only)

| Parameter | Value |
|-----------|-------|
| **Thrust** | 5,250 lbf (23.4 kN) |
| **Location** | Above center engine exhaust |
| **Purpose** | Takeoff boost (+15% thrust) |
| **Usage** | "Hot and high" operations |
| **Feed** | Dedicated intake |

---

## 4. Aerodynamics

### 4.1 Wing Design

| Parameter | Value |
|-----------|-------|
| **Configuration** | Low-mounted swept wing |
| **Quarter-Chord Sweep** | 35° |
| **Airfoil Family** | NACA 230-series & 66-series |
| **Critical Mach** | 0.93 |
| **Design Cruise Mach** | 0.88 |

**Wing Evolution by Variant:**

- **1C**: Krueger flaps (inboard), leading-edge droops, double-slotted trailing-edge flaps
- **1E**: Leading-edge slats replace droops, +5 ft 2 in wingspan (+6.5% wing area)
- **2E**: Küchemann wingtips, 98 ft wingspan
- **3B**: Same wing as 2E

### 4.2 Performance Characteristics

| Parameter | Value |
|-----------|-------|
| **Cruise Speed** | 610+ mph (980 km/h) / Mach 0.88 |
| **Stall Speed** | ~129 mph (112 kts) |
| **Climb Rate (1E, winter)** | 3,000-4,000 fpm |
| **Normal Descent Rate** | Up to 4,500 fpm |
| **Emergency Descent Rate** | Up to 10,000 fpm |
| **Takeoff Distance (to 35 ft)** | ~8,900 ft |

**Known Handling Characteristics:**

- Nicknamed "Ground Gripper" due to long takeoff runs
- Low thrust-to-weight ratio
- Limited lift at low speeds (trade-off for high-speed efficiency)
- Unique: 1C could use reverse thrust BEFORE touchdown (wet runway technique)
- Gear can extend below 280 KIAS as airbrake

---

## 5. Aircraft Systems

### 5.1 Triplex Safety System

The Trident pioneered a triple-redundant architecture:

| System | Configuration |
|--------|---------------|
| **Hydraulic** | 3 independent systems, each driven by one engine |
| **Electrical** | 3 independent systems |
| **Autopilot** | 3 autopilots (2:1 voting for autoland) |

### 5.2 Fuel System

| Variant | Configuration |
|---------|---------------|
| **1C** | Standard wing/center tanks |
| **1E** | Enlarged center fuselage tank |
| **2E** | +350 gal tank in vertical stabilizer |
| **3B** | 5,620 Imperial gallons total |
| **Super 3B** | Additional extended-range tanks |

### 5.3 Autoland System (Smiths SEP5)

| Milestone | Date |
|-----------|------|
| First automatic landing (revenue service) | June 10, 1965 |
| First "blind" landing (revenue service) | November 4, 1966 |
| Category II certification | February 7, 1968 |
| Category IIIA certification | May 1972 |
| Category IIIB certification | 1975 |

**System Features:**

- Developed by Hawker Siddeley + Smiths Aircraft Instruments
- Smith SEP5 autopilot (duplex/triplex configurations)
- Capable of: approach, flare, touchdown, roll-out
- 2:1 voting system (if 2 of 3 computers agree, proceed)
- World's first civil Cat III autoland certification

### 5.4 Unique Features

| Feature | Details |
|---------|---------|
| **Doppler Navigation** | Paper scrolling map display |
| **In-Flight Reverse Thrust** | 1C: Could engage before touchdown |
| **Flight Data Recorder** | 64-variable quick-access digital recorder |
| **APU Location** | Initially belly, later moved to base of rudder |
| **Control Column** | "Bicycle handlebar" type |
| **Landing Gear** | Two tires per hub, rotating axle on retraction |

---

## 6. X-Plane 12 Development Requirements

### 6.1 Blade Element Theory (BET)

X-Plane 12 uses BET for flight modeling:

- Dissects aircraft into small geometric elements
- Calculates aerodynamic forces on each element multiple times per second
- Considers: velocities, downwash, propwash, induced AoA
- Flight behavior derived from geometry, not pre-programmed stability derivatives

### 6.2 Development Tools

| Tool | Purpose |
|------|---------|
| **Plane Maker** | ACF file creation, geometry, systems |
| **Airfoil Maker** | Custom airfoil coefficient curves |
| **X-Plane SDK** | Plugin development (SASL, XLUA) |
| **Blender** | 3D modeling (export to X-Plane format) |

### 6.3 Folder Structure

```
X-Plane 12/Aircraft/HS_Trident/
├── [Trident_1C]/
│   ├── Trident_1C.acf
│   ├── objects/
│   ├── cockpit/
│   └── liveries/
├── [Trident_1E]/
├── [Trident_2E]/
├── [Trident_3B]/
└── [Trident_Super3B]/
```

### 6.4 Study-Level Requirements

For study-level fidelity, implement:

- Complete electrical system (triplex)
- Complete hydraulic system (triplex)
- Fuel system with cross-feed & variant-specific tanks
- Autoland system with Cat III capability
- Accurate V-speeds and performance envelopes
- Period-accurate cockpit instruments
- Realistic startup/shutdown procedures

---

## 7. Reference Sources

### 7.1 Technical Manuals (Available)

- HAWKER SIDDELEY TRIDENT I - OPS MANUAL VOL I - TECHNICAL
- De Havilland / Hawker Siddeley HS-121 Trident Aircraft Operations Manual - Volume 1 - BEA

### 7.2 Primary Research Sources

- Wikipedia: Hawker Siddeley Trident
- Airport Spotting: Comprehensive variant breakdowns
- Concordespeakers.com: Pilot accounts and operational details
- Shockcone.co.uk: UK aviation history
- Simple Flying: Historical articles
- Cranfield University: Wind tunnel studies

---

## 8. Key Validation Targets (Within 1% Accuracy)

| Parameter | Target Source |
|-----------|---------------|
| Cruise speed (Mach) | Published: 0.88 |
| MTOW | Published per variant |
| Takeoff distance | ~8,900 ft (to 35 ft) |
| Stall speed | ~129 mph / 112 kts |
| Climb rate | 3,000-4,000 fpm (1E, winter) |
| Range | Per variant specifications |
| Fuel consumption | ~0.63 lb/(lbf·h) SFC baseline |
