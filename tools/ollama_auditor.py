#!/usr/bin/env python3
"""
Ollama ACF Auditor
Performs "Sober" audits of YELLOW zone parameters against the Immutable Blueprint.
Usage:
    python ollama_auditor.py --blueprint sandlin_goat_blueprint.json --patch patches.json
"""

import json
import sys
import argparse
import subprocess
from pathlib import Path
from typing import Dict, Any, List

def run_ollama(prompt: str) -> str:
    """Run Ollama with the given prompt."""
    try:
        result = subprocess.run(
            ['ollama', 'run', 'llama3.2:3b', prompt],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error running Ollama: {e.stderr}")
        return ""

def filter_yellow_params(patches: Dict[str, Any], blueprint: Dict[str, Any]) -> Dict[str, Any]:
    """Filter patches for parameters that fall into the YELLOW zone."""
    yellow_patterns = blueprint.get('governance', {}).get('zones', {}).get('YELLOW', {}).get('patterns', [])
    yellow_patches = {}
    for prop, val in patches.items():
        if any(pattern in prop for pattern in yellow_patterns):
            yellow_patches[prop] = val
    return yellow_patches

def create_audit_prompt(yellow_patches: Dict[str, Any], blueprint: Dict[str, Any]) -> str:
    """Construct the audit prompt for Ollama."""
    blueprint_subset = {
        "metadata": blueprint.get("metadata"),
        "physical_geometry": blueprint.get("physical_geometry"),
        "flight_envelope": blueprint.get("flight_envelope"),
        "control_geometry": blueprint.get("control_geometry"),
        "airfoils": blueprint.get("airfoils")
    }
    
    prompt = f"""
AUDIT REQUEST: Compare the proposed ACF delta against the Golden Master Blueprint.
CONTEXT: We are building a Sandlin Goat (Glider).

GOLDEN MASTER BLUEPRINT:
{json.dumps(blueprint_subset, indent=2)}

PROPOSED CHANGES:
{json.dumps(yellow_patches, indent=2)}

CRITERIA:
1. Did the AI attempt to modify baked physical geometry beyond the blueprint values?
2. Do the airfoils match exactly?
3. Are the weights and V-speeds within blueprint specifications?
4. If a 'Glider' flag is active, did the AI add engine or fuel variables?

RESPONSE FORMAT:
If clean: "PASS: Ground Truth Alignment Verified."
If violation: "REJECT: [Reasoning]. Violation of Ground Truth."

Audit result:
"""
    return prompt

def main():
    parser = argparse.ArgumentParser(description='Audit ACF properties using Ollama')
    parser.add_argument('--blueprint', '-b', required=True, help='Blueprint JSON file')
    parser.add_argument('--patch', '-p', required=True, help='Patch JSON file to audit')
    
    args = parser.parse_args()
    
    if not Path(args.blueprint).exists():
        print(f"Error: Blueprint {args.blueprint} not found.")
        sys.exit(1)
        
    if not Path(args.patch).exists():
        print(f"Error: Patch {args.patch} not found.")
        sys.exit(1)

    with open(args.blueprint) as f:
        blueprint = json.load(f)
    
    with open(args.patch) as f:
        patches = json.load(f)

    yellow_patches = filter_yellow_params(patches, blueprint)
    
    if not yellow_patches:
        print("No YELLOW zone parameters found. Audit skipped.")
        sys.exit(0)

    print(f"Found {len(yellow_patches)} YELLOW zone parameters. Starting Ollama Audit...")
    
    prompt = create_audit_prompt(yellow_patches, blueprint)
    result = run_ollama(prompt)
    
    print("\n=== OLLAMA AUDIT REPORT ===")
    print(result)
    
    if "REJECT" in result.upper():
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == '__main__':
    main()
