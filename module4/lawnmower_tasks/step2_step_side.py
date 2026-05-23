"""Module 4 Lawnmower — Step 2: Step Sideways
Move one row-width to the right before the next pass.

Your task:
    Each frame:
    1. Integrate vel[0] * dt to track _rgt (rightward distance).
    2. Compute err = ROW_WIDTH - _rgt.
    3. If |err| < 0.2 → stop, print, _done = True.
    4. Else → roll = clamp(err * 0.25, -MAX_SPEED, MAX_SPEED)
              drone.flight.send_pcmd(0, roll, 0, 0)
"""

import drone_core

from module4.lawnmower_tasks.step1_setup import SEARCH_ALTITUDE
from util.PDControl import FullController

ROW_WIDTH  = 2.0    # metres between lawnmower rows

full_controller = FullController()

_fwd = 0.0
_rgt = 0.0
_done = False

def reset():
    global _fwd, _rgt, _done
    _fwd = 0.0
    _rgt = 0.0
    _done = False

def update(drone):
    global _fwd, _rgt, _done
    if _done: return True

    ##################################
    #### START PUT CODE HERE #########

    # YOUR CODE HERE
    vel = drone.physics.get_linear_velocity()
    _fwd += vel[2] * drone.get_delta_time()
    _rgt += vel[0] * drone.get_delta_time()

    full_controller.set_setpoint(0.0, ROW_WIDTH, 0.0, SEARCH_ALTITUDE)
    output = full_controller.calculate(_fwd, _rgt, drone.physics.get_attitude()[2], drone.physics.get_altitude(), vel[2], vel[2], vel[1], drone.get_delta_time())

    if full_controller.get_trans_error() < 0.05:
        drone.flight.stop()
        print("step side done")
        _done = True
    else:
        drone.flight.send_pcmd(output[0], output[1], output[2], output[3])

    ###### END PUT CODE HERE #########
    ##################################

    return _done
