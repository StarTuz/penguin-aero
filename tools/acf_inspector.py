#!/usr/bin/env python3
"""
ACF Body Inspector

Analyzes X-Plane ACF files to determine which native Plane Maker
geometry (bodies, wings) is actually defined.

This helps diagnose "invisible aircraft" issues where OBJ files exist
but no native geometry is defined for rendering.

Usage:
    python acf_inspector.py aircraft.acf
    python acf_inspector.py --compare working.acf broken.acf
"""

import re
import sys
import argparse
from pathlib import Path
from typing import Dict, List, Any, Tuple
from collections import defaultdict


class ACFInspector:
    """Inspects ACF files for native Plane Maker geometry definitions."""
    
    # Body slots in Plane Maker (0-19)
    MAX_BODIES = 20
    
    # Wing slots (0-56 covers main wings + misc wings)
    MAX_WINGS = 57
    
    def __init__(self, acf_path: str):
        self.acf_path = Path(acf_path)
        self.properties = {}
        self.bodies = {}
        self.wings = {}
        self.objects = {}
        self.parse()
    
    def parse(self):
        """Parse all P lines from ACF file."""
        with open(self.acf_path, 'r', errors='ignore') as f:
            for line in f:
                if line.startswith('P '):
                    parts = line.strip().split(' ', 2)
                    if len(parts) >= 3:
                        prop, value = parts[1], parts[2]
                        self.properties[prop] = value
        
        self._extract_bodies()
        self._extract_wings()
        self._extract_objects()
    
    def _extract_bodies(self):
        """Extract body definitions."""
        for i in range(self.MAX_BODIES):
            body = {
                'index': i,
                'enabled': False,
                'radius': 0.0,
                'length': 0.0,
                'sections': 0,
                'type': 'unknown'
            }
            
            prefix = f'_body/{i}/'
            
            # Check various body properties
            for prop, value in self.properties.items():
                if not prop.startswith(prefix):
                    continue
                
                try:
                    if '_r_body' in prop:
                        body['radius'] = max(body['radius'], abs(float(value)))
                    elif '_l_body' in prop or '_z_body' in prop:
                        body['length'] = max(body['length'], abs(float(value)))
                    elif '_is_fuse' in prop:
                        body['type'] = 'fuselage' if float(value) > 0 else 'nacelle'
                    elif '_body_x' in prop or '_body_y' in prop or '_body_z' in prop:
                        # Has section data
                        body['sections'] += 1
                except ValueError:
                    pass
            
            # Consider body "defined" if it has radius or length
            if body['radius'] > 0.01 or body['length'] > 0.01:
                body['enabled'] = True
                self.bodies[i] = body
    
    def _extract_wings(self):
        """Extract wing definitions."""
        for i in range(self.MAX_WINGS):
            wing = {
                'index': i,
                'enabled': False,
                'semi_span': 0.0,
                'root_chord': 0.0,
                'tip_chord': 0.0,
                'sweep': 0.0,
                'dihedral': 0.0,
                'is_left': True,
                'name': f'Wing {i}'
            }
            
            prefix = f'_wing/{i}/'
            
            for prop, value in self.properties.items():
                if not prop.startswith(prefix):
                    continue
                
                try:
                    if '_semilen_SEG' in prop:
                        wing['semi_span'] = float(value)
                    elif '_Croot' in prop:
                        wing['root_chord'] = float(value)
                    elif '_Ctip' in prop:
                        wing['tip_chord'] = float(value)
                    elif '_sweep' in prop:
                        wing['sweep'] = float(value)
                    elif '_dihed' in prop:
                        wing['dihedral'] = float(value)
                    elif '_is_left' in prop:
                        wing['is_left'] = float(value) > 0
                except ValueError:
                    pass
            
            # Wing categories
            if i == 0:
                wing['name'] = 'Main Wing'
            elif i == 1:
                wing['name'] = 'H-Stab'
            elif i == 2:
                wing['name'] = 'V-Stab'
            elif i <= 10:
                wing['name'] = f'Misc Wing {i}'
            
            # Wing is "defined" if it has span
            if wing['semi_span'] > 0.01:
                wing['enabled'] = True
                self.wings[i] = wing
    
    def _extract_objects(self):
        """Extract attached OBJ files."""
        for prop, value in self.properties.items():
            if '_obja/' in prop and '_file' in prop:
                try:
                    idx = int(prop.split('/')[1])
                    if value.strip():
                        self.objects[idx] = value.strip()
                except (ValueError, IndexError):
                    pass
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of defined geometry."""
        return {
            'file': str(self.acf_path.name),
            'bodies_defined': len(self.bodies),
            'wings_defined': len(self.wings),
            'objects_attached': len(self.objects),
            'has_fuselage': any(b['type'] == 'fuselage' for b in self.bodies.values()),
            'has_main_wing': 0 in self.wings,
            'has_hstab': 1 in self.wings,
            'has_vstab': 2 in self.wings
        }
    
    def print_report(self):
        """Print detailed inspection report."""
        print("=" * 60)
        print(f"ACF INSPECTION: {self.acf_path.name}")
        print("=" * 60)
        
        summary = self.get_summary()
        
        # Overall status
        if summary['has_fuselage'] and summary['has_main_wing']:
            print("✅ STATUS: Aircraft has native geometry (should render)")
        else:
            print("❌ STATUS: Missing native geometry (will NOT render)")
            if not summary['has_fuselage']:
                print("   → No fuselage defined in Bodies")
            if not summary['has_main_wing']:
                print("   → No main wing defined in Wings")
        
        print()
        
        # Bodies
        print(f"BODIES ({len(self.bodies)} defined)")
        print("-" * 40)
        if self.bodies:
            for idx, body in sorted(self.bodies.items()):
                print(f"  Body {idx}: {body['type']}, r={body['radius']:.2f}ft, len={body['length']:.2f}ft")
        else:
            print("  ⚠️  No bodies defined!")
        
        print()
        
        # Wings
        print(f"WINGS ({len(self.wings)} defined)")
        print("-" * 40)
        if self.wings:
            for idx, wing in sorted(self.wings.items()):
                print(f"  Wing {idx} ({wing['name']}): span={wing['semi_span']:.2f}ft, "
                      f"root={wing['root_chord']:.2f}ft, tip={wing['tip_chord']:.2f}ft, "
                      f"sweep={wing['sweep']:.1f}°, dihed={wing['dihedral']:.1f}°")
        else:
            print("  ⚠️  No wings defined!")
        
        print()
        
        # Objects
        print(f"ATTACHED OBJECTS ({len(self.objects)} files)")
        print("-" * 40)
        if self.objects:
            for idx, obj_file in sorted(self.objects.items()):
                print(f"  [{idx}] {obj_file}")
        else:
            print("  (none)")
        
        print()


def compare_acfs(working_path: str, broken_path: str):
    """Compare a working ACF to a broken one."""
    print("=" * 60)
    print("ACF COMPARISON")
    print("=" * 60)
    
    working = ACFInspector(working_path)
    broken = ACFInspector(broken_path)
    
    ws = working.get_summary()
    bs = broken.get_summary()
    
    print(f"\n{'Category':<25} {'Working (' + ws['file'] + ')':<20} {'Broken (' + bs['file'] + ')':<20}")
    print("-" * 65)
    print(f"{'Bodies defined':<25} {ws['bodies_defined']:<20} {bs['bodies_defined']:<20}")
    print(f"{'Wings defined':<25} {ws['wings_defined']:<20} {bs['wings_defined']:<20}")
    print(f"{'Objects attached':<25} {ws['objects_attached']:<20} {bs['objects_attached']:<20}")
    print(f"{'Has fuselage':<25} {'✅' if ws['has_fuselage'] else '❌':<20} {'✅' if bs['has_fuselage'] else '❌':<20}")
    print(f"{'Has main wing':<25} {'✅' if ws['has_main_wing'] else '❌':<20} {'✅' if bs['has_main_wing'] else '❌':<20}")
    print(f"{'Has H-stab':<25} {'✅' if ws['has_hstab'] else '❌':<20} {'✅' if bs['has_hstab'] else '❌':<20}")
    print(f"{'Has V-stab':<25} {'✅' if ws['has_vstab'] else '❌':<20} {'✅' if bs['has_vstab'] else '❌':<20}")
    
    print("\n" + "=" * 60)
    print("DIAGNOSIS")
    print("=" * 60)
    
    issues = []
    if bs['bodies_defined'] == 0:
        issues.append("No bodies defined - need to create fuselage in Plane Maker → Standard → Bodies")
    if bs['wings_defined'] == 0:
        issues.append("No wings defined - need to create wing in Plane Maker → Standard → Wings")
    if ws['objects_attached'] > 0 and bs['objects_attached'] > 0:
        print(f"Both have OBJ attachments, but working has {ws['bodies_defined']} bodies vs {bs['bodies_defined']}")
    
    if issues:
        print("\n❌ ISSUES FOUND:")
        for i, issue in enumerate(issues, 1):
            print(f"   {i}. {issue}")
    else:
        print("\n✅ No obvious structural differences found")
    
    print()


def main():
    parser = argparse.ArgumentParser(description='ACF Body Inspector')
    parser.add_argument('acf', nargs='?', help='ACF file to inspect')
    parser.add_argument('--compare', '-c', nargs=2, metavar=('WORKING', 'BROKEN'),
                        help='Compare working ACF to broken ACF')
    
    args = parser.parse_args()
    
    if args.compare:
        compare_acfs(args.compare[0], args.compare[1])
    elif args.acf:
        inspector = ACFInspector(args.acf)
        inspector.print_report()
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
