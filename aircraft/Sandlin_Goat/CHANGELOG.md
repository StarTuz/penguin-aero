## ACF Cleanup - 2026-01-08T08:49:27.319335

**Aircraft:** Sandlin_Goat.acf
**Backup:** Sandlin_Goat.acf.backup_20260108_084927

### Changes

- Created backup: Sandlin_Goat.acf.backup_20260108_084927
- Kept OBJ: Sandlin_Goat_fuselage.obj
- Removed OBJ: undercarriage.obj
- Removed OBJ: seat.obj
- Removed OBJ: keys.obj
- Removed OBJ: windshield.obj
- Removed OBJ: windshield_glass.obj
- Removed OBJ: windshield_glass_interior.obj
- Removed OBJ: object_antenna.obj
- Removed OBJ: pilot_mina.obj
- Removed OBJ: ballistic_parachute.obj
- Kept OBJ: Sandlin_Goat_tail.obj
- Removed OBJ: yoke.obj
- Removed OBJ: pedals.obj
- Removed OBJ: fairings.obj
- Kept OBJ: Sandlin_Goat_wing.obj
- Removed OBJ: controls.obj
- Removed OBJ: objects_clips.obj
- Summary: Kept 3 OBJs, removed 14 invalid references

### Reason

Per team meeting 2026-01-08: The original ACF was cloned from Aerolite and 
contained 14 invalid OBJ references. This cleanup removes those references
to allow the aircraft to load properly in Plane Maker.

### Valid OBJs Retained

- Sandlin_Goat_fuselage.obj
- Sandlin_Goat_tail.obj
- Sandlin_Goat_wing.obj

## Repo Convergence - 2026-04-06

### Changes

- Promoted the cleaned Sandlin package to the canonical repo-local `Sandlin_Goat.acf`
- Switched `sandlin_goat.yaml` to the repo-local ACF path used by tooling
- Marked the benchmark package as the authoritative Sandlin truth source in the blueprint
- Bundled local airfoil alias files required for self-contained dependency validation
- Kept legacy ACF variants as archival comparison artifacts rather than active working state

### Result

The active Penguin Aero benchmark package is now:

- `aircraft/Sandlin_Goat/Sandlin_Goat.acf`
