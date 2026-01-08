# Plane Maker Technical Reference

Extracted from official X-Plane Plane Maker documentation for tool development.

## Key Findings for Trident Development

### Engine Types

- **jet 1 spool**: N1/N2 ratio is simple power curve (backwards compatibility)
- **jet 2 spool**: N2 is power turbine, N1 spins from N2 torque (bypass fan) - **Recommended for Spey**
  - N2 can surge while N1 responds slowly
  - N1 can windmill even if N2 is shut down

### Engine Configuration

- Set number of engines in Locations tab
- Position: `long arm`, `lat arm`, `vert arm` (feet)
- `vert cant` / `side cant` for thrust vectoring (degrees)
- `thrust vectors` checkbox for VTOLs
- Max throttle settings (one engine failed, all running, reverse)
- **FADEC options**: over-boost prevention, ITT/EGT over-temp
- **Reverse thrust**: Check "reverse available" box

### Throttle Settings

- `max temperature`: 15°C if not flat-rated
- `max throttle with one engine failed`: Emergency power
- `high idle` / `low idle` engine ratios
- `throttle drives N2` or `throttle drives EPR` options

### Fuel System

- Tanks tab in Weight & Balance dialog
- Up to 9 fuel tanks
- **Tank ratios must sum to 1.0**
- `fuel pump pressure`: Higher PSI = empties first
- Tank position affects inertial properties

### Hydraulic System

- Up to 4 hydraulic pumps:
  - Up to 3 electric-powered
  - 1 RAM air turbine powered
  - Up to 2 engine-driven
- Hydraulic systems in General 2 tab

### Electrical System

- Number of buses (up to 6)
- Batteries, generators per bus
- `buses always cross-tied` option
- Base load per bus (amps)
- Inverters for DC→AC conversion
- APU generator option

### Wing Configuration

- Wings = wing sections (can have multiple)
- **Semi-length**: Root to tip along 25% chord line
- Root chord, tip chord, sweep, dihedral
- `snap to` dropdown to align sections
- Control surfaces added in Element Specs box

### Landing Gear

- Up to 10 gear units
- Types: single, dual lateral, dual long, trucks
- Extended/retracted angles
- Tire radius (not diameter!), tire semi-width
- Strut (leg) length
- `retracts` checkbox for retractable gear

### Test Flight Checklist

1. Control surface movements (full deflection all axes)
2. Straight-and-level trim requirements
3. CG feel verification
4. Lift/drag vectors (press `/` key)

### Important Warnings

- **Don't use artificial tuning** - Match real-world parameters
- Future X-Plane updates will break artificially tuned aircraft
- ACF format changes with each X-Plane version

---

## ACF Property Mappings

From reverse engineering and documentation:

### Engine Properties

```
_engn/[n]/_type          # JET_1SPOOL, JET_2SPOOL, etc.
_engn/[n]/_part_x        # Lateral arm (ft)
_engn/[n]/_part_y        # Vertical arm (ft)
_engn/[n]/_part_z        # Longitudinal arm (ft)
_engn/[n]/_throtmax_FWD  # Max thrust (lbs)
_engn/_num_engn          # Total engines
```

### Wing Properties

```
_wing/[n]/_semilen_SEG   # Semi-length (ft)
_wing/[n]/_Croot         # Root chord (ft)
_wing/[n]/_Ctip          # Tip chord (ft)
_wing/[n]/_sweep_design  # Sweep angle (deg)
_wing/[n]/_dihed_design  # Dihedral angle (deg)
_wing/[n]/_afl_file_1    # Root airfoil
_wing/[n]/_afl_file_2    # Mid airfoil
_wing/[n]/_afl_file_3    # Tip airfoil
```

### Weight/CG Properties

```
acf/_m_empty            # Empty weight (lbs)
acf/_m_fuel_tot         # Max fuel (lbs)
acf/_m_max              # MTOW (lbs)
acf/_cgZ_fwd            # Forward CG limit (ft)
acf/_cgZ_aft            # Aft CG limit (ft)
```

### Fuel Tank Properties

```
_fuel/[n]/_tank_rat     # Tank ratio (sum = 1.0)
_fuel/[n]/_fuel_psi     # Pump pressure
```

---

## Tool Improvement Opportunities

1. **ACF Patcher**: Add fuel tank ratios calculation
2. **Validation tool**: Check tank ratios sum to 1.0
3. **Jet 2 spool**: Update YAML to support engine spool type selection
4. **Landing gear generator**: Add gear configuration to YAML
5. **Control surfaces**: Add aileron/elevator/flap spans to patcher
