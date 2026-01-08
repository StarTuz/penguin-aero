# Team Decision: Reliable Visual Verification

**User Requirements**:

- Robust, guards against hallucination
- Produces EXACTLY what user will see
- Real results, scalable

---

## Option Analysis

### Option A: Enhance `acf_visualizer.py`

| Criterion | Score | Notes |
|-----------|-------|-------|
| Reliability | ⚠️ Low | We interpret ACF, may differ from X-Plane |
| Anti-hallucination | ❌ Poor | Our math could be wrong |
| Accuracy | ⚠️ Approximate | Not ground truth |
| Scalability | ✅ Good | Pure Python, fast |

**Jaana**: "This is building our own interpretation layer. Every interpretation is a potential hallucination."

---

### Option B: New Headless 3D Renderer

| Criterion | Score | Notes |
|-----------|-------|-------|
| Reliability | ⚠️ Medium | Complex to match X-Plane exactly |
| Anti-hallucination | ⚠️ Medium | We could diverge from reality |
| Accuracy | ⚠️ Approximate | Not guaranteed to match |
| Scalability | ✅ Good | No GUI needed |

**Viktor**: "We'd be reimplementing Plane Maker. Years of work to get it right."

---

### Option C: Automate Real Plane Maker

| Criterion | Score | Notes |
|-----------|-------|-------|
| Reliability | ✅ HIGH | Uses actual X-Plane software |
| Anti-hallucination | ✅ NONE | Ground truth by definition |
| Accuracy | ✅ EXACT | What we see = what user sees |
| Scalability | ⚠️ Medium | Needs X11, slower |

**Stamos**: "This is the only option that guarantees no hallucination. We're using the same binary the user uses."

**Kelsey**: "We can run Plane Maker headlessly with Xvfb. Then screenshot. It's slower but it's TRUTH."

---

## Team Recommendation: Option C

**Unanimous**: Automate real Plane Maker.

**Why**:

1. **Ground truth** - Same software = same results
2. **Zero interpretation** - We don't guess, we observe
3. **Future-proof** - If X-Plane updates, we automatically get correct behavior
4. **Auditable** - Screenshots are evidence

**Implementation**:

```bash
# 1. Start virtual X server
Xvfb :99 -screen 0 1920x1080x24 &

# 2. Launch Plane Maker with ACF
DISPLAY=:99 /xplane/x-plane/X-Plane12/Plane\ Maker.app --acf aircraft.acf

# 3. Wait for load, take screenshot
DISPLAY=:99 scrot -d 3 screenshot.png

# 4. AI analyzes screenshot for geometry
```

**Tradeoffs accepted**:

- Slower (seconds vs milliseconds)
- Requires X11/Xvfb
- More complex setup

**Tradeoffs worth it for**: Zero hallucination guarantee.

---

## Ellie Marchetti (Plane Maker Expert)

> "This is actually how I'd test it myself - load it and look at it. The AI doing the same thing makes sense.
>
> One addition: Plane Maker can be launched in 'batch' mode for some operations. We should investigate what command-line options exist."

---

## Implementation Plan

1. **Research Plane Maker CLI options** - Does it have headless/batch mode?
2. **Set up Xvfb automation** - Virtual X server for headless screenshots
3. **Build screenshot capture tool** - Load ACF, capture visualization
4. **Add to CI pipeline** - After dependency check, verify visual rendering
5. **AI screenshot analysis** - Detect if geometry rendered or blank

---

**Decision**: Proceed with Option C - Plane Maker automation.
