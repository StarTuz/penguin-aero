# Hawker Siddeley Trident for X-Plane 12

A study-level simulation of the Hawker Siddeley Trident, the world's first trijet airliner with Cat III autoland capability.

## Project Status

| Phase | Status | Description |
|-------|--------|-------------|
| 1. Research | ✅ Complete | Specifications, manuals, systems architecture |
| 2. Flight Model | ✅ Complete | Airfoils, Plane Maker config, engine specs |
| 3. Systems | ✅ Complete | Triplex HYD/ELEC, fuel, autoland, Doppler |
| 4. 3D/Cockpit | ⏳ Pending | External model, instruments |
| 5. Validation | ⏳ Pending | Performance tuning to 1% accuracy |

## Variants

| Variant | Status | Key Differences |
|---------|--------|-----------------|
| **Trident 2E** | 🔄 Base Model | Spey 512, 98ft span, fin tank |
| Trident 1E | ⏳ Planned | Spey 511, 95ft span |
| Trident 1C | ⏳ Planned | Spey 505, leading-edge droops |
| Trident 3B | ⏳ Planned | Stretched +16ft, RB.162 booster |
| Super 3B | ⏳ Planned | Extended range (CAAC) |

## Features Implemented

### Flight Model

- NACA 23012 airfoil with Cl/Cd data
- 35° swept wing configuration
- Spey 512 engine specifications (53.2 kN each)

### Systems (Lua)

- **Triplex Hydraulic** - 3× 3000 PSI engine-driven systems
- **Triplex Electrical** - 3× AC generators + battery backup
- **Fuel System** - 4-tank with fin gravity transfer & crossfeed
- **Smiths SEP5 Autoland** - Cat III with 2:1 voting
- **Doppler Navigation** - Period-accurate groundspeed/drift

### Autoland Capability

- Triple ILS receivers with voting
- Dual radio altimeters
- 5 phases: Armed → Approach → Flare → Touchdown → Rollout
- Cat IIIB certified when all triplex systems operational

## Directory Structure

```
HS_Trident/
├── README.md
├── aircraft/
│   └── Trident_2E/
│       ├── config.md           # Dimensions, weights, V-speeds
│       └── planemaker_guide.md # Step-by-step ACF creation
├── airfoils/
│   ├── README.md               # Cl/Cd data, AFL setup
│   └── naca23012.dat           # UIUC coordinates
├── plugins/systems/
│   ├── main.lua                # Init & datarefs
│   ├── hydraulic_system.lua    # Triplex HYD
│   ├── electrical_system.lua   # Triplex ELEC
│   ├── fuel_system.lua         # 4-tank fuel
│   ├── autoland_sep5.lua       # Cat III autoland
│   └── doppler_nav.lua         # Doppler nav
├── research/
│   ├── trident_specifications.md
│   ├── systems_architecture.md
│   ├── engine_specifications.md
│   ├── variant_differences.md
│   ├── manuals_catalog.md
│   └── resource_acquisition.md
└── Trident/                    # Acquired PDF manuals (~460MB)
```

## Getting Started

### 1. Create ACF File

Follow `aircraft/Trident_2E/planemaker_guide.md` to create the base aircraft in X-Plane Plane Maker.

### 2. Install Systems Plugin

Copy `plugins/systems/` to your aircraft folder and configure for SASL or FlyWithLua.

### 3. Test Flight

- Start with engines running
- Verify hydraulic pressure (3× 3000 PSI)
- Test autoland on ILS approach

## Technical Documentation

| Document | Purpose |
|----------|---------|
| [config.md](aircraft/Trident_2E/config.md) | All aircraft dimensions, weights, performance |
| [systems_architecture.md](research/systems_architecture.md) | Triplex diagrams, autoland logic |
| [engine_specifications.md](research/engine_specifications.md) | Spey 505/511/512 + RB.162 specs |
| [planemaker_guide.md](aircraft/Trident_2E/planemaker_guide.md) | Step-by-step Plane Maker setup |

## Performance Targets (1% Accuracy)

| Parameter | Target | Source |
|-----------|--------|--------|
| Cruise Mach | 0.88 ±0.009 | Published |
| MTOW | 143,500 lb ±1,435 | Published |
| Stall Speed | 112 kts ±1 | Estimated |
| Takeoff Distance | 8,900 ft ±89 | Published |

## Acquired Resources

### Manuals

- Trident I OPS Manual Vol 1 (351 pages)
- DH121-1E Crew's Notes (3 volumes, ~1,450 pages)
- 2E/3B Marketing Brochures

### Sounds

- Benoit Plamondon Spey 511 packs (FlightSim.com) - needs conversion

## Next Steps

1. Create ACF in Plane Maker
2. Test basic flight stability
3. Tune BET for Mach 0.88 cruise
4. Create 3D external model
5. Build period-accurate cockpit
6. Validate against published data

## License

TBD

## Credits

- Research: BEA Operations Manual, DM Flight Sim community
- Sound: Benoit Plamondon (planned)
- Development: HS_Trident Project

---
*Project started: January 2026*
