#!/usr/bin/env python3
"""
Dependency Graph Builder

Builds and visualizes transitive dependency graphs for X-Plane aircraft.
Per Jaana's recommendation: full dependency tree with JSON storage.

Usage:
    python dependency_graph.py build aircraft.acf
    python dependency_graph.py visualize graph.json
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Dict, List, Set, Any, Optional
from dataclasses import dataclass, field, asdict
from collections import defaultdict


@dataclass
class DependencyNode:
    """A node in the dependency graph."""
    path: str
    node_type: str  # 'acf', 'obj', 'texture', 'airfoil', 'sound'
    exists: bool
    size_bytes: int = 0
    dependencies: List[str] = field(default_factory=list)


class DependencyGraph:
    """Build and manage transitive dependency graphs."""
    
    def __init__(self, acf_path: str):
        self.acf_path = Path(acf_path)
        self.aircraft_dir = self.acf_path.parent
        self.xplane_root = self._detect_xplane_root()
        self.nodes: Dict[str, DependencyNode] = {}
        self.root_node = str(self.acf_path)
    
    def _detect_xplane_root(self) -> Optional[Path]:
        """Detect X-Plane installation root."""
        current = self.aircraft_dir
        for _ in range(10):
            if (current / 'Airfoils').exists() and (current / 'Aircraft').exists():
                return current
            if current.parent == current:
                break
            current = current.parent
        return None
    
    def build(self) -> Dict[str, DependencyNode]:
        """Build the complete dependency graph."""
        # Start with ACF as root
        self._add_acf_node()
        
        # Parse ACF for dependencies
        self._parse_acf()
        
        # Recursively resolve dependencies (OBJ → texture)
        self._resolve_transitive()
        
        return self.nodes
    
    def _add_acf_node(self):
        """Add the root ACF node."""
        self.nodes[str(self.acf_path)] = DependencyNode(
            path=str(self.acf_path),
            node_type='acf',
            exists=self.acf_path.exists(),
            size_bytes=self.acf_path.stat().st_size if self.acf_path.exists() else 0
        )
    
    def _parse_acf(self):
        """Parse ACF and add direct dependencies."""
        acf_node = self.nodes[str(self.acf_path)]
        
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
                    self._add_dependency(acf_node, value, 'obj')
                
                # Airfoil references
                elif '_afl_file' in prop:
                    self._add_dependency(acf_node, value, 'airfoil')
                
                # Texture references
                elif value.endswith('.png'):
                    self._add_dependency(acf_node, value, 'texture')
    
    def _add_dependency(self, parent: DependencyNode, ref: str, dep_type: str):
        """Add a dependency node and link to parent."""
        resolved, exists = self._resolve_path(ref, dep_type)
        node_key = str(resolved)
        
        if node_key not in self.nodes:
            size = resolved.stat().st_size if exists else 0
            self.nodes[node_key] = DependencyNode(
                path=node_key,
                node_type=dep_type,
                exists=exists,
                size_bytes=size
            )
        
        if node_key not in parent.dependencies:
            parent.dependencies.append(node_key)
    
    def _resolve_path(self, ref: str, dep_type: str) -> tuple:
        """Resolve reference to path and check existence."""
        # Handle relative paths
        if ref.startswith('../'):
            resolved = (self.aircraft_dir / ref).resolve()
        elif ref.startswith('./'):
            resolved = (self.aircraft_dir / ref[2:]).resolve()
        else:
            resolved = self.aircraft_dir / ref
            if not resolved.exists():
                resolved = self.aircraft_dir / 'objects' / ref
            
            # Check system airfoils
            if not resolved.exists() and dep_type == 'airfoil' and self.xplane_root:
                system_afl = self.xplane_root / 'Airfoils' / ref
                if system_afl.exists():
                    resolved = system_afl
        
        return resolved, resolved.exists()
    
    def _resolve_transitive(self):
        """Resolve transitive dependencies (OBJ → textures)."""
        for node in list(self.nodes.values()):
            if node.node_type == 'obj' and node.exists:
                self._parse_obj_textures(node)
    
    def _parse_obj_textures(self, obj_node: DependencyNode):
        """Parse OBJ for TEXTURE dependencies."""
        try:
            obj_dir = Path(obj_node.path).parent
            with open(obj_node.path, 'r', errors='ignore') as f:
                for line in f:
                    line = line.strip()
                    if line.startswith('TEXTURE ') or line.startswith('TEXTURE\t'):
                        parts = line.split(None, 1)
                        if len(parts) >= 2:
                            tex_ref = parts[1].strip()
                            # Resolve relative to OBJ location
                            tex_path = obj_dir / tex_ref
                            if not tex_path.exists():
                                tex_path = obj_dir / 'objects' / tex_ref
                            
                            node_key = str(tex_path.resolve())
                            if node_key not in self.nodes:
                                exists = tex_path.exists()
                                self.nodes[node_key] = DependencyNode(
                                    path=node_key,
                                    node_type='texture',
                                    exists=exists,
                                    size_bytes=tex_path.stat().st_size if exists else 0
                                )
                            
                            if node_key not in obj_node.dependencies:
                                obj_node.dependencies.append(node_key)
        except Exception:
            pass
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary statistics."""
        by_type = defaultdict(lambda: {'count': 0, 'missing': 0, 'size': 0})
        
        for node in self.nodes.values():
            by_type[node.node_type]['count'] += 1
            if not node.exists:
                by_type[node.node_type]['missing'] += 1
            by_type[node.node_type]['size'] += node.size_bytes
        
        total_missing = sum(d['missing'] for d in by_type.values())
        
        return {
            'root': self.root_node,
            'total_nodes': len(self.nodes),
            'total_missing': total_missing,
            'valid': total_missing == 0,
            'by_type': dict(by_type)
        }
    
    def to_json(self) -> str:
        """Export graph as JSON."""
        output = {
            'root': self.root_node,
            'summary': self.get_summary(),
            'nodes': {k: asdict(v) for k, v in self.nodes.items()}
        }
        return json.dumps(output, indent=2)
    
    def save(self, output_path: str = None) -> str:
        """Save graph to JSON file."""
        if output_path is None:
            output_path = self.aircraft_dir / 'dependency_graph.json'
        
        with open(output_path, 'w') as f:
            f.write(self.to_json())
        
        return str(output_path)
    
    def print_tree(self, max_depth: int = 3):
        """Print dependency tree."""
        def _print_node(node_key: str, depth: int, visited: Set[str]):
            if depth > max_depth or node_key in visited:
                return
            
            visited.add(node_key)
            node = self.nodes.get(node_key)
            if not node:
                return
            
            indent = "  " * depth
            status = "✅" if node.exists else "❌"
            name = Path(node.path).name
            print(f"{indent}{status} [{node.node_type}] {name}")
            
            for dep in node.dependencies:
                _print_node(dep, depth + 1, visited)
        
        print(f"Dependency Tree: {Path(self.root_node).name}")
        print("=" * 50)
        _print_node(self.root_node, 0, set())


def main():
    parser = argparse.ArgumentParser(description='Dependency Graph Builder')
    subparsers = parser.add_subparsers(dest='command')
    
    # Build command
    build_parser = subparsers.add_parser('build', help='Build dependency graph')
    build_parser.add_argument('acf', help='ACF file')
    build_parser.add_argument('--output', '-o', help='Output JSON path')
    build_parser.add_argument('--tree', '-t', action='store_true', help='Print tree')
    
    # Visualize command  
    viz_parser = subparsers.add_parser('visualize', help='Visualize graph')
    viz_parser.add_argument('graph', help='Graph JSON file')
    
    args = parser.parse_args()
    
    if args.command == 'build':
        graph = DependencyGraph(args.acf)
        graph.build()
        
        summary = graph.get_summary()
        print(f"Built dependency graph: {summary['total_nodes']} nodes")
        print(f"Missing: {summary['total_missing']}")
        print(f"Valid: {'✅ Yes' if summary['valid'] else '❌ No'}")
        
        if args.tree:
            print()
            graph.print_tree()
        
        output = graph.save(args.output)
        print(f"\nSaved to: {output}")
    
    elif args.command == 'visualize':
        with open(args.graph) as f:
            data = json.load(f)
        
        print(f"Root: {Path(data['root']).name}")
        print(f"Nodes: {data['summary']['total_nodes']}")
        print(f"Missing: {data['summary']['total_missing']}")
        
        print("\nBy type:")
        for dtype, info in data['summary']['by_type'].items():
            status = "✅" if info['missing'] == 0 else "❌"
            size_mb = info['size'] / 1024 / 1024
            print(f"  {status} {dtype}: {info['count']} ({size_mb:.2f} MB)")
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
