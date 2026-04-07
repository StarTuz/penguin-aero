#!/usr/bin/env python3
"""
ACF Property Validator

Validates ACF properties against the extracted schema.
Rejects any property not in the schema (prevents hallucination).

Usage:
    python acf_validator.py --schema acf_schema.json --check "_wing/0/_semilen_SEG"
    python acf_validator.py --schema acf_schema.json --validate patches.json
"""

import json
import re
import sys
import argparse
from pathlib import Path
from typing import Dict, Any, Tuple, List, Optional


class Governance:
    """Manages ACF property governance zones."""
    def __init__(self, blueprint_path: Optional[str] = None):
        self.zones = {}
        if blueprint_path and Path(blueprint_path).exists():
            with open(blueprint_path) as f:
                data = json.load(f)
                self.zones = data.get('governance', {}).get('zones', {})
                self.is_glider = data.get('metadata', {}).get('class') == 'Glider'
        else:
            self.is_glider = False

    def get_zone(self, prop_path: str) -> str:
        """Determine which zone a property belongs to."""
        for zone_name, zone_info in self.zones.items():
            for pattern in zone_info.get('patterns', []):
                if pattern in prop_path:
                    return zone_name
        return "GREEN"  # Default to Safe if not explicitly categorized

    def is_glider_violation(self, prop_path: str) -> bool:
        """Check if a property is engine/fuel related and should be nullified for gliders."""
        if not self.is_glider:
            return False
        
        # Hard-Null patterns for Gliders
        null_patterns = [
            "_engine", "_fuel_tank", "_prop", "_pwr", "_hp", 
            "_thrst", "_ignit", "_mixture", "_carb"
        ]
        return any(pattern in prop_path.lower() for pattern in null_patterns)


def load_schema(schema_path: str) -> Dict[str, Any]:
    """Load the ACF schema."""
    with open(schema_path) as f:
        data = json.load(f)
    return data['schema']


def property_to_template(prop_path: str) -> str:
    """Convert specific path to template. e.g., _wing/0/_foo -> _wing/{n}/_foo"""
    return re.sub(r'/(\d+)/', '/{n}/', prop_path)


def validate_property(prop_path: str, value: Any, schema: Dict[str, Any], governance: Governance) -> Tuple[bool, str]:
    """
    Validate a single property against schema and governance.
    Returns (is_valid, message)
    """
    # 1. Glider Hard-Null Check
    if governance.is_glider_violation(prop_path):
        return False, f"GLIDER VIOLATION: '{prop_path}' is an engine/fuel parameter. ACCESS DENIED."

    # 2. Zone Check
    zone = governance.get_zone(prop_path)
    if zone == "RED":
        return False, f"ZONE VIOLATION (RED): '{prop_path}' is Physical Geometry. READ-ONLY. ACCESS DENIED."
    
    # 3. Schema Check
    template = property_to_template(prop_path)
    if template not in schema:
        return False, f"UNKNOWN PROPERTY: '{prop_path}' (template: '{template}') not in schema"
    
    entry = schema[template]
    
    # Type checking
    expected_type = entry['type']
    if expected_type == 'float':
        try:
            val = float(value)
            # Range checking
            if 'range' in entry:
                min_val, max_val = entry['range']
                if val < min_val or val > max_val:
                    return False, f"OUT OF RANGE: '{prop_path}' = {val}, expected [{min_val}, {max_val}]"
        except ValueError:
            return False, f"TYPE ERROR: '{prop_path}' expected float, got '{value}'"
    
    elif expected_type == 'integer':
        try:
            int(float(value))
        except ValueError:
            return False, f"TYPE ERROR: '{prop_path}' expected integer, got '{value}'"
    
    # YELLOW Zone warning (requires audit)
    if zone == "YELLOW":
        return True, f"VALID (YELLOW): '{prop_path}' matches schema but REQUIRES AUDIT against blueprint."

    # Confidence warning
    confidence = entry.get('confidence', 'unknown')
    if confidence == 'inferred':
        return True, f"WARNING: '{prop_path}' is only inferred, not verified"
    
    return True, f"VALID (GREEN): '{prop_path}' ({confidence})"


def validate_patches(patches: Dict[str, Any], schema: Dict[str, Any], governance: Governance) -> List[Dict]:
    """Validate a dictionary of patches."""
    results = []
    for prop_path, value in patches.items():
        is_valid, message = validate_property(prop_path, value, schema, governance)
        results.append({
            'property': prop_path,
            'value': value,
            'valid': is_valid,
            'message': message
        })
    return results


def main():
    parser = argparse.ArgumentParser(description='Validate ACF properties with Governance')
    parser.add_argument('--schema', '-s', required=True, help='Schema JSON file')
    parser.add_argument('--blueprint', '-b', help='Blueprint JSON file for governance')
    parser.add_argument('--check', '-c', help='Check single property')
    parser.add_argument('--value', '-v', help='Value for single property check')
    parser.add_argument('--validate', help='Validate patches JSON file')
    parser.add_argument('--stats', action='store_true', help='Show schema stats')
    
    args = parser.parse_args()
    
    schema = load_schema(args.schema)
    governance = Governance(args.blueprint)
    
    if args.stats:
        print(f"Schema contains {len(schema)} property templates")
        verified = sum(1 for e in schema.values() if e.get('confidence') == 'verified')
        print(f"  Verified: {verified}")
        print(f"  Observed: {sum(1 for e in schema.values() if e.get('confidence') == 'observed')}")
        print(f"  Inferred: {sum(1 for e in schema.values() if e.get('confidence') == 'inferred')}")
        return
    
    if args.check:
        value = args.value or "0"
        is_valid, message = validate_property(args.check, value, schema, governance)
        print(message)
        sys.exit(0 if is_valid else 1)
    
    if args.validate:
        with open(args.validate) as f:
            patches = json.load(f)
        results = validate_patches(patches, schema, governance)
        
        errors = [r for r in results if not r['valid']]
        warnings = [r for r in results if r['valid'] and ('WARNING' in r['message'] or 'YELLOW' in r['message'])]
        
        print(f"Validated {len(results)} properties")
        print(f"  Valid: {len(results) - len(errors)}")
        print(f"  Errors: {len(errors)}")
        print(f"  Warnings: {len(warnings)}")
        
        if errors:
            print("\n=== ERRORS ===")
            for e in errors:
                print(f"  {e['message']}")
        
        if warnings:
            print("\n=== WARNINGS/YELLOW ZONE ===")
            for w in warnings:
                print(f"  {w['message']}")
        
        sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
