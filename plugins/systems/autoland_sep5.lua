--[[
    Smiths SEP5 Autoland System
    
    World's first Cat III certified autoland.
    Triple redundant with 2:1 voting system.
    
    Phases:
    1. APPROACH: Track LOC/GS from intercept to 200ft RA
    2. FLARE: 50ft to touchdown, pitch up, retard thrust
    3. TOUCHDOWN: Deploy spoilers, reverse thrust
    4. ROLLOUT: Track centerline, auto-brake
]]

-- ============================================================================
-- CONSTANTS
-- ============================================================================

AUTOLAND_PHASE_OFF = 0
AUTOLAND_PHASE_ARMED = 1
AUTOLAND_PHASE_APPROACH = 2
AUTOLAND_PHASE_FLARE = 3
AUTOLAND_PHASE_TOUCHDOWN = 4
AUTOLAND_PHASE_ROLLOUT = 5

-- Altitude triggers (ft AGL)
AUTOLAND_ARM_ALT = 1500
AUTOLAND_APPROACH_ALT = 200
AUTOLAND_FLARE_ALT = 50
AUTOLAND_ROLLOUT_SPEED = 60  -- kts

-- ILS tracking limits
LOC_MAX_DEV = 2.5   -- dots for valid tracking
GS_MAX_DEV = 2.0    -- dots for valid tracking

-- ============================================================================
-- STATE
-- ============================================================================

local autoland_state = {
    phase = AUTOLAND_PHASE_OFF,
    armed = false,
    engaged = false,
    
    -- ILS tracking (simulated triple redundancy)
    loc_channel = { 0, 0, 0 },  -- 3 LOC readings
    gs_channel = { 0, 0, 0 },   -- 3 GS readings
    
    -- Radio altimeters (dual)
    ra_channel = { 0, 0 },
    
    -- Voting status
    loc_valid = false,
    gs_valid = false,
    ra_valid = false,
    vote_status = 0,  -- 0=fail, 1=degraded, 2=full
    
    -- Category achieved
    category = 0,  -- 1, 2, 3A, 3B encoded as 1,2,3,4
    
    -- Flare parameters
    flare_pitch_rate = 0,
    flare_started = false,
    
    -- Alerts
    alert_disconnect = false,
    alert_go_around = false
}

-- ============================================================================
-- FUNCTIONS
-- ============================================================================

function init_autoland()
    autoland_state.phase = AUTOLAND_PHASE_OFF
    autoland_state.armed = false
    autoland_state.engaged = false
    
    if DEBUG then
        print("[Trident AUTOLAND] SEP5 autoland system initialized")
    end
end

function update_autoland()
    local dt = SIM_PERIOD or 0.016
    
    -- Read ILS and RA data
    update_ils_channels()
    update_ra_channels()
    
    -- Perform voting
    perform_voting()
    
    -- State machine
    update_autoland_state(dt)
    
    -- Write to datarefs
    set(autoland_armed, autoland_state.armed and 1 or 0)
    set(autoland_engaged, autoland_state.engaged and 1 or 0)
    set(autoland_phase, autoland_state.phase)
    set(autoland_vote_status, autoland_state.vote_status)
    set(autoland_loc_valid, autoland_state.loc_valid and 1 or 0)
    set(autoland_gs_valid, autoland_state.gs_valid and 1 or 0)
end

function update_ils_channels()
    -- Simulate triple ILS receivers with slight variations
    local loc_base = get(xp_nav1_hdef)
    local gs_base = get(xp_nav1_vdef)
    local ils_flag = get(xp_nav1_flag)
    
    if ils_flag > 0 then  -- ILS valid
        -- Add small noise to simulate 3 separate receivers
        autoland_state.loc_channel[1] = loc_base + (math.random() - 0.5) * 0.1
        autoland_state.loc_channel[2] = loc_base + (math.random() - 0.5) * 0.1
        autoland_state.loc_channel[3] = loc_base + (math.random() - 0.5) * 0.1
        
        autoland_state.gs_channel[1] = gs_base + (math.random() - 0.5) * 0.1
        autoland_state.gs_channel[2] = gs_base + (math.random() - 0.5) * 0.1
        autoland_state.gs_channel[3] = gs_base + (math.random() - 0.5) * 0.1
    else
        -- Invalid ILS
        autoland_state.loc_channel = { 99, 99, 99 }
        autoland_state.gs_channel = { 99, 99, 99 }
    end
end

function update_ra_channels()
    -- Dual radio altimeters
    local ra_base = get(xp_radio_alt)
    
    autoland_state.ra_channel[1] = ra_base + (math.random() - 0.5) * 2
    autoland_state.ra_channel[2] = ra_base + (math.random() - 0.5) * 2
end

function perform_voting()
    --[[
        2:1 voting system:
        - 2 of 3 ILS channels must agree within tolerance
        - 2 of 2 RA channels must agree
    ]]
    
    -- LOC voting
    local loc_ok = 0
    for i = 1, 3 do
        if math.abs(autoland_state.loc_channel[i]) < LOC_MAX_DEV then
            loc_ok = loc_ok + 1
        end
    end
    autoland_state.loc_valid = (loc_ok >= 2)
    
    -- GS voting
    local gs_ok = 0
    for i = 1, 3 do
        if math.abs(autoland_state.gs_channel[i]) < GS_MAX_DEV then
            gs_ok = gs_ok + 1
        end
    end
    autoland_state.gs_valid = (gs_ok >= 2)
    
    -- RA voting (both must agree within 10ft)
    local ra_diff = math.abs(autoland_state.ra_channel[1] - autoland_state.ra_channel[2])
    autoland_state.ra_valid = (ra_diff < 10)
    
    -- Check triplex systems
    local hyd_status = get_triplex_status()
    local elec_status = get_elec_triplex_status()
    
    -- Overall vote status
    if autoland_state.loc_valid and autoland_state.gs_valid and 
       autoland_state.ra_valid and hyd_status >= 2 and elec_status >= 2 then
        autoland_state.vote_status = 2  -- Full Cat III capability
    elseif autoland_state.loc_valid and autoland_state.gs_valid and 
           autoland_state.ra_valid and hyd_status >= 1 and elec_status >= 1 then
        autoland_state.vote_status = 1  -- Degraded (Cat II)
    else
        autoland_state.vote_status = 0  -- Fail
    end
end

function update_autoland_state(dt)
    local ra = (autoland_state.ra_channel[1] + autoland_state.ra_channel[2]) / 2
    local ias = get(xp_ias)
    local on_ground = get(xp_on_ground) > 0
    
    -- Phase state machine
    if autoland_state.phase == AUTOLAND_PHASE_OFF then
        -- Do nothing
        
    elseif autoland_state.phase == AUTOLAND_PHASE_ARMED then
        -- Waiting for approach intercept
        if autoland_state.loc_valid and autoland_state.gs_valid then
            if math.abs(autoland_state.loc_channel[1]) < 1.0 and
               math.abs(autoland_state.gs_channel[1]) < 1.0 then
                -- Captured
                autoland_state.phase = AUTOLAND_PHASE_APPROACH
                autoland_state.engaged = true
                
                if DEBUG then
                    print("[Trident AUTOLAND] APPROACH phase - ILS captured")
                end
            end
        end
        
        -- Check for disarm conditions
        if autoland_state.vote_status == 0 then
            disarm_autoland("Vote failure")
        end
        
    elseif autoland_state.phase == AUTOLAND_PHASE_APPROACH then
        -- Tracking LOC/GS
        
        -- Check for flare entry
        if ra <= AUTOLAND_FLARE_ALT then
            autoland_state.phase = AUTOLAND_PHASE_FLARE
            autoland_state.flare_started = true
            
            if DEBUG then
                print("[Trident AUTOLAND] FLARE phase - " .. math.floor(ra) .. "ft")
            end
        end
        
        -- Monitor for faults
        if autoland_state.vote_status == 0 then
            trigger_go_around("Vote failure during approach")
        end
        
    elseif autoland_state.phase == AUTOLAND_PHASE_FLARE then
        -- Flare maneuver
        
        if on_ground then
            autoland_state.phase = AUTOLAND_PHASE_TOUCHDOWN
            
            if DEBUG then
                print("[Trident AUTOLAND] TOUCHDOWN")
            end
        end
        
    elseif autoland_state.phase == AUTOLAND_PHASE_TOUCHDOWN then
        -- On ground, transition to rollout
        autoland_state.phase = AUTOLAND_PHASE_ROLLOUT
        
        if DEBUG then
            print("[Trident AUTOLAND] ROLLOUT phase")
        end
        
    elseif autoland_state.phase == AUTOLAND_PHASE_ROLLOUT then
        -- Track centerline, auto-brake
        
        if ias < AUTOLAND_ROLLOUT_SPEED then
            -- Autoland complete
            autoland_state.phase = AUTOLAND_PHASE_OFF
            autoland_state.armed = false
            autoland_state.engaged = false
            
            if DEBUG then
                print("[Trident AUTOLAND] Complete - manual control")
            end
        end
    end
end

-- ============================================================================
-- CONTROLS
-- ============================================================================

function arm_autoland()
    local ra = get(xp_radio_alt)
    
    -- Can only arm above minimum altitude with valid systems
    if ra > AUTOLAND_ARM_ALT and autoland_state.vote_status >= 1 then
        autoland_state.armed = true
        autoland_state.phase = AUTOLAND_PHASE_ARMED
        
        if DEBUG then
            print("[Trident AUTOLAND] Armed - vote status: " .. autoland_state.vote_status)
        end
        return true
    end
    
    return false
end

function disarm_autoland(reason)
    autoland_state.armed = false
    autoland_state.engaged = false
    autoland_state.phase = AUTOLAND_PHASE_OFF
    
    if DEBUG then
        print("[Trident AUTOLAND] Disarmed: " .. (reason or "manual"))
    end
end

function trigger_go_around(reason)
    autoland_state.alert_go_around = true
    disarm_autoland("GO AROUND: " .. reason)
end

-- ============================================================================
-- STATUS
-- ============================================================================

function get_autoland_status()
    local phase_names = { "OFF", "ARMED", "APPROACH", "FLARE", "TOUCHDOWN", "ROLLOUT" }
    
    return {
        phase = phase_names[autoland_state.phase + 1],
        phase_num = autoland_state.phase,
        armed = autoland_state.armed,
        engaged = autoland_state.engaged,
        loc_valid = autoland_state.loc_valid,
        gs_valid = autoland_state.gs_valid,
        ra_valid = autoland_state.ra_valid,
        vote_status = autoland_state.vote_status,
        go_around = autoland_state.alert_go_around
    }
end

function get_autoland_category()
    --[[
        Returns highest category available based on current conditions
        0 = None
        1 = Cat I (200ft DH)
        2 = Cat II (100ft DH)
        3 = Cat IIIA (50ft DH)
        4 = Cat IIIB (<50ft DH)
    ]]
    
    if autoland_state.vote_status == 2 then
        return 4  -- Full Cat IIIB
    elseif autoland_state.vote_status == 1 then
        return 2  -- Cat II
    else
        return 0  -- No autoland
    end
end
