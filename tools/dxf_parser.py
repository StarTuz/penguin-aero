#!/usr/bin/env python3
"""
DXF Blueprint Parser for X-Plane Aircraft Development

Parses DXF files to extract geometry coordinates for accurate aircraft positioning.
Outputs measurements that can be used to update YAML configs.

Usage:
    python dxf_parser.py input.dxf [--scale 250]
"""

import sys
import re
from pathlib import Path
from typing import Dict, List, Tuple


def parse_dxf(filepath: str) -> Dict:
    """Parse DXF file and extract geometry entities."""
    
    with open(filepath, 'r', errors='ignore') as f:
        content = f.read()
    
    result = {
        'layers': [],
        'bounds': {'min_x': float('inf'), 'max_x': float('-inf'),
                   'min_y': float('inf'), 'max_y': float('-inf')},
        'entities': {'lines': 0, 'polylines': 0, 'splines': 0, 'arcs': 0, 'circles': 0},
        'coordinates': []
    }
    
    # Extract layer names
    layer_pattern = r'LAYER\s+2\s+(\w+)'
    layers = re.findall(r'^\s*8\s*\n\s*(\S+)', content, re.MULTILINE)
    result['layers'] = list(set(layers))
    
    # Extract coordinates from entities (group code 10/20/30 for X/Y/Z)
    lines = content.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # X coordinate (group code 10, 11, 12, 13)
        if line in ['10', '11', '12', '13']:
            try:
                x = float(lines[i+1].strip())
                # Filter extreme values (uninitialized DXF data)
                if abs(x) > 1e10:
                    i += 1
                    continue
                # Look for Y coordinate
                if i + 3 < len(lines) and lines[i+2].strip() in ['20', '21', '22', '23']:
                    y = float(lines[i+3].strip())
                    if abs(y) > 1e10:
                        i += 1
                        continue
                    result['coordinates'].append((x, y))
                    result['bounds']['min_x'] = min(result['bounds']['min_x'], x)
                    result['bounds']['max_x'] = max(result['bounds']['max_x'], x)
                    result['bounds']['min_y'] = min(result['bounds']['min_y'], y)
                    result['bounds']['max_y'] = max(result['bounds']['max_y'], y)
            except (ValueError, IndexError):
                pass
        
        # Count entity types
        if line == 'LINE':
            result['entities']['lines'] += 1
        elif line == 'POLYLINE' or line == 'LWPOLYLINE':
            result['entities']['polylines'] += 1
        elif line == 'SPLINE':
            result['entities']['splines'] += 1
        elif line == 'ARC':
            result['entities']['arcs'] += 1
        elif line == 'CIRCLE':
            result['entities']['circles'] += 1
        
        i += 1
    
    return result


def calculate_scale(bounds: Dict, known_length_m: float = 34.98) -> float:
    """Calculate scale factor from bounding box and known dimension."""
    width = bounds['max_x'] - bounds['min_x']
    height = bounds['max_y'] - bounds['min_y']
    
    # Assume the longer dimension is the fuselage length
    max_dim = max(width, height)
    
    # Scale: DXF units per meter
    scale = max_dim / known_length_m
    return scale


def main():
    if len(sys.argv) < 2:
        print("Usage: python dxf_parser.py input.dxf")
        sys.exit(1)
    
    filepath = sys.argv[1]
    print(f"Parsing DXF: {filepath}")
    
    result = parse_dxf(filepath)
    
    print(f"\n=== DXF Analysis ===")
    print(f"Layers found: {len(result['layers'])}")
    for layer in sorted(result['layers'])[:20]:
        print(f"  - {layer}")
    
    print(f"\nEntities:")
    for entity, count in result['entities'].items():
        if count > 0:
            print(f"  {entity}: {count}")
    
    print(f"\nBounding Box (DXF units):")
    print(f"  X: {result['bounds']['min_x']:.2f} to {result['bounds']['max_x']:.2f}")
    print(f"  Y: {result['bounds']['min_y']:.2f} to {result['bounds']['max_y']:.2f}")
    
    width = result['bounds']['max_x'] - result['bounds']['min_x']
    height = result['bounds']['max_y'] - result['bounds']['min_y']
    print(f"  Width: {width:.2f}, Height: {height:.2f}")
    
    # Calculate scale assuming Trident length = 34.98m
    scale = calculate_scale(result['bounds'], 34.98)
    print(f"\nEstimated Scale: 1 DXF unit = {1/scale:.4f} meters")
    print(f"  (assuming longest dimension is 34.98m fuselage)")
    
    print(f"\nTotal coordinate points: {len(result['coordinates'])}")


if __name__ == '__main__':
    main()
