#!/usr/bin/env python3
"""
Plane Maker Screenshot Tool

Automates X-Plane Plane Maker to capture ground truth screenshots.
This is the anti-hallucination layer - what we see IS what user sees.

Usage:
    python planemaker_screenshot.py /path/to/aircraft.acf
    python planemaker_screenshot.py /path/to/aircraft.acf --output screenshot.png
"""

import os
import sys
import time
import argparse
import subprocess
from pathlib import Path
from typing import Optional


# X-Plane installation
XPLANE_ROOT = Path("/xplane/x-plane/X-Plane12")
PLANE_MAKER = XPLANE_ROOT / "Plane Maker-x86_64"


class PlaneMakerAutomation:
    """Automate Plane Maker for visual verification."""
    
    def __init__(self, acf_path: str, output_dir: str = None):
        self.acf_path = Path(acf_path)
        self.output_dir = Path(output_dir) if output_dir else self.acf_path.parent
        self.process = None
        self.window_id = None
    
    def launch(self) -> bool:
        """Launch Plane Maker with the ACF file."""
        if not PLANE_MAKER.exists():
            print(f"Error: Plane Maker not found at {PLANE_MAKER}")
            return False
        
        if not self.acf_path.exists():
            print(f"Error: ACF file not found: {self.acf_path}")
            return False
        
        # Set working directory to X-Plane root (required for resources)
        env = os.environ.copy()
        
        print(f"Launching Plane Maker with: {self.acf_path.name}")
        
        # Launch Plane Maker
        # Note: Plane Maker opens the last-used aircraft by default
        # We need to use File -> Open or command line
        self.process = subprocess.Popen(
            [str(PLANE_MAKER)],
            cwd=str(XPLANE_ROOT),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        return True
    
    def wait_for_window(self, timeout: int = 30) -> bool:
        """Wait for Plane Maker window to appear."""
        print("Waiting for Plane Maker window...")
        
        for _ in range(timeout):
            try:
                result = subprocess.run(
                    ["xdotool", "search", "--name", "Plane Maker"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0 and result.stdout.strip():
                    self.window_id = result.stdout.strip().split('\n')[0]
                    print(f"Found window: {self.window_id}")
                    return True
            except:
                pass
            time.sleep(1)
        
        print("Timeout waiting for Plane Maker window")
        return False
    
    def open_acf(self) -> bool:
        """Open the ACF file in Plane Maker."""
        if not self.window_id:
            return False
        
        print(f"Opening ACF: {self.acf_path}")
        
        # Focus window
        subprocess.run(["xdotool", "windowactivate", self.window_id])
        time.sleep(0.5)
        
        # Use File menu (Alt+F, O for Open)
        subprocess.run(["xdotool", "key", "alt+f"])
        time.sleep(0.3)
        subprocess.run(["xdotool", "key", "o"])  # Open
        time.sleep(1)
        
        # In file dialog, type the path
        subprocess.run(["xdotool", "type", "--delay", "50", str(self.acf_path)])
        time.sleep(0.3)
        subprocess.run(["xdotool", "key", "Return"])
        
        # Wait for file to load
        print("Waiting for ACF to load...")
        time.sleep(3)
        
        return True
    
    def capture_screenshot(self, output_path: str = None) -> Optional[str]:
        """Capture screenshot of Plane Maker visualization."""
        if not self.window_id:
            return None
        
        if output_path is None:
            output_path = self.output_dir / f"{self.acf_path.stem}_planemaker.png"
        
        print(f"Capturing screenshot: {output_path}")
        
        # Focus window
        subprocess.run(["xdotool", "windowactivate", self.window_id])
        time.sleep(0.5)
        
        # Use ImageMagick import to capture the window
        result = subprocess.run(
            ["import", "-window", self.window_id, str(output_path)],
            capture_output=True,
            timeout=10
        )
        
        if result.returncode == 0 and Path(output_path).exists():
            print(f"Screenshot saved: {output_path}")
            return str(output_path)
        
        print("Screenshot failed")
        return None
    
    def close(self):
        """Close Plane Maker."""
        if self.process:
            print("Closing Plane Maker...")
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except:
                self.process.kill()
    
    def analyze_screenshot(self, screenshot_path: str) -> dict:
        """Analyze screenshot to detect if geometry rendered."""
        from PIL import Image
        import statistics
        
        try:
            img = Image.open(screenshot_path)
            pixels = list(img.getdata())
            
            # Get brightness distribution
            if img.mode == 'RGB':
                brightness = [sum(p)/3 for p in pixels]
            elif img.mode == 'RGBA':
                brightness = [sum(p[:3])/3 for p in pixels]
            else:
                brightness = list(pixels)
            
            avg_brightness = statistics.mean(brightness)
            std_brightness = statistics.stdev(brightness) if len(brightness) > 1 else 0
            
            # Empty visualization is typically very dark with low variance
            is_empty = avg_brightness < 50 and std_brightness < 30
            
            return {
                'has_geometry': not is_empty,
                'avg_brightness': avg_brightness,
                'std_brightness': std_brightness,
                'diagnosis': 'Geometry detected' if not is_empty else 'EMPTY - No visible geometry'
            }
        except ImportError:
            return {'error': 'PIL not installed, cannot analyze'}
        except Exception as e:
            return {'error': str(e)}


def main():
    parser = argparse.ArgumentParser(description='Plane Maker Screenshot Tool')
    parser.add_argument('acf', help='ACF file to open')
    parser.add_argument('--output', '-o', help='Output screenshot path')
    parser.add_argument('--analyze', '-a', action='store_true', 
                        help='Analyze screenshot for geometry')
    parser.add_argument('--no-close', action='store_true',
                        help='Leave Plane Maker open after screenshot')
    
    args = parser.parse_args()
    
    automation = PlaneMakerAutomation(args.acf)
    
    try:
        # Launch
        if not automation.launch():
            sys.exit(1)
        
        # Wait for window
        if not automation.wait_for_window():
            sys.exit(1)
        
        # Open ACF
        automation.open_acf()
        
        # Capture
        screenshot = automation.capture_screenshot(args.output)
        
        if screenshot and args.analyze:
            result = automation.analyze_screenshot(screenshot)
            print("\nAnalysis:")
            for key, value in result.items():
                print(f"  {key}: {value}")
            
            if result.get('has_geometry'):
                print("\n✅ PASSED - Geometry renders correctly")
            else:
                print("\n❌ FAILED - No visible geometry")
                sys.exit(1)
    
    finally:
        if not args.no_close:
            automation.close()


if __name__ == '__main__':
    main()
