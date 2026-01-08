# Sandlin Goat - Plane Maker Quick Guide

## Track 1 Sprint: Get Flying in 20 Minutes

---

## Step 1: Open Plane Maker

Open existing ACF:

```
/xplane/x-plane/X-Plane12/Aircraft/HS_Trident/Sandlin_Goat/Sandlin_Goat.acf
```

---

## Step 2: Define Fuselage (Standard → Bodies)

Since this is a tube-frame glider, define minimal body:

### Body 0 (Main Fuselage)

| Parameter | Value | Notes |
|-----------|-------|-------|
| Enable | ✓ | Check to enable |
| Part Type | Fuselage | Main body |
| Radius (root) | 0.3 ft | Narrow tube frame |
| Radius (tip) | 0.2 ft | Tapers to tail |
| Length | 17 ft | From YAML: 5.21m |
| Arm | -1 ft | Position aft of wing |

---

## Step 3: Define Main Wing (Standard → Wings)

### Wing 0 (Main Parasol Wing)

| Parameter | Value | Notes |
|-----------|-------|-------|
| Semi-span | 18 ft | 36ft total / 2 |
| Root chord | 5.2 ft | 1.6m from YAML |
| Tip chord | 4.3 ft | 1.3m from YAML |
| Sweep | 0° | Straight wing |
| Dihedral | 5° | Typical for stability |
| Incidence | 3° | Positive for lift |
| Part X | 0 ft | Centered |
| Part Y | 5 ft | HIGH above seat (parasol) |
| Part Z | 0 ft | At CG |

---

## Step 4: Define Horizontal Stabilizer (Standard → Misc Wings 1)

### Misc Wing 1 (H-Stab)

| Parameter | Value | Notes |
|-----------|-------|-------|
| Semi-span | 5 ft | 10ft total |
| Root chord | 2.5 ft | |
| Tip chord | 2 ft | |
| Part Y | 1 ft | Low (conventional) |
| Part Z | -14 ft | Far aft |

---

## Step 5: Define Vertical Stabilizer (Standard → Misc Wings 2)

### Misc Wing 2 (V-Stab)

| Parameter | Value | Notes |
|-----------|-------|-------|
| Semi-span | 3 ft | Height |
| Root chord | 2.5 ft | |
| Tip chord | 1.5 ft | |
| Dihedral | 90° | Makes it vertical |
| Part Y | 1 ft | Above tail boom |
| Part Z | -15 ft | Far aft |

---

## Step 6: Set Weight & Balance (Standard → Weight & Balance)

| Parameter | Value | Source |
|-----------|-------|--------|
| Empty weight | 140 lb | Wikipedia |
| Max weight | 300 lb | Wikipedia |
| CG Position | At wing | Glider must balance |

---

## Step 7: Save and Test

1. **File → Save**
2. **Special → Load in X-Plane**
3. Start at altitude (use slew mode `P` key)
4. Release and glide
5. Verify stall speed ~22 mph

---

## Success Criteria

| Test | Expected | Notes |
|------|----------|-------|
| Stall speed | ~22 mph (19 kts) | From specs |
| Glide stability | Stable | Should trim hands-off |
| Turn response | Gentle | Low wing loading |

---

## Troubleshooting

**Aircraft falls straight down**: Wing not generating lift

- Check incidence angle (should be positive)
- Check wing area is reasonable

**Aircraft pitches wildly**: CG problem

- Move CG forward
- Increase h-stab area

**Aircraft rolls uncontrollably**: Dihedral issue

- Increase wing dihedral
