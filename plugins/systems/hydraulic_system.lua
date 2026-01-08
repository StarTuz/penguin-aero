--[[
    Trident Triplex Hydraulic System
    
    Three independent hydraulic systems, each driven by respective engine.
    
    System 1: Engine 1 → Ailerons, Elevators, Spoilers, Flaps, Slats, Gear, Brakes, NWS
    System 2: Engine 2 → Ailerons, Rudder, Spoilers, Flaps, Gear, Brakes
    System 3: Engine 3 → Elevators, Rudder, Spoilers, Slats, Brakes
]]

-- ============================================================================
-- CONSTANTS
-- ============================================================================

HYD_NORMAL_PRESSURE = 3000  -- PSI
HYD_LOW_PRESSURE = 1500     -- PSI (degraded operation)
HYD_MIN_PRESSURE = 500      -- PSI (minimum for any operation)
HYD_ACCUMULATOR_TIME = 30   -- Seconds of residual pressure after engine shutdown

-- Engine N2 thresholds
HYD_PUMP_MIN_N2 = 50        -- Minimum N2% for pump to produce pressure
HYD_PUMP_FULL_N2 = 65       -- N2% for full pressure

-- ============================================================================
-- STATE
-- ============================================================================

local hyd_state = {
    sys1 = {
        pressure = 0,
        pump_running = false,
        failed = false,
        accumulator = 0,
        services = {"ailerons", "elevators", "spoilers", "flaps", "slats", "gear", "brakes", "nws"}
    },
    sys2 = {
        pressure = 0,
        pump_running = false,
        failed = false,
        accumulator = 0,
        services = {"ailerons", "rudder", "spoilers", "flaps", "gear", "brakes"}
    },
    sys3 = {
        pressure = 0,
        pump_running = false,
        failed = false,
        accumulator = 0,
        services = {"elevators", "rudder", "spoilers", "slats", "brakes"}
    }
}

-- ============================================================================
-- FUNCTIONS
-- ============================================================================

function init_hydraulic_system()
    -- Initialize with engines off
    hyd_state.sys1.pressure = 0
    hyd_state.sys2.pressure = 0
    hyd_state.sys3.pressure = 0
    
    if DEBUG then
        print("[Trident HYD] Hydraulic system initialized")
    end
end

function update_hydraulic_system()
    -- Update each system based on engine state
    update_hyd_system(1, get(xp_eng1_n2))
    update_hyd_system(2, get(xp_eng2_n2))
    update_hyd_system(3, get(xp_eng3_n2))
    
    -- Write to datarefs
    set(hyd_sys1_pressure, hyd_state.sys1.pressure)
    set(hyd_sys2_pressure, hyd_state.sys2.pressure)
    set(hyd_sys3_pressure, hyd_state.sys3.pressure)
    set(hyd_sys1_failed, hyd_state.sys1.failed and 1 or 0)
    set(hyd_sys2_failed, hyd_state.sys2.failed and 1 or 0)
    set(hyd_sys3_failed, hyd_state.sys3.failed and 1 or 0)
end

function update_hyd_system(sys_num, engine_n2)
    local sys = hyd_state["sys" .. sys_num]
    local dt = SIM_PERIOD or 0.016  -- Fallback to 60fps
    
    -- Check if system is failed
    if sys.failed then
        -- Pressure bleeds off quickly
        sys.pressure = math.max(0, sys.pressure - (500 * dt))
        sys.pump_running = false
        return
    end
    
    -- Calculate pump output based on engine N2
    local pump_output = 0
    if engine_n2 >= HYD_PUMP_FULL_N2 then
        pump_output = HYD_NORMAL_PRESSURE
        sys.pump_running = true
    elseif engine_n2 >= HYD_PUMP_MIN_N2 then
        -- Linear interpolation between min and full
        local ratio = (engine_n2 - HYD_PUMP_MIN_N2) / (HYD_PUMP_FULL_N2 - HYD_PUMP_MIN_N2)
        pump_output = HYD_MIN_PRESSURE + (ratio * (HYD_NORMAL_PRESSURE - HYD_MIN_PRESSURE))
        sys.pump_running = true
    else
        pump_output = 0
        sys.pump_running = false
    end
    
    -- Pressure builds/bleeds with realistic lag
    if pump_output > sys.pressure then
        -- Pressure building (slower)
        sys.pressure = sys.pressure + ((pump_output - sys.pressure) * 0.5 * dt)
    else
        -- Pressure bleeding (faster if no pump, slower if pump just low)
        local bleed_rate = sys.pump_running and 0.3 or 2.0
        sys.pressure = sys.pressure - ((sys.pressure - pump_output) * bleed_rate * dt)
    end
    
    -- Clamp pressure
    sys.pressure = math.max(0, math.min(HYD_NORMAL_PRESSURE, sys.pressure))
end

-- ============================================================================
-- SERVICE AVAILABILITY
-- ============================================================================

function is_service_available(service_name)
    --[[
        Check if a hydraulic service is available.
        Some services require multiple systems for full operation.
        
        Returns: 0 = unavailable, 1 = degraded, 2 = full
    ]]
    
    local service_status = {
        ailerons = 0,
        elevators = 0,
        rudder = 0,
        spoilers = 0,
        flaps = 0,
        slats = 0,
        gear = 0,
        brakes = 0,
        nws = 0
    }
    
    -- Check each system
    local sys1_ok = hyd_state.sys1.pressure >= HYD_MIN_PRESSURE
    local sys2_ok = hyd_state.sys2.pressure >= HYD_MIN_PRESSURE
    local sys3_ok = hyd_state.sys3.pressure >= HYD_MIN_PRESSURE
    
    -- Ailerons (SYS 1 + SYS 2)
    if sys1_ok and sys2_ok then
        service_status.ailerons = 2
    elseif sys1_ok or sys2_ok then
        service_status.ailerons = 1
    end
    
    -- Elevators (SYS 1 + SYS 3)
    if sys1_ok and sys3_ok then
        service_status.elevators = 2
    elseif sys1_ok or sys3_ok then
        service_status.elevators = 1
    end
    
    -- Rudder (SYS 2 + SYS 3)
    if sys2_ok and sys3_ok then
        service_status.rudder = 2
    elseif sys2_ok or sys3_ok then
        service_status.rudder = 1
    end
    
    -- Spoilers (ALL 3 systems)
    local spoiler_count = (sys1_ok and 1 or 0) + (sys2_ok and 1 or 0) + (sys3_ok and 1 or 0)
    service_status.spoilers = math.min(2, spoiler_count)
    
    -- Flaps (SYS 1 + SYS 2)
    if sys1_ok and sys2_ok then
        service_status.flaps = 2
    elseif sys1_ok or sys2_ok then
        service_status.flaps = 1
    end
    
    -- Slats (SYS 1 + SYS 3)
    if sys1_ok and sys3_ok then
        service_status.slats = 2
    elseif sys1_ok or sys3_ok then
        service_status.slats = 1
    end
    
    -- Gear (SYS 1 + SYS 2)
    if sys1_ok and sys2_ok then
        service_status.gear = 2
    elseif sys1_ok or sys2_ok then
        service_status.gear = 1
    end
    
    -- Brakes (ALL 3 systems)
    service_status.brakes = spoiler_count
    
    -- NWS (SYS 1 only)
    service_status.nws = sys1_ok and 2 or 0
    
    return service_status[service_name] or 0
end

-- ============================================================================
-- FAILURE SIMULATION
-- ============================================================================

function fail_hyd_system(sys_num)
    local sys = hyd_state["sys" .. sys_num]
    sys.failed = true
    sys.pump_running = false
    
    if DEBUG then
        print("[Trident HYD] System " .. sys_num .. " FAILED")
    end
end

function restore_hyd_system(sys_num)
    local sys = hyd_state["sys" .. sys_num]
    sys.failed = false
    
    if DEBUG then
        print("[Trident HYD] System " .. sys_num .. " restored")
    end
end

-- ============================================================================
-- STATUS FUNCTIONS
-- ============================================================================

function get_hyd_status()
    return {
        sys1 = {
            pressure = math.floor(hyd_state.sys1.pressure),
            running = hyd_state.sys1.pump_running,
            failed = hyd_state.sys1.failed
        },
        sys2 = {
            pressure = math.floor(hyd_state.sys2.pressure),
            running = hyd_state.sys2.pump_running,
            failed = hyd_state.sys2.failed
        },
        sys3 = {
            pressure = math.floor(hyd_state.sys3.pressure),
            running = hyd_state.sys3.pump_running,
            failed = hyd_state.sys3.failed
        }
    }
end

function get_triplex_status()
    --[[
        Returns triplex system status for autoland voting
        0 = Less than 2 systems available
        1 = 2 systems available (degraded)
        2 = All 3 systems available (full Cat III)
    ]]
    local count = 0
    if hyd_state.sys1.pressure >= HYD_LOW_PRESSURE then count = count + 1 end
    if hyd_state.sys2.pressure >= HYD_LOW_PRESSURE then count = count + 1 end
    if hyd_state.sys3.pressure >= HYD_LOW_PRESSURE then count = count + 1 end
    
    if count >= 3 then return 2
    elseif count >= 2 then return 1
    else return 0
    end
end
