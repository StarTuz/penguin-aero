--[[
    Hawker Siddeley Trident - Systems Simulation
    Main initialization script for X-Plane 12
    
    Uses SASL (or FlyWithLua) framework
    
    Systems simulated:
    - Triplex Hydraulic System
    - Triplex Electrical System
    - Fuel System
    - Smiths SEP5 Autoland
    - Doppler Navigation
]]

-- ============================================================================
-- CONFIGURATION
-- ============================================================================

TRIDENT_VERSION = "0.1.0"
TRIDENT_VARIANT = "2E"  -- Can be "1C", "1E", "2E", "3B", "Super3B"

-- Debug mode
DEBUG = true

-- ============================================================================
-- CUSTOM DATAREFS
-- ============================================================================

-- Hydraulic System
dataref("hyd_sys1_pressure", "hs_trident/hyd/sys1_pressure", "writable")
dataref("hyd_sys2_pressure", "hs_trident/hyd/sys2_pressure", "writable")
dataref("hyd_sys3_pressure", "hs_trident/hyd/sys3_pressure", "writable")
dataref("hyd_sys1_failed", "hs_trident/hyd/sys1_failed", "writable")
dataref("hyd_sys2_failed", "hs_trident/hyd/sys2_failed", "writable")
dataref("hyd_sys3_failed", "hs_trident/hyd/sys3_failed", "writable")

-- Electrical System
dataref("elec_gen1_online", "hs_trident/elec/gen1_online", "writable")
dataref("elec_gen2_online", "hs_trident/elec/gen2_online", "writable")
dataref("elec_gen3_online", "hs_trident/elec/gen3_online", "writable")
dataref("elec_ac_bus1_volts", "hs_trident/elec/ac_bus1_volts", "writable")
dataref("elec_ac_bus2_volts", "hs_trident/elec/ac_bus2_volts", "writable")
dataref("elec_ac_bus3_volts", "hs_trident/elec/ac_bus3_volts", "writable")
dataref("elec_essential_bus", "hs_trident/elec/essential_bus", "writable")

-- Fuel System
dataref("fuel_tank_left", "hs_trident/fuel/tank_left", "writable")
dataref("fuel_tank_right", "hs_trident/fuel/tank_right", "writable")
dataref("fuel_tank_center", "hs_trident/fuel/tank_center", "writable")
dataref("fuel_tank_fin", "hs_trident/fuel/tank_fin", "writable")
dataref("fuel_crossfeed", "hs_trident/fuel/crossfeed", "writable")

-- Autoland System
dataref("autoland_armed", "hs_trident/autoland/armed", "writable")
dataref("autoland_engaged", "hs_trident/autoland/engaged", "writable")
dataref("autoland_phase", "hs_trident/autoland/phase", "writable")
dataref("autoland_vote_status", "hs_trident/autoland/vote_status", "writable")
dataref("autoland_loc_valid", "hs_trident/autoland/loc_valid", "writable")
dataref("autoland_gs_valid", "hs_trident/autoland/gs_valid", "writable")

-- Doppler Nav
dataref("doppler_groundspeed", "hs_trident/doppler/groundspeed", "writable")
dataref("doppler_drift", "hs_trident/doppler/drift", "writable")

-- ============================================================================
-- X-PLANE DATAREFS (READ)
-- ============================================================================

-- Engines
xp_eng1_running = globalPropertyi("sim/flightmodel/engine/ENGN_running", 0)
xp_eng2_running = globalPropertyi("sim/flightmodel/engine/ENGN_running", 1)
xp_eng3_running = globalPropertyi("sim/flightmodel/engine/ENGN_running", 2)
xp_eng1_n2 = globalPropertyf("sim/flightmodel/engine/ENGN_N2_", 0)
xp_eng2_n2 = globalPropertyf("sim/flightmodel/engine/ENGN_N2_", 1)
xp_eng3_n2 = globalPropertyf("sim/flightmodel/engine/ENGN_N2_", 2)

-- Flight data
xp_radio_alt = globalPropertyf("sim/cockpit2/gauges/indicators/radio_altimeter_height_ft_pilot")
xp_ias = globalPropertyf("sim/cockpit2/gauges/indicators/airspeed_kts_pilot")
xp_groundspeed = globalPropertyf("sim/flightmodel/position/groundspeed")
xp_on_ground = globalPropertyi("sim/flightmodel/failures/onground_any")

-- ILS
xp_nav1_hdef = globalPropertyf("sim/cockpit/radios/nav1_hdef_dot")
xp_nav1_vdef = globalPropertyf("sim/cockpit/radios/nav1_vdef_dot")
xp_nav1_flag = globalPropertyi("sim/cockpit2/radios/indicators/nav1_flag_from_to_pilot")

-- ============================================================================
-- SYSTEM MODULES
-- ============================================================================

-- Load system modules
dofile("plugins/systems/hydraulic_system.lua")
dofile("plugins/systems/electrical_system.lua")
dofile("plugins/systems/fuel_system.lua")
dofile("plugins/systems/autoland_sep5.lua")
dofile("plugins/systems/doppler_nav.lua")

-- ============================================================================
-- MAIN UPDATE LOOP
-- ============================================================================

function update()
    -- Update all systems each frame
    update_hydraulic_system()
    update_electrical_system()
    update_fuel_system()
    update_autoland()
    update_doppler()
end

-- ============================================================================
-- INITIALIZATION
-- ============================================================================

function init()
    if DEBUG then
        print("[Trident] Initializing Hawker Siddeley Trident " .. TRIDENT_VARIANT)
        print("[Trident] Version: " .. TRIDENT_VERSION)
    end
    
    -- Initialize all systems
    init_hydraulic_system()
    init_electrical_system()
    init_fuel_system()
    init_autoland()
    init_doppler()
    
    if DEBUG then
        print("[Trident] All systems initialized")
    end
end

-- Register callbacks
do_on_new_plane(init)
do_every_frame(update)

-- Initial call
init()
