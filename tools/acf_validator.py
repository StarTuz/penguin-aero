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
from typing import Dict, Any, Tuple, List


def load_schema(schema_path: str) -> Dict[str, Any]:
    """Load the ACF schema."""
    with open(schema_path) as f:
        data = json.load(f)
    return data['schema']


def property_to_template(prop_path: str) -> str:
    """Convert specific path to template. e.g., _wing/0/_foo -> _wing/{n}/_foo"""
    return re.sub(r'/(\d+)/', '/{n}/', prop_path)


def validate_property(prop_path: str, value: Any, schema: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate a single property against schema.
    Returns (is_valid, message)
    """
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
    
    # Confidence warning
    confidence = entry.get('confidence', 'unknown')
    if confidence == 'inferred':
        return True, f"WARNING: '{prop_path}' is only inferred, not verified"
    
    return True, f"VALID: '{prop_path}' ({confidence})"


def validate_patches(patches: Dict[str, Any], schema: Dict[str, Any]) -> List[Dict]:
    """Validate a dictionary of patches."""
    results = []
    for prop_path, value in patches.items():
        is_valid, message = validate_property(prop_path, value, schema)
        results.append({
            'property': prop_path,
            'value': value,
            'valid': is_valid,
            'message': message
        })
    return results


def main():
    parser = argparse.ArgumentParser(description='Validate ACF properties')
    parser.add_argument('--schema', '-s', required=True, help='Schema JSON file')
    parser.add_argument('--check', '-c', help='Check single property')
    parser.add_argument('--value', '-v', help='Value for single property check')
    parser.add_argument('--validate', help='Validate patches JSON file')
    parser.add_argument('--stats', action='store_true', help='Show schema stats')
    
    args = parser.parse_args()
    
    schema = load_schema(args.schema)
    
    if args.stats:
        print(f"Schema contains {len(schema)} property templates")
        verified = sum(1 for e in schema.values() if e.get('confidence') == 'verified')
        print(f"  Verified: {verified}")
        print(f"  Observed: {sum(1 for e in schema.values() if e.get('confidence') == 'observed')}")
        print(f"  Inferred: {sum(1 for e in schema.values() if e.get('confidence') == 'inferred')}")
        return
    
    if args.check:
        value = args.value or "0"
        is_valid, message = validate_property(args.check, value, schema)
        print(message)
        sys.exit(0 if is_valid else 1)
    
    if args.validate:
        with open(args.validate) as f:
            patches = json.load(f)
        results = validate_patches(patches, schema)
        
        errors = [r for r in results if not r['valid']]
        warnings = [r for r in results if r['valid'] and 'WARNING' in r['message']]
        
        print(f"Validated {len(results)} properties")
        print(f"  Valid: {len(results) - len(errors)}")
        print(f"  Errors: {len(errors)}")
        print(f"  Warnings: {len(warnings)}")
        
        if errors:
            print("\n=== ERRORS ===")
            for e in errors:
                print(f"  {e['message']}")
        
        sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
