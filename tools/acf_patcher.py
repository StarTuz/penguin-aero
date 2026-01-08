#!/usr/bin/env python3
"""
X-Plane ACF Patcher

Directly modifies an existing .acf file based on YAML configuration.
Reads trident_2e.yaml, applies values to the ACF file, saves backup.

Usage:
    python acf_patcher.py config.yaml input.acf [--output patched.acf]
    python acf_patcher.py config.yaml input.acf --dry-run
"""

import argparse
import yaml
import re
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple


def meters_to_feet(m: float) -> float:
    return m * 3.28084

def kg_to_lbs(kg: float) -> float:
    return kg * 2.20462

def newtons_to_lbs(n: float) -> float:
    return n * 0.224809


def load_yaml_config(yaml_path: str) -> dict:
    """Load YAML configuration."""
    with open(yaml_path) as f:
        return yaml.safe_load(f)


def generate_patches(config: dict) -> Dict[str, str]:
    """
    Generate property patches from YAML config.
    
    Returns dict of {acf_property_path: new_value}
    """
    patches = {}
    
    # === Aircraft Identity ===
    patches['acf/_ICAO'] = config.get('icao', 'TRID')
    patches['acf/_name'] = config.get('name', '')
    patches['acf/_studio'] = config.get('studio', '')
    patches['acf/_author'] = config.get('manufacturer', '')
    patches['acf/_descrip'] = config.get('description', '')
    
    # === Weights ===
    weights = config.get('weights', {})
    if 'empty_kg' in weights:
        patches['acf/_m_empty'] = f"{kg_to_lbs(weights['empty_kg']):.6f}"
    if 'max_fuel_kg' in weights:
        patches['acf/_m_fuel_tot'] = f"{kg_to_lbs(weights['max_fuel_kg']):.6f}"
    if 'mtow_kg' in weights:
        patches['acf/_m_max'] = f"{kg_to_lbs(weights['mtow_kg']):.6f}"
    
    # === CG ===
    cg = config.get('cg', {})
    if 'fwd_m' in cg:
        patches['acf/_cgZ_fwd'] = f"{meters_to_feet(cg['fwd_m']):.6f}"
    if 'aft_m' in cg:
        patches['acf/_cgZ_aft'] = f"{meters_to_feet(cg['aft_m']):.6f}"
    if 'empty_m' in cg:
        patches['acf/_cgZ_empty'] = f"{meters_to_feet(cg['empty_m']):.6f}"
    
    # === V-Speeds (note: X-Plane uses _kts suffix) ===
    speeds = config.get('speeds', {})
    if 'vso_kts' in speeds:
        patches['acf/_Vso_kts'] = f"{speeds['vso_kts']:.6f}"
    if 'vs_kts' in speeds:
        patches['acf/_Vs_kts'] = f"{speeds['vs_kts']:.6f}"
    if 'vfe_kts' in speeds:
        patches['acf/_Vfem_kts'] = f"{speeds['vfe_kts']:.6f}"  # Max flap extended
    if 'vno_kts' in speeds:
        patches['acf/_Vno_kts'] = f"{speeds['vno_kts']:.6f}"
    if 'vne_kts' in speeds:
        patches['acf/_Vne_kts'] = f"{speeds['vne_kts']:.6f}"
    if 'mmo' in speeds:
        patches['acf/_Mmo'] = f"{speeds['mmo']:.6f}"
    # Additional V-speeds
    if 'va_kts' in speeds:
        patches['acf/_Va_kts'] = f"{speeds['va_kts']:.6f}"
    if 'vx_kts' in speeds:
        patches['acf/_Vx_kts'] = f"{speeds['vx_kts']:.6f}"
    if 'vy_kts' in speeds:
        patches['acf/_Vy_kts'] = f"{speeds['vy_kts']:.6f}"
    if 'vle_kts' in speeds:
        patches['acf/_Vle_kts'] = f"{speeds['vle_kts']:.6f}"
    
    # === Viewpoint ===
    vp = config.get('viewpoint', {})
    if 'x_m' in vp:
        patches['acf/_view_x'] = f"{meters_to_feet(vp['x_m']):.6f}"
    if 'y_m' in vp:
        patches['acf/_view_y'] = f"{meters_to_feet(vp['y_m']):.6f}"
    if 'z_m' in vp:
        patches['acf/_view_z'] = f"{meters_to_feet(vp['z_m']):.6f}"
    
    # === Wings ===
    for i, wing in enumerate(config.get('wings', [])):
        prefix = f"_wing/{i}/"
        
        if 'semi_span_m' in wing:
            patches[prefix + '_semilen_SEG'] = f"{meters_to_feet(wing['semi_span_m']):.6f}"
        if 'root_chord_m' in wing:
            patches[prefix + '_Croot'] = f"{meters_to_feet(wing['root_chord_m']):.6f}"
        if 'tip_chord_m' in wing:
            patches[prefix + '_Ctip'] = f"{meters_to_feet(wing['tip_chord_m']):.6f}"
        if 'sweep_deg' in wing:
            patches[prefix + '_sweep_design'] = f"{wing['sweep_deg']:.6f}"
        if 'dihedral_deg' in wing:
            patches[prefix + '_dihed_design'] = f"{wing['dihedral_deg']:.6f}"
        if 'incidence_root_deg' in wing:
            patches[prefix + '_inc_root'] = f"{wing['incidence_root_deg']:.6f}"
        if 'incidence_tip_deg' in wing:
            patches[prefix + '_inc_tip'] = f"{wing['incidence_tip_deg']:.6f}"
        
        # Wing position
        pos = wing.get('position', [0, 0, 0])
        patches[prefix + '_part_x'] = f"{meters_to_feet(pos[0]):.6f}"
        patches[prefix + '_part_y'] = f"{meters_to_feet(pos[1]):.6f}"
        patches[prefix + '_part_z'] = f"{meters_to_feet(pos[2]):.6f}"
        
        # Airfoils
        if 'airfoil_root' in wing:
            patches[prefix + '_afl_file_1'] = wing['airfoil_root']
        if 'airfoil_mid' in wing:
            patches[prefix + '_afl_file_2'] = wing['airfoil_mid']
        if 'airfoil_tip' in wing:
            patches[prefix + '_afl_file_3'] = wing['airfoil_tip']
    
    # === Engines ===
    engines = config.get('engines', [])
    patches['_engn/_num_engn'] = str(len(engines))
    
    for i, eng in enumerate(engines):
        prefix = f"_engn/{i}/"
        
        # Engine type - JET_2SPOOL recommended for bypass turbofans (Spey, etc.)
        etype = eng.get('type', 'JET').upper()
        spool = eng.get('spool', 2)  # Default to 2-spool for modern jets
        type_map = {
            'JET': f'JET_{spool}SPOOL',
            'TURBO_FAN': 'JET_2SPOOL',
            'JET_1SPOOL': 'JET_1SPOOL',
            'JET_2SPOOL': 'JET_2SPOOL',
        }
        patches[prefix + '_type'] = type_map.get(etype, 'JET_2SPOOL')
        
        # Thrust - use _thrust_max_limit for jet engines
        if 'thrust_n' in eng:
            thrust_lbs = newtons_to_lbs(eng['thrust_n'])
            patches[prefix + '_thrust_max_limit'] = f"{thrust_lbs:.6f}"
        
        # Position
        pos = eng.get('position', [0, 0, 0])
        patches[prefix + '_part_x'] = f"{meters_to_feet(pos[0]):.6f}"  # lat arm
        patches[prefix + '_part_y'] = f"{meters_to_feet(pos[1]):.6f}"  # vert arm
        patches[prefix + '_part_z'] = f"{meters_to_feet(pos[2]):.6f}"  # long arm
    
    # === Fuel Tanks ===
    # X-Plane requires tank ratios to sum to 1.0
    # Property path is acf/_tank_rat/[n], NOT _fuel/[n]/_tank_rat
    tanks = config.get('fuel_tanks', [])
    if tanks:
        total_capacity = sum(t.get('capacity_liters', 0) for t in tanks)
        if total_capacity > 0:
            for i, tank in enumerate(tanks):
                capacity = tank.get('capacity_liters', 0)
                # Calculate ratio (must sum to 1.0)
                ratio = capacity / total_capacity
                patches[f'acf/_tank_rat/{i}'] = f"{ratio:.6f}"
                
                # Tank position (different path)
                pos = tank.get('position', [0, 0, 0])
                patches[f'acf/_tank_xyz/{i},0'] = f"{meters_to_feet(pos[0]):.6f}"
                patches[f'acf/_tank_xyz/{i},1'] = f"{meters_to_feet(pos[1]):.6f}"
                patches[f'acf/_tank_xyz/{i},2'] = f"{meters_to_feet(pos[2]):.6f}"
    
    # === Landing Gear ===
    gears = config.get('landing_gear', [])
    for i, gear in enumerate(gears):
        prefix = f"_gear/{i}/"
        
        # Gear type: 0=none, 1=single, 2=dual lateral, 3=dual long, 4=2x2 truck, etc.
        gear_type = gear.get('type', 2)  # Default dual lateral
        patches[prefix + '_gear_type'] = str(gear_type)
        
        # Position
        pos = gear.get('position', [0, 0, 0])
        patches[prefix + '_gear_x'] = f"{meters_to_feet(pos[0]):.6f}"
        patches[prefix + '_gear_y'] = f"{meters_to_feet(pos[1]):.6f}"
        patches[prefix + '_gear_z'] = f"{meters_to_feet(pos[2]):.6f}"
        
        # Tire dimensions
        if 'tire_radius_m' in gear:
            patches[prefix + '_tire_radius'] = f"{meters_to_feet(gear['tire_radius_m']):.6f}"
        if 'tire_width_m' in gear:
            patches[prefix + '_tire_swidth'] = f"{meters_to_feet(gear['tire_width_m'] / 2):.6f}"
        if 'tire_psi' in gear:
            patches[prefix + '_tire_psi'] = f"{gear['tire_psi']:.6f}"
        
        # Strut
        if 'leg_length_m' in gear:
            patches[prefix + '_leg_len'] = f"{meters_to_feet(gear['leg_length_m']):.6f}"
        
        # Retraction
        patches[prefix + '_gear_can_retract'] = '1' if gear.get('retracts', True) else '0'
        patches[prefix + '_gear_brakes'] = '1' if gear.get('has_brakes', False) else '0'
        
        # Retraction angles
        if 'retract_long_deg' in gear:
            patches[prefix + '_lonR'] = f"{gear['retract_long_deg']:.6f}"
        if 'retract_lat_deg' in gear:
            patches[prefix + '_latR'] = f"{gear['retract_lat_deg']:.6f}"
    
    # === Fuselage ===
    # Generate circular cross-sections along the fuselage length
    fuselage = config.get('fuselage', {})
    if fuselage:
        import math
        
        length_m = fuselage.get('length_m', 30)
        diameter_m = fuselage.get('diameter_m', 3.4)
        nose_taper = fuselage.get('nose_taper', 0.3)  # Fraction of length for nose cone
        tail_taper = fuselage.get('tail_taper', 0.2)  # Fraction of length for tail cone
        
        length_ft = meters_to_feet(length_m)
        radius_ft = meters_to_feet(diameter_m / 2)
        
        # Station positions along fuselage (Z axis, negative is forward)
        # Nose at front, CG near center, tail at rear
        cg_offset_m = fuselage.get('cg_offset_m', length_m * 0.4)  # CG 40% from nose
        cg_offset_ft = meters_to_feet(cg_offset_m)
        
        num_sections = 10  # Simplified: 10 cross-sections
        points_per_section = 18  # 18 points around each cross-section
        
        patches['_body/0/_s_dim'] = str(num_sections)
        patches['_body/0/_descrip'] = 'Fuselage'
        
        for s in range(num_sections):
            # Z position (longitudinal) - from nose to tail
            z_ratio = s / (num_sections - 1)  # 0.0 to 1.0
            z_ft = cg_offset_ft - (z_ratio * length_ft)  # Nose forward (positive), tail aft (negative)
            
            # Calculate radius at this station (taper at nose and tail)
            if z_ratio < nose_taper:
                # Nose cone - taper from 0 to full radius
                r_mult = z_ratio / nose_taper
            elif z_ratio > (1 - tail_taper):
                # Tail cone - taper from full radius to 0.3
                tail_progress = (z_ratio - (1 - tail_taper)) / tail_taper
                r_mult = 1.0 - (0.7 * tail_progress)  # End at 30% of full radius
            else:
                # Cylindrical section
                r_mult = 1.0
            
            section_radius = radius_ft * r_mult
            
            # Generate circular cross-section points
            for p in range(points_per_section):
                angle = (p / points_per_section) * 2 * math.pi
                x_ft = section_radius * math.sin(angle)
                y_ft = section_radius * math.cos(angle) + radius_ft  # Offset so bottom is at y=0
                
                patches[f'_body/0/_geo_xyz/{s},{p},0'] = f"{x_ft:.6f}"
                patches[f'_body/0/_geo_xyz/{s},{p},1'] = f"{y_ft:.6f}"
                patches[f'_body/0/_geo_xyz/{s},{p},2'] = f"{z_ft:.6f}"
    
    # === Engine Nacelles ===
    # Generate cylindrical nacelle bodies for each engine
    nacelles = config.get('engine_nacelles', [])
    if not nacelles and config.get('engines'):
        # Auto-generate nacelles from engine positions if not specified
        nacelles = []
        for i, eng in enumerate(config.get('engines', [])):
            nacelles.append({
                'name': f"Nacelle {i+1}",
                'engine_index': i,
                'length_m': eng.get('nacelle_length_m', 3.0),
                'diameter_m': eng.get('nacelle_diameter_m', 1.5),
                'position': eng.get('position', [0, 0, 0])
            })
    
    for i, nacelle in enumerate(nacelles):
        import math
        body_idx = i + 1  # Start at body/1 (body/0 is fuselage)
        
        length_m = nacelle.get('length_m', 3.0)
        diameter_m = nacelle.get('diameter_m', 1.5)
        pos = nacelle.get('position', [0, 0, 0])
        engine_idx = nacelle.get('engine_index', i)
        
        length_ft = meters_to_feet(length_m)
        radius_ft = meters_to_feet(diameter_m / 2)
        pos_x_ft = meters_to_feet(pos[0])
        pos_y_ft = meters_to_feet(pos[1])
        pos_z_ft = meters_to_feet(pos[2])
        
        num_sections = 5  # Simpler nacelle
        points_per_section = 12
        
        patches[f'_body/{body_idx}/_s_dim'] = str(num_sections)
        patches[f'_body/{body_idx}/_descrip'] = nacelle.get('name', f'Nacelle {i+1}')
        patches[f'_body/{body_idx}/_engn_for_body'] = str(engine_idx)
        patches[f'_body/{body_idx}/_gear_for_body'] = '-1'
        
        for s in range(num_sections):
            # Z position along nacelle (forward to back)
            z_ratio = s / (num_sections - 1)
            z_local = -z_ratio * length_ft  # Nacelle extends aft from position
            
            # Taper at front (intake) and back (nozzle)
            if z_ratio < 0.2:
                r_mult = 0.7 + (0.3 * z_ratio / 0.2)  # Intake taper
            elif z_ratio > 0.8:
                r_mult = 1.0 - (0.3 * (z_ratio - 0.8) / 0.2)  # Nozzle taper
            else:
                r_mult = 1.0
            
            section_radius = radius_ft * r_mult
            
            for p in range(points_per_section):
                angle = (p / points_per_section) * 2 * math.pi
                x_local = section_radius * math.sin(angle)
                y_local = section_radius * math.cos(angle)
                
                # Offset by nacelle position
                x_ft = x_local + pos_x_ft
                y_ft = y_local + pos_y_ft + radius_ft  # Center at pos_y
                z_ft = z_local + pos_z_ft
                
                patches[f'_body/{body_idx}/_geo_xyz/{s},{p},0'] = f"{x_ft:.6f}"
                patches[f'_body/{body_idx}/_geo_xyz/{s},{p},1'] = f"{y_ft:.6f}"
                patches[f'_body/{body_idx}/_geo_xyz/{s},{p},2'] = f"{z_ft:.6f}"
    
    return patches


def apply_patches(acf_lines: List[str], patches: Dict[str, str], insert_missing: bool = True) -> Tuple[List[str], int, int]:
    """
    Apply patches to ACF lines.
    
    Returns (modified_lines, count_of_changes, count_of_insertions)
    """
    modified = []
    changes = 0
    applied_patches = set()
    
    # First pass: modify existing lines
    for line in acf_lines:
        if line.startswith('P '):
            # Parse: P property_path value
            parts = line.split(' ', 2)
            if len(parts) >= 2:
                prop_path = parts[1].strip()
                
                # Check if we have a patch for this property
                if prop_path in patches:
                    new_value = patches[prop_path]
                    modified.append(f"P {prop_path} {new_value}\n")
                    applied_patches.add(prop_path)
                    changes += 1
                    continue
        
        modified.append(line)
    
    # Second pass: insert missing patches
    insertions = 0
    if insert_missing:
        unapplied = set(patches.keys()) - applied_patches
        if unapplied:
            # Find the line before PROPERTIES_END or end of file
            insert_idx = len(modified) - 1
            for i, line in enumerate(modified):
                if 'PROPERTIES_END' in line:
                    insert_idx = i
                    break
            
            # Sort patches for consistent output
            new_lines = []
            for prop_path in sorted(unapplied):
                new_value = patches[prop_path]
                new_lines.append(f"P {prop_path} {new_value}\n")
                insertions += 1
            
            # Insert before PROPERTIES_END
            modified = modified[:insert_idx] + new_lines + modified[insert_idx:]
    
    return modified, changes, insertions


def patch_acf(yaml_path: str, acf_path: str, output_path: str = None, dry_run: bool = False):
    """
    Patch an ACF file with values from YAML config.
    """
    print(f"Loading config: {yaml_path}")
    config = load_yaml_config(yaml_path)
    print(f"Aircraft: {config.get('name', 'Unknown')}")
    
    print(f"Loading ACF: {acf_path}")
    with open(acf_path, 'r') as f:
        lines = f.readlines()
    print(f"  {len(lines)} lines")
    
    # Generate patches
    patches = generate_patches(config)
    print(f"Generated {len(patches)} patches")
    
    if dry_run:
        print("\n=== DRY RUN - Changes to apply ===")
        for prop, value in sorted(patches.items()):
            print(f"  {prop} = {value}")
        return
    
    # Apply patches (modify existing + insert new)
    modified, changes, insertions = apply_patches(lines, patches)
    print(f"Applied {changes} changes, {insertions} insertions")
    
    # Determine output path
    if output_path is None:
        output_path = acf_path
        # Create backup
        backup_path = acf_path + f".backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.copy2(acf_path, backup_path)
        print(f"Backup: {backup_path}")
    
    # Write output
    with open(output_path, 'w') as f:
        f.writelines(modified)
    print(f"Saved: {output_path}")
    print(f"Total lines: {len(modified)}")


def show_info(yaml_path: str):
    """Display summary of YAML configuration."""
    config = load_yaml_config(yaml_path)
    
    print(f"\n{'='*60}")
    print(f"Aircraft Configuration: {config.get('name', 'Unknown')}")
    print(f"{'='*60}")
    
    print(f"\n[Identity]")
    print(f"  Name: {config.get('name')}")
    print(f"  ICAO: {config.get('icao')}")
    print(f"  Manufacturer: {config.get('manufacturer')}")
    
    if 'dimensions' in config:
        d = config['dimensions']
        print(f"\n[Dimensions]")
        print(f"  Length: {d.get('length_m', 'N/A')}m")
        print(f"  Wingspan: {d.get('wingspan_m', 'N/A')}m")
        print(f"  Height: {d.get('height_m', 'N/A')}m")
    
    if 'weights' in config:
        w = config['weights']
        print(f"\n[Weights]")
        print(f"  Empty: {w.get('empty_kg', 'N/A'):,}kg ({kg_to_lbs(w.get('empty_kg', 0)):,.0f}lbs)")
        print(f"  MTOW: {w.get('mtow_kg', 'N/A'):,}kg ({kg_to_lbs(w.get('mtow_kg', 0)):,.0f}lbs)")
        print(f"  Fuel: {w.get('max_fuel_kg', 'N/A'):,}kg ({kg_to_lbs(w.get('max_fuel_kg', 0)):,.0f}lbs)")
    
    if 'engines' in config:
        print(f"\n[Engines] ({len(config['engines'])} total)")
        for i, e in enumerate(config['engines']):
            thrust_lbs = newtons_to_lbs(e.get('thrust_n', 0))
            print(f"  {i}: {e.get('name')} - {thrust_lbs:,.0f}lbf")
    
    if 'wings' in config:
        print(f"\n[Wings] ({len(config['wings'])} total)")
        for i, w in enumerate(config['wings']):
            print(f"  {i}: {w.get('name')} - span {w.get('semi_span_m', 0)*2:.1f}m")
    
    if 'fuel_tanks' in config:
        total = sum(t.get('capacity_liters', 0) for t in config['fuel_tanks'])
        print(f"\n[Fuel Tanks] ({len(config['fuel_tanks'])} tanks, {total:,}L total)")
    
    if 'landing_gear' in config:
        print(f"\n[Landing Gear] ({len(config['landing_gear'])} units)")
    
    if 'fuselage' in config:
        f = config['fuselage']
        print(f"\n[Fuselage]")
        print(f"  Length: {f.get('length_m')}m, Diameter: {f.get('diameter_m')}m")
    
    # Generate patches to show count
    patches = generate_patches(config)
    
    # Categorize patches
    categories = {}
    for prop in patches.keys():
        if prop.startswith('_body/0'):
            cat = 'Fuselage'
        elif prop.startswith('_body/'):
            cat = 'Nacelles'
        elif prop.startswith('_wing/'):
            cat = 'Wings'
        elif prop.startswith('_engn/'):
            cat = 'Engines'
        elif prop.startswith('_gear/'):
            cat = 'Landing Gear'
        elif prop.startswith('acf/_tank'):
            cat = 'Fuel'
        elif prop.startswith('acf/_V') or prop.startswith('acf/_M'):
            cat = 'V-Speeds'
        elif prop.startswith('acf/_m_') or prop.startswith('acf/_cg'):
            cat = 'Weights/CG'
        else:
            cat = 'Other'
        categories[cat] = categories.get(cat, 0) + 1
    
    print(f"\n[Patch Summary]")
    print(f"  Total patches: {len(patches)}")
    for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
        print(f"    {cat}: {count}")


def main():
    parser = argparse.ArgumentParser(
        description='Patch X-Plane ACF from YAML config',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s config.yaml aircraft.acf          # Apply patches
  %(prog)s config.yaml aircraft.acf -n       # Dry run
  %(prog)s config.yaml --info                # Show config summary
        """
    )
    parser.add_argument('config', help='YAML configuration file')
    parser.add_argument('acf', nargs='?', help='Input .acf file')
    parser.add_argument('--output', '-o', help='Output .acf file (default: modify in place)')
    parser.add_argument('--dry-run', '-n', action='store_true', help='Show changes without applying')
    parser.add_argument('--info', '-i', action='store_true', help='Show configuration summary')
    
    args = parser.parse_args()
    
    if args.info:
        show_info(args.config)
    elif args.acf:
        patch_acf(args.config, args.acf, args.output, args.dry_run)
    else:
        parser.error("ACF file required unless using --info")


if __name__ == '__main__':
    main()
