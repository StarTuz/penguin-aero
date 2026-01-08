#!/usr/bin/env python3
"""
X-Plane OBJ8 Format Validator

Validates OBJ files against X-Plane's OBJ8 specification.
Catches format errors before loading in Plane Maker.

Based on Austin Meyer's spec requirements:
1. Header: I / 800 (or 1000) / OBJ
2. POINT_COUNTS: Required, must match geometry
3. VT lines: 8 values per vertex
4. TRIS/LINES: Offset and count valid
5. IDX/IDX10: Within vertex range
6. Textures: Must exist in same directory

Usage:
    python obj_validator.py object.obj
    python obj_validator.py --all /path/to/aircraft/
"""

import os
import re
import sys
import argparse
from pathlib import Path
from typing import List, Dict, Tuple, Any


class OBJValidationError:
    """Represents a validation error."""
    def __init__(self, line_num: int, severity: str, message: str):
        self.line_num = line_num
        self.severity = severity  # ERROR, WARNING
        self.message = message
    
    def __str__(self):
        icon = "🚨" if self.severity == "ERROR" else "⚠️"
        loc = f"Line {self.line_num}" if self.line_num > 0 else "File"
        return f"{icon} [{self.severity}] {loc}: {self.message}"


class XPlaneOBJValidator:
    """Validates X-Plane OBJ8 format files."""
    
    VALID_VERSIONS = ['800', '1000', '1100']
    
    def __init__(self, filepath: str):
        self.filepath = Path(filepath)
        self.errors: List[OBJValidationError] = []
        self.warnings: List[OBJValidationError] = []
        
        # Parsed data
        self.version = None
        self.textures: List[str] = []
        self.vertices: List[List[float]] = []
        self.point_counts = None
        self.tris_decl = None  # (offset, count)
        self.indices: List[int] = []
        
    def error(self, line_num: int, msg: str):
        self.errors.append(OBJValidationError(line_num, "ERROR", msg))
    
    def warning(self, line_num: int, msg: str):
        self.warnings.append(OBJValidationError(line_num, "WARNING", msg))
    
    def validate(self) -> Tuple[bool, List[OBJValidationError]]:
        """Run all validation checks. Returns (passed, issues)."""
        
        if not self.filepath.exists():
            self.error(0, f"File not found: {self.filepath}")
            return False, self.errors + self.warnings
        
        try:
            with open(self.filepath, 'r') as f:
                lines = f.readlines()
        except Exception as e:
            self.error(0, f"Cannot read file: {e}")
            return False, self.errors + self.warnings
        
        if len(lines) < 3:
            self.error(0, "File too short - missing required header")
            return False, self.errors + self.warnings
        
        # Validate header
        self._validate_header(lines)
        
        # Parse and validate content
        self._parse_content(lines)
        
        # Validate geometry consistency
        self._validate_geometry()
        
        # Validate textures exist
        self._validate_textures()
        
        passed = len(self.errors) == 0
        return passed, self.errors + self.warnings
    
    def _validate_header(self, lines: List[str]):
        """Validate X-Plane OBJ8 header."""
        
        # Line 1: Must be 'I' or 'A'
        line1 = lines[0].strip()
        if line1 not in ['I', 'A']:
            self.error(1, f"Invalid header line 1: Expected 'I' or 'A', got '{line1}'")
        
        # Line 2: Version (800, 1000, 1100)
        line2 = lines[1].strip()
        if line2 not in self.VALID_VERSIONS:
            self.error(2, f"Invalid version: Expected {self.VALID_VERSIONS}, got '{line2}'")
        self.version = line2
        
        # Line 3: Must be 'OBJ'
        line3 = lines[2].strip()
        if line3 != 'OBJ':
            self.error(3, f"Invalid header line 3: Expected 'OBJ', got '{line3}'")
    
    def _parse_content(self, lines: List[str]):
        """Parse OBJ content and validate line formats."""
        
        for i, line in enumerate(lines[3:], start=4):  # Skip header
            line = line.strip()
            
            if not line or line.startswith('#'):
                continue
            
            parts = line.split()
            if not parts:
                continue
            
            cmd = parts[0]
            
            if cmd == 'TEXTURE':
                if len(parts) < 2:
                    self.error(i, "TEXTURE command missing filename")
                else:
                    self.textures.append(parts[1])
            
            elif cmd == 'POINT_COUNTS':
                if len(parts) < 5:
                    self.error(i, "POINT_COUNTS requires 4 values: verts lines lights indices")
                else:
                    try:
                        self.point_counts = [int(p) for p in parts[1:5]]
                    except ValueError:
                        self.error(i, "POINT_COUNTS values must be integers")
            
            elif cmd == 'VT':
                if len(parts) != 9:
                    self.error(i, f"VT requires 8 values (x y z nx ny nz s t), got {len(parts)-1}")
                else:
                    try:
                        vertex = [float(p) for p in parts[1:9]]
                        self.vertices.append(vertex)
                    except ValueError:
                        self.error(i, "VT values must be numeric")
            
            elif cmd == 'TRIS':
                if len(parts) != 3:
                    self.error(i, "TRIS requires 2 values: offset count")
                else:
                    try:
                        self.tris_decl = (int(parts[1]), int(parts[2]))
                    except ValueError:
                        self.error(i, "TRIS values must be integers")
            
            elif cmd == 'IDX':
                if len(parts) != 2:
                    self.error(i, "IDX requires 1 value")
                else:
                    try:
                        self.indices.append(int(parts[1]))
                    except ValueError:
                        self.error(i, "IDX value must be integer")
            
            elif cmd == 'IDX10':
                if len(parts) != 11:
                    self.error(i, f"IDX10 requires 10 values, got {len(parts)-1}")
                else:
                    try:
                        for v in parts[1:11]:
                            self.indices.append(int(v))
                    except ValueError:
                        self.error(i, "IDX10 values must be integers")
    
    def _validate_geometry(self):
        """Validate geometry consistency."""
        
        # Check POINT_COUNTS present
        if self.point_counts is None:
            self.warning(0, "Missing POINT_COUNTS - recommended for X-Plane")
        else:
            expected_verts = self.point_counts[0]
            if len(self.vertices) != expected_verts:
                self.error(0, f"POINT_COUNTS declares {expected_verts} vertices, but found {len(self.vertices)}")
        
        # Check vertices exist
        if len(self.vertices) == 0:
            self.error(0, "No VT (vertex) lines found - object has no geometry")
        
        # Check TRIS declaration
        if self.tris_decl is None and len(self.indices) > 0:
            self.error(0, "Found IDX entries but no TRIS declaration")
        
        # Check indices within vertex range
        max_valid_idx = len(self.vertices) - 1
        for i, idx in enumerate(self.indices):
            if idx < 0 or idx > max_valid_idx:
                self.error(0, f"Index {idx} out of range (max valid: {max_valid_idx})")
                break  # Only report first occurrence
        
        # Check TRIS count matches indices
        if self.tris_decl:
            expected_indices = self.tris_decl[1]
            if len(self.indices) < expected_indices:
                self.error(0, f"TRIS declares {expected_indices} indices, but only {len(self.indices)} found")
    
    def _validate_textures(self):
        """Validate referenced textures exist."""
        
        obj_dir = self.filepath.parent
        
        for tex in self.textures:
            tex_path = obj_dir / tex
            if not tex_path.exists():
                self.warning(0, f"Referenced texture not found: {tex}")


def validate_file(filepath: str, verbose: bool = True) -> bool:
    """Validate a single OBJ file."""
    
    validator = XPlaneOBJValidator(filepath)
    passed, issues = validator.validate()
    
    if verbose:
        print(f"\n{'='*60}")
        print(f"Validating: {filepath}")
        print(f"{'='*60}")
        
        if passed and not issues:
            print("✅ PASSED - Valid X-Plane OBJ8 format")
        else:
            for issue in issues:
                print(f"  {issue}")
            
            if passed:
                print(f"\n⚠️  PASSED with {len(issues)} warning(s)")
            else:
                errors = [i for i in issues if i.severity == "ERROR"]
                print(f"\n🚨 FAILED - {len(errors)} error(s)")
    
    return passed


def validate_directory(dirpath: str) -> Dict[str, bool]:
    """Validate all OBJ files in a directory."""
    
    results = {}
    obj_files = list(Path(dirpath).rglob("*.obj"))
    
    print(f"Found {len(obj_files)} OBJ file(s) in {dirpath}")
    
    for obj_file in obj_files:
        results[str(obj_file)] = validate_file(str(obj_file))
    
    return results


def main():
    parser = argparse.ArgumentParser(description='X-Plane OBJ8 Format Validator')
    parser.add_argument('path', help='OBJ file or directory to validate')
    parser.add_argument('--all', '-a', action='store_true', 
                        help='Validate all OBJ files in directory recursively')
    parser.add_argument('--quiet', '-q', action='store_true',
                        help='Only show errors, not full output')
    
    args = parser.parse_args()
    
    path = Path(args.path)
    
    if args.all or path.is_dir():
        results = validate_directory(str(path))
        
        passed = sum(1 for v in results.values() if v)
        failed = len(results) - passed
        
        print(f"\n{'='*60}")
        print(f"SUMMARY: {passed} passed, {failed} failed out of {len(results)} files")
        
        sys.exit(0 if failed == 0 else 1)
    else:
        passed = validate_file(str(path), verbose=not args.quiet)
        sys.exit(0 if passed else 1)


if __name__ == '__main__':
    main()
