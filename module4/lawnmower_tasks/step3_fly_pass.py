"""Module 4 Lawnmower — Step 3: Fly One Pass
Sweep forward (or backward) across the search area, scanning for the target.

_at_bottom=True  → fly forward  (+pitch)
_at_bottom=False → fly backward (-pitch)

Returns True if target found, False when pass length reached.

Your task:
    Each frame:
    1. Accumulate abs(vel[2]) * dt into _fwd (distance along the pass).
    2. Determine pitch sign: FLY_SPEED if _at_bottom else -FLY_SPEED.
    3. Send PCMD (pitch, 0, 0, 0).
    4. Check camera for green target. If found → stop, export found_cx/found_cy,
       set _found=True, _done=True, return True.
    5. If _fwd >= PASS_LENGTH → stop, _done=True.
    6. Return _found.
"""

import numpy as np
import drone_core, drone_utils as uav_utils

from util.PDControl import FullController

TARGET_LOWER  = (40, 100,  80)
TARGET_UPPER  = (80, 255, 255)
MIN_AREA      = 400
PASS_LENGTH   = 6.0   # metres — length of each sweep pass
FLY_SPEED     = 0.35

found_cx = 0; found_cy = 0
_at_bottom = True; _fwd = 0.0; _rgt = 0.0
_done = False; _found = False
full_controller = FullController(max_speed=FLY_SPEED)

def reset(at_bottom=True):
    global _at_bottom, _fwd, _rgt, _done, _found, found_cx, found_cy
    _at_bottom = at_bottom; _fwd = 0.0; _rgt = 0.0; _done = False; _found = False
    found_cx = 0; found_cy = 0

def update(drone):
    global _fwd, _rgt, _done, _found, found_cx, found_cy
    if _done: return _found

    ##################################
    #### START PUT CODE HERE #########

    # YOUR CODE HERE
    vel = drone.physics.get_linear_velocity()
    _fwd += vel[2] * drone.get_delta_time()
    _rgt += vel[0] * drone.get_delta_time()
    full_controller.set_setpoint(PASS_LENGTH if _at_bottom else -PASS_LENGTH)
    output = full_controller.calculate(_fwd, _rgt, drone.physics.get_attitude()[2], drone.physics.get_altitude(), vel[2], vel[2], vel[1], drone.get_delta_time())
    drone.flight.send_pcmd(output[0], output[1], output[2], output[3])
    # image = drone.camera.get_color_image()
    # contours = uav_utils.find_contours(image, TARGET_LOWER, TARGET_UPPER)
    # best = uav_utils.get_largest_contour(contours, MIN_AREA)
    # if best is not None:
    #     found_cx, found_cy = uav_utils.get_contour_center(best)
    #     drone.flight.stop()
    #     print("found")
    #     _found = True
    #     _done = True
    if full_controller.get_trans_error() < 0.05:
        drone.flight.stop(); _done = True

    ###### END PUT CODE HERE #########
    ##################################

    return _found
