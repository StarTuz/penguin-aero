#!/usr/bin/env python3
"""
NACA Airfoil to X-Plane .afl Generator

Generates X-Plane compatible .afl airfoil files from NACA designations.
Supports NACA 4-digit and 5-digit series.

Usage:
    python naca_to_afl.py 23012 --output naca23012.afl
    python naca_to_afl.py 2412 --re 6000000 --mach 0.3
    
For Trident project:
    python naca_to_afl.py 23012 23011 23009 0012 0009 --batch
"""

import argparse
import math
import subprocess
import tempfile
import os
from pathlib import Path
from dataclasses import dataclass
from typing import List, Tuple, Optional

# ============================================================================
# NACA GEOMETRY GENERATION
# ============================================================================

def naca_4digit_thickness(x: float, t: float) -> float:
    """
    Calculate half-thickness for NACA 4-digit airfoil.
    
    Args:
        x: Position along chord (0 to 1)
        t: Max thickness as fraction (e.g., 0.12 for 12%)
    
    Returns:
        Half-thickness at position x
    """
    return 5 * t * (
        0.2969 * math.sqrt(x)
        - 0.1260 * x
        - 0.3516 * x**2
        + 0.2843 * x**3
        - 0.1015 * x**4  # Closed trailing edge
    )


def naca_4digit_camber(x: float, m: float, p: float) -> Tuple[float, float]:
    """
    Calculate camber line y-coordinate and gradient for NACA 4-digit.
    
    Args:
        x: Position along chord (0 to 1)
        m: Max camber as fraction
        p: Position of max camber as fraction
    
    Returns:
        (y_camber, dy/dx gradient)
    """
    if m == 0 or p == 0:
        return 0.0, 0.0
    
    if x < p:
        yc = m / p**2 * (2 * p * x - x**2)
        dyc = 2 * m / p**2 * (p - x)
    else:
        yc = m / (1 - p)**2 * ((1 - 2*p) + 2*p*x - x**2)
        dyc = 2 * m / (1 - p)**2 * (p - x)
    
    return yc, dyc


def naca_5digit_camber(x: float, cl_design: float, p: float) -> Tuple[float, float]:
    """
    Calculate camber line for NACA 5-digit series (230xx).
    Uses reflex-less camber line equations.
    
    Args:
        x: Position along chord (0 to 1)
        cl_design: Design lift coefficient (first digit / 10 * 1.5)
        p: Position of max camber (second two digits / 200)
    
    Returns:
        (y_camber, dy/dx gradient)
    """
    # Standard k1 values for 5-digit NACA airfoils
    # Dependent on the second and third digits (position parameter)
    k1_values = {
        0.05: 361.4,
        0.10: 51.64,
        0.15: 15.957,
        0.20: 6.643,
        0.25: 3.230,
    }
    
    # Find closest p value
    p_key = min(k1_values.keys(), key=lambda k: abs(k - p))
    k1 = k1_values[p_key]
    
    # Adjust k1 for design Cl
    k1 = k1 * cl_design / 0.3  # Normalize to Cl=0.3 reference
    
    m = p  # For 5-digit, max camber position is p
    
    if x < m:
        yc = k1/6 * (x**3 - 3*m*x**2 + m**2*(3-m)*x)
        dyc = k1/6 * (3*x**2 - 6*m*x + m**2*(3-m))
    else:
        yc = k1/6 * m**3 * (1 - x)
        dyc = -k1/6 * m**3
    
    return yc, dyc


def parse_naca(designation: str) -> dict:
    """
    Parse NACA designation string.
    
    Args:
        designation: e.g., "2412", "23012", "0012"
    
    Returns:
        Dict with airfoil parameters
    """
    d = designation.strip()
    
    if len(d) == 4:
        # 4-digit series: MPTT
        m = int(d[0]) / 100  # Max camber
        p = int(d[1]) / 10   # Position of max camber
        t = int(d[2:4]) / 100  # Max thickness
        return {
            'series': 4,
            'designation': d,
            'camber': m,
            'camber_pos': p,
            'thickness': t,
            'cl_design': None
        }
    
    elif len(d) == 5:
        # 5-digit series: LPPTT
        l = int(d[0])  # Design Cl = L * 0.15
        pp = int(d[1:3])  # Position of max camber = PP / 200
        t = int(d[3:5]) / 100  # Max thickness
        
        cl_design = l * 0.15
        p = pp / 200
        
        return {
            'series': 5,
            'designation': d,
            'camber': None,  # Calculated differently
            'camber_pos': p,
            'thickness': t,
            'cl_design': cl_design
        }
    
    else:
        raise ValueError(f"Unknown NACA designation format: {d}")


def generate_coordinates(params: dict, n_points: int = 100) -> Tuple[List[float], List[float]]:
    """
    Generate airfoil coordinates from NACA parameters.
    
    Returns:
        (x_coords, y_coords) for upper and lower surfaces combined
    """
    t = params['thickness']
    
    # Generate x distribution (cosine spacing for better resolution at LE)
    beta = [i * math.pi / (n_points - 1) for i in range(n_points)]
    x = [(1 - math.cos(b)) / 2 for b in beta]
    
    upper_x, upper_y = [], []
    lower_x, lower_y = [], []
    
    for xi in x:
        # Get thickness
        yt = naca_4digit_thickness(xi, t)
        
        # Get camber based on series
        if params['series'] == 4:
            yc, dyc = naca_4digit_camber(xi, params['camber'], params['camber_pos'])
        else:  # 5-digit
            yc, dyc = naca_5digit_camber(xi, params['cl_design'], params['camber_pos'])
        
        # Calculate angle
        theta = math.atan(dyc) if dyc != 0 else 0
        
        # Upper surface
        xu = xi - yt * math.sin(theta)
        yu = yc + yt * math.cos(theta)
        upper_x.append(xu)
        upper_y.append(yu)
        
        # Lower surface
        xl = xi + yt * math.sin(theta)
        yl = yc - yt * math.cos(theta)
        lower_x.append(xl)
        lower_y.append(yl)
    
    return (upper_x, upper_y, lower_x, lower_y)


# ============================================================================
# AERODYNAMIC COEFFICIENTS (EMPIRICAL APPROXIMATIONS)
# ============================================================================

@dataclass
class AeroCoeffs:
    """Aerodynamic coefficients at a given alpha."""
    alpha: float
    cl: float
    cd: float
    cm: float


def estimate_coefficients(params: dict, alpha_deg: float) -> AeroCoeffs:
    """
    Estimate Cl, Cd, Cm for given airfoil at angle of attack.
    Uses empirical correlations - for better accuracy, use XFOIL.
    
    Args:
        params: Airfoil parameters from parse_naca()
        alpha_deg: Angle of attack in degrees
    
    Returns:
        AeroCoeffs dataclass
    """
    alpha_rad = math.radians(alpha_deg)
    t = params['thickness']
    
    # Get design Cl and zero-lift alpha
    if params['series'] == 4:
        cl_design = params['camber'] * 10  # Approximate
        alpha_0 = -params['camber'] * 15 if params['camber'] > 0 else 0  # Zero-lift angle
    else:  # 5-digit
        cl_design = params['cl_design']
        alpha_0 = -cl_design / 0.11  # Approximate zero-lift angle
    
    # === Lift Coefficient ===
    cl_slope = 2 * math.pi  # rad^-1, thin airfoil theory
    
    if -20 <= alpha_deg <= 20:
        # Linear region with stall modeling
        alpha_stall = 14.0
        cl_max = 1.5 + cl_design * 0.3
        
        cl_linear = cl_slope * math.radians(alpha_deg - alpha_0)
        
        if alpha_deg > alpha_stall:
            # Post-stall drop
            stall_factor = 1 - 0.5 * ((alpha_deg - alpha_stall) / 10)**2
            cl = cl_max * max(0.3, stall_factor)
        elif alpha_deg < -alpha_stall:
            stall_factor = 1 - 0.5 * ((alpha_deg + alpha_stall) / 10)**2
            cl = -cl_max * max(0.3, stall_factor)
        else:
            cl = min(cl_max, max(-cl_max, cl_linear))
    else:
        # Extended angle range (flat plate approximation)
        cl = 1.0 * math.sin(2 * alpha_rad)
    
    # === Drag Coefficient ===
    cd_0 = 0.006 + 0.1 * t  # Zero-lift drag
    
    if -20 <= alpha_deg <= 20:
        # Parabolic drag polar
        cd = cd_0 + 0.05 * cl**2
        
        # Stall drag increase
        if abs(alpha_deg) > 12:
            cd += 0.02 * (abs(alpha_deg) - 12)**1.5 / 10
    else:
        # High alpha / flat plate
        cd = 1.28 * abs(math.sin(alpha_rad)) + 0.05
    
    # === Moment Coefficient ===
    cm_0 = -0.02 - cl_design * 0.05  # Zero-lift moment
    
    if -20 <= alpha_deg <= 20:
        cm = cm_0 - 0.002 * (alpha_deg - alpha_0)
    else:
        cm = -0.1 * math.sin(alpha_rad)
    
    return AeroCoeffs(alpha_deg, cl, cd, cm)


def generate_polar(params: dict) -> List[AeroCoeffs]:
    """
    Generate full polar from -180 to +180 degrees.
    
    Returns:
        List of AeroCoeffs for each alpha
    """
    polars = []
    
    # Full range with 1-degree increments
    for alpha in range(-180, 181):
        coeffs = estimate_coefficients(params, float(alpha))
        polars.append(coeffs)
    
    return polars


# ============================================================================
# X-PLANE .AFL FILE GENERATION
# ============================================================================

def generate_afl_content(
    params: dict,
    reynolds: float = 6_000_000,
    mach: float = 0.3,
    polar_data: Optional[List[AeroCoeffs]] = None
) -> str:
    """
    Generate X-Plane .afl file content.
    
    Args:
        params: Airfoil parameters from parse_naca()
        reynolds: Reynolds number
        mach: Mach number for drag divergence
        polar_data: Optional pre-computed polar data
    
    Returns:
        String content for .afl file
    """
    t = params['thickness']
    designation = params['designation']
    
    # Generate coordinates for visual display
    upper_x, upper_y, lower_x, lower_y = generate_coordinates(params, n_points=10)
    
    # Generate polar if not provided
    if polar_data is None:
        polar_data = generate_polar(params)
    
    # Find key aerodynamic parameters
    cl_max = max(p.cl for p in polar_data if -20 <= p.alpha <= 20)
    alpha_cl_max = next(p.alpha for p in polar_data if p.cl == cl_max)
    cd_min = min(p.cd for p in polar_data if -10 <= p.alpha <= 10)
    cl_at_cd_min = next(p.cl for p in polar_data if p.cd == cd_min)
    
    # Header
    lines = [
        "I",
        "1110 Version",
        "1234 device type code",
        f"{t:.6f}",  # Thickness ratio
        f"{mach + 0.5:.6f}",  # Drag divergence Mach
    ]
    
    # Visual coordinates (9 upper + 9 lower surface points)
    # Simplified - use key points
    visual_points = [
        (-0.25, 0.0),  # LE
        (-0.20, upper_y[2] * 5),
        (-0.10, upper_y[4] * 5),
        (0.05, upper_y[6] * 5),
        (0.25, upper_y[8] * 5),
        (0.75, 0.0),  # Padding
        (0.75, 0.0),
        (0.75, 0.0),
        (0.75, 0.0),
        (0.25, -lower_y[8] * 5),
        (0.05, -lower_y[6] * 5),
        (-0.10, -lower_y[4] * 5),
        (-0.20, -lower_y[2] * 5),
        (-0.25, 0.0),  # LE
    ]
    
    for x, y in visual_points:
        lines.append(f"{x:8.5f} {y:8.5f}")
    
    lines.append("4")  # Number of Reynolds numbers (legacy)
    
    # Airfoil Maker parameters line
    # Format: Re thick Mdiv alpha_0 alpha_stall_neg alpha_stall_pos ...
    params_line = (
        f"{reynolds/1e6:.5f} "  # Reynolds (millions)
        f"{t:.5f} "  # Thickness
        f"{mach:.5f} "  # Reference Mach
        f"-15.00000 15.00000 "  # Stall alphas
        f"6.00000 "  # Cl slope
        f"2.00000 "  # Stall sharpness
        f"{cl_max:.5f} "  # Cl max
        f"0.10000 "  # Cl curve
        f"{cl_max:.5f} "  # Cl max copy
        f"0.80000 "  # Alpha at Cl max ratio  
        f"{cd_min:.5f} "  # Cd min
        f"{cl_at_cd_min:.5f} "  # Cl at Cd min
        f"0.03300 3.00010 "  # Cd bucket params
        f"0.30000 0.00000 0.00200 "  # Cm params
        f"2.00000 "  # Moment curve
        f"-10.00000 16.00000 "  # Moment alphas
        f"0.05000 -0.05000 -0.02500 -0.07500"  # Cm values
    )
    lines.append(params_line)
    
    # Polar data header and table
    lines.append("alpha cl cd cm:")
    
    for p in polar_data:
        lines.append(f"{p.alpha:6.1f} {p.cl:8.5f} {p.cd:8.5f} {p.cm:8.5f}")
    
    # Join with CR (X-Plane format)
    return "\r".join(lines)


def save_afl(content: str, filename: str):
    """Save .afl content to file."""
    with open(filename, 'w', newline='') as f:
        f.write(content)
    print(f"Created: {filename}")


# ============================================================================
# XFOIL INTEGRATION (OPTIONAL)
# ============================================================================

def run_xfoil_analysis(
    params: dict,
    reynolds: float = 6_000_000,
    mach: float = 0.3,
    alpha_range: Tuple[float, float] = (-20, 20),
    alpha_step: float = 0.5
) -> Optional[List[AeroCoeffs]]:
    """
    Run XFOIL analysis for accurate polar data.
    Requires xfoil to be installed.
    
    Returns:
        List of AeroCoeffs or None if XFOIL not available
    """
    try:
        # Check if XFOIL is available
        result = subprocess.run(['which', 'xfoil'], capture_output=True, text=True)
        if result.returncode != 0:
            print("XFOIL not found, using empirical estimates")
            return None
        
        # Generate coordinate file
        upper_x, upper_y, lower_x, lower_y = generate_coordinates(params, n_points=100)
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.dat', delete=False) as f:
            coord_file = f.name
            f.write(f"NACA {params['designation']}\n")
            # Write upper surface (TE to LE)
            for i in range(len(upper_x) - 1, -1, -1):
                f.write(f"{upper_x[i]:.6f} {upper_y[i]:.6f}\n")
            # Write lower surface (LE to TE, skip first point)
            for i in range(1, len(lower_x)):
                f.write(f"{lower_x[i]:.6f} {lower_y[i]:.6f}\n")
        
        # Create XFOIL command file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.inp', delete=False) as f:
            cmd_file = f.name
            polar_file = coord_file.replace('.dat', '_polar.txt')
            
            f.write(f"LOAD {coord_file}\n")
            f.write("PANE\n")
            f.write("OPER\n")
            f.write(f"VISC {reynolds}\n")
            f.write(f"MACH {mach}\n")
            f.write("ITER 100\n")
            f.write(f"PACC\n{polar_file}\n\n")
            f.write(f"ASEQ {alpha_range[0]} {alpha_range[1]} {alpha_step}\n")
            f.write("PACC\n")
            f.write("\nQUIT\n")
        
        # Run XFOIL
        subprocess.run(['xfoil'], stdin=open(cmd_file), capture_output=True, timeout=60)
        
        # Parse results
        polars = []
        if os.path.exists(polar_file):
            with open(polar_file) as f:
                for line in f:
                    if line.strip() and not line.startswith('#') and not line.startswith('-'):
                        parts = line.split()
                        if len(parts) >= 4:
                            try:
                                alpha = float(parts[0])
                                cl = float(parts[1])
                                cd = float(parts[2])
                                # CDp is parts[3], Cm is parts[4] if available
                                cm = float(parts[4]) if len(parts) > 4 else 0.0
                                polars.append(AeroCoeffs(alpha, cl, cd, cm))
                            except (ValueError, IndexError):
                                continue
        
        # Cleanup
        for f in [coord_file, cmd_file, polar_file]:
            if os.path.exists(f):
                os.unlink(f)
        
        if polars:
            return polars
        
    except Exception as e:
        print(f"XFOIL analysis failed: {e}")
    
    return None


# ============================================================================
# XFLR5 POLAR IMPORT
# ============================================================================

def import_xflr5_polar(filename: str) -> List[AeroCoeffs]:
    """
    Import polar data from XFLR5 export file.
    
    Args:
        filename: Path to XFLR5 polar export (text format)
    
    Returns:
        List of AeroCoeffs
    """
    polars = []
    
    with open(filename) as f:
        in_data = False
        for line in f:
            line = line.strip()
            
            # XFLR5 format: alpha, Cl, Cd, Cdp, Cm, Top_Xtr, Bot_Xtr
            if 'alpha' in line.lower():
                in_data = True
                continue
            
            if in_data and line:
                parts = line.split()
                if len(parts) >= 5:
                    try:
                        alpha = float(parts[0])
                        cl = float(parts[1])
                        cd = float(parts[2])
                        cm = float(parts[4])
                        polars.append(AeroCoeffs(alpha, cl, cd, cm))
                    except (ValueError, IndexError):
                        continue
    
    return polars


# ============================================================================
# MAIN
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description='Generate X-Plane .afl files from NACA designations'
    )
    parser.add_argument(
        'naca',
        nargs='+',
        help='NACA designation(s), e.g., 2412 23012 0012'
    )
    parser.add_argument(
        '--output', '-o',
        help='Output filename (default: NACA_<designation>.afl)'
    )
    parser.add_argument(
        '--outdir', '-d',
        default='.',
        help='Output directory'
    )
    parser.add_argument(
        '--re', '--reynolds',
        type=float,
        default=6_000_000,
        help='Reynolds number (default: 6000000)'
    )
    parser.add_argument(
        '--mach', '-m',
        type=float,
        default=0.3,
        help='Mach number (default: 0.3)'
    )
    parser.add_argument(
        '--xfoil',
        action='store_true',
        help='Use XFOIL for polar analysis (if available)'
    )
    parser.add_argument(
        '--xflr5',
        help='Import polar from XFLR5 export file'
    )
    parser.add_argument(
        '--batch',
        action='store_true',
        help='Batch mode: generate all airfoils with default names'
    )
    
    args = parser.parse_args()
    
    os.makedirs(args.outdir, exist_ok=True)
    
    for naca in args.naca:
        print(f"\nProcessing NACA {naca}...")
        
        # Parse designation
        try:
            params = parse_naca(naca)
        except ValueError as e:
            print(f"Error: {e}")
            continue
        
        # Get polar data
        polar_data = None
        
        if args.xflr5:
            print(f"Importing polar from {args.xflr5}")
            polar_data = import_xflr5_polar(args.xflr5)
        elif args.xfoil:
            print("Running XFOIL analysis...")
            polar_data = run_xfoil_analysis(params, args.re, args.mach)
        
        if polar_data is None:
            print("Using empirical coefficient estimates")
        
        # Generate .afl content
        content = generate_afl_content(
            params,
            reynolds=args.re,
            mach=args.mach,
            polar_data=polar_data
        )
        
        # Determine output filename
        if args.output and len(args.naca) == 1:
            filename = args.output
        else:
            filename = f"NACA_{naca}.afl"
        
        filepath = Path(args.outdir) / filename
        save_afl(content, str(filepath))
        
        print(f"  Thickness: {params['thickness']*100:.1f}%")
        print(f"  Reynolds: {args.re:.0f}")
        print(f"  Mach: {args.mach}")


if __name__ == '__main__':
    main()
