#!/usr/bin/env python3
"""
Dependency Validator

Validates all file dependencies for X-Plane aircraft packages.
Implements transitive dependency resolution per Jaana's recommendation.

Dependencies validated:
- ACF → OBJ files
- ACF → AFL (airfoil) files  
- ACF → PNG textures
- OBJ → PNG textures

Usage:
    python dependency_validator.py aircraft.acf
    python dependency_validator.py aircraft.acf --json
    python dependency_validator.py aircraft.acf --dry-run
"""

import os
import re
import sys
import json
import argparse
from pathlib import Path
from typing import Dict, List, Set, Tuple, Any
from dataclasses import dataclass, field, asdict


@dataclass
class Dependency:
    """Represents a single dependency."""
    source_file: str
    dep_type: str  # 'obj', 'texture', 'airfoil'
    referenced_path: str
    resolved_path: str
    exists: bool
    line_number: int = 0


@dataclass 
class ValidationResult:
    """Result of dependency validation."""
    aircraft_path: str
    total_dependencies: int = 0
    valid_dependencies: int = 0
    missing_dependencies: int = 0
    dependencies: List[Dependency] = field(default_factory=list)
    
    @property
    def passed(self) -> bool:
        return self.missing_dependencies == 0


class DependencyValidator:
    """Validates all file dependencies for an aircraft."""
    
    def __init__(self, acf_path: str, xplane_root: str = None):
        self.acf_path = Path(acf_path)
        self.aircraft_dir = self.acf_path.parent
        self.result = ValidationResult(aircraft_path=str(self.acf_path))
        
        # Detect X-Plane root for system file resolution
        if xplane_root:
            self.xplane_root = Path(xplane_root)
        else:
            # Try to detect from aircraft path (walk up to find X-Plane12 or similar)
            self.xplane_root = self._detect_xplane_root()
        
        # System paths for shared resources
        self.airfoils_dir = self.xplane_root / 'Airfoils' if self.xplane_root else None
    
    def _detect_xplane_root(self) -> Path:
        """Detect X-Plane installation root from aircraft path."""
        current = self.aircraft_dir
        for _ in range(10):  # Max 10 levels up
            # Check for typical X-Plane markers
            if (current / 'Airfoils').exists() and (current / 'Aircraft').exists():
                return current
            if current.parent == current:
                break
            current = current.parent
        return None
        
    def validate(self) -> ValidationResult:
        """Run full dependency validation."""
        # Parse ACF for dependencies
        acf_deps = self._parse_acf_dependencies()
        
        # Validate each dependency
        for dep in acf_deps:
            self.result.dependencies.append(dep)
            self.result.total_dependencies += 1
            if dep.exists:
                self.result.valid_dependencies += 1
            else:
                self.result.missing_dependencies += 1
        
        # Transitive: validate OBJ → texture dependencies
        for dep in list(self.result.dependencies):
            if dep.dep_type == 'obj' and dep.exists:
                texture_deps = self._parse_obj_textures(dep.resolved_path)
                for tex_dep in texture_deps:
                    self.result.dependencies.append(tex_dep)
                    self.result.total_dependencies += 1
                    if tex_dep.exists:
                        self.result.valid_dependencies += 1
                    else:
                        self.result.missing_dependencies += 1
        
        return self.result
    
    def _parse_acf_dependencies(self) -> List[Dependency]:
        """Parse ACF file for all file references."""
        dependencies = []
        
        with open(self.acf_path, 'r', errors='ignore') as f:
            for line_num, line in enumerate(f, 1):
                if not line.startswith('P '):
                    continue
                
                parts = line.strip().split(' ', 2)
                if len(parts) < 3:
                    continue
                    
                prop, value = parts[1], parts[2].strip()
                
                # Skip empty values
                if not value:
                    continue
                
                # OBJ file references
                if '_v10_att_file_stl' in prop and value:
                    dep = self._create_dependency(
                        source=str(self.acf_path),
                        dep_type='obj',
                        ref_path=value,
                        line_num=line_num
                    )
                    if dep:
                        dependencies.append(dep)
                
                # Airfoil references
                elif '_afl_file' in prop and value:
                    dep = self._create_dependency(
                        source=str(self.acf_path),
                        dep_type='airfoil',
                        ref_path=value,
                        line_num=line_num
                    )
                    if dep:
                        dependencies.append(dep)
                
                # Texture references (livery, panel, etc.)
                elif ('_tex_' in prop or '_png' in prop) and value.endswith('.png'):
                    dep = self._create_dependency(
                        source=str(self.acf_path),
                        dep_type='texture',
                        ref_path=value,
                        line_num=line_num
                    )
                    if dep:
                        dependencies.append(dep)
        
        return dependencies
    
    def _parse_obj_textures(self, obj_path: str) -> List[Dependency]:
        """Parse OBJ file for TEXTURE references (transitive deps)."""
        dependencies = []
        obj_dir = Path(obj_path).parent
        
        try:
            with open(obj_path, 'r', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if line.startswith('TEXTURE ') or line.startswith('TEXTURE\t'):
                        parts = line.split(None, 1)
                        if len(parts) >= 2:
                            texture_ref = parts[1].strip()
                            dep = self._create_dependency(
                                source=obj_path,
                                dep_type='texture',
                                ref_path=texture_ref,
                                line_num=line_num,
                                base_dir=obj_dir
                            )
                            if dep:
                                dependencies.append(dep)
        except Exception:
            pass
            
        return dependencies
    
    def _create_dependency(self, source: str, dep_type: str, ref_path: str, 
                          line_num: int, base_dir: Path = None) -> Dependency:
        """Create a Dependency object with path resolution."""
        if base_dir is None:
            base_dir = self.aircraft_dir
        
        resolved = None
        exists = False
        
        # Handle relative paths
        if ref_path.startswith('../'):
            resolved = (base_dir / ref_path).resolve()
            exists = resolved.exists()
        elif ref_path.startswith('./'):
            resolved = (base_dir / ref_path[2:]).resolve()
            exists = resolved.exists()
        else:
            # Try relative to base_dir first
            resolved = base_dir / ref_path
            exists = resolved.exists()
            
            if not exists:
                # Try objects/ subdirectory
                resolved = base_dir / 'objects' / ref_path
                exists = resolved.exists()
            
            # For airfoils, also check X-Plane system Airfoils folder
            if not exists and dep_type == 'airfoil' and self.airfoils_dir:
                system_afl = self.airfoils_dir / ref_path
                if system_afl.exists():
                    resolved = system_afl
                    exists = True
        
        return Dependency(
            source_file=source,
            dep_type=dep_type,
            referenced_path=ref_path,
            resolved_path=str(resolved),
            exists=exists,
            line_number=line_num
        )
    
    def print_report(self):
        """Print human-readable validation report."""
        result = self.result
        
        print("=" * 60)
        print("DEPENDENCY VALIDATION REPORT")
        print("=" * 60)
        print(f"Aircraft: {result.aircraft_path}")
        print(f"Total dependencies: {result.total_dependencies}")
        print(f"Valid: {result.valid_dependencies}")
        print(f"Missing: {result.missing_dependencies}")
        print()
        
        if result.passed:
            print("✅ PASSED - All dependencies found")
        else:
            print("❌ FAILED - Missing dependencies:")
            print()
            for dep in result.dependencies:
                if not dep.exists:
                    print(f"  [{dep.dep_type.upper()}] {dep.referenced_path}")
                    print(f"      Source: {Path(dep.source_file).name}:{dep.line_number}")
                    print(f"      Expected: {dep.resolved_path}")
                    print()
        
        print("-" * 60)
        
        # Show dependency tree summary
        by_type = {}
        for dep in result.dependencies:
            by_type.setdefault(dep.dep_type, {'valid': 0, 'missing': 0})
            if dep.exists:
                by_type[dep.dep_type]['valid'] += 1
            else:
                by_type[dep.dep_type]['missing'] += 1
        
        print("By type:")
        for dtype, counts in sorted(by_type.items()):
            status = "✅" if counts['missing'] == 0 else "❌"
            print(f"  {status} {dtype}: {counts['valid']} valid, {counts['missing']} missing")
    
    def to_json(self) -> str:
        """Return JSON representation for CI integration."""
        output = {
            'aircraft': str(self.result.aircraft_path),
            'passed': self.result.passed,
            'summary': {
                'total': self.result.total_dependencies,
                'valid': self.result.valid_dependencies,
                'missing': self.result.missing_dependencies
            },
            'missing_files': [
                {
                    'type': dep.dep_type,
                    'reference': dep.referenced_path,
                    'source': dep.source_file,
                    'line': dep.line_number
                }
                for dep in self.result.dependencies if not dep.exists
            ]
        }
        return json.dumps(output, indent=2)


def main():
    parser = argparse.ArgumentParser(description='Validate aircraft dependencies')
    parser.add_argument('acf', help='ACF file to validate')
    parser.add_argument('--json', '-j', action='store_true', 
                        help='Output as JSON for CI integration')
    parser.add_argument('--dry-run', '-n', action='store_true',
                        help='Show what would be validated without detailed checks')
    
    args = parser.parse_args()
    
    if not Path(args.acf).exists():
        print(f"Error: ACF file not found: {args.acf}")
        sys.exit(1)
    
    validator = DependencyValidator(args.acf)
    
    if args.dry_run:
        print(f"Would validate dependencies for: {args.acf}")
        print(f"Aircraft directory: {validator.aircraft_dir}")
        sys.exit(0)
    
    result = validator.validate()
    
    if args.json:
        print(validator.to_json())
    else:
        validator.print_report()
    
    sys.exit(0 if result.passed else 1)


if __name__ == '__main__':
    main()
