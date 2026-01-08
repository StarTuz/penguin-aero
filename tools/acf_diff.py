#!/usr/bin/env python3
"""
ACF Diff Tool

Compares two ACF files and shows differences.
Useful for comparing generated ACF against reference aircraft.

Usage:
    python acf_diff.py reference.acf generated.acf
    python acf_diff.py reference.acf generated.acf --output diff_report.md
"""

import json
import argparse
from pathlib import Path
from typing import Dict, List, Any, Tuple
from collections import defaultdict


def parse_acf_properties(acf_path: str) -> Dict[str, str]:
    """Parse all P (property) lines from an ACF file."""
    properties = {}
    
    with open(acf_path, 'r', errors='ignore') as f:
        for line in f:
            line = line.strip()
            if line.startswith('P '):
                parts = line.split(' ', 2)
                if len(parts) >= 3:
                    prop_path = parts[1]
                    value = parts[2]
                    properties[prop_path] = value
    
    return properties


def compare_properties(ref: Dict[str, str], gen: Dict[str, str]) -> Dict[str, Any]:
    """Compare two property dictionaries."""
    
    results = {
        'added': [],      # In generated, not in reference
        'removed': [],    # In reference, not in generated
        'changed': [],    # Different values
        'unchanged': 0    # Same values
    }
    
    ref_keys = set(ref.keys())
    gen_keys = set(gen.keys())
    
    # Added properties
    for key in gen_keys - ref_keys:
        results['added'].append({
            'property': key,
            'value': gen[key]
        })
    
    # Removed properties
    for key in ref_keys - gen_keys:
        results['removed'].append({
            'property': key,
            'value': ref[key]
        })
    
    # Changed properties
    for key in ref_keys & gen_keys:
        if ref[key] != gen[key]:
            # Calculate numeric difference if possible
            try:
                ref_val = float(ref[key])
                gen_val = float(gen[key])
                diff = gen_val - ref_val
                pct = (diff / ref_val * 100) if ref_val != 0 else 0
                results['changed'].append({
                    'property': key,
                    'ref': ref[key],
                    'gen': gen[key],
                    'diff': f"{diff:+.4f}",
                    'pct': f"{pct:+.2f}%"
                })
            except ValueError:
                results['changed'].append({
                    'property': key,
                    'ref': ref[key],
                    'gen': gen[key],
                    'diff': 'N/A',
                    'pct': 'N/A'
                })
        else:
            results['unchanged'] += 1
    
    return results


def categorize_by_component(properties: List[Dict]) -> Dict[str, List]:
    """Categorize properties by component (wing, body, engn, etc.)"""
    categories = defaultdict(list)
    
    for prop in properties:
        path = prop['property']
        if path.startswith('_wing'):
            categories['Wings'].append(prop)
        elif path.startswith('_body'):
            categories['Bodies'].append(prop)
        elif path.startswith('_engn'):
            categories['Engines'].append(prop)
        elif path.startswith('_gear'):
            categories['Landing Gear'].append(prop)
        elif path.startswith('_blad') or path.startswith('_prop'):
            categories['Propellers'].append(prop)
        elif path.startswith('acf/'):
            categories['Aircraft General'].append(prop)
        else:
            categories['Other'].append(prop)
    
    return dict(categories)


def generate_report(ref_path: str, gen_path: str, results: Dict) -> str:
    """Generate a markdown diff report."""
    
    lines = []
    lines.append(f"# ACF Diff Report")
    lines.append(f"")
    lines.append(f"**Reference**: {Path(ref_path).name}")
    lines.append(f"**Generated**: {Path(gen_path).name}")
    lines.append(f"")
    
    # Summary
    lines.append(f"## Summary")
    lines.append(f"")
    lines.append(f"| Metric | Count |")
    lines.append(f"|--------|-------|")
    lines.append(f"| Unchanged | {results['unchanged']} |")
    lines.append(f"| Changed | {len(results['changed'])} |")
    lines.append(f"| Added | {len(results['added'])} |")
    lines.append(f"| Removed | {len(results['removed'])} |")
    lines.append(f"")
    
    # Changed properties
    if results['changed']:
        lines.append(f"## Changed Properties ({len(results['changed'])})")
        lines.append(f"")
        
        categories = categorize_by_component(results['changed'])
        for cat, props in sorted(categories.items()):
            lines.append(f"### {cat}")
            lines.append(f"")
            lines.append(f"| Property | Reference | Generated | Diff |")
            lines.append(f"|----------|-----------|-----------|------|")
            for p in props[:20]:  # Limit to 20 per category
                lines.append(f"| `{p['property'][:40]}` | {p['ref'][:15]} | {p['gen'][:15]} | {p['pct']} |")
            if len(props) > 20:
                lines.append(f"| ... | {len(props) - 20} more | ... | ... |")
            lines.append(f"")
    
    # Added properties
    if results['added']:
        lines.append(f"## Added Properties ({len(results['added'])})")
        lines.append(f"")
        lines.append(f"| Property | Value |")
        lines.append(f"|----------|-------|")
        for p in results['added'][:30]:
            lines.append(f"| `{p['property'][:50]}` | {p['value'][:20]} |")
        if len(results['added']) > 30:
            lines.append(f"| ... | {len(results['added']) - 30} more |")
        lines.append(f"")
    
    # Removed properties
    if results['removed']:
        lines.append(f"## Removed Properties ({len(results['removed'])})")
        lines.append(f"")
        lines.append(f"> ⚠️ These properties exist in reference but not in generated.")
        lines.append(f"")
        lines.append(f"| Property | Reference Value |")
        lines.append(f"|----------|-----------------|")
        for p in results['removed'][:30]:
            lines.append(f"| `{p['property'][:50]}` | {p['value'][:20]} |")
        if len(results['removed']) > 30:
            lines.append(f"| ... | {len(results['removed']) - 30} more |")
    
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description='ACF Diff Tool')
    parser.add_argument('reference', help='Reference ACF file')
    parser.add_argument('generated', help='Generated ACF file')
    parser.add_argument('--output', '-o', help='Output markdown report')
    parser.add_argument('--json', '-j', help='Output JSON diff')
    parser.add_argument('--quiet', '-q', action='store_true', help='Quiet mode')
    
    args = parser.parse_args()
    
    if not args.quiet:
        print(f"=== ACF Diff Tool ===")
        print(f"Reference: {args.reference}")
        print(f"Generated: {args.generated}")
    
    # Parse both files
    ref_props = parse_acf_properties(args.reference)
    gen_props = parse_acf_properties(args.generated)
    
    if not args.quiet:
        print(f"\nReference properties: {len(ref_props)}")
        print(f"Generated properties: {len(gen_props)}")
    
    # Compare
    results = compare_properties(ref_props, gen_props)
    
    # Output
    if not args.quiet:
        print(f"\n=== Diff Summary ===")
        print(f"Unchanged: {results['unchanged']}")
        print(f"Changed: {len(results['changed'])}")
        print(f"Added: {len(results['added'])}")
        print(f"Removed: {len(results['removed'])}")
    
    if args.output:
        report = generate_report(args.reference, args.generated, results)
        with open(args.output, 'w') as f:
            f.write(report)
        print(f"\nReport saved: {args.output}")
    
    if args.json:
        with open(args.json, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"JSON saved: {args.json}")


if __name__ == '__main__':
    main()
