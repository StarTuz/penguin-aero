--[[
    Trident Triplex Electrical System
    
    Three independent AC generators (one per engine) with DC conversion.
    Essential bus with battery backup for critical instruments.
    
    System 1: Engine 1 → AC Bus 1 → DC Bus 1 (TRU 1)
    System 2: Engine 2 → AC Bus 2 → DC Bus 2 (TRU 2)
    System 3: Engine 3 → AC Bus 3 → DC Bus 3 (TRU 3)
    Essential Bus: Battery backup + any available generator
]]

-- ============================================================================
-- CONSTANTS
-- ============================================================================

ELEC_AC_VOLTAGE = 200       -- 200V 400Hz AC
ELEC_DC_VOLTAGE = 28        -- 28V DC
ELEC_BATTERY_CAPACITY = 40  -- Amp-hours
ELEC_BATTERY_DRAIN = 0.5    -- Amps for essential loads
ELEC_GEN_MIN_N2 = 45        -- Minimum N2% for generator output

-- ============================================================================
-- STATE
-- ============================================================================

local elec_state = {
    gen1 = { online = false, volts = 0, load = 0 },
    gen2 = { online = false, volts = 0, load = 0 },
    gen3 = { online = false, volts = 0, load = 0 },
    
    ac_bus1 = { volts = 0, powered = false },
    ac_bus2 = { volts = 0, powered = false },
    ac_bus3 = { volts = 0, powered = false },
    
    dc_bus1 = { volts = 0, powered = false },
    dc_bus2 = { volts = 0, powered = false },
    dc_bus3 = { volts = 0, powered = false },
    
    essential = { volts = 0, powered = false, source = "none" },
    
    battery = {
        capacity = ELEC_BATTERY_CAPACITY,
        remaining = ELEC_BATTERY_CAPACITY,
        charging = false,
        volts = 24
    },
    
    apu_gen = { online = false, volts = 0 }
}

-- ============================================================================
-- FUNCTIONS
-- ============================================================================

function init_electrical_system()
    -- Start with battery only
    elec_state.battery.remaining = ELEC_BATTERY_CAPACITY * 0.95
    elec_state.battery.volts = 24
    
    if DEBUG then
        print("[Trident ELEC] Electrical system initialized")
    end
end

function update_electrical_system()
    local dt = SIM_PERIOD or 0.016
    
    -- Update generators based on engine N2
    update_generator(1, get(xp_eng1_n2))
    update_generator(2, get(xp_eng2_n2))
    update_generator(3, get(xp_eng3_n2))
    
    -- Update AC buses
    update_ac_buses()
    
    -- Update DC buses (via TRUs)
    update_dc_buses()
    
    -- Update essential bus
    update_essential_bus()
    
    -- Update battery
    update_battery(dt)
    
    -- Write to datarefs
    set(elec_gen1_online, elec_state.gen1.online and 1 or 0)
    set(elec_gen2_online, elec_state.gen2.online and 1 or 0)
    set(elec_gen3_online, elec_state.gen3.online and 1 or 0)
    set(elec_ac_bus1_volts, elec_state.ac_bus1.volts)
    set(elec_ac_bus2_volts, elec_state.ac_bus2.volts)
    set(elec_ac_bus3_volts, elec_state.ac_bus3.volts)
    set(elec_essential_bus, elec_state.essential.powered and 1 or 0)
end

function update_generator(gen_num, engine_n2)
    local gen = elec_state["gen" .. gen_num]
    
    if engine_n2 >= ELEC_GEN_MIN_N2 then
        gen.online = true
        -- Voltage ramps up with N2
        local ratio = math.min(1.0, (engine_n2 - ELEC_GEN_MIN_N2) / 20)
        gen.volts = ELEC_AC_VOLTAGE * ratio
    else
        gen.online = false
        gen.volts = 0
    end
end

function update_ac_buses()
    -- Each AC bus powered by its respective generator
    elec_state.ac_bus1.volts = elec_state.gen1.online and ELEC_AC_VOLTAGE or 0
    elec_state.ac_bus1.powered = elec_state.gen1.online
    
    elec_state.ac_bus2.volts = elec_state.gen2.online and ELEC_AC_VOLTAGE or 0
    elec_state.ac_bus2.powered = elec_state.gen2.online
    
    elec_state.ac_bus3.volts = elec_state.gen3.online and ELEC_AC_VOLTAGE or 0
    elec_state.ac_bus3.powered = elec_state.gen3.online
    
    -- APU gen can power any bus (simplified - powers all if online)
    if elec_state.apu_gen.online then
        if not elec_state.ac_bus1.powered then
            elec_state.ac_bus1.volts = ELEC_AC_VOLTAGE
            elec_state.ac_bus1.powered = true
        end
        if not elec_state.ac_bus2.powered then
            elec_state.ac_bus2.volts = ELEC_AC_VOLTAGE
            elec_state.ac_bus2.powered = true
        end
        if not elec_state.ac_bus3.powered then
            elec_state.ac_bus3.volts = ELEC_AC_VOLTAGE
            elec_state.ac_bus3.powered = true
        end
    end
end

function update_dc_buses()
    -- DC buses powered via TRUs from respective AC buses
    elec_state.dc_bus1.volts = elec_state.ac_bus1.powered and ELEC_DC_VOLTAGE or 0
    elec_state.dc_bus1.powered = elec_state.ac_bus1.powered
    
    elec_state.dc_bus2.volts = elec_state.ac_bus2.powered and ELEC_DC_VOLTAGE or 0
    elec_state.dc_bus2.powered = elec_state.ac_bus2.powered
    
    elec_state.dc_bus3.volts = elec_state.ac_bus3.powered and ELEC_DC_VOLTAGE or 0
    elec_state.dc_bus3.powered = elec_state.ac_bus3.powered
end

function update_essential_bus()
    -- Essential bus priority:
    -- 1. Any available AC bus (via TRU)
    -- 2. Battery
    
    if elec_state.dc_bus1.powered then
        elec_state.essential.volts = ELEC_DC_VOLTAGE
        elec_state.essential.powered = true
        elec_state.essential.source = "DC1"
    elseif elec_state.dc_bus2.powered then
        elec_state.essential.volts = ELEC_DC_VOLTAGE
        elec_state.essential.powered = true
        elec_state.essential.source = "DC2"
    elseif elec_state.dc_bus3.powered then
        elec_state.essential.volts = ELEC_DC_VOLTAGE
        elec_state.essential.powered = true
        elec_state.essential.source = "DC3"
    elseif elec_state.battery.remaining > 0 then
        elec_state.essential.volts = elec_state.battery.volts
        elec_state.essential.powered = true
        elec_state.essential.source = "BAT"
    else
        elec_state.essential.volts = 0
        elec_state.essential.powered = false
        elec_state.essential.source = "none"
    end
end

function update_battery(dt)
    local any_gen_online = elec_state.gen1.online or elec_state.gen2.online or elec_state.gen3.online
    
    if any_gen_online then
        -- Charging
        elec_state.battery.charging = true
        elec_state.battery.remaining = math.min(
            ELEC_BATTERY_CAPACITY,
            elec_state.battery.remaining + (2.0 * dt / 60)  -- ~2Ah per minute charging
        )
        elec_state.battery.volts = 24 + (4 * (elec_state.battery.remaining / ELEC_BATTERY_CAPACITY))
    elseif elec_state.essential.source == "BAT" then
        -- Discharging (powering essential bus)
        elec_state.battery.charging = false
        elec_state.battery.remaining = math.max(
            0,
            elec_state.battery.remaining - (ELEC_BATTERY_DRAIN * dt / 3600)
        )
        elec_state.battery.volts = 20 + (8 * (elec_state.battery.remaining / ELEC_BATTERY_CAPACITY))
    else
        elec_state.battery.charging = false
    end
end

-- ============================================================================
-- STATUS FUNCTIONS
-- ============================================================================

function get_elec_status()
    return {
        gen1 = elec_state.gen1.online,
        gen2 = elec_state.gen2.online,
        gen3 = elec_state.gen3.online,
        ac_bus1 = elec_state.ac_bus1.powered,
        ac_bus2 = elec_state.ac_bus2.powered,
        ac_bus3 = elec_state.ac_bus3.powered,
        essential = elec_state.essential.powered,
        essential_source = elec_state.essential.source,
        battery_percent = (elec_state.battery.remaining / ELEC_BATTERY_CAPACITY) * 100
    }
end

function get_elec_triplex_status()
    --[[
        Returns electrical triplex status for autoland
        0 = Less than 2 buses available
        1 = 2 buses available
        2 = All 3 buses available
    ]]
    local count = 0
    if elec_state.ac_bus1.powered then count = count + 1 end
    if elec_state.ac_bus2.powered then count = count + 1 end
    if elec_state.ac_bus3.powered then count = count + 1 end
    
    if count >= 3 then return 2
    elseif count >= 2 then return 1
    else return 0
    end
end

-- ============================================================================
-- APU CONTROL
-- ============================================================================

function start_apu()
    -- Simplified APU start
    if elec_state.battery.remaining > (ELEC_BATTERY_CAPACITY * 0.2) then
        elec_state.apu_gen.online = true
        elec_state.apu_gen.volts = ELEC_AC_VOLTAGE
        
        if DEBUG then
            print("[Trident ELEC] APU generator online")
        end
        return true
    end
    return false
end

function stop_apu()
    elec_state.apu_gen.online = false
    elec_state.apu_gen.volts = 0
    
    if DEBUG then
        print("[Trident ELEC] APU generator offline")
    end
end
