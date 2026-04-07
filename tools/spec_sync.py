import yaml
import sys
import argparse
from pathlib import Path
from typing import Dict, Any, List
from acf_full_parser import ACFParser

class SpecSync:
    """
    Enforces the 'Golden Truth' by comparing an ACF file against its YAML specification.
    """
    def __init__(self, yaml_path: str, acf_path: str):
        self.yaml_path = yaml_path
        self.acf_path = acf_path
        self.spec = self._load_yaml()
        self.acf = ACFParser(acf_path).parse()
        self.errors = []

    def _load_yaml(self) -> Dict[str, Any]:
        with open(self.yaml_path, 'r') as f:
            return yaml.safe_load(f)

    def validate(self) -> bool:
        """Runs all validation checks."""
        self.errors = []

        self._check_classification()
        self._check_engines()
        self._check_wings()
        self._check_weights()
        self._check_speeds()

        return len(self.errors) == 0

    def _expected_is_glider(self) -> bool:
        """Infer glider classification from the YAML spec."""
        category = str(self.spec.get('category', '')).lower()
        return 'glider' in category

    def _check_classification(self):
        """Verify glider classification matches the YAML spec."""
        expected = 1.0 if self._expected_is_glider() else 0.0
        acf_val = float(self.acf.properties.get('acf/_is_glider', '0.0'))
        if acf_val != expected:
            self.errors.append(
                f"GOVERNANCE_FAILURE: is_glider mismatch. Spec: {int(expected)}, ACF: {int(acf_val)}"
            )

    def _check_speeds(self):
        """Verifies V-Speeds match spec."""
        spec_speeds = self.spec.get('speeds', {})
        if not spec_speeds:
            return

        # Plane Maker property paths for V-Speeds (XP12 adds _kts suffix)
        checks = [
            ('vne_kts', 'acf/_Vne_kts'),
            ('vs0_kts', 'acf/_Vso_kts'),  # Stall in landing config
            ('vno_kts', 'acf/_Vno_kts'),  # Max structural cruise
        ]

        for spec_key, acf_prop in checks:
            spec_val = float(spec_speeds.get(spec_key, 0))
            if spec_val == 0:
                continue
                
            acf_val = float(self.acf.properties.get(acf_prop, '0.0'))
            
            # Use 2 knot tolerance for round-off
            if abs(acf_val - spec_val) > 2.0:
                self.errors.append(f"GOVERNANCE_FAILURE: {spec_key} mismatch. Spec: {spec_val} kts, ACF: {acf_val} kts")

    def _check_engines(self):
        """Verifies engine count matches spec."""
        spec_engines = self.spec.get('engines', [])
        spec_count = len(spec_engines)

        acf_num_engines = int(float(self.acf.properties.get('acf/_num_engn', '0')))
        acf_num_props = int(float(self.acf.properties.get('acf/_num_prop', '0')))

        if acf_num_engines != spec_count:
            self.errors.append(
                f"GOVERNANCE_FAILURE: Engine count mismatch. Spec: {spec_count}, ACF: {acf_num_engines}"
            )

        if spec_count == 0 and acf_num_props != 0:
            self.errors.append(
                f"GOVERNANCE_FAILURE: YAML specifies 0 engines, but ACF reports {acf_num_props} propellers."
            )

    def _check_wings(self):
        """Verifies wing dimensions match spec (within tolerance)."""
        spec_wings = self.spec.get('wings', [])
        acf_wing_data = self.acf.extract_wing_data()
        
        # We look for the main wing (usually index 0 or 1 in ACF)
        main_wing_spec = next((w for w in spec_wings if 'Main' in w['name']), None)
        if not main_wing_spec:
            return

        spec_semi_ft = main_wing_spec['semi_span_m'] * 3.28084
        
        # Check all ACF wings for a match
        found_match = False
        for wing in acf_wing_data:
            try:
                acf_semi = float(wing['semi_length'])
                if abs(acf_semi - spec_semi_ft) < 0.5: # 6 inch tolerance
                    found_match = True
                    break
            except (ValueError, TypeError):
                continue
                
        if not found_match:
            self.errors.append(f"GOVERNANCE_FAILURE: Main wing span mismatch. Expected ~{spec_semi_ft:.2f}ft, not found in ACF.")

    def _check_weights(self):
        """Verifies empty weight."""
        spec_empty_lbs = self.spec.get('weights', {}).get('empty_kg', 0) * 2.20462
        if spec_empty_lbs == 0:
            return

        acf_empty_lbs = float(
            self.acf.properties.get(
                'acf/_m_empty',
                self.acf.properties.get('acf/_wt_empty', '0.0')
            )
        )
        
        if abs(acf_empty_lbs - spec_empty_lbs) > 50: # 50lb tolerance for base configuration
            self.errors.append(f"GOVERNANCE_FAILURE: Empty weight mismatch. Spec: {spec_empty_lbs:.1f}lb, ACF: {acf_empty_lbs:.1f}lb")

    def report(self):
        if not self.errors:
            print("✅ SPEC_SYNC: ACF matches Golden Truth specification.")
        else:
            print("❌ SPEC_SYNC: GOVERNANCE BREACH DETECTED")
            for err in self.errors:
                print(f"  - {err}")

def main():
    parser = argparse.ArgumentParser(description="Synchronize ACF state with YAML specification.")
    parser.add_argument("yaml", help="Path to YAML spec")
    parser.add_argument("acf", help="Path to ACF file")
    
    args = parser.parse_args()
    
    sync = SpecSync(args.yaml, args.acf)
    if not sync.validate():
        sync.report()
        sys.exit(1)
    else:
        sync.report()
        sys.exit(0)

if __name__ == "__main__":
    main()
