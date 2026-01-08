#!/usr/bin/env python3
"""
Trident Aerospace CI Pipeline

Unified workflow: parse → validate → generate → visualize → test

Usage:
    python ci_pipeline.py run config.yaml --reference reference.acf
    python ci_pipeline.py status
"""

import subprocess
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List


# Tool paths
TOOLS_DIR = Path(__file__).parent
SCHEMA_PATH = TOOLS_DIR / "acf_schema.json"
KB_PATH = TOOLS_DIR / "knowledge_base.json"


class Pipeline:
    """CI Pipeline with Red Team validation at each step."""
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.results = {
            'timestamp': datetime.now().isoformat(),
            'steps': [],
            'passed': True
        }
    
    def log(self, message: str, level: str = 'INFO'):
        """Log a message."""
        if self.verbose:
            icons = {'INFO': '📋', 'OK': '✅', 'WARN': '⚠️', 'ERROR': '🚨'}
            icon = icons.get(level, '📋')
            print(f"{icon} {message}")
    
    def run_step(self, name: str, cmd: List[str], critical: bool = True) -> bool:
        """Run a pipeline step."""
        self.log(f"Step: {name}")
        
        step_result = {
            'name': name,
            'command': ' '.join(cmd),
            'passed': False,
            'output': ''
        }
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            step_result['output'] = result.stdout + result.stderr
            step_result['passed'] = result.returncode == 0
            
            if step_result['passed']:
                self.log(f"  {name}: PASSED", 'OK')
            else:
                self.log(f"  {name}: FAILED (exit {result.returncode})", 'ERROR')
                if self.verbose:
                    print(f"    Output: {result.stderr[:200]}")
                if critical:
                    self.results['passed'] = False
        
        except subprocess.TimeoutExpired:
            step_result['output'] = 'TIMEOUT'
            self.log(f"  {name}: TIMEOUT", 'ERROR')
            if critical:
                self.results['passed'] = False
        
        except Exception as e:
            step_result['output'] = str(e)
            self.log(f"  {name}: ERROR - {e}", 'ERROR')
            if critical:
                self.results['passed'] = False
        
        self.results['steps'].append(step_result)
        return step_result['passed']
    
    def run_full_pipeline(self, config_path: str, reference_acf: str = None, 
                          output_acf: str = None, acf_path: str = None):
        """Run the full CI pipeline."""
        
        self.log("=== Trident Aerospace CI Pipeline ===")
        self.log(f"Config: {config_path}")
        
        # Load config to get acf_path if specified
        config_dir = Path(config_path).parent
        if not acf_path:
            try:
                import yaml
                with open(config_path) as f:
                    cfg = yaml.safe_load(f)
                    acf_path = cfg.get('acf_path')
            except:
                pass
        
        # Step 1: Dependency Validation (FIRST per Kelsey's recommendation)
        if acf_path and Path(acf_path).exists():
            self.log(f"ACF Path: {acf_path}")
            passed = self.run_step(
                "Validate Dependencies",
                [sys.executable, str(TOOLS_DIR / "dependency_validator.py"),
                 acf_path],
                critical=True
            )
            if not passed:
                self.log("Pipeline failed at dependency validation step", 'ERROR')
                self.log("Fix missing dependencies before proceeding", 'ERROR')
                return self.results
        else:
            self.log("No ACF path specified, skipping dependency validation", 'WARN')
        
        # Step 2: Validate schema exists
        if not SCHEMA_PATH.exists():
            self.log(f"Schema not found: {SCHEMA_PATH}", 'ERROR')
            self.results['passed'] = False
            return self.results
        
        self.log(f"Schema: {SCHEMA_PATH}", 'OK')
        
        # Step 3: Validate config with schema
        self.run_step(
            "Validate Config",
            [sys.executable, str(TOOLS_DIR / "acf_patcher_validated.py"),
             config_path, reference_acf or "/dev/null",  # Dry run if no ref
             "--schema", str(SCHEMA_PATH), "--dry-run"],
            critical=True
        )
        
        if not self.results['passed']:
            self.log("Pipeline failed at validation step", 'ERROR')
            return self.results
        
        # Step 3: Visualize geometry
        output_dir = Path(config_path).parent
        viz_output = output_dir / "pipeline_visualization.png"
        
        self.run_step(
            "Visualize Geometry",
            [sys.executable, str(TOOLS_DIR / "acf_visualizer.py"),
             config_path, "--validate", 
             "--output", str(viz_output)],
            critical=True
        )
        
        # Step 4: Validate OBJ files in aircraft directory
        aircraft_dir = Path(config_path).parent
        obj_files = list(aircraft_dir.glob("*.obj"))
        if obj_files:
            self.run_step(
                "Validate OBJ Files",
                [sys.executable, str(TOOLS_DIR / "obj_validator.py"),
                 "--all", str(aircraft_dir)],
                critical=True
            )
        else:
            self.log("No OBJ files found, skipping OBJ validation", 'INFO')
        
        # Step 5: If reference provided, run diff
        if reference_acf and output_acf and Path(output_acf).exists():
            diff_output = output_dir / "diff_report.md"
            self.run_step(
                "Diff Against Reference",
                [sys.executable, str(TOOLS_DIR / "acf_diff.py"),
                 reference_acf, output_acf,
                 "--output", str(diff_output)],
                critical=False  # Diff is informational
            )
        
        # Summary
        self.log("")
        self.log("=== Pipeline Summary ===")
        passed = sum(1 for s in self.results['steps'] if s['passed'])
        total = len(self.results['steps'])
        self.log(f"Steps: {passed}/{total} passed")
        
        if self.results['passed']:
            self.log("Pipeline: PASSED", 'OK')
        else:
            self.log("Pipeline: FAILED", 'ERROR')
        
        return self.results


def main():
    parser = argparse.ArgumentParser(description='Trident Aerospace CI Pipeline')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Run command
    run_parser = subparsers.add_parser('run', help='Run pipeline')
    run_parser.add_argument('config', help='YAML configuration file')
    run_parser.add_argument('--reference', '-r', help='Reference ACF for comparison')
    run_parser.add_argument('--output', '-o', help='Output ACF file')
    run_parser.add_argument('--quiet', '-q', action='store_true')
    run_parser.add_argument('--json', help='Output results as JSON')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Check tool status')
    
    args = parser.parse_args()
    
    if args.command == 'run':
        pipeline = Pipeline(verbose=not args.quiet)
        results = pipeline.run_full_pipeline(
            args.config,
            args.reference,
            args.output
        )
        
        if args.json:
            with open(args.json, 'w') as f:
                json.dump(results, f, indent=2)
        
        sys.exit(0 if results['passed'] else 1)
    
    elif args.command == 'status':
        print("=== Tool Status ===")
        tools = [
            ('Schema', SCHEMA_PATH),
            ('Knowledge Base', KB_PATH),
            ('Schema Extractor', TOOLS_DIR / 'acf_schema_extractor.py'),
            ('Validator', TOOLS_DIR / 'acf_validator.py'),
            ('Patcher', TOOLS_DIR / 'acf_patcher_validated.py'),
            ('Visualizer', TOOLS_DIR / 'acf_visualizer.py'),
            ('Diff Tool', TOOLS_DIR / 'acf_diff.py'),
            ('OBJ Validator', TOOLS_DIR / 'obj_validator.py'),
        ]
        
        for name, path in tools:
            status = "✅" if path.exists() else "❌"
            print(f"  {status} {name}: {path.name}")
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
