#!/usr/bin/env python3
"""
ACF Wing Position Fixer

Fixes wing geometry positions based on actual aircraft specifications.
For Sandlin Goat: 5.21m fuselage, 11m wingspan parasol wing.

Usage:
    python fix_wing_positions.py aircraft.acf --output fixed.acf
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime


def fix_sandlin_goat_positions(acf_path: str, output_path: str = None):
    """Fix wing positions for Sandlin Goat."""
    
    # Sandlin Goat specifications (see sandlin_goat.yaml):
    # - Fuselage length: 5.21m = 17.09ft
    # - Wing span: 11m = 36ft (semi-span 5.5m = 18ft each side)
    # - Parasol wing: mounted HIGH above cockpit
    
    # Proper positions per Ellie's guidance:
    # Wing 0 (Main): At ~40% fuselage, height ~5ft for parasol
    # Wing 1 (H-Stab): At ~85% fuselage, low height
    # Wing 2 (V-Stab): At ~90% fuselage, vertical
    
    fuse_length_ft = 17.09
    
    fixes = {
        # Main wing - 40% back, 5ft up (parasol), centered
        "_wing/0/_part_x": "0.000000",
        "_wing/0/_part_y": "5.000000",  # 5ft up for parasol (was 4.9)
        "_wing/0/_part_z": f"{-fuse_length_ft * 0.35:.6f}",  # ~6ft back from nose
        "_wing/0/_semilen_SEG": "18.044620",  # 18ft semi-span (correct)
        "_wing/0/_Croot": "5.249344",  # ~1.6m chord
        "_wing/0/_Ctip": "4.265092",  # ~1.3m chord
        "_wing/0/_dihed1": "5.000000",  # 5° dihedral for stability
        "_wing/0/_incidence": "3.000000",  # 3° incidence
        
        # H-Stab - 85% back, 3ft up
        "_wing/1/_part_x": "0.000000",
        "_wing/1/_part_y": "3.000000",  # 3ft up (was 0.98)
        "_wing/1/_part_z": f"{-fuse_length_ft * 0.85:.6f}",  # ~14.5ft back (was -14.76)
        "_wing/1/_semilen_SEG": "4.921260",  # ~1.5m semi-span
        "_wing/1/_Croot": "2.624672",  # ~0.8m chord
        "_wing/1/_Ctip": "1.968504",  # ~0.6m chord
        "_wing/1/_dihed1": "0.000000",
        "_wing/1/_incidence": "0.000000",
        
        # V-Stab - 90% back, 4ft up, vertical
        "_wing/2/_part_x": "0.000000",
        "_wing/2/_part_y": "4.000000",  # 4ft up (was 1.97)
        "_wing/2/_part_z": f"{-fuse_length_ft * 0.90:.6f}",  # ~15.4ft back (was -15.75)
        "_wing/2/_semilen_SEG": "2.624672",  # ~0.8m height
        "_wing/2/_Croot": "2.296588",  # ~0.7m chord
        "_wing/2/_Ctip": "1.640420",  # ~0.5m chord
        "_wing/2/_dihed1": "90.000000",  # VERTICAL
        "_wing/2/_sweep_design": "15.000000",  # 15° sweep
    }
    
    # Read original ACF
    with open(acf_path, 'r', errors='ignore') as f:
        lines = f.readlines()
    
    # Apply fixes
    modified = 0
    output_lines = []
    
    for line in lines:
        if line.startswith('P '):
            parts = line.strip().split(' ', 2)
            if len(parts) >= 2:
                prop = parts[1]
                if prop in fixes:
                    new_line = f"P {prop} {fixes[prop]}\n"
                    output_lines.append(new_line)
                    modified += 1
                    continue
        output_lines.append(line)
    
    # Write output
    if output_path is None:
        output_path = acf_path
    
    with open(output_path, 'w') as f:
        f.writelines(output_lines)
    
    print(f"Fixed wing positions in: {output_path}")
    print(f"Modified {modified} properties")
    
    return modified


def main():
    parser = argparse.ArgumentParser(description='Fix ACF Wing Positions')
    parser.add_argument('acf', help='ACF file to fix')
    parser.add_argument('--output', '-o', help='Output ACF path (default: overwrite)')
    
    args = parser.parse_args()
    
    fix_sandlin_goat_positions(args.acf, args.output)


if __name__ == '__main__':
    main()
