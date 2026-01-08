#!/usr/bin/env python3
"""
Blender Template Generator

Generates Blender Python scripts for X-Plane aircraft OBJ creation.
Per Viktor's recommendation: standard scene setup, XPlane2Blender validation.

Usage:
    python blender_template.py create "Sandlin Goat"
    python blender_template.py validate scene.blend
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime


# Blender Python script template for XPlane2Blender workflow
BLENDER_SCRIPT_TEMPLATE = '''# X-Plane Aircraft OBJ Creator - {aircraft_name}
# Generated: {timestamp}
# Requires: Blender 4.x + XPlane2Blender addon

import bpy
import os
from pathlib import Path

# ============================================================
# CONFIGURATION
# ============================================================

AIRCRAFT_NAME = "{aircraft_name}"
OUTPUT_DIR = r"{output_dir}"

# Standard X-Plane coordinate system:
# X = right, Y = up, Z = forward (towards tail)
# Origin: Aircraft reference point (pilot seat or CG)

# ============================================================
# SETUP FUNCTIONS
# ============================================================

def clear_scene():
    """Clear default Blender objects."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    
    # Remove orphan data
    for collection in bpy.data.collections:
        bpy.data.collections.remove(collection)

def setup_xplane_scene():
    """Configure scene for X-Plane export."""
    scene = bpy.context.scene
    
    # Set units to meters (X-Plane uses meters internally)
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    
    # Set frame rate (for animations)
    scene.render.fps = 30
    
    # Create layer collections for organization
    root_collection = scene.collection
    
    collections = [
        "Fuselage",
        "Wings", 
        "Tail",
        "Cockpit",
        "Landing_Gear",
        "Animations"
    ]
    
    for name in collections:
        col = bpy.data.collections.new(name)
        root_collection.children.link(col)
    
    print(f"Created {{len(collections)}} collections for organization")

def create_placeholder_geometry():
    """Create placeholder objects for aircraft components."""
    
    # Fuselage placeholder (cylinder)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.5, 
        depth=8.0,
        location=(0, 1, 4)  # Center of fuselage
    )
    fuselage = bpy.context.active_object
    fuselage.name = f"{{AIRCRAFT_NAME}}_fuselage"
    fuselage.rotation_euler = (1.5708, 0, 0)  # 90 degrees to align with Z
    bpy.data.collections["Fuselage"].objects.link(fuselage)
    bpy.context.scene.collection.objects.unlink(fuselage)
    
    # Wing placeholder (cube stretched)
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, 0.5, 2)
    )
    wing = bpy.context.active_object
    wing.name = f"{{AIRCRAFT_NAME}}_wing"
    wing.scale = (10, 0.1, 2)  # Wide, thin, medium depth
    bpy.data.collections["Wings"].objects.link(wing)
    bpy.context.scene.collection.objects.unlink(wing)
    
    # Tail placeholder
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, 1.5, 7)
    )
    tail = bpy.context.active_object
    tail.name = f"{{AIRCRAFT_NAME}}_tail"
    tail.scale = (3, 0.1, 1)
    bpy.data.collections["Tail"].objects.link(tail)
    bpy.context.scene.collection.objects.unlink(tail)
    
    print("Created placeholder geometry (replace with real models)")

def setup_materials():
    """Create basic PBR materials for X-Plane."""
    
    materials = [
        ("MAT_Fuselage", (0.8, 0.8, 0.8, 1.0)),  # Light gray
        ("MAT_Wing", (0.7, 0.7, 0.7, 1.0)),       # Medium gray
        ("MAT_Cockpit", (0.3, 0.3, 0.3, 1.0)),   # Dark gray
    ]
    
    for mat_name, base_color in materials:
        mat = bpy.data.materials.new(name=mat_name)
        mat.use_nodes = True
        
        principled = mat.node_tree.nodes.get('Principled BSDF')
        if principled:
            principled.inputs['Base Color'].default_value = base_color
            principled.inputs['Roughness'].default_value = 0.7
    
    print(f"Created {{len(materials)}} placeholder materials")

def validate_for_export():
    """Validate scene before X-Plane export."""
    issues = []
    
    # Check for objects without materials
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and len(obj.data.materials) == 0:
            issues.append(f"Object '{{obj.name}}' has no material assigned")
    
    # Check for non-triangulated meshes
    for obj in bpy.data.objects:
        if obj.type == 'MESH':
            for poly in obj.data.polygons:
                if len(poly.vertices) > 4:
                    issues.append(f"Object '{{obj.name}}' has n-gons (faces with >4 vertices)")
                    break
    
    # Check scale
    for obj in bpy.data.objects:
        if obj.type == 'MESH':
            if obj.scale != (1, 1, 1):
                issues.append(f"Object '{{obj.name}}' has unapplied scale")
    
    if issues:
        print("⚠️  Pre-export warnings:")
        for issue in issues:
            print(f"  - {{issue}}")
    else:
        print("✅ Scene ready for X-Plane export")
    
    return len(issues) == 0

def export_xplane_obj(obj_name: str):
    """Export selected object as X-Plane OBJ."""
    # This requires XPlane2Blender addon to be installed
    # https://github.com/X-Plane/XPlane2Blender
    
    output_path = Path(OUTPUT_DIR) / f"{{obj_name}}.obj"
    
    try:
        # Select the object
        bpy.ops.object.select_all(action='DESELECT')
        obj = bpy.data.objects.get(obj_name)
        if obj:
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            
            # XPlane2Blender export
            # Note: Requires addon to be enabled
            bpy.ops.export.xplane_obj(filepath=str(output_path))
            print(f"Exported: {{output_path}}")
            return True
    except Exception as e:
        print(f"Export failed: {{e}}")
        print("Ensure XPlane2Blender addon is installed and enabled")
    
    return False

# ============================================================
# MAIN EXECUTION
# ============================================================

def main():
    print(f"Setting up X-Plane scene for {{AIRCRAFT_NAME}}")
    print("=" * 50)
    
    # Clear and setup
    clear_scene()
    setup_xplane_scene()
    create_placeholder_geometry()
    setup_materials()
    
    print()
    print("Scene setup complete!")
    print()
    print("Next steps:")
    print("  1. Replace placeholder geometry with real models")
    print("  2. Create proper UV maps for textures")
    print("  3. Assign materials (one material per OBJ)")
    print("  4. Apply all transforms (Ctrl+A → All Transforms)")
    print("  5. Run validate_for_export() before exporting")
    print("  6. Use File → Export → X-Plane Object (.obj)")

if __name__ == "__main__":
    main()
'''


def create_template(aircraft_name: str, output_dir: str = None) -> str:
    """Generate Blender Python script for an aircraft."""
    if output_dir is None:
        output_dir = str(Path.cwd())
    
    script = BLENDER_SCRIPT_TEMPLATE.format(
        aircraft_name=aircraft_name,
        timestamp=datetime.now().isoformat(),
        output_dir=output_dir
    )
    
    return script


def main():
    parser = argparse.ArgumentParser(description='Blender Template Generator')
    subparsers = parser.add_subparsers(dest='command')
    
    # Create command
    create_parser = subparsers.add_parser('create', help='Create Blender script')
    create_parser.add_argument('name', help='Aircraft name')
    create_parser.add_argument('--output', '-o', help='Output script path')
    create_parser.add_argument('--output-dir', '-d', help='OBJ output directory')
    
    args = parser.parse_args()
    
    if args.command == 'create':
        script = create_template(args.name, args.output_dir)
        
        output_path = args.output or f"{args.name.replace(' ', '_').lower()}_blender_setup.py"
        
        with open(output_path, 'w') as f:
            f.write(script)
        
        print(f"Created Blender template: {output_path}")
        print()
        print("Usage:")
        print(f"  1. Open Blender")
        print(f"  2. Switch to Scripting workspace")
        print(f"  3. Open {output_path}")
        print(f"  4. Click 'Run Script'")
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
