#!/usr/bin/env python3
"""
ACF Geometry Visualizer

Renders aircraft geometry from ACF or YAML config as 3-view (top, side, front).
Enables AI verification before loading in Plane Maker.

Usage:
    python acf_visualizer.py config.yaml --output aircraft_views.png
    python acf_visualizer.py aircraft.acf --output aircraft_views.png
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Polygon, Circle, Rectangle
import numpy as np
import yaml
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any, Tuple


# Unit conversions
def meters_to_feet(m): return m * 3.28084
def feet_to_meters(ft): return ft / 3.28084


def load_config(config_path: str) -> Dict[str, Any]:
    """Load YAML configuration."""
    with open(config_path) as f:
        return yaml.safe_load(f)


def load_acf(acf_path: str) -> Dict[str, Any]:
    """Parse ACF file to extract geometry data."""
    config = {
        'wings': [],
        'fuselage': {},
        'engines': [],
        'landing_gear': []
    }
    
    with open(acf_path, 'r', errors='ignore') as f:
        for line in f:
            if line.startswith('P '):
                parts = line.strip().split(' ', 2)
                if len(parts) >= 3:
                    prop, value = parts[1], parts[2]
                    
                    # Extract wing data
                    if prop.startswith('_wing/'):
                        # Parse wing index
                        try:
                            idx = int(prop.split('/')[1])
                            while len(config['wings']) <= idx:
                                config['wings'].append({})
                            
                            if '_semilen_SEG' in prop:
                                config['wings'][idx]['semi_span_ft'] = float(value)
                            elif '_Croot' in prop:
                                config['wings'][idx]['root_chord_ft'] = float(value)
                            elif '_Ctip' in prop:
                                config['wings'][idx]['tip_chord_ft'] = float(value)
                            elif '_sweep_design' in prop:
                                config['wings'][idx]['sweep_deg'] = float(value)
                            elif '_dihed_design' in prop:
                                config['wings'][idx]['dihedral_deg'] = float(value)
                            elif '_part_x ' in prop:
                                config['wings'][idx]['pos_x'] = float(value)
                            elif '_part_y ' in prop:
                                config['wings'][idx]['pos_y'] = float(value)
                            elif '_part_z ' in prop:
                                config['wings'][idx]['pos_z'] = float(value)
                        except (ValueError, IndexError):
                            pass
                    
                    # Extract fuselage data
                    elif prop.startswith('_body/0/'):
                        if '_part_z ' in prop:
                            config['fuselage']['length_ft'] = abs(float(value)) * 2  # Rough estimate
    
    return config


def draw_wing_top_view(ax, wing: Dict, color='blue', alpha=0.5):
    """Draw a wing in top view (X-Z plane)."""
    semi_span = wing.get('semi_span_ft', wing.get('semi_span_m', 10) * 3.28084 if 'semi_span_m' in wing else 10)
    root_chord = wing.get('root_chord_ft', wing.get('root_chord_m', 4) * 3.28084 if 'root_chord_m' in wing else 4)
    tip_chord = wing.get('tip_chord_ft', wing.get('tip_chord_m', 2) * 3.28084 if 'tip_chord_m' in wing else 2)
    sweep = wing.get('sweep_deg', 0)
    pos_z = wing.get('pos_z', wing.get('position', [0, 0, 0])[2] * 3.28084 if 'position' in wing else 0)
    
    # Convert sweep to offset
    sweep_offset = semi_span * np.tan(np.radians(sweep))
    
    # Wing vertices (right wing)
    # Leading edge at front, trailing edge at back
    vertices_right = [
        (pos_z, 0),  # Root LE
        (pos_z - root_chord, 0),  # Root TE
        (pos_z - sweep_offset - tip_chord, semi_span),  # Tip TE
        (pos_z - sweep_offset, semi_span),  # Tip LE
    ]
    
    # Left wing (mirror)
    vertices_left = [
        (pos_z, 0),  # Root LE
        (pos_z - root_chord, 0),  # Root TE
        (pos_z - sweep_offset - tip_chord, -semi_span),  # Tip TE
        (pos_z - sweep_offset, -semi_span),  # Tip LE
    ]
    
    wing_r = Polygon(vertices_right, closed=True, facecolor=color, edgecolor='black', alpha=alpha)
    wing_l = Polygon(vertices_left, closed=True, facecolor=color, edgecolor='black', alpha=alpha)
    ax.add_patch(wing_r)
    ax.add_patch(wing_l)


def draw_fuselage_top_view(ax, config: Dict, color='gray', alpha=0.7):
    """Draw fuselage in top view (ellipse)."""
    length = config.get('fuselage', {}).get('length_m', 35) * 3.28084
    diameter = config.get('fuselage', {}).get('diameter_m', 3.5) * 3.28084
    
    # Draw as ellipse from nose to tail
    ellipse = mpatches.Ellipse((0, 0), length, diameter, angle=0,
                                 facecolor=color, edgecolor='black', alpha=alpha)
    ax.add_patch(ellipse)


def draw_wing_side_view(ax, wing: Dict, color='blue', alpha=0.5):
    """Draw wing in side view (Y-Z plane, showing dihedral)."""
    semi_span = wing.get('semi_span_ft', wing.get('semi_span_m', 10) * 3.28084 if 'semi_span_m' in wing else 10)
    pos_y = wing.get('pos_y', wing.get('position', [0, 0, 0])[1] * 3.28084 if 'position' in wing else 0)
    pos_z = wing.get('pos_z', wing.get('position', [0, 0, 0])[2] * 3.28084 if 'position' in wing else 0)
    dihedral = wing.get('dihedral_deg', 0)
    root_chord = wing.get('root_chord_ft', wing.get('root_chord_m', 4) * 3.28084 if 'root_chord_m' in wing else 4)
    
    # Simplified side view - show wing position
    ax.plot([pos_z, pos_z - root_chord], [pos_y, pos_y], color=color, linewidth=3, alpha=alpha)


def draw_fuselage_side_view(ax, config: Dict, color='gray', alpha=0.7):
    """Draw fuselage in side view."""
    length = config.get('fuselage', {}).get('length_m', 35) * 3.28084
    diameter = config.get('fuselage', {}).get('diameter_m', 3.5) * 3.28084
    nose_taper = config.get('fuselage', {}).get('nose_taper', 0.15)
    tail_taper = config.get('fuselage', {}).get('tail_taper', 0.25)
    
    # Draw fuselage profile
    nose_len = length * nose_taper
    tail_len = length * tail_taper
    body_len = length - nose_len - tail_len
    
    # Simplified profile
    half = length / 2
    points = [
        (half, 0),  # Nose tip
        (half - nose_len, diameter/2),  # Nose end top
        (-half + tail_len, diameter/2),  # Tail start top
        (-half, 0),  # Tail tip
        (-half + tail_len, -diameter/2),  # Tail start bottom
        (half - nose_len, -diameter/2),  # Nose end bottom
    ]
    
    fuse = Polygon(points, closed=True, facecolor=color, edgecolor='black', alpha=alpha)
    ax.add_patch(fuse)


def create_3view(config: Dict, output_path: str = None):
    """Create 3-view drawing of aircraft."""
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    # Title
    aircraft_name = config.get('name', 'Aircraft')
    fig.suptitle(f'{aircraft_name} - 3-View', fontsize=14, fontweight='bold')
    
    # TOP VIEW (X-Z, looking down)
    ax_top = axes[0]
    ax_top.set_title('Top View (Plan)')
    ax_top.set_xlabel('Z (longitudinal) - ft')
    ax_top.set_ylabel('X (lateral) - ft')
    ax_top.set_aspect('equal')
    ax_top.grid(True, alpha=0.3)
    
    # Draw fuselage
    draw_fuselage_top_view(ax_top, config)
    
    # Draw wings
    for i, wing in enumerate(config.get('wings', [])):
        dihedral = wing.get('dihedral_deg', 0)
        if abs(dihedral) < 45:  # Not vertical
            color = 'blue' if i == 0 else 'green'
            draw_wing_top_view(ax_top, wing, color=color)
    
    # SIDE VIEW (Y-Z, looking from side)
    ax_side = axes[1]
    ax_side.set_title('Side View (Profile)')
    ax_side.set_xlabel('Z (longitudinal) - ft')
    ax_side.set_ylabel('Y (vertical) - ft')
    ax_side.set_aspect('equal')
    ax_side.grid(True, alpha=0.3)
    
    # Draw fuselage
    draw_fuselage_side_view(ax_side, config)
    
    # Draw wing positions
    for i, wing in enumerate(config.get('wings', [])):
        color = 'blue' if i == 0 else 'green'
        draw_wing_side_view(ax_side, wing, color=color)
    
    # FRONT VIEW (X-Y, looking from front)
    ax_front = axes[2]
    ax_front.set_title('Front View')
    ax_front.set_xlabel('X (lateral) - ft')
    ax_front.set_ylabel('Y (vertical) - ft')
    ax_front.set_aspect('equal')
    ax_front.grid(True, alpha=0.3)
    
    # Draw fuselage cross-section
    diameter = config.get('fuselage', {}).get('diameter_m', 3.5) * 3.28084
    circle = Circle((0, diameter/2), diameter/2, facecolor='gray', edgecolor='black', alpha=0.7)
    ax_front.add_patch(circle)
    
    # Draw wing span
    for i, wing in enumerate(config.get('wings', [])):
        semi_span = wing.get('semi_span_ft', wing.get('semi_span_m', 10) * 3.28084 if 'semi_span_m' in wing else 10)
        pos_y = wing.get('pos_y', wing.get('position', [0, 0, 0])[1] * 3.28084 if 'position' in wing else 0)
        dihedral = wing.get('dihedral_deg', 0)
        
        # Draw wing dihedral
        if abs(dihedral) < 90:  # Horizontal-ish wing
            tip_y = pos_y + semi_span * np.sin(np.radians(dihedral))
            color = 'blue' if i == 0 else 'green'
            ax_front.plot([-semi_span, semi_span], [pos_y, pos_y], color=color, linewidth=3)
    
    # Set limits
    length = config.get('fuselage', {}).get('length_m', 35) * 3.28084
    span = max((w.get('semi_span_m', 10) for w in config.get('wings', [{}])), default=10) * 3.28084 * 2
    
    ax_top.set_xlim(-length/2 - 20, length/2 + 20)
    ax_top.set_ylim(-span/2 - 10, span/2 + 10)
    
    ax_side.set_xlim(-length/2 - 20, length/2 + 20)
    ax_side.set_ylim(-20, 40)
    
    ax_front.set_xlim(-span/2 - 10, span/2 + 10)
    ax_front.set_ylim(-10, 30)
    
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"Saved: {output_path}")
    else:
        plt.show()
    
    plt.close()


def overlay_blueprint(ax, blueprint_path: str, scale: float = 1.0, 
                      offset_x: float = 0, offset_y: float = 0, alpha: float = 0.3):
    """Overlay a blueprint image on an axis."""
    try:
        from PIL import Image
        img = Image.open(blueprint_path)
        img_array = np.array(img)
        
        # Calculate extent based on scale
        height, width = img_array.shape[:2]
        extent = [offset_x - width/2 * scale, offset_x + width/2 * scale,
                  offset_y - height/2 * scale, offset_y + height/2 * scale]
        
        ax.imshow(img_array, extent=extent, alpha=alpha, aspect='auto')
        print(f"Blueprint overlay: {blueprint_path}")
    except ImportError:
        print("Warning: PIL not available for blueprint overlay")
    except Exception as e:
        print(f"Warning: Could not load blueprint: {e}")


def validate_geometry(config: Dict) -> List[Dict]:
    """
    Validate geometry for common issues.
    Returns list of validation results (errors, warnings).
    
    RED TEAM: Find every reason this geometry could be wrong!
    """
    results = []
    
    # Check fuselage
    fuselage = config.get('fuselage', {})
    length = fuselage.get('length_m', 0)
    diameter = fuselage.get('diameter_m', 0)
    
    if length <= 0:
        results.append({'level': 'ERROR', 'msg': 'Fuselage length not specified or zero'})
    if diameter <= 0:
        results.append({'level': 'ERROR', 'msg': 'Fuselage diameter not specified or zero'})
    if length > 0 and diameter > 0 and length < diameter:
        results.append({'level': 'WARNING', 'msg': f'Fuselage length ({length}m) < diameter ({diameter}m) - unusual'})
    
    # Check wings
    wings = config.get('wings', [])
    if len(wings) == 0:
        results.append({'level': 'ERROR', 'msg': 'No wings defined!'})
    
    for i, wing in enumerate(wings):
        name = wing.get('name', f'Wing {i}')
        
        # Check if wing exists
        semi_span = wing.get('semi_span_m', 0)
        if semi_span <= 0:
            results.append({'level': 'ERROR', 'msg': f'{name}: semi_span not specified'})
        
        # Check position
        pos = wing.get('position', [0, 0, 0])
        if len(pos) != 3:
            results.append({'level': 'ERROR', 'msg': f'{name}: position must have 3 values [x, y, z]'})
        else:
            # Y must be positive (above ground)
            if pos[1] < 0:
                results.append({'level': 'ERROR', 'msg': f'{name}: Y position {pos[1]}m is NEGATIVE - wing underground!'})
            
            # Check if wing attached to fuselage (RED TEAM: did it hallucinate position?)
            if diameter > 0 and abs(pos[0]) > diameter/2 + semi_span:
                results.append({'level': 'WARNING', 'msg': f'{name}: X position may be outside fuselage'})
        
        # Check chord ratios
        root = wing.get('root_chord_m', 0)
        tip = wing.get('tip_chord_m', 0)
        if root > 0 and tip > 0:
            taper = tip / root
            if taper > 1.0:
                results.append({'level': 'WARNING', 'msg': f'{name}: tip chord > root chord (taper={taper:.2f})'})
            if taper < 0.2:
                results.append({'level': 'WARNING', 'msg': f'{name}: very high taper ratio ({taper:.2f}) - verify intended'})
    
    # Check engines
    engines = config.get('engines', [])
    for i, eng in enumerate(engines):
        name = eng.get('name', f'Engine {i}')
        pos = eng.get('position', [0, 0, 0])
        
        # Check if engines behind CG (typical for rear-mounted)
        if 'Trident' in config.get('name', '') and pos[2] > 0:
            results.append({'level': 'WARNING', 'msg': f'{name}: Z position {pos[2]}m is FORWARD of CG for rear-mounted engine'})
    
    return results


def print_validation_report(results: List[Dict]):
    """Print validation report with colors."""
    errors = [r for r in results if r['level'] == 'ERROR']
    warnings = [r for r in results if r['level'] == 'WARNING']
    
    print(f"\n=== VALIDATION REPORT ===")
    print(f"Errors: {len(errors)}, Warnings: {len(warnings)}")
    
    if errors:
        print(f"\n🚨 ERRORS:")
        for e in errors:
            print(f"   ❌ {e['msg']}")
    
    if warnings:
        print(f"\n⚠️  WARNINGS:")
        for w in warnings:
            print(f"   ⚠️  {w['msg']}")
    
    if not errors and not warnings:
        print(f"\n✅ All geometry checks passed!")
    
    return len(errors) == 0


def create_3view_with_validation(config: Dict, output_path: str = None, 
                                  blueprint_path: str = None, blueprint_scale: float = 0.1):
    """Create 3-view with validation report and optional blueprint overlay."""
    
    # Run validation first (RED TEAM analysis)
    results = validate_geometry(config)
    passed = print_validation_report(results)
    
    # Create visualization
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    aircraft_name = config.get('name', 'Aircraft')
    status = "✅ VALID" if passed else "❌ ERRORS FOUND"
    fig.suptitle(f'{aircraft_name} - 3-View {status}', fontsize=14, fontweight='bold')
    
    # TOP VIEW
    ax_top = axes[0]
    ax_top.set_title('Top View (Plan)')
    ax_top.set_xlabel('Z (longitudinal) - ft')
    ax_top.set_ylabel('X (lateral) - ft')
    ax_top.set_aspect('equal')
    ax_top.grid(True, alpha=0.3)
    
    # Blueprint overlay on top view
    if blueprint_path:
        overlay_blueprint(ax_top, blueprint_path, scale=blueprint_scale, alpha=0.3)
    
    draw_fuselage_top_view(ax_top, config)
    for i, wing in enumerate(config.get('wings', [])):
        dihedral = wing.get('dihedral_deg', 0)
        if abs(dihedral) < 45:
            color = 'blue' if i == 0 else 'green'
            draw_wing_top_view(ax_top, wing, color=color)
    
    # SIDE VIEW
    ax_side = axes[1]
    ax_side.set_title('Side View (Profile)')
    ax_side.set_xlabel('Z (longitudinal) - ft')
    ax_side.set_ylabel('Y (vertical) - ft')
    ax_side.set_aspect('equal')
    ax_side.grid(True, alpha=0.3)
    
    draw_fuselage_side_view(ax_side, config)
    for i, wing in enumerate(config.get('wings', [])):
        color = 'blue' if i == 0 else 'green'
        draw_wing_side_view(ax_side, wing, color=color)
    
    # FRONT VIEW
    ax_front = axes[2]
    ax_front.set_title('Front View')
    ax_front.set_xlabel('X (lateral) - ft')
    ax_front.set_ylabel('Y (vertical) - ft')
    ax_front.set_aspect('equal')
    ax_front.grid(True, alpha=0.3)
    
    diameter = config.get('fuselage', {}).get('diameter_m', 3.5) * 3.28084
    circle = Circle((0, diameter/2), diameter/2, facecolor='gray', edgecolor='black', alpha=0.7)
    ax_front.add_patch(circle)
    
    for i, wing in enumerate(config.get('wings', [])):
        semi_span = wing.get('semi_span_ft', wing.get('semi_span_m', 10) * 3.28084 if 'semi_span_m' in wing else 10)
        pos_y = wing.get('pos_y', wing.get('position', [0, 0, 0])[1] * 3.28084 if 'position' in wing else 0)
        if abs(wing.get('dihedral_deg', 0)) < 90:
            color = 'blue' if i == 0 else 'green'
            ax_front.plot([-semi_span, semi_span], [pos_y, pos_y], color=color, linewidth=3)
    
    # Set limits
    length = config.get('fuselage', {}).get('length_m', 35) * 3.28084
    span = max((w.get('semi_span_m', 10) for w in config.get('wings', [{}])), default=10) * 3.28084 * 2
    
    ax_top.set_xlim(-length/2 - 20, length/2 + 20)
    ax_top.set_ylim(-span/2 - 10, span/2 + 10)
    ax_side.set_xlim(-length/2 - 20, length/2 + 20)
    ax_side.set_ylim(-20, 40)
    ax_front.set_xlim(-span/2 - 10, span/2 + 10)
    ax_front.set_ylim(-10, 30)
    
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"\nSaved: {output_path}")
    
    plt.close()
    return passed


def main():
    parser = argparse.ArgumentParser(description='ACF Geometry Visualizer')
    parser.add_argument('input', help='YAML config or ACF file')
    parser.add_argument('--output', '-o', default='aircraft_3view.png', help='Output image')
    parser.add_argument('--blueprint', '-b', help='Blueprint image to overlay')
    parser.add_argument('--scale', '-s', type=float, default=0.1, help='Blueprint scale factor')
    parser.add_argument('--validate', '-v', action='store_true', help='Run validation checks')
    
    args = parser.parse_args()
    
    print(f"=== ACF Visualizer ===")
    
    if args.input.endswith('.yaml') or args.input.endswith('.yml'):
        config = load_config(args.input)
        print(f"Loaded YAML: {args.input}")
    elif args.input.endswith('.acf'):
        config = load_acf(args.input)
        print(f"Loaded ACF: {args.input}")
    else:
        print("Error: Input must be .yaml or .acf file")
        return
    
    print(f"Aircraft: {config.get('name', 'Unknown')}")
    print(f"Wings: {len(config.get('wings', []))}")
    
    if args.validate or args.blueprint:
        passed = create_3view_with_validation(config, args.output, 
                                               args.blueprint, args.scale)
        if not passed:
            print("\n⚠️  Fix errors before proceeding to Plane Maker!")
    else:
        create_3view(config, args.output)


if __name__ == '__main__':
    main()

