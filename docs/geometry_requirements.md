# X-Plane Aircraft Geometry Requirements

> **Critical**: This document describes how geometry MUST be defined for X-Plane aircraft.
> Failure to follow these rules will result in non-rendering or broken aircraft.

---

## Geometry Types and Where They Belong

| Geometry Type | Definition Location | Format |
|--------------|---------------------|--------|
| **Fuselage/Bodies** | Plane Maker → Standard → Bodies | Native ACF |
| **Wings** | Plane Maker → Standard → Wings | Native ACF |
| **Horizontal Stabilizer** | Plane Maker → Standard → Misc Wings | Native ACF |
| **Vertical Stabilizer** | Plane Maker → Standard → Misc Wings | Native ACF |
| **Control Surfaces** | Plane Maker → Standard → Control Geometry | Native ACF |
| **Cockpit Details** | External OBJ via Blender | X-Plane OBJ8 |
| **Attached Objects** | Standard → Objects | X-Plane OBJ8 |
| **Animated Parts** | External OBJ with ANIM blocks | X-Plane OBJ8 |

---

## ❌ What Does NOT Work

**OBJ files for primary aircraft structure:**

- Fuselage OBJ attached via `_obja` → **Will not render as body**
- Wing OBJ attached via `_obja` → **Will not generate lift**
- Tail OBJ attached via `_obja` → **Will not provide stability**

These MUST be defined in Plane Maker's native editors to generate aerodynamic forces.

---

## ✅ X-Plane OBJ8 Format (For Visual Details)

External OBJ files MUST follow X-Plane OBJ8 format:

### Required Header

```
I
800
OBJ
```

### Required Commands

| Command | Purpose | Example |
|---------|---------|---------|
| `TEXTURE` | Texture file reference | `TEXTURE my_texture.png` |
| `POINT_COUNTS` | Declare counts | `POINT_COUNTS 100 0 0 300` |
| `VT` | Vertex (8 values) | `VT x y z nx ny nz s t` |
| `TRIS` | Triangle declaration | `TRIS offset count` |
| `IDX` | Index reference | `IDX 0` |

### POINT_COUNTS Format

```
POINT_COUNTS vertices lines lights indices
```

### Vertex Format (VT)

```
VT x y z nx ny nz s t
   │ │ │  │  │  │  │ │
   │ │ │  │  │  │  │ └── texture V
   │ │ │  │  │  │  └──── texture U
   │ │ │  │  │  └─────── normal Z
   │ │ │  │  └────────── normal Y
   │ │ │  └───────────── normal X
   │ │ └──────────────── position Z
   │ └────────────────── position Y
   └──────────────────── position X
```

---

## Validation

Always validate OBJ files before loading in Plane Maker:

```bash
python tools/obj_validator.py your_file.obj
python tools/obj_validator.py --all /path/to/aircraft/
```

---

## Recommended Workflow

1. **Define aerodynamic surfaces in Plane Maker** (Bodies, Wings)
2. **Create visual details in Blender** with X-Plane2Blender plugin
3. **Export as X-Plane OBJ8** format
4. **Validate with `obj_validator.py`**
5. **Attach via Standard → Objects** in Plane Maker
