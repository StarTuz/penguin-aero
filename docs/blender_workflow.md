# X-Plane2Blender Installation and Workflow Guide

## Track 2: Blender → X-Plane Pipeline

For the repo-local Codex to Blender MCP workflow, see `docs/BLENDER_MCP_WORKFLOW.md`.

---

## Installation

### Prerequisites

- Blender 2.80+ (2.80-2.83 officially supported)
- X-Plane 11/12

### Step 1: Download Plugin

```
https://github.com/X-Plane/XPlane2Blender/releases
```

Download the `.zip` file (NOT "Source Code", do NOT unzip)

### Step 2: Install in Blender

1. Open Blender
2. `Edit → Preferences → Add-ons`
3. Click `Install...`
4. Select downloaded `.zip` file
5. Enable `Import-Export: Export: X-Plane (.obj)`
6. Restart Blender

---

## Export Workflow

### Key Constraint
>
> **One texture per OBJ8 file.** All objects must share the same material.

### Step 1: Configure Scene

1. `Properties → Scene Properties`
2. Scroll to "X-Plane" panel
3. Click `Add X-Plane layers`

### Step 2: Configure Layer

1. Enable `Export` checkbox
2. Set `Name` (without .obj extension)
3. Set textures:
   - Default (day texture)
   - Night (optional)
   - Normal/Specular (optional)

### Step 3: Export

Menu: `File → Export → X-Plane Object (.obj)`

Or: Click `Export OBJs` button in Scene Properties

---

## Integration with Our Pipeline

### Pre-Export Validation

```bash
# After export, validate the OBJ
python tools/obj_validator.py exported_object.obj
```

### CI Pipeline Integration

The OBJ validator step in `ci_pipeline.py` will automatically validate exported OBJs.

---

## Directory Structure

```
aircraft/
├── Sandlin_Goat/
│   ├── sandlin_goat.yaml       # Config
│   ├── Sandlin_Goat.acf        # X-Plane ACF
│   ├── models/                 # Blender sources
│   │   ├── cockpit.blend
│   │   └── details.blend
│   └── objects/                # Exported OBJs
│       ├── cockpit.obj
│       └── details.obj
```

---

## Best Practices

1. **Aerodynamic surfaces in Plane Maker** - NOT Blender
2. **Visual details in Blender** - cockpit, instruments, gear
3. **One material per OBJ** - X-Plane limitation
4. **Validate before committing** - run obj_validator.py
5. **Keep .blend files in repo** - source control

---

## Automation Opportunities

| Task | Current | Automated |
|------|---------|-----------|
| Export | Manual | Blender CLI script |
| Validation | Manual | CI pipeline step |
| Texture check | Manual | obj_validator.py |

### Future: Blender CLI Export

```bash
blender --background model.blend --python export_xplane.py
```

---

## References

- [X-Plane2Blender GitHub](https://github.com/X-Plane/XPlane2Blender)
- [X-Plane2Blender Manual](https://xplane2blender.gitbook.io/)
- [OBJ8 Specification](https://developer.x-plane.com/article/obj8-file-format-specification/)
