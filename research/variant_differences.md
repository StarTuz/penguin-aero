# Trident Variant Differences

Quick reference for deriving variants from 2E base.

---

## From 2E → 1E

| Change | 2E Value | 1E Value |
|--------|----------|----------|
| Engines | Spey 512 | Spey 511 |
| Thrust (each) | 11,960 lbf | 11,400 lbf |
| Wingspan | 98 ft | 95 ft |
| MTOW | 143,500 lb | 128,000 lb |
| Fin Tank | Yes (350 gal) | No |
| Range | 2,200+ nm | 1,910 nm |

**Geometry Changes:**

- Remove Küchemann wingtips (shorten by ~3 ft)
- Reduce fuel capacity

---

## From 2E → 1C

| Change | 2E Value | 1C Value |
|--------|----------|----------|
| Engines | Spey 512 | Spey 505 |
| Thrust (each) | 11,960 lbf | 10,400 lbf |
| Wingspan | 98 ft | 89 ft 10 in |
| MTOW | 143,500 lb | 115,000 lb |
| Leading Edge | Slats | Droops + Krueger |
| Fin Tank | Yes | No |

**Significant Changes:**

- Different leading edge devices (droops vs slats)
- Shorter wingspan
- Lower fuel capacity
- Unique: In-flight reverse thrust capability

---

## From 2E → 3B

| Change | 2E Value | 3B Value |
|--------|----------|----------|
| Length | 114 ft 9 in | 131 ft 2 in |
| Fuselage Stretch | - | +16 ft 5 in |
| Engines | 3× Spey 512 | 3× Spey 512 + RB.162 |
| Total Thrust | 35,880 lbf | 41,130 lbf |
| MTOW | 143,500 lb | 150,000 lb |
| Passengers | 97-149 | 136-180 |
| Range | 2,200+ nm | 1,300 nm |

**Significant Changes:**

- Two fuselage plugs (fore and aft of wing)
- 4th engine (RB.162 booster above #2)
- APU moved to base of rudder
- Higher capacity, shorter range

---

## From 3B → Super 3B

| Change | 3B Value | Super 3B Value |
|--------|----------|----------------|
| Additional Fuel | - | Extended tanks |
| Range | 1,300 nm | 1,825 nm |
| Operator | BEA | CAAC only |
| Units Built | 26 | 2 |

**Only Change:** Additional fuel tankage for extended range.

---

## Variant Build Order

```
1. Trident 2E (BASE)
   ↓
2. Trident 1E (reduce thrust, wingspan)
   ↓
3. Trident 1C (further reduce, change LE devices)
   ↓
4. Trident 3B (stretch fuselage, add booster)
   ↓
5. Super 3B (add fuel tanks to 3B)
```
