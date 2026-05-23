"""
MIT BWSI Autonomous Drone Racing Course - UAV Neo
GNU General Public License v3.0

File Name: drone_control.py

Title: Lab 2 — Drone Control

Purpose: Five-stage autonomous flight demonstrating closed-loop altitude
control (P-controller) followed by forward flight through a gate.

Expected Outcome:
    1. Drone takes off (TAKEOFF_WAIT seconds)
    2. Drone climbs to TARGET_ALTITUDE using a P-controller
    3. Drone flies forward through the gate for FLY_DURATION seconds
    4. Drone hovers for HOVER_DURATION seconds
    5. Drone lands
    update_slow() prints altitude, throttle, and current phase once per second.

Scene: Module2_DroneControl
    Load this scene in the UAV Neo simulator before running.

How to run:
    drone sim labs/module2/drone_control.py
"""

########################################################################################
# Imports
########################################################################################

import drone_core

from util.PDControl import FullController

########################################################################################
# Global variables
########################################################################################

drone = drone_core.create_drone()

# Phases
TAKEOFF  = 0
CLIMB    = 1
FORWARD  = 2
HOVER    = 3
LAND     = 4

phase       = TAKEOFF
phase_timer = 0.0

# Last computed throttle (used in update_slow for display)
_throttle = 0.0

# Tunable constants
TAKEOFF_WAIT    = 3.5   # seconds
TARGET_ALTITUDE = 3.0   # metres
ALT_THRESHOLD   = 0.05  # acceptable altitude error (metres)
FORWARD_SPEED   = 0.4   # PCMD pitch ratio for forward flight
FLY_DURATION    = 4.0   # seconds of forward flight
HOVER_DURATION  = 2.0   # seconds to hover after gate

full_controller = FullController()

########################################################################################
# Functions
########################################################################################

def start():
    global phase, phase_timer, _throttle
    phase       = TAKEOFF
    phase_timer = 0.0
    _throttle   = 0.0
    drone.flight.stop()
    full_controller.set_setpoint(0, 0, 0, 0)

def update():
    global phase, phase_timer, _throttle

    dt           = drone.get_delta_time()
    phase_timer += dt

    altitude = drone.physics.get_altitude()
    vel = drone.physics.get_linear_velocity()
    alt_vel = vel[1]

    full_controller.set_setpoint(0, 0, 0, TARGET_ALTITUDE)

    output = full_controller.calculate(0.0, 0.0, drone.physics.get_attitude()[2],
                                       drone.physics.get_altitude(), vel[2], vel[2], vel[1],
                                       drone.get_delta_time())

    if phase == TAKEOFF:
        drone.flight.takeoff()
        if phase_timer >= TAKEOFF_WAIT:
            phase       = CLIMB
            phase_timer = 0.0

    elif phase == CLIMB:

        ## START PUT CODE HERE ##
        # 1. Compute error = TARGET_ALTITUDE - altitude
        # 2. Clamp: throttle = max(-MAX_THROTTLE, min(MAX_THROTTLE, KP * error))
        # 3. Send PCMD with only throttle: drone.flight.send_pcmd(0, 0, 0, throttle)
        # 4. Store throttle in _throttle so update_slow() can print it
        # 5. Advance to FORWARD when abs(error) < ALT_THRESHOLD
        #       phase = FORWARD  ;  phase_timer = 0.0
        ## END PUT CODE HERE ##

        drone.flight.send_pcmd(output[0], output[1], output[2], output[3])
        if full_controller.get_trans_error() < ALT_THRESHOLD:
            phase = FORWARD
            phase_timer = 0.0

    elif phase == FORWARD:

        ## START PUT CODE HERE ##
        # Send forward flight command and advance to HOVER after FLY_DURATION seconds
        ## END PUT CODE HERE ##

        drone.flight.send_pcmd(FORWARD_SPEED, 0, 0, output[3])
        if phase_timer >= FLY_DURATION:
            phase = HOVER
            phase_timer = 0.0

    elif phase == HOVER:
        drone.flight.stop()
        if phase_timer >= HOVER_DURATION:
            phase = LAND

    elif phase == LAND:
        drone.flight.land()

def update_slow():
    phase_names = ["TAKEOFF", "CLIMB", "FORWARD", "HOVER", "LAND"]
    print(
        f"Phase: {phase_names[phase]} | "
        f"alt: {drone.physics.get_altitude():.2f} m | "
        f"throttle: {_throttle:.3f}"
    )
    drone.camera.get_color_image()

########################################################################################
# DO NOT MODIFY: Register callbacks and begin execution
########################################################################################

if __name__ == "__main__":
    drone.set_start_update(start, update, update_slow)
    drone.go()