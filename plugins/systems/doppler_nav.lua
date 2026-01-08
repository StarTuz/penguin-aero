--[[
    Trident Doppler Navigation System
    
    Period-accurate Doppler radar providing:
    - Groundspeed
    - Drift angle
    - Position (displayed on rolling paper map)
    
    The Trident featured an early "moving map" display using
    a paper chart that scrolled to show aircraft position.
]]

-- ============================================================================
-- CONSTANTS
-- ============================================================================

DOPPLER_UPDATE_RATE = 2.0   -- Updates per second (era-appropriate)
DOPPLER_DRIFT_LAG = 0.5     -- Seconds of averaging lag

-- ============================================================================
-- STATE
-- ============================================================================

local doppler_state = {
    groundspeed = 0,        -- knots
    drift_angle = 0,        -- degrees (positive = right)
    
    -- Moving average buffers
    gs_buffer = {},
    drift_buffer = {},
    buffer_size = 10,
    buffer_idx = 1,
    
    -- Paper map position (simplified)
    map_x = 0,              -- nm from origin
    map_y = 0,              -- nm from origin
    
    -- System state
    active = false,
    last_update = 0
}

-- ============================================================================
-- FUNCTIONS
-- ============================================================================

function init_doppler()
    -- Initialize buffers
    for i = 1, doppler_state.buffer_size do
        doppler_state.gs_buffer[i] = 0
        doppler_state.drift_buffer[i] = 0
    end
    
    doppler_state.active = true
    
    if DEBUG then
        print("[Trident DOPPLER] Doppler navigation system initialized")
    end
end

function update_doppler()
    if not doppler_state.active then return end
    
    local dt = SIM_PERIOD or 0.016
    
    -- Check if it's time for an update (Doppler updates at fixed rate)
    doppler_state.last_update = doppler_state.last_update + dt
    
    if doppler_state.last_update >= (1.0 / DOPPLER_UPDATE_RATE) then
        doppler_state.last_update = 0
        
        -- Get actual values from X-Plane
        update_doppler_reading()
    end
    
    -- Update moving map position (continuous)
    update_map_position(dt)
    
    -- Write to datarefs
    set(doppler_groundspeed, doppler_state.groundspeed)
    set(doppler_drift, doppler_state.drift_angle)
end

function update_doppler_reading()
    -- Get groundspeed from X-Plane (m/s → knots)
    local gs_ms = get(xp_groundspeed)
    local gs_kts = gs_ms * 1.944
    
    -- Calculate drift angle (simplified - would need track vs heading)
    -- For now, derive from lateral acceleration or just simulate
    local drift = 0  -- Placeholder - would need more X-Plane data
    
    -- Add to moving average buffers (simulates Doppler averaging)
    doppler_state.gs_buffer[doppler_state.buffer_idx] = gs_kts
    doppler_state.drift_buffer[doppler_state.buffer_idx] = drift
    
    doppler_state.buffer_idx = doppler_state.buffer_idx + 1
    if doppler_state.buffer_idx > doppler_state.buffer_size then
        doppler_state.buffer_idx = 1
    end
    
    -- Calculate averages
    local gs_sum = 0
    local drift_sum = 0
    for i = 1, doppler_state.buffer_size do
        gs_sum = gs_sum + doppler_state.gs_buffer[i]
        drift_sum = drift_sum + doppler_state.drift_buffer[i]
    end
    
    doppler_state.groundspeed = gs_sum / doppler_state.buffer_size
    doppler_state.drift_angle = drift_sum / doppler_state.buffer_size
end

function update_map_position(dt)
    -- Update the paper map position
    -- Simplified: just accumulate distance based on groundspeed
    -- In reality, would integrate track angle
    
    local gs_nms = doppler_state.groundspeed / 3600  -- nm per second
    
    -- Assume tracking straight ahead for now
    doppler_state.map_y = doppler_state.map_y + (gs_nms * dt)
    
    -- Drift would move X position
    local drift_rad = math.rad(doppler_state.drift_angle)
    doppler_state.map_x = doppler_state.map_x + (gs_nms * dt * math.sin(drift_rad))
end

-- ============================================================================
-- CONTROLS
-- ============================================================================

function reset_doppler_position()
    doppler_state.map_x = 0
    doppler_state.map_y = 0
    
    if DEBUG then
        print("[Trident DOPPLER] Position reset")
    end
end

function toggle_doppler(state)
    doppler_state.active = state
    
    if DEBUG then
        print("[Trident DOPPLER] " .. (state and "Activated" or "Deactivated"))
    end
end

-- ============================================================================
-- STATUS
-- ============================================================================

function get_doppler_status()
    return {
        active = doppler_state.active,
        groundspeed = math.floor(doppler_state.groundspeed),
        drift = doppler_state.drift_angle,
        map_position = {
            x = doppler_state.map_x,
            y = doppler_state.map_y
        }
    }
end

--[[
    NOTE: Paper Map Display
    
    The Trident's Doppler system displayed position on a rolling paper
    chart with a fixed pointer. The paper would scroll to show the 
    aircraft's progress along the route.
    
    For X-Plane implementation, this could be:
    1. A 2D texture that scrolls under a pointer
    2. A custom-drawn moving map using OpenGL/Cairo
    3. A simplified digital readout for modern simplicity
    
    The historical accuracy would require researching the actual
    paper chart format used by BEA.
]]
