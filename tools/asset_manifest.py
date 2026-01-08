#!/usr/bin/env python3
"""
Asset Manifest System

Generates and validates asset manifests for X-Plane aircraft packages.
Per Viktor's recommendation: parse OBJ TEXTURE commands, handle relative paths.

Usage:
    python asset_manifest.py generate aircraft.acf
    python asset_manifest.py validate manifest.json
"""

import os
import re
import sys
import json
import argparse
from pathlib import Path
from typing import Dict, List, Set, Any
from dataclasses import dataclass, field, asdict


@dataclass
class AssetManifest:
    """Asset manifest for an aircraft package."""
    aircraft_name: str
    acf_file: str
    generated_at: str
    obj_files: List[str] = field(default_factory=list)
    textures: List[str] = field(default_factory=list)
    airfoils: List[str] = field(default_factory=list)
    sounds: List[str] = field(default_factory=list)
    plugins: List[str] = field(default_factory=list)
    total_size_bytes: int = 0


class ManifestGenerator:
    """Generates asset manifests from ACF files."""
    
    def __init__(self, acf_path: str):
        self.acf_path = Path(acf_path)
        self.aircraft_dir = self.acf_path.parent
        self.manifest = AssetManifest(
            aircraft_name=self.acf_path.stem,
            acf_file=self.acf_path.name,
            generated_at=""
        )
    
    def generate(self) -> AssetManifest:
        """Generate manifest by scanning ACF and directory."""
        from datetime import datetime
        self.manifest.generated_at = datetime.now().isoformat()
        
        # Parse ACF for referenced files
        self._parse_acf_references()
        
        # Scan directory for all assets
        self._scan_directory()
        
        # Calculate total size
        self._calculate_size()
        
        return self.manifest
    
    def _parse_acf_references(self):
        """Parse ACF for file references."""
        with open(self.acf_path, 'r', errors='ignore') as f:
            for line in f:
                if not line.startswith('P '):
                    continue
                
                parts = line.strip().split(' ', 2)
                if len(parts) < 3:
                    continue
                
                prop, value = parts[1], parts[2].strip()
                if not value:
                    continue
                
                # OBJ references
                if '_v10_att_file_stl' in prop:
                    self._add_obj(value)
                
                # Airfoil references  
                elif '_afl_file' in prop:
                    if value not in self.manifest.airfoils:
                        self.manifest.airfoils.append(value)
                
                # Texture references
                elif value.endswith('.png'):
                    if value not in self.manifest.textures:
                        self.manifest.textures.append(value)
    
    def _add_obj(self, obj_ref: str):
        """Add OBJ and parse its texture dependencies."""
        if obj_ref in self.manifest.obj_files:
            return
        
        self.manifest.obj_files.append(obj_ref)
        
        # Resolve path and parse for textures
        obj_path = self._resolve_path(obj_ref)
        if obj_path and obj_path.exists():
            self._parse_obj_textures(obj_path)
    
    def _parse_obj_textures(self, obj_path: Path):
        """Parse OBJ file for TEXTURE commands (transitive deps)."""
        try:
            with open(obj_path, 'r', errors='ignore') as f:
                for line in f:
                    line = line.strip()
                    if line.startswith('TEXTURE ') or line.startswith('TEXTURE\t'):
                        parts = line.split(None, 1)
                        if len(parts) >= 2:
                            tex_ref = parts[1].strip()
                            if tex_ref and tex_ref not in self.manifest.textures:
                                self.manifest.textures.append(tex_ref)
        except Exception:
            pass
    
    def _resolve_path(self, ref: str) -> Path:
        """Resolve a file reference to absolute path."""
        if ref.startswith('../'):
            return (self.aircraft_dir / ref).resolve()
        elif ref.startswith('./'):
            return (self.aircraft_dir / ref[2:]).resolve()
        else:
            # Try direct
            direct = self.aircraft_dir / ref
            if direct.exists():
                return direct
            # Try objects/
            objects = self.aircraft_dir / 'objects' / ref
            if objects.exists():
                return objects
            return direct
    
    def _scan_directory(self):
        """Scan aircraft directory for all assets."""
        for path in self.aircraft_dir.rglob('*'):
            if path.is_file():
                rel = str(path.relative_to(self.aircraft_dir))
                
                # Plugins
                if 'plugins' in rel.lower() and rel.endswith('.lua'):
                    if rel not in self.manifest.plugins:
                        self.manifest.plugins.append(rel)
                
                # Sounds
                if rel.endswith('.wav') or rel.endswith('.ogg'):
                    if rel not in self.manifest.sounds:
                        self.manifest.sounds.append(rel)
    
    def _calculate_size(self):
        """Calculate total size of all assets."""
        total = 0
        
        # ACF file
        total += self.acf_path.stat().st_size
        
        # All referenced files
        for ref in (self.manifest.obj_files + self.manifest.textures):
            path = self._resolve_path(ref)
            if path and path.exists():
                total += path.stat().st_size
        
        self.manifest.total_size_bytes = total
    
    def save(self, output_path: str = None) -> str:
        """Save manifest to JSON file."""
        if output_path is None:
            output_path = self.aircraft_dir / 'manifest.json'
        
        manifest_dict = asdict(self.manifest)
        
        with open(output_path, 'w') as f:
            json.dump(manifest_dict, f, indent=2)
        
        return str(output_path)


def validate_manifest(manifest_path: str, aircraft_dir: str = None) -> Dict[str, Any]:
    """Validate a manifest against the filesystem."""
    with open(manifest_path) as f:
        manifest = json.load(f)
    
    if aircraft_dir is None:
        aircraft_dir = Path(manifest_path).parent
    else:
        aircraft_dir = Path(aircraft_dir)
    
    result = {
        'valid': True,
        'missing_files': [],
        'extra_files': [],
        'summary': {}
    }
    
    # Check all referenced files exist
    for obj in manifest.get('obj_files', []):
        path = aircraft_dir / obj
        if not path.exists():
            path = aircraft_dir / 'objects' / obj
        if not path.exists():
            result['missing_files'].append(('obj', obj))
            result['valid'] = False
    
    for tex in manifest.get('textures', []):
        path = aircraft_dir / tex
        if not path.exists():
            path = aircraft_dir / 'objects' / tex
        if not path.exists() and not tex.startswith('../'):
            result['missing_files'].append(('texture', tex))
            result['valid'] = False
    
    result['summary'] = {
        'obj_files': len(manifest.get('obj_files', [])),
        'textures': len(manifest.get('textures', [])),
        'airfoils': len(manifest.get('airfoils', [])),
        'missing': len(result['missing_files'])
    }
    
    return result


def main():
    parser = argparse.ArgumentParser(description='Asset Manifest System')
    subparsers = parser.add_subparsers(dest='command')
    
    # Generate command
    gen_parser = subparsers.add_parser('generate', help='Generate manifest from ACF')
    gen_parser.add_argument('acf', help='ACF file')
    gen_parser.add_argument('--output', '-o', help='Output manifest path')
    
    # Validate command
    val_parser = subparsers.add_parser('validate', help='Validate manifest')
    val_parser.add_argument('manifest', help='Manifest JSON file')
    val_parser.add_argument('--aircraft-dir', help='Aircraft directory')
    
    args = parser.parse_args()
    
    if args.command == 'generate':
        generator = ManifestGenerator(args.acf)
        manifest = generator.generate()
        output = generator.save(args.output)
        
        print(f"Generated manifest: {output}")
        print(f"  OBJ files: {len(manifest.obj_files)}")
        print(f"  Textures: {len(manifest.textures)}")
        print(f"  Airfoils: {len(manifest.airfoils)}")
        print(f"  Total size: {manifest.total_size_bytes / 1024 / 1024:.2f} MB")
    
    elif args.command == 'validate':
        result = validate_manifest(args.manifest, args.aircraft_dir)
        
        if result['valid']:
            print("✅ Manifest valid - all files present")
        else:
            print("❌ Manifest invalid - missing files:")
            for ftype, fpath in result['missing_files']:
                print(f"  [{ftype}] {fpath}")
        
        sys.exit(0 if result['valid'] else 1)
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
