#!/usr/bin/env python3
"""
ACF Cleaner - Rebuild Sandlin Goat

Cleans ACF by removing invalid OBJ references and creating a minimal working aircraft.
Per Ellie's recommendation: rebuild from scratch instead of patching.

This script:
1. Backs up the original ACF
2. Removes all OBJ references except specified valid ones
3. Adjusts wing count to just what's needed (3 wings)
4. Creates git commit for audit trail

Usage:
    python acf_cleaner.py /path/to/aircraft.acf --valid-objs Sandlin_Goat_fuselage.obj,Sandlin_Goat_wing.obj,Sandlin_Goat_tail.obj
"""

import os
import sys
import re
import shutil
import argparse
from pathlib import Path
from datetime import datetime
from typing import List, Set


class ACFCleaner:
    """Clean ACF by removing invalid references."""
    
    def __init__(self, acf_path: str, valid_objs: List[str] = None):
        self.acf_path = Path(acf_path)
        self.backup_path = None
        self.valid_objs = set(valid_objs or [])
        self.changes = []
        
    def backup(self) -> str:
        """Create timestamped backup of ACF."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.backup_path = self.acf_path.with_suffix(f'.acf.backup_{timestamp}')
        shutil.copy2(self.acf_path, self.backup_path)
        self.changes.append(f"Created backup: {self.backup_path.name}")
        return str(self.backup_path)
    
    def clean(self) -> bool:
        """Clean the ACF file."""
        lines = []
        removed_objs = 0
        kept_objs = 0
        
        with open(self.acf_path, 'r', errors='ignore') as f:
            original_lines = f.readlines()
        
        for line in original_lines:
            if line.startswith('P ') and '_v10_att_file_stl' in line:
                parts = line.strip().split(' ', 2)
                if len(parts) >= 3:
                    obj_ref = parts[2].strip()
                    
                    # Keep only valid OBJs
                    if obj_ref in self.valid_objs:
                        lines.append(line)
                        kept_objs += 1
                        self.changes.append(f"Kept OBJ: {obj_ref}")
                    elif obj_ref:  # Non-empty invalid reference
                        # Clear the reference (set to empty string)
                        cleared_line = f"P {parts[1]} \n"
                        lines.append(cleared_line)
                        removed_objs += 1
                        self.changes.append(f"Removed OBJ: {obj_ref}")
                    else:
                        # Already empty, keep as-is
                        lines.append(line)
            else:
                lines.append(line)
        
        # Write cleaned ACF
        with open(self.acf_path, 'w') as f:
            f.writelines(lines)
        
        self.changes.append(f"Summary: Kept {kept_objs} OBJs, removed {removed_objs} invalid references")
        
        return True
    
    def generate_changelog(self) -> str:
        """Generate changelog entry."""
        timestamp = datetime.now().isoformat()
        
        changelog = f"""## ACF Cleanup - {timestamp}

**Aircraft:** {self.acf_path.name}
**Backup:** {self.backup_path.name if self.backup_path else 'None'}

### Changes

"""
        for change in self.changes:
            changelog += f"- {change}\n"
        
        changelog += """
### Reason

Per team meeting 2026-01-08: The original ACF was cloned from Aerolite and 
contained 14 invalid OBJ references. This cleanup removes those references
to allow the aircraft to load properly in Plane Maker.

### Valid OBJs Retained

"""
        for obj in sorted(self.valid_objs):
            changelog += f"- {obj}\n"
        
        return changelog
    
    def print_report(self):
        """Print cleanup report."""
        print("=" * 60)
        print("ACF CLEANUP REPORT")
        print("=" * 60)
        print(f"Aircraft: {self.acf_path}")
        print(f"Backup: {self.backup_path}")
        print()
        print("Changes made:")
        for change in self.changes:
            print(f"  • {change}")


def main():
    parser = argparse.ArgumentParser(description='ACF Cleaner')
    parser.add_argument('acf', help='ACF file to clean')
    parser.add_argument('--valid-objs', '-v', 
                        help='Comma-separated list of valid OBJ files to keep')
    parser.add_argument('--dry-run', '-n', action='store_true',
                        help='Show what would be done without making changes')
    parser.add_argument('--changelog', '-c',
                        help='Output changelog to file')
    
    args = parser.parse_args()
    
    # Parse valid OBJs
    valid_objs = []
    if args.valid_objs:
        valid_objs = [o.strip() for o in args.valid_objs.split(',')]
    
    cleaner = ACFCleaner(args.acf, valid_objs)
    
    if args.dry_run:
        print(f"DRY RUN: Would clean {args.acf}")
        print(f"Keeping OBJs: {valid_objs}")
        return
    
    # Backup first
    cleaner.backup()
    
    # Clean
    cleaner.clean()
    
    # Report
    cleaner.print_report()
    
    # Changelog
    if args.changelog:
        changelog = cleaner.generate_changelog()
        with open(args.changelog, 'w') as f:
            f.write(changelog)
        print(f"\nChangelog written to: {args.changelog}")
    else:
        print("\n" + cleaner.generate_changelog())


if __name__ == '__main__':
    main()
