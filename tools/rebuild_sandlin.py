#!/usr/bin/env python3
"""
Rebuild Sandlin Goat from ASK 21 Template

Uses the robust Laminar Research ASK 21 glider as a base to create the Sandlin Goat.
This ensures valid "glider" internal properties while applying Sandlin geometry.

Mappings:
- ASK 21 Wing 0 -> Sandlin Main Wing (Wing 0)
- ASK 21 Wing 8 -> Sandlin H-Stab (Wing 1)  <-- using 'Wing 8' slot if 1 is used, or remapping.
  ACTUALLY: We will clear all wings and create 0, 1, 2 fresh from the text block structure.
"""

import os
from pathlib import Path

TEMPLATE_ACF = "/xplane/x-plane/X-Plane12/Aircraft/Laminar Research/Schleicher ASK 21/ASK21.acf"
OUTPUT_ACF = "/xplane/x-plane/X-Plane12/Aircraft/HS_Trident/Sandlin_Goat/Sandlin_Goat.acf"

# Sandlin Specs (Imperial for X-Plane)
# Main Wing: 36ft span (18ft semi), 5ft chord. Pos: 0, 5, -6
# H-Stab: 10ft span (5ft semi), 2.5ft chord. Pos: 0, 3, -14.5
# V-Stab: 5ft span (2.5ft semi), 2.3ft chord. Pos: 0, 4, -15.4

def rebuild():
    with open(TEMPLATE_ACF, 'r', errors='ignore') as f:
        lines = f.readlines()
    
    new_lines = []
    
    # 1. Strip all existing geometry and engine related properties
    # We want a clean slate for wings, bodies, weights, and engines
    skip_prefixes = [
        'P _wing/', 'P _body/', 'P _gear/', 'P _obja/', 'P _slid/', 'P _sbrk/',
        'P acf/_num_engn', 'P acf/_num_prop', 'P acf/_is_glider',
        'P acf/_Vne_kts', 'P acf/_Vso_kts', 'P acf/_Vs_kts', 'P acf/_Vno_kts',
        'P acf/_weight_empty', 'P acf/_weight_max', 'P acf/_r_gyr'
    ]
    
    for line in lines:
        if not any(line.startswith(p) for p in skip_prefixes):
            new_lines.append(line)
            
    # 2. Inject PURE GLIDER Core Properties
    new_lines.append("P acf/_is_glider 1\n")
    new_lines.append("P acf/_num_engn 0\n")
    new_lines.append("P acf/_num_prop 0\n")
    
    # 3. Inject Speeds (Sandlin Specs)
    new_lines.append("P acf/_Vso_kts 19.0\n")
    new_lines.append("P acf/_Vs_kts 19.0\n")
    new_lines.append("P acf/_Vno_kts 35.0\n")
    new_lines.append("P acf/_Vne_kts 39.0\n")
    
    # 4. Inject Weights (Imperial)
    new_lines.append("P acf/_weight_empty 141.0\n")
    new_lines.append("P acf/_weight_max 300.0\n")
    new_lines.append("P acf/_r_gyr_pitch 4.5\n")
    new_lines.append("P acf/_r_gyr_roll 5.0\n")
    new_lines.append("P acf/_r_gyr_yaw 5.0\n")

    # 5. Inject Geometry (Sandlin Goat)
    # Wing 0: Main Wing (Parasol)
    new_lines.append("P _wing/0/_descrip Main Wing\n")
    new_lines.append("P _wing/0/_semilen_SEG 18.0\n")
    new_lines.append("P _wing/0/_Croot 5.0\n")
    new_lines.append("P _wing/0/_Ctip 5.0\n")
    new_lines.append("P _wing/0/_part_y 5.0\n") # 5ft Up
    new_lines.append("P _wing/0/_part_z -6.0\n") # 6ft Back
    new_lines.append("P _wing/0/_afl_file_1 NACA 4412.afl\n")
    new_lines.append("P _wing/0/_afl_file_2 NACA 4412.afl\n")
    
    # Wing 1: H-Stab
    new_lines.append("P _wing/1/_descrip H-Stab\n")
    new_lines.append("P _wing/1/_semilen_SEG 5.0\n")
    new_lines.append("P _wing/1/_Croot 2.6\n")
    new_lines.append("P _wing/1/_part_z -14.5\n")
    
    # Wing 2: V-Stab
    new_lines.append("P _wing/2/_descrip V-Stab\n")
    new_lines.append("P _wing/2/_semilen_SEG 2.6\n")
    new_lines.append("P _wing/2/_dihed1 90.0\n")
    new_lines.append("P _wing/2/_part_z -15.4\n")

    # 6. Append OBJ Attachments (Sections)
    # This ensures they are there upon loading
    new_lines.append("P _obja/0/_file Sandlin_Goat_fuselage.obj\n")
    new_lines.append("P _obja/1/_file Sandlin_Goat_wing.obj\n")
    new_lines.append("P _obja/1/_xyz/1 5.0\n")
    new_lines.append("P _obja/1/_xyz/2 -6.0\n")
    new_lines.append("P _obja/2/_file Sandlin_Goat_tail.obj\n")

    with open(OUTPUT_ACF, 'w') as f:
        f.writelines(new_lines)
    
    print(f"✅ SUCCESS: Created clean Glider ACF at {OUTPUT_ACF}")
    print("   - Base: ASK 21 (Laminar Glider Template)")
    print("   - Engines: 0 (Pure Glider Strategy)")
    print("   - Speeds: Vne=39, Vso=19")
    print("   - Weights: 141 lbs")
    
    print(f"Created: {OUTPUT_ACF}")
    print("Base: ASK 21 Glider")
    print("Geometry: Sandlin Goat Specs")

if __name__ == "__main__":
    rebuild()
