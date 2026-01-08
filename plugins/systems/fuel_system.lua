--[[
    Trident Fuel System
    
    Variant-specific tank configuration:
    - 1C/1E: Wing tanks + center only
    - 2E onwards: Wing + center + fin tank (350 gal)
    - 3B/Super 3B: As 2E + additional capacity
    
    Fuel flow:
    - Fin tank gravity feeds to center
    - Wing tanks feed respective engines
    - Center tank crossfeed to all engines
]]

-- ============================================================================
-- CONSTANTS (Trident 2E configuration)
-- ============================================================================

FUEL_TANK_LEFT_MAX = 8182       -- Liters (~1,800 Imp gal)
FUEL_TANK_RIGHT_MAX = 8182      -- Liters
FUEL_TANK_CENTER_MAX = 6818     -- Liters (~1,500 Imp gal)
FUEL_TANK_FIN_MAX = 1591        -- Liters (350 Imp gal) - 2E onwards only

FUEL_DENSITY = 0.8              -- kg/L for Jet-A
FUEL_FLOW_RATE = 0.5            -- kg/s per engine at cruise thrust

-- Gravity transfer rate (fin to center)
FUEL_GRAVITY_TRANSFER = 2.0     -- L/s

-- ============================================================================
-- STATE
-- ============================================================================

local fuel_state = {
    tank_left = 0,
    tank_right = 0,
    tank_center = 0,
    tank_fin = 0,
    
    total_kg = 0,
    
    crossfeed_open = false,
    fin_transfer_active = false,
    
    -- Pumps
    pump_left = true,
    pump_right = true,
    pump_center = true,
    
    -- Fuel flow per engine (kg/s)
    flow_eng1 = 0,
    flow_eng2 = 0,
    flow_eng3 = 0
}

-- ============================================================================
-- FUNCTIONS
-- ============================================================================

function init_fuel_system()
    -- Default to half fuel load
    fuel_state.tank_left = FUEL_TANK_LEFT_MAX * 0.5
    fuel_state.tank_right = FUEL_TANK_RIGHT_MAX * 0.5
    fuel_state.tank_center = FUEL_TANK_CENTER_MAX * 0.5
    
    -- Fin tank for 2E variant
    if TRIDENT_VARIANT == "2E" or TRIDENT_VARIANT == "3B" or TRIDENT_VARIANT == "Super3B" then
        fuel_state.tank_fin = FUEL_TANK_FIN_MAX * 0.5
    else
        fuel_state.tank_fin = 0
    end
    
    update_total_fuel()
    
    if DEBUG then
        print("[Trident FUEL] Fuel system initialized: " .. math.floor(fuel_state.total_kg) .. " kg")
    end
end

function update_fuel_system()
    local dt = SIM_PERIOD or 0.016
    
    -- Fin tank gravity transfer to center
    update_fin_transfer(dt)
    
    -- Engine fuel consumption
    update_engine_consumption(dt)
    
    -- Update total
    update_total_fuel()
    
    -- Write to datarefs
    set(fuel_tank_left, fuel_state.tank_left)
    set(fuel_tank_right, fuel_state.tank_right)
    set(fuel_tank_center, fuel_state.tank_center)
    set(fuel_tank_fin, fuel_state.tank_fin)
    set(fuel_crossfeed, fuel_state.crossfeed_open and 1 or 0)
end

function update_fin_transfer(dt)
    -- Fin tank gravity feeds to center tank
    if fuel_state.tank_fin > 0 and fuel_state.tank_center < FUEL_TANK_CENTER_MAX then
        local transfer = math.min(
            fuel_state.tank_fin,
            FUEL_GRAVITY_TRANSFER * dt,
            FUEL_TANK_CENTER_MAX - fuel_state.tank_center
        )
        
        fuel_state.tank_fin = fuel_state.tank_fin - transfer
        fuel_state.tank_center = fuel_state.tank_center + transfer
        fuel_state.fin_transfer_active = true
    else
        fuel_state.fin_transfer_active = false
    end
end

function update_engine_consumption(dt)
    -- Get engine thrust settings (simplified - use N1 as proxy)
    local eng1_running = get(xp_eng1_running) > 0
    local eng2_running = get(xp_eng2_running) > 0
    local eng3_running = get(xp_eng3_running) > 0
    
    -- Calculate fuel flow (simplified)
    local eng1_flow = eng1_running and FUEL_FLOW_RATE or 0
    local eng2_flow = eng2_running and FUEL_FLOW_RATE or 0
    local eng3_flow = eng3_running and FUEL_FLOW_RATE or 0
    
    fuel_state.flow_eng1 = eng1_flow
    fuel_state.flow_eng2 = eng2_flow
    fuel_state.flow_eng3 = eng3_flow
    
    -- Convert flow to liters
    local eng1_burn = (eng1_flow / FUEL_DENSITY) * dt
    local eng2_burn = (eng2_flow / FUEL_DENSITY) * dt
    local eng3_burn = (eng3_flow / FUEL_DENSITY) * dt
    
    -- Engine 1 feeds from left wing (or crossfeed)
    if fuel_state.crossfeed_open then
        consume_from_crossfeed(eng1_burn)
    else
        fuel_state.tank_left = math.max(0, fuel_state.tank_left - eng1_burn)
    end
    
    -- Engine 2 feeds from center tank
    fuel_state.tank_center = math.max(0, fuel_state.tank_center - eng2_burn)
    
    -- Engine 3 feeds from right wing (or crossfeed)
    if fuel_state.crossfeed_open then
        consume_from_crossfeed(eng3_burn)
    else
        fuel_state.tank_right = math.max(0, fuel_state.tank_right - eng3_burn)
    end
end

function consume_from_crossfeed(amount)
    -- When crossfeed is open, consume from center first, then wings equally
    if fuel_state.tank_center >= amount then
        fuel_state.tank_center = fuel_state.tank_center - amount
    else
        local remaining = amount - fuel_state.tank_center
        fuel_state.tank_center = 0
        
        local half = remaining / 2
        fuel_state.tank_left = math.max(0, fuel_state.tank_left - half)
        fuel_state.tank_right = math.max(0, fuel_state.tank_right - half)
    end
end

function update_total_fuel()
    local total_liters = fuel_state.tank_left + fuel_state.tank_right + 
                         fuel_state.tank_center + fuel_state.tank_fin
    fuel_state.total_kg = total_liters * FUEL_DENSITY
end

-- ============================================================================
-- CONTROLS
-- ============================================================================

function toggle_crossfeed()
    fuel_state.crossfeed_open = not fuel_state.crossfeed_open
    
    if DEBUG then
        print("[Trident FUEL] Crossfeed: " .. (fuel_state.crossfeed_open and "OPEN" or "CLOSED"))
    end
end

function set_fuel_load(percent)
    -- Set all tanks to percentage of max
    fuel_state.tank_left = FUEL_TANK_LEFT_MAX * (percent / 100)
    fuel_state.tank_right = FUEL_TANK_RIGHT_MAX * (percent / 100)
    fuel_state.tank_center = FUEL_TANK_CENTER_MAX * (percent / 100)
    
    if TRIDENT_VARIANT == "2E" or TRIDENT_VARIANT == "3B" or TRIDENT_VARIANT == "Super3B" then
        fuel_state.tank_fin = FUEL_TANK_FIN_MAX * (percent / 100)
    end
    
    update_total_fuel()
    
    if DEBUG then
        print("[Trident FUEL] Fuel set to " .. percent .. "% (" .. math.floor(fuel_state.total_kg) .. " kg)")
    end
end

-- ============================================================================
-- STATUS FUNCTIONS
-- ============================================================================

function get_fuel_status()
    return {
        left_liters = math.floor(fuel_state.tank_left),
        right_liters = math.floor(fuel_state.tank_right),
        center_liters = math.floor(fuel_state.tank_center),
        fin_liters = math.floor(fuel_state.tank_fin),
        total_kg = math.floor(fuel_state.total_kg),
        total_lbs = math.floor(fuel_state.total_kg * 2.205),
        crossfeed = fuel_state.crossfeed_open,
        fin_transfer = fuel_state.fin_transfer_active
    }
end

function get_fuel_imbalance()
    -- Returns imbalance in liters (positive = more on left)
    return fuel_state.tank_left - fuel_state.tank_right
end

function get_fuel_remaining_time()
    -- Estimate time remaining at current burn rate (seconds)
    local total_flow = fuel_state.flow_eng1 + fuel_state.flow_eng2 + fuel_state.flow_eng3
    
    if total_flow > 0 then
        return fuel_state.total_kg / total_flow
    else
        return 999999  -- Infinite if no consumption
    end
end
