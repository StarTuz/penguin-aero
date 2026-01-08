# Trident 2E Systems Architecture

## System Overview

The Trident 2E features a pioneering triplex safety architecture designed for automatic landing capability.

```
┌─────────────────────────────────────────────────────────────────┐
│                    TRIPLEX SAFETY SYSTEM                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────┐   ┌─────────────┐   ┌─────────────┐          │
│  │  ENGINE 1   │   │  ENGINE 2   │   │  ENGINE 3   │          │
│  │  Spey 512   │   │  Spey 512   │   │  Spey 512   │          │
│  └──────┬──────┘   └──────┬──────┘   └──────┬──────┘          │
│         │                 │                 │                  │
│    ┌────▼────┐       ┌────▼────┐       ┌────▼────┐            │
│    │ HYD 1   │       │ HYD 2   │       │ HYD 3   │            │
│    └────┬────┘       └────┬────┘       └────┬────┘            │
│         │                 │                 │                  │
│    ┌────▼────┐       ┌────▼────┐       ┌────▼────┐            │
│    │ ELEC 1  │       │ ELEC 2  │       │ ELEC 3  │            │
│    └────┬────┘       └────┬────┘       └────┬────┘            │
│         │                 │                 │                  │
│    ┌────▼────┐       ┌────▼────┐       ┌────▼────┐            │
│    │ A/P 1   │       │ A/P 2   │       │ A/P 3   │            │
│    └────┬────┘       └────┬────┘       └────┬────┘            │
│         │                 │                 │                  │
│         └─────────────────┼─────────────────┘                  │
│                           │                                    │
│                    ┌──────▼──────┐                             │
│                    │  2:1 VOTING │                             │
│                    │   SYSTEM    │                             │
│                    └──────┬──────┘                             │
│                           │                                    │
│                    ┌──────▼──────┐                             │
│                    │  AUTOLAND   │                             │
│                    │  (SEP5)     │                             │
│                    └─────────────┘                             │
└─────────────────────────────────────────────────────────────────┘
```

---

## 1. Hydraulic System

### Configuration

- **System Count**: 3 independent systems
- **Power Source**: Each driven by respective engine
- **Pressure**: 3000 PSI (typical for era)

### Services per System

| Component | HYD 1 | HYD 2 | HYD 3 |
|-----------|-------|-------|-------|
| Ailerons | ✓ | ✓ | - |
| Elevators | ✓ | - | ✓ |
| Rudder | - | ✓ | ✓ |
| Spoilers | ✓ | ✓ | ✓ |
| Flaps | ✓ | ✓ | - |
| Slats | ✓ | - | ✓ |
| Gear | ✓ | ✓ | - |
| Brakes | ✓ | ✓ | ✓ |
| Nose Wheel Steering | ✓ | - | - |

### Failure Modes

- Single system loss: Full control retained
- Dual system loss: Degraded but flyable
- Triple loss: Manual reversion (limited)

---

## 2. Electrical System

### Configuration

- **Generators**: 3 × engine-driven AC generators
- **Voltage**: 200V 400Hz AC (typical)
- **DC System**: Via transformer-rectifiers

### Bus Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      AC BUSES                               │
├──────────────┬──────────────┬──────────────┬───────────────┤
│   AC BUS 1   │   AC BUS 2   │   AC BUS 3   │  ESSENTIAL    │
│   (Gen 1)    │   (Gen 2)    │   (Gen 3)    │    BUS        │
└──────┬───────┴──────┬───────┴──────┬───────┴───────────────┘
       │              │              │
       ▼              ▼              ▼
┌──────────────┬──────────────┬──────────────┐
│   DC BUS 1   │   DC BUS 2   │   DC BUS 3   │
│    (TRU 1)   │    (TRU 2)   │    (TRU 3)   │
└──────────────┴──────────────┴──────────────┘
```

### Critical Loads

- Autopilot channels: Separate buses for redundancy
- Flight instruments: Essential bus with battery backup
- Autoland computers: Triple-fed

---

## 3. Fuel System

### Trident 2E Configuration

| Tank | Location | Capacity (approx) |
|------|----------|-------------------|
| Left Wing | Wing structure | ~2,000 Imp gal |
| Right Wing | Wing structure | ~2,000 Imp gal |
| Center | Fuselage | Variable |
| Fin Tank | Vertical stabilizer | 350 Imp gal |

**Total Capacity**: ~5,000+ Imperial gallons

### Fuel Flow

```
       ┌─────────────┐
       │  FIN TANK   │ (350 gal, 2E onwards)
       │  (gravity)  │
       └──────┬──────┘
              │
    ┌─────────▼─────────┐
    │   CENTER TANK     │
    └─────────┬─────────┘
              │
    ┌─────────┼─────────┐
    │         │         │
┌───▼───┐ ┌───▼───┐ ┌───▼───┐
│ ENG 1 │ │ ENG 2 │ │ ENG 3 │
└───────┘ └───────┘ └───────┘
    ▲         ▲         ▲
    │         │         │
┌───┴───┐     │     ┌───┴───┐
│ L WING│     │     │R WING │
└───────┘     │     └───────┘
              │
         (crossfeed)
```

### Fuel Sequence (Normal)

1. Fin tank → Center tank (gravity transfer)
2. Wing tanks feed respective engines
3. Center tank feeds all engines via crossfeed
4. Crossfeed available for imbalance correction

---

## 4. Autoland System (Smiths SEP5)

### System Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                    AUTOLAND SYSTEM                              │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│   ILS RECEIVERS                    RADIO ALTIMETERS            │
│   ┌─────┐ ┌─────┐ ┌─────┐        ┌─────┐ ┌─────┐              │
│   │LOC 1│ │LOC 2│ │LOC 3│        │RA 1 │ │RA 2 │              │
│   │G/S 1│ │G/S 2│ │G/S 3│        └──┬──┘ └──┬──┘              │
│   └──┬──┘ └──┬──┘ └──┬──┘           │       │                 │
│      │       │       │              │       │                 │
│      └───────┼───────┘              └───┬───┘                 │
│              │                          │                     │
│         ┌────▼────┐                ┌────▼────┐                │
│         │  VOTE   │                │  VOTE   │                │
│         │  (2:1)  │                │  (2:1)  │                │
│         └────┬────┘                └────┬────┘                │
│              │                          │                     │
│         ┌────▼──────────────────────────▼────┐                │
│         │         FLIGHT DIRECTOR            │                │
│         │      (Approach/Flare/Rollout)      │                │
│         └────────────────┬───────────────────┘                │
│                          │                                    │
│         ┌────────────────▼───────────────────┐                │
│         │         AUTOPILOT SERVOS           │                │
│         │    (Pitch / Roll / Yaw / Thrust)   │                │
│         └────────────────────────────────────┘                │
└────────────────────────────────────────────────────────────────┘
```

### Autoland Phases

| Phase | Altitude | Function |
|-------|----------|----------|
| **Approach** | >200 ft RA | Track LOC/G/S |
| **Flare** | 50-0 ft RA | Pitch up, retard thrust |
| **Touchdown** | 0 ft | Idle thrust, spoilers |
| **Rollout** | Ground | Track centerline, brake |

### Decision Logic

```
IF (2 of 3 ILS channels agree) AND (2 of 2 RA agree):
    CONTINUE autoland
ELSE:
    ALERT crew → GO-AROUND required
```

### Category Certification

| Category | Decision Height | RVR | Trident Certified |
|----------|-----------------|-----|-------------------|
| Cat I | 200 ft | 550m | ✓ |
| Cat II | 100 ft | 350m | ✓ (1968) |
| Cat IIIA | 50 ft | 200m | ✓ (1972) |
| Cat IIIB | <50 ft | 75m | ✓ (1975) |

---

## 5. Implementation Notes (X-Plane)

### Datarefs Required (Custom)

```
hs_trident/hyd/sys1_pressure
hs_trident/hyd/sys2_pressure
hs_trident/hyd/sys3_pressure
hs_trident/elec/ac_bus1_volts
hs_trident/elec/ac_bus2_volts
hs_trident/elec/ac_bus3_volts
hs_trident/fuel/tank_fin
hs_trident/fuel/tank_center
hs_trident/autoland/engaged
hs_trident/autoland/phase  (0=off, 1=approach, 2=flare, 3=rollout)
hs_trident/autoland/vote_status
```

### Failure Simulation

Implement via X-Plane failure system + custom logic:

- Engine failures cascade to respective HYD/ELEC
- HYD failures affect specific control surfaces
- Autoland requires 2-of-3 systems for Cat III
