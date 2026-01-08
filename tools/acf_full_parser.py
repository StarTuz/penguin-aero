#!/usr/bin/env python3
"""
ACF Full Parser

Complete structural analysis of X-Plane ACF files.
Extracts schema, counts, sections, and required properties.

Usage:
    python acf_full_parser.py analyze aircraft.acf
    python acf_full_parser.py schema aircraft.acf --output schema.json
    python acf_full_parser.py compare good.acf broken.acf
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Dict, List, Set, Any, Tuple
from collections import defaultdict
from dataclasses import dataclass, field, asdict
import re


@dataclass
class ACFSection:
    """A section in the ACF file (e.g., _wing/0/, _gear/1/)"""
    prefix: str
    index: int
    property_count: int
    properties: Dict[str, Any] = field(default_factory=dict)
    
    
@dataclass
class ACFSchema:
    """Complete schema extracted from ACF file."""
    version: str
    total_properties: int
    sections: Dict[str, List[int]] = field(default_factory=dict)  # prefix -> indices
    section_properties: Dict[str, Set[str]] = field(default_factory=dict)  # prefix -> property names
    count_properties: Dict[str, int] = field(default_factory=dict)  # path -> count value
    required_prefixes: List[str] = field(default_factory=list)


class ACFParser:
    """Full ACF file parser with structural analysis."""
    
    def __init__(self, acf_path: str):
        self.acf_path = Path(acf_path)
        self.version = ""
        self.properties: Dict[str, Any] = {}
        self.sections: Dict[str, Dict[int, ACFSection]] = defaultdict(dict)
        self.counts: Dict[str, int] = {}
        
    def parse(self) -> 'ACFParser':
        """Parse the ACF file completely."""
        with open(self.acf_path, 'r', errors='ignore') as f:
            lines = f.readlines()
        
        # Parse header
        for i, line in enumerate(lines[:10]):
            if 'version' in line.lower():
                self.version = line.strip()
                break
        
        # Parse properties
        for line in lines:
            if not line.startswith('P '):
                continue
            
            parts = line.strip().split(' ', 2)
            if len(parts) < 3:
                continue
            
            prop_path = parts[1]
            prop_value = parts[2]
            
            self.properties[prop_path] = prop_value
            
            # Extract section info
            self._analyze_property(prop_path, prop_value)
        
        return self
    
    def _analyze_property(self, path: str, value: str):
        """Analyze a property for section membership."""
        # Pattern: _section/index/property
        match = re.match(r'^(_[a-zA-Z]+)/(\d+)/(.+)$', path)
        if match:
            prefix, index, prop_name = match.groups()
            index = int(index)
            
            if index not in self.sections[prefix]:
                self.sections[prefix][index] = ACFSection(
                    prefix=prefix,
                    index=index,
                    property_count=0
                )
            
            self.sections[prefix][index].property_count += 1
            self.sections[prefix][index].properties[prop_name] = value
        
        # Track count properties
        if path.endswith('/count'):
            try:
                self.counts[path] = int(value)
            except:
                pass
    
    def get_schema(self) -> ACFSchema:
        """Extract schema from parsed ACF."""
        schema = ACFSchema(
            version=self.version,
            total_properties=len(self.properties)
        )
        
        # Extract section indices
        for prefix, indices in self.sections.items():
            schema.sections[prefix] = sorted(indices.keys())
            
            # Collect all property names used in this section
            all_props = set()
            for section in indices.values():
                all_props.update(section.properties.keys())
            schema.section_properties[prefix] = all_props
        
        schema.count_properties = dict(self.counts)
        
        # Identify required prefixes (those with actual data)
        for prefix, indices in self.sections.items():
            if indices:
                # Check if any section has non-trivial data
                for section in indices.values():
                    if section.property_count > 10:  # Arbitrary threshold
                        if prefix not in schema.required_prefixes:
                            schema.required_prefixes.append(prefix)
                        break
        
        return schema
    
    def get_section_summary(self) -> Dict[str, Any]:
        """Get summary of sections and their indices."""
        summary = {}
        for prefix, indices in self.sections.items():
            summary[prefix] = {
                'indices': sorted(indices.keys()),
                'count': len(indices),
                'total_properties': sum(s.property_count for s in indices.values())
            }
        return summary
    
    def extract_wing_data(self) -> List[Dict[str, Any]]:
        """Extract wing-specific data for analysis."""
        wings = []
        
        for idx in sorted(self.sections.get('_wing', {}).keys()):
            section = self.sections['_wing'][idx]
            props = section.properties
            
            wing_data = {
                'index': idx,
                'semi_length': props.get('_semilen_SEG', 'N/A'),
                'root_chord': props.get('_Croot', 'N/A'),
                'tip_chord': props.get('_Ctip', 'N/A'),
                'part_x': props.get('_part_x', 'N/A'),
                'part_y': props.get('_part_y', 'N/A'),
                'part_z': props.get('_part_z', 'N/A'),
                'sweep': props.get('_sweep_design', 'N/A'),
                'dihedral': props.get('_dihed1', 'N/A'),
                'property_count': section.property_count
            }
            wings.append(wing_data)
        
        return wings


def analyze_acf(acf_path: str):
    """Full analysis of an ACF file."""
    parser = ACFParser(acf_path)
    parser.parse()
    
    print(f"ACF Analysis: {Path(acf_path).name}")
    print("=" * 60)
    print(f"Version: {parser.version}")
    print(f"Total Properties: {len(parser.properties)}")
    print()
    
    # Section summary
    print("SECTIONS:")
    print("-" * 40)
    summary = parser.get_section_summary()
    for prefix, info in sorted(summary.items()):
        print(f"  {prefix}: indices {info['indices'][:5]}{'...' if len(info['indices']) > 5 else ''} ({info['count']} items, {info['total_properties']} props)")
    
    # Wing analysis
    print()
    print("WING DATA:")
    print("-" * 40)
    wings = parser.extract_wing_data()
    for wing in wings:
        print(f"  Wing {wing['index']}: semi={wing['semi_length']}, root={wing['root_chord']}, tip={wing['tip_chord']}")
        print(f"          pos=({wing['part_x']}, {wing['part_y']}, {wing['part_z']})")
    
    return parser


def compare_acfs(good_path: str, broken_path: str):
    """Compare two ACF files to find structural differences."""
    good = ACFParser(good_path).parse()
    broken = ACFParser(broken_path).parse()
    
    print(f"Comparing:")
    print(f"  Good: {Path(good_path).name} ({len(good.properties)} props)")
    print(f"  Broken: {Path(broken_path).name} ({len(broken.properties)} props)")
    print()
    
    # Section comparison
    good_sections = set(good.sections.keys())
    broken_sections = set(broken.sections.keys())
    
    missing_sections = good_sections - broken_sections
    if missing_sections:
        print("MISSING SECTIONS in broken:")
        for s in missing_sections:
            print(f"  {s}")
    
    # Wing comparison
    good_wings = good.extract_wing_data()
    broken_wings = broken.extract_wing_data()
    
    print()
    print("WING COMPARISON:")
    print("-" * 40)
    for i, (gw, bw) in enumerate(zip(good_wings, broken_wings)):
        if gw['semi_length'] != bw['semi_length'] or gw['root_chord'] != bw['root_chord']:
            print(f"  Wing {i} DIFFERS:")
            print(f"    Good:   semi={gw['semi_length']}, root={gw['root_chord']}")
            print(f"    Broken: semi={bw['semi_length']}, root={bw['root_chord']}")


def export_schema(acf_path: str, output_path: str):
    """Export ACF schema to JSON."""
    parser = ACFParser(acf_path)
    parser.parse()
    schema = parser.get_schema()
    
    # Convert sets to lists for JSON
    schema_dict = asdict(schema)
    schema_dict['section_properties'] = {k: list(v) for k, v in schema.section_properties.items()}
    
    with open(output_path, 'w') as f:
        json.dump(schema_dict, f, indent=2)
    
    print(f"Schema exported to: {output_path}")


def main():
    parser = argparse.ArgumentParser(description='ACF Full Parser')
    subparsers = parser.add_subparsers(dest='command')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze ACF structure')
    analyze_parser.add_argument('acf', help='ACF file')
    
    # Schema command
    schema_parser = subparsers.add_parser('schema', help='Export schema')
    schema_parser.add_argument('acf', help='ACF file')
    schema_parser.add_argument('--output', '-o', default='acf_schema.json')
    
    # Compare command
    compare_parser = subparsers.add_parser('compare', help='Compare two ACFs')
    compare_parser.add_argument('good', help='Working ACF')
    compare_parser.add_argument('broken', help='Broken ACF')
    
    args = parser.parse_args()
    
    if args.command == 'analyze':
        analyze_acf(args.acf)
    elif args.command == 'schema':
        export_schema(args.acf, args.output)
    elif args.command == 'compare':
        compare_acfs(args.good, args.broken)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
