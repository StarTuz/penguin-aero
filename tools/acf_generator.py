#!/usr/bin/env python3
"""
X-Plane ACF Generator/Modifier

Takes a YAML configuration file and either:
1. Modifies an existing .acf template
2. Generates key parameters for manual entry in Plane Maker

Usage:
    python acf_generator.py config.yaml --template base.acf --output trident.acf
    python acf_generator.py config.yaml --print-only
"""

import argparse
import yaml
import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
import math


# ============================================================================
# CONFIGURATION SCHEMA
# ============================================================================

@dataclass
class EngineConfig:
    """Engine configuration."""
    type: str = "JET"  # JET, TURBO_PROP, RECIP, etc.
    thrust_n: float = 0.0
    power_kw: float = 0.0
    tsfc: float = 0.0
    bypass_ratio: float = 0.0
    position: List[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])  # x, y, z in meters
    
@dataclass
class WingConfig:
    """Wing configuration."""
    semi_span_m: float = 0.0
    root_chord_m: float = 0.0
    tip_chord_m: float = 0.0
    sweep_deg: float = 0.0
    dihedral_deg: float = 0.0
    incidence_root_deg: float = 0.0
    incidence_tip_deg: float = 0.0
    position: List[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])
    airfoil_root: str = ""
    airfoil_mid: str = ""
    airfoil_tip: str = ""

@dataclass 
class FuelTank:
    """Fuel tank configuration."""
    name: str = ""
    capacity_liters: float = 0.0
    position: List[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])

@dataclass
class AircraftConfig:
    """Complete aircraft configuration."""
    # Identity
    name: str = ""
    manufacturer: str = ""
    studio: str = ""
    icao: str = ""
    description: str = ""
    
    # Dimensions
    fuselage_length_m: float = 0.0
    fuselage_diameter_m: float = 0.0
    
    # Weights (kg)
    empty_weight_kg: float = 0.0
    max_fuel_kg: float = 0.0
    mtow_kg: float = 0.0
    
    # CG limits (meters from datum)
    cg_fwd_m: float = 0.0
    cg_aft_m: float = 0.0
    cg_empty_m: float = 0.0
    
    # Speeds
    vso_kts: float = 0.0
    vs_kts: float = 0.0
    vfe_kts: float = 0.0
    vno_kts: float = 0.0
    vne_kts: float = 0.0
    mmo: float = 0.0
    
    # Components
    wings: List[WingConfig] = field(default_factory=list)
    engines: List[EngineConfig] = field(default_factory=list)
    fuel_tanks: List[FuelTank] = field(default_factory=list)
    
    # Viewpoint
    pilot_xyz: List[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])


# ============================================================================
# YAML LOADER
# ============================================================================

def load_config(yaml_path: str) -> AircraftConfig:
    """Load aircraft configuration from YAML file."""
    with open(yaml_path) as f:
        data = yaml.safe_load(f)
    
    config = AircraftConfig()
    
    # Identity
    config.name = data.get('name', '')
    config.manufacturer = data.get('manufacturer', '')
    config.studio = data.get('studio', '')
    config.icao = data.get('icao', '')
    config.description = data.get('description', '')
    
    # Dimensions
    dims = data.get('dimensions', {})
    config.fuselage_length_m = dims.get('length_m', 0)
    config.fuselage_diameter_m = dims.get('diameter_m', 0)
    
    # Weights
    weights = data.get('weights', {})
    config.empty_weight_kg = weights.get('empty_kg', 0)
    config.max_fuel_kg = weights.get('max_fuel_kg', 0)
    config.mtow_kg = weights.get('mtow_kg', 0)
    
    # CG
    cg = data.get('cg', {})
    config.cg_fwd_m = cg.get('fwd_m', 0)
    config.cg_aft_m = cg.get('aft_m', 0)
    config.cg_empty_m = cg.get('empty_m', 0)
    
    # Speeds
    speeds = data.get('speeds', {})
    config.vso_kts = speeds.get('vso_kts', 0)
    config.vs_kts = speeds.get('vs_kts', 0)
    config.vfe_kts = speeds.get('vfe_kts', 0)
    config.vno_kts = speeds.get('vno_kts', 0)
    config.vne_kts = speeds.get('vne_kts', 0)
    config.mmo = speeds.get('mmo', 0)
    
    # Viewpoint
    vp = data.get('viewpoint', {})
    config.pilot_xyz = [vp.get('x_m', 0), vp.get('y_m', 0), vp.get('z_m', 0)]
    
    # Wings
    for w in data.get('wings', []):
        wing = WingConfig(
            semi_span_m=w.get('semi_span_m', 0),
            root_chord_m=w.get('root_chord_m', 0),
            tip_chord_m=w.get('tip_chord_m', 0),
            sweep_deg=w.get('sweep_deg', 0),
            dihedral_deg=w.get('dihedral_deg', 0),
            incidence_root_deg=w.get('incidence_root_deg', 0),
            incidence_tip_deg=w.get('incidence_tip_deg', 0),
            position=w.get('position', [0, 0, 0]),
            airfoil_root=w.get('airfoil_root', ''),
            airfoil_mid=w.get('airfoil_mid', ''),
            airfoil_tip=w.get('airfoil_tip', ''),
        )
        config.wings.append(wing)
    
    # Engines
    for e in data.get('engines', []):
        engine = EngineConfig(
            type=e.get('type', 'JET'),
            thrust_n=e.get('thrust_n', 0),
            power_kw=e.get('power_kw', 0),
            tsfc=e.get('tsfc', 0),
            bypass_ratio=e.get('bypass_ratio', 0),
            position=e.get('position', [0, 0, 0]),
        )
        config.engines.append(engine)
    
    # Fuel tanks
    for t in data.get('fuel_tanks', []):
        tank = FuelTank(
            name=t.get('name', ''),
            capacity_liters=t.get('capacity_liters', 0),
            position=t.get('position', [0, 0, 0]),
        )
        config.fuel_tanks.append(tank)
    
    return config


# ============================================================================
# ACF PROPERTY MAPPING
# ============================================================================

def meters_to_feet(m: float) -> float:
    return m * 3.28084

def kg_to_lbs(kg: float) -> float:
    return kg * 2.20462

def newtons_to_lbs(n: float) -> float:
    return n * 0.224809


def generate_acf_properties(config: AircraftConfig) -> Dict[str, str]:
    """
    Generate X-Plane ACF property name-value pairs from config.
    
    Returns dict of {property_path: value}
    """
    props = {}
    
    # === Identity ===
    props['acf/_ICAO'] = config.icao
    props['acf/_name'] = config.name
    props['acf/_studio'] = config.studio
    props['acf/_author'] = config.manufacturer
    props['acf/_descrip'] = config.description
    
    # === Weights (X-Plane uses lbs internally) ===
    props['acf/_m_empty'] = f"{kg_to_lbs(config.empty_weight_kg):.6f}"
    props['acf/_m_fuel_tot'] = f"{kg_to_lbs(config.max_fuel_kg):.6f}"
    props['acf/_m_max'] = f"{kg_to_lbs(config.mtow_kg):.6f}"
    
    # === CG (feet) ===
    props['acf/_cgZ_fwd'] = f"{meters_to_feet(config.cg_fwd_m):.6f}"
    props['acf/_cgZ_aft'] = f"{meters_to_feet(config.cg_aft_m):.6f}"
    props['acf/_cgZ_empty'] = f"{meters_to_feet(config.cg_empty_m):.6f}"
    
    # === V-Speeds ===
    props['acf/_Vso'] = f"{config.vso_kts:.6f}"
    props['acf/_Vs'] = f"{config.vs_kts:.6f}"
    props['acf/_Vfe'] = f"{config.vfe_kts:.6f}"
    props['acf/_Vno'] = f"{config.vno_kts:.6f}"
    props['acf/_Vne'] = f"{config.vne_kts:.6f}"
    props['acf/_Mmo'] = f"{config.mmo:.6f}"
    
    # === Viewpoint (feet) ===
    props['acf/_view_x'] = f"{meters_to_feet(config.pilot_xyz[0]):.6f}"
    props['acf/_view_y'] = f"{meters_to_feet(config.pilot_xyz[1]):.6f}"
    props['acf/_view_z'] = f"{meters_to_feet(config.pilot_xyz[2]):.6f}"
    
    # === Wings ===
    for i, wing in enumerate(config.wings):
        prefix = f"_wing/{i}/"
        
        # Geometry (in feet for X-Plane)
        props[prefix + '_semi_len'] = f"{meters_to_feet(wing.semi_span_m):.6f}"
        props[prefix + '_Croot'] = f"{meters_to_feet(wing.root_chord_m):.6f}"
        props[prefix + '_Ctip'] = f"{meters_to_feet(wing.tip_chord_m):.6f}"
        props[prefix + '_sweep_design'] = f"{wing.sweep_deg:.6f}"
        props[prefix + '_dihed_design'] = f"{wing.dihedral_deg:.6f}"
        props[prefix + '_inc_root'] = f"{wing.incidence_root_deg:.6f}"
        props[prefix + '_inc_tip'] = f"{wing.incidence_tip_deg:.6f}"
        
        # Position (feet)
        props[prefix + '_part_x'] = f"{meters_to_feet(wing.position[0]):.6f}"
        props[prefix + '_part_y'] = f"{meters_to_feet(wing.position[1]):.6f}"
        props[prefix + '_part_z'] = f"{meters_to_feet(wing.position[2]):.6f}"
        
        # Airfoils
        if wing.airfoil_root:
            props[prefix + '_afl_file_1'] = wing.airfoil_root
        if wing.airfoil_mid:
            props[prefix + '_afl_file_2'] = wing.airfoil_mid
        if wing.airfoil_tip:
            props[prefix + '_afl_file_3'] = wing.airfoil_tip
    
    # === Engines ===
    for i, eng in enumerate(config.engines):
        prefix = f"_engn/{i}/"
        
        # Type mapping
        type_map = {
            'JET': 'JET',
            'TURBO_FAN': 'JET',
            'TURBO_PROP': 'TRB',
            'TURBO_SHAFT': 'TRB',
            'RECIP': 'RCP',
        }
        props[prefix + '_type'] = type_map.get(eng.type.upper(), 'JET')
        
        # Thrust/Power
        if eng.thrust_n > 0:
            props[prefix + '_thrust_max_limit'] = f"{newtons_to_lbs(eng.thrust_n):.6f}"
        if eng.power_kw > 0:
            props[prefix + '_power_max_limit'] = f"{eng.power_kw:.6f}"
        
        # Position (feet)
        props[prefix + '_part_x'] = f"{meters_to_feet(eng.position[0]):.6f}"
        props[prefix + '_part_y'] = f"{meters_to_feet(eng.position[1]):.6f}"
        props[prefix + '_part_z'] = f"{meters_to_feet(eng.position[2]):.6f}"
    
    props['_engn/count'] = str(len(config.engines))
    
    return props


# ============================================================================
# ACF FILE MODIFIER
# ============================================================================

def modify_acf(template_path: str, properties: Dict[str, str], output_path: str):
    """
    Modify an existing .acf file with new property values.
    
    Args:
        template_path: Path to template .acf file
        properties: Dict of property names to new values
        output_path: Path to write modified .acf
    """
    with open(template_path, 'r') as f:
        lines = f.readlines()
    
    modified_count = 0
    
    for i, line in enumerate(lines):
        if line.startswith('P '):
            # Parse property line: P path value
            parts = line.split(' ', 2)
            if len(parts) >= 2:
                prop_path = parts[1].strip()
                
                if prop_path in properties:
                    new_value = properties[prop_path]
                    lines[i] = f"P {prop_path} {new_value}\n"
                    modified_count += 1
    
    with open(output_path, 'w') as f:
        f.writelines(lines)
    
    print(f"Modified {modified_count} properties")
    print(f"Output: {output_path}")


# ============================================================================
# PLANE MAKER INSTRUCTIONS GENERATOR
# ============================================================================

def generate_planemaker_instructions(config: AircraftConfig) -> str:
    """
    Generate human-readable Plane Maker instructions from config.
    """
    lines = []
    lines.append(f"# Plane Maker Settings for {config.name}")
    lines.append("")
    
    # Author
    lines.append("## Standard → Author")
    lines.append(f"- Studio: {config.studio}")
    lines.append(f"- Manufacturer: {config.manufacturer}")
    lines.append(f"- Aircraft: {config.name}")
    lines.append(f"- ICAO: {config.icao}")
    lines.append("")
    
    # Viewpoint
    lines.append("## Standard → Viewpoint")
    lines.append(f"- long arm pilot's viewpoint: {meters_to_feet(config.pilot_xyz[2]):.1f} ft")
    lines.append(f"- lat arm pilot's viewpoint: {meters_to_feet(config.pilot_xyz[0]):.1f} ft")
    lines.append(f"- vert arm pilot's viewpoint: {meters_to_feet(config.pilot_xyz[1]):.1f} ft")
    lines.append("")
    lines.append("### V-Speeds")
    lines.append(f"- Vso: {config.vso_kts:.0f} kts")
    lines.append(f"- Vs: {config.vs_kts:.0f} kts")
    lines.append(f"- Vfe: {config.vfe_kts:.0f} kts")
    lines.append(f"- Vno: {config.vno_kts:.0f} kts")
    lines.append(f"- Vne: {config.vne_kts:.0f} kts")
    lines.append(f"- Mmo: {config.mmo:.2f}")
    lines.append("")
    
    # Weight & Balance
    lines.append("## Standard → Weight & Balance")
    lines.append(f"- empty weight: {kg_to_lbs(config.empty_weight_kg):.0f} lb")
    lines.append(f"- fuel load: {kg_to_lbs(config.max_fuel_kg):.0f} lb")
    lines.append(f"- maximum weight: {kg_to_lbs(config.mtow_kg):.0f} lb")
    lines.append("")
    lines.append("### CG Limits")
    lines.append(f"- long CG (forward): {meters_to_feet(config.cg_fwd_m):.1f} ft")
    lines.append(f"- long CG (aft): {meters_to_feet(config.cg_aft_m):.1f} ft")
    lines.append(f"- long CG (empty): {meters_to_feet(config.cg_empty_m):.1f} ft")
    lines.append("")
    
    # Wings
    lines.append("## Standard → Wings")
    for i, wing in enumerate(config.wings):
        wing_names = ["Main Wing", "Horizontal Stab", "Vertical Stab", "Wing 4"]
        lines.append(f"### {wing_names[i] if i < len(wing_names) else f'Wing {i+1}'}")
        lines.append(f"- semi-length: {meters_to_feet(wing.semi_span_m):.1f} ft")
        lines.append(f"- root chord: {meters_to_feet(wing.root_chord_m):.1f} ft")
        lines.append(f"- tip chord: {meters_to_feet(wing.tip_chord_m):.1f} ft")
        lines.append(f"- sweep: {wing.sweep_deg:.1f}°")
        lines.append(f"- dihedral: {wing.dihedral_deg:.1f}°")
        lines.append(f"- long arm: {meters_to_feet(wing.position[2]):.1f} ft")
        lines.append(f"- vert arm: {meters_to_feet(wing.position[1]):.1f} ft")
        if wing.airfoil_root:
            lines.append(f"- Airfoil root: {wing.airfoil_root}")
        if wing.airfoil_tip:
            lines.append(f"- Airfoil tip: {wing.airfoil_tip}")
        lines.append("")
    
    # Engines
    lines.append("## Engines")
    for i, eng in enumerate(config.engines):
        lines.append(f"### Engine {i+1}")
        lines.append(f"- Type: {eng.type}")
        if eng.thrust_n > 0:
            lines.append(f"- Thrust: {eng.thrust_n:.0f} N ({newtons_to_lbs(eng.thrust_n):.0f} lbf)")
        lines.append(f"- Position X: {meters_to_feet(eng.position[0]):.1f} ft")
        lines.append(f"- Position Y: {meters_to_feet(eng.position[1]):.1f} ft")
        lines.append(f"- Position Z: {meters_to_feet(eng.position[2]):.1f} ft")
        lines.append("")
    
    return "\n".join(lines)


# ============================================================================
# MAIN
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description='Generate X-Plane ACF from YAML configuration'
    )
    parser.add_argument(
        'config',
        help='YAML configuration file'
    )
    parser.add_argument(
        '--template', '-t',
        help='Template .acf file to modify'
    )
    parser.add_argument(
        '--output', '-o',
        help='Output .acf file'
    )
    parser.add_argument(
        '--print-only', '-p',
        action='store_true',
        help='Only print Plane Maker instructions, do not generate .acf'
    )
    parser.add_argument(
        '--properties',
        action='store_true',
        help='Print raw property mappings'
    )
    
    args = parser.parse_args()
    
    # Load configuration
    print(f"Loading config: {args.config}")
    config = load_config(args.config)
    print(f"Aircraft: {config.name} ({config.icao})")
    
    if args.print_only:
        # Generate Plane Maker instructions
        instructions = generate_planemaker_instructions(config)
        print("\n" + instructions)
        return
    
    # Generate properties
    props = generate_acf_properties(config)
    
    if args.properties:
        print("\nACF Properties:")
        for k, v in sorted(props.items()):
            print(f"  {k} = {v}")
        return
    
    if args.template and args.output:
        # Modify template
        modify_acf(args.template, props, args.output)
    else:
        # Print instructions
        instructions = generate_planemaker_instructions(config)
        print("\n" + instructions)
        print("\nTo generate .acf file, provide --template and --output")


if __name__ == '__main__':
    main()
