#!/usr/bin/env python3
"""
ACF Schema Extractor

Parses X-Plane ACF files to extract a complete property schema.
This is the foundation of our hallucination-prevention guardrails.

Usage:
    python acf_schema_extractor.py aircraft1.acf aircraft2.acf ... --output schema.json
"""

import json
import re
import sys
import argparse
from pathlib import Path
from typing import Dict, List, Any
from collections import defaultdict


def parse_acf_properties(acf_path: str) -> Dict[str, Any]:
    """Parse all P (property) lines from an ACF file."""
    properties = {}
    
    with open(acf_path, 'r', errors='ignore') as f:
        for line in f:
            line = line.strip()
            if line.startswith('P '):
                # Format: P _property/path value
                parts = line.split(' ', 2)
                if len(parts) >= 3:
                    prop_path = parts[1]
                    value = parts[2]
                    properties[prop_path] = value
    
    return properties


def infer_type(value: str) -> str:
    """Infer the data type from a value string."""
    # Try float
    try:
        float(value)
        if '.' in value:
            return 'float'
        return 'integer'
    except ValueError:
        pass
    
    # Boolean-like
    if value.lower() in ('true', 'false', '0', '1'):
        return 'boolean'
    
    # String (fallback)
    return 'string'


def extract_property_template(prop_path: str) -> str:
    """
    Convert a specific property path to a template.
    e.g., _wing/0/_semilen_SEG -> _wing/{n}/_semilen_SEG
    """
    # Replace numeric indices with {n}
    return re.sub(r'/(\d+)/', '/{n}/', prop_path)


def build_schema(acf_files: List[str]) -> Dict[str, Any]:
    """
    Build a schema from multiple ACF files.
    Properties seen in multiple files get higher confidence.
    """
    schema = {}
    property_occurrences = defaultdict(list)  # template -> list of (file, value)
    
    for acf_path in acf_files:
        print(f"Parsing: {acf_path}")
        properties = parse_acf_properties(acf_path)
        aircraft_name = Path(acf_path).stem
        
        for prop_path, value in properties.items():
            template = extract_property_template(prop_path)
            property_occurrences[template].append({
                'source': aircraft_name,
                'path': prop_path,
                'value': value
            })
    
    # Build schema entries
    for template, occurrences in property_occurrences.items():
        values = [occ['value'] for occ in occurrences]
        sources = list(set(occ['source'] for occ in occurrences))
        
        # Infer type from values
        types = [infer_type(v) for v in values]
        primary_type = max(set(types), key=types.count)
        
        # Calculate numeric ranges if applicable
        numeric_values = []
        for v in values:
            try:
                numeric_values.append(float(v))
            except ValueError:
                pass
        
        entry = {
            'type': primary_type,
            'sources': sources,
            'occurrences': len(occurrences),
            'confidence': 'verified' if len(sources) >= 3 else 'observed' if len(sources) >= 2 else 'inferred',
            'example_values': list(set(values))[:5]  # First 5 unique values
        }
        
        if numeric_values:
            entry['range'] = [min(numeric_values), max(numeric_values)]
        
        schema[template] = entry
    
    return schema


def analyze_schema(schema: Dict[str, Any]) -> Dict[str, Any]:
    """Generate statistics about the schema."""
    stats = {
        'total_properties': len(schema),
        'by_confidence': {
            'verified': 0,
            'observed': 0,
            'inferred': 0
        },
        'by_type': defaultdict(int),
        'by_category': defaultdict(int)
    }
    
    for template, entry in schema.items():
        stats['by_confidence'][entry['confidence']] += 1
        stats['by_type'][entry['type']] += 1
        
        # Categorize by prefix
        if template.startswith('_wing'):
            stats['by_category']['wings'] += 1
        elif template.startswith('_body'):
            stats['by_category']['bodies'] += 1
        elif template.startswith('_engn'):
            stats['by_category']['engines'] += 1
        elif template.startswith('_gear'):
            stats['by_category']['landing_gear'] += 1
        elif template.startswith('_prop') or template.startswith('_blad'):
            stats['by_category']['propellers'] += 1
        elif template.startswith('acf/'):
            stats['by_category']['aircraft_general'] += 1
        else:
            stats['by_category']['other'] += 1
    
    return stats


def main():
    parser = argparse.ArgumentParser(description='Extract ACF property schema')
    parser.add_argument('acf_files', nargs='+', help='ACF files to parse')
    parser.add_argument('--output', '-o', default='acf_schema.json', help='Output schema file')
    parser.add_argument('--stats', action='store_true', help='Show statistics')
    
    args = parser.parse_args()
    
    print(f"=== ACF Schema Extractor ===")
    print(f"Parsing {len(args.acf_files)} aircraft files...")
    
    schema = build_schema(args.acf_files)
    stats = analyze_schema(schema)
    
    # Save schema
    output_data = {
        'metadata': {
            'sources': [Path(f).name for f in args.acf_files],
            'total_properties': stats['total_properties'],
            'generated_by': 'acf_schema_extractor.py'
        },
        'statistics': stats,
        'schema': schema
    }
    
    with open(args.output, 'w') as f:
        json.dump(output_data, f, indent=2, default=str)
    
    print(f"\n=== Schema Statistics ===")
    print(f"Total properties: {stats['total_properties']}")
    print(f"\nBy confidence:")
    for level, count in stats['by_confidence'].items():
        print(f"  {level}: {count}")
    print(f"\nBy category:")
    for cat, count in sorted(stats['by_category'].items(), key=lambda x: -x[1]):
        print(f"  {cat}: {count}")
    
    print(f"\nSchema saved to: {args.output}")


if __name__ == '__main__':
    main()
