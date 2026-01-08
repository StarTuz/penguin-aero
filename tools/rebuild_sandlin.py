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
OUTPUT_ACF = "/xplane/x-plane/X-Plane12/Aircraft/HS_Trident/Sandlin_Goat/Sandlin_Goat_glider.acf"

# Sandlin Specs (Imperial for X-Plane)
# Main Wing: 36ft span (18ft semi), 5ft chord. Pos: 0, 5, -6
# H-Stab: 10ft span (5ft semi), 2.5ft chord. Pos: 0, 3, -14.5
# V-Stab: 5ft span (2.5ft semi), 2.3ft chord. Pos: 0, 4, -15.4

def rebuild():
    with open(TEMPLATE_ACF, 'r', errors='ignore') as f:
        lines = f.readlines()
    
    new_lines = []
    
    # Sections to keep/map
    # We will keep header/global props
    # We will FILTER OUT existing _wing/* and _body/* and _gear/* to replace them cleanly
    # EXCEPT we might want to keep some "glider" defaults? 
    # No, safer to remove specific geometry sections and append new ones.
    
    # However, X-Plane text format is effectively a list of properties.
    # Order matters for sections.
    
    skip_sections = ['_wing/', '_body/', '_gear/', '_obja/', '_slid/', '_sbrk/']
    
    # 1. Pass through all global properties, skip geometry
    for line in lines:
        is_geometry = any(s in line for s in skip_sections)
        if not is_geometry:
            new_lines.append(line)
            
    # 2. Append NEW Geometry
    
    # --- BODIES ---
    # Single fuselage
    new_lines.append("P _body/0/_descrip fuselage\n")
    new_lines.append("P _body/0/_bot_s1 0.0\n")
    new_lines.append("P _body/0/_bot_s2 1.0\n") 
    new_lines.append("P _body/0/_bot_t1 0.0\n")
    new_lines.append("P _body/0/_bot_t2 1.0\n")
    # Basic tube shape
    for i in range(20):
        new_lines.append(f"P _body/0/_geo_xyz/0,{i},0 -0.5\n") # Width
        new_lines.append(f"P _body/0/_geo_xyz/0,{i},1 0.0\n") # Height (bottom)
        new_lines.append(f"P _body/0/_geo_xyz/0,{i},2 {2.0 - i}\n") # Length
        new_lines.append(f"P _body/0/_geo_xyz/1,{i},0 0.5\n") # Width
        new_lines.append(f"P _body/0/_geo_xyz/1,{i},1 2.0\n") # Height (top)
        new_lines.append(f"P _body/0/_geo_xyz/1,{i},2 {2.0 - i}\n") # Length

    # --- WINGS ---
    
    # Wing 0: Main Wing
    prefix = "_wing/0/"
    new_lines.append(f"P {prefix}_descrip Main Wing\n")
    new_lines.append(f"P {prefix}_semilen_SEG 18.04\n") # 18ft semi-span
    new_lines.append(f"P {prefix}_Croot 5.25\n")
    new_lines.append(f"P {prefix}_Ctip 4.25\n")
    new_lines.append(f"P {prefix}_part_x 0.0\n")
    new_lines.append(f"P {prefix}_part_y 5.0\n") # 5ft up (Parasol)
    new_lines.append(f"P {prefix}_part_z -6.0\n") # 6ft back
    new_lines.append(f"P {prefix}_dihed1 3.0\n")
    new_lines.append(f"P {prefix}_sweep_design 0.0\n")
    new_lines.append(f"P {prefix}_incidence 2.0\n")
    new_lines.append(f"P {prefix}_afl_file_1 NACA 4412.afl\n") # Standard glider airfoil
    new_lines.append(f"P {prefix}_afl_file_2 NACA 4412.afl\n")
    new_lines.append(f"P {prefix}_els 10\n") # 10 elements

    # Wing 1: H-Stab
    prefix = "_wing/1/"
    new_lines.append(f"P {prefix}_descrip H-Stab\n")
    new_lines.append(f"P {prefix}_semilen_SEG 5.0\n") # 10ft span
    new_lines.append(f"P {prefix}_Croot 2.6\n")
    new_lines.append(f"P {prefix}_Ctip 2.0\n")
    new_lines.append(f"P {prefix}_part_x 0.0\n")
    new_lines.append(f"P {prefix}_part_y 3.0\n")
    new_lines.append(f"P {prefix}_part_z -14.5\n")
    new_lines.append(f"P {prefix}_dihed1 0.0\n")
    new_lines.append(f"P {prefix}_afl_file_1 NACA 0009.afl\n")
    new_lines.append(f"P {prefix}_els 5\n")

    # Wing 2: V-Stab
    prefix = "_wing/2/"
    new_lines.append(f"P {prefix}_descrip V-Stab\n")
    new_lines.append(f"P {prefix}_semilen_SEG 2.6\n") # 5ft high
    new_lines.append(f"P {prefix}_Croot 2.3\n")
    new_lines.append(f"P {prefix}_Ctip 1.6\n")
    new_lines.append(f"P {prefix}_part_x 0.0\n")
    new_lines.append(f"P {prefix}_part_y 4.0\n")
    new_lines.append(f"P {prefix}_part_z -15.4\n")
    new_lines.append(f"P {prefix}_dihed1 90.0\n") # Vertical
    new_lines.append(f"P {prefix}_afl_file_1 NACA 0009.afl\n")
    new_lines.append(f"P {prefix}_els 5\n")

    # --- GEAR ---
    # Simple tricycle
    for i in range(3):
        prefix = f"_gear/{i}/"
        new_lines.append(f"P {prefix}_gear_x {0.0 if i==0 else (-2.0 if i==1 else 2.0)}\n") # Nose, Left, Right
        new_lines.append(f"P {prefix}_gear_y -2.0\n")
        new_lines.append(f"P {prefix}_gear_z { -5.0 if i==0 else -8.0}\n")
        new_lines.append(f"P {prefix}_tire_r 0.5\n")
        new_lines.append(f"P {prefix}_gear_type 0\n") # Wheel

    with open(OUTPUT_ACF, 'w') as f:
        f.writelines(new_lines)
    
    print(f"Created: {OUTPUT_ACF}")
    print("Base: ASK 21 Glider")
    print("Geometry: Sandlin Goat Specs")

if __name__ == "__main__":
    rebuild()
