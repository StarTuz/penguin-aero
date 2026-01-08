#!/usr/bin/env python3
"""
Validated ACF Patcher

Enhanced patcher that validates ALL properties against the extracted schema.
No more hallucinated properties!

Usage:
    python acf_patcher_validated.py config.yaml target.acf --schema acf_schema.json
"""

import json
import yaml
import re
import sys
import argparse
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Tuple


# Unit conversions
def meters_to_feet(m): return m * 3.28084
def kg_to_lbs(kg): return kg * 2.20462
def newtons_to_lbf(n): return n * 0.224809
def liters_to_gallons(l): return l * 0.264172


def load_schema(schema_path: str) -> Dict[str, Any]:
    """Load the validated ACF schema."""
    with open(schema_path) as f:
        data = json.load(f)
    return data['schema']


def property_to_template(prop_path: str) -> str:
    """Convert specific path to template."""
    return re.sub(r'/(\d+)/', '/{n}/', prop_path)


def validate_patch(prop_path: str, value: Any, schema: Dict[str, Any]) -> Tuple[bool, str]:
    """Validate a patch against schema."""
    template = property_to_template(prop_path)
    
    if template not in schema:
        return False, f"REJECTED: '{prop_path}' not in schema (would be hallucination)"
    
    entry = schema[template]
    confidence = entry.get('confidence', 'unknown')
    
    if confidence == 'inferred':
        return True, f"WARNING: '{prop_path}' is only inferred, not verified"
    
    # Type checking
    if entry['type'] == 'float':
        try:
            float(value)
        except (ValueError, TypeError):
            return False, f"TYPE ERROR: '{prop_path}' expected float, got '{value}'"
    
    return True, f"VALID ({confidence})"


def generate_patches(config: Dict[str, Any], schema: Dict[str, Any]) -> Tuple[Dict[str, str], List[str]]:
    """
    Generate patches from config, validating each against schema.
    Returns (valid_patches, errors)
    """
    patches = {}
    errors = []
    warnings = []
    
    # === Basic Aircraft Info ===
    if 'name' in config:
        patches['acf/_name'] = config['name']
    if 'icao' in config:
        patches['acf/_ICAO'] = config['icao']
    
    # === Weights ===
    weights = config.get('weights', {})
    if 'empty_kg' in weights:
        patches['acf/_m_empty'] = f"{kg_to_lbs(weights['empty_kg']):.1f}"
    if 'mtow_kg' in weights:
        patches['acf/_m_max'] = f"{kg_to_lbs(weights['mtow_kg']):.1f}"
    if 'max_fuel_kg' in weights:
        patches['acf/_m_fuel_max_tot'] = f"{kg_to_lbs(weights['max_fuel_kg']):.1f}"
    
    # === V-Speeds ===
    speeds = config.get('speeds', {})
    speed_map = {
        'vs0_kts': 'acf/_Vso_kts',
        'vs1_kts': 'acf/_Vs_kts',
        'vfe_kts': 'acf/_Vfe1_kts',  # Note: _Vfe1_kts not _Vfe_kts
        'vno_kts': 'acf/_Vno_kts',
        'vne_kts': 'acf/_Vne_kts'
        # Note: 'vr_kts' removed - acf/_Vr_kts doesn't exist in X-Plane
    }
    for key, prop in speed_map.items():
        if key in speeds:
            patches[prop] = f"{speeds[key]:.1f}"
    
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
        
        # Position
        pos = wing.get('position', [0, 0, 0])
        patches[prefix + '_part_x'] = f"{meters_to_feet(pos[0]):.6f}"
        patches[prefix + '_part_y'] = f"{meters_to_feet(pos[1]):.6f}"
        patches[prefix + '_part_z'] = f"{meters_to_feet(pos[2]):.6f}"
    
    # === Engines ===
    for i, eng in enumerate(config.get('engines', [])):
        prefix = f"_engn/{i}/"
        
        if 'thrust_n' in eng:
            patches[prefix + '_thrust_max_limit'] = f"{newtons_to_lbf(eng['thrust_n']):.1f}"
    
    # Validate all patches
    valid_patches = {}
    for prop, value in patches.items():
        is_valid, msg = validate_patch(prop, value, schema)
        if is_valid:
            valid_patches[prop] = value
            if 'WARNING' in msg:
                warnings.append(msg)
        else:
            errors.append(msg)
    
    if warnings:
        print(f"\n⚠️  {len(warnings)} warnings:")
        for w in warnings:
            print(f"   {w}")
    
    return valid_patches, errors


def apply_patches(lines: List[str], patches: Dict[str, str]) -> Tuple[List[str], int]:
    """Apply patches to ACF lines."""
    modified = []
    changes = 0
    
    for line in lines:
        matched = False
        if line.startswith('P '):
            parts = line.split(' ', 2)
            if len(parts) >= 3:
                prop_path = parts[1]
                if prop_path in patches:
                    modified.append(f"P {prop_path} {patches[prop_path]}\n")
                    matched = True
                    changes += 1
        
        if not matched:
            modified.append(line if line.endswith('\n') else line + '\n')
    
    return modified, changes


def main():
    parser = argparse.ArgumentParser(description='Validated ACF Patcher')
    parser.add_argument('config', help='YAML configuration file')
    parser.add_argument('acf', help='Target ACF file')
    parser.add_argument('--schema', '-s', required=True, help='Schema JSON file')
    parser.add_argument('--dry-run', action='store_true', help='Validate only, no changes')
    
    args = parser.parse_args()
    
    print("=== Validated ACF Patcher ===")
    print(f"Config: {args.config}")
    print(f"Schema: {args.schema}")
    print(f"Target: {args.acf}")
    
    # Load schema
    schema = load_schema(args.schema)
    print(f"Schema: {len(schema)} property templates")
    
    # Load config
    with open(args.config) as f:
        config = yaml.safe_load(f)
    print(f"Aircraft: {config.get('name', 'Unknown')}")
    
    # Generate validated patches
    patches, errors = generate_patches(config, schema)
    
    if errors:
        print(f"\n🚨 {len(errors)} ERRORS (blocked):")
        for e in errors:
            print(f"   {e}")
        print("\n❌ Cannot proceed - fix errors first!")
        sys.exit(1)
    
    print(f"\n✅ Generated {len(patches)} validated patches")
    
    if args.dry_run:
        print("\n[Dry run - no changes made]")
        return
    
    # Load and patch ACF
    with open(args.acf, 'r') as f:
        lines = f.readlines()
    
    print(f"Loaded: {len(lines)} lines")
    
    # Backup
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup = f"{args.acf}.backup_{timestamp}"
    shutil.copy(args.acf, backup)
    print(f"Backup: {backup}")
    
    # Apply patches
    modified, changes = apply_patches(lines, patches)
    
    # Save
    with open(args.acf, 'w') as f:
        f.writelines(modified)
    
    print(f"\n🎉 Applied {changes} changes")
    print(f"Saved: {args.acf}")


if __name__ == '__main__':
    main()
