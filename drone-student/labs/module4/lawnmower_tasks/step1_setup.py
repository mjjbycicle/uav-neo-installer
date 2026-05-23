"""Module 4 Lawnmower — Step 1: Setup
Take off and reach search altitude. (Same pattern as spiral step1.)

Your task:
    Phase 0: Takeoff — wait TAKEOFF_WAIT seconds.
    Phase 1: Proportional throttle to SEARCH_ALTITUDE.
             When |err| < 0.12 → stop, print, _done = True.
"""

import drone_core
from util.PDControl import PDController, KP_ALT, KD_ALT, MAX_THROTTLE

SEARCH_ALTITUDE = 2.5
TAKEOFF_WAIT    = 3.5
_phase = 0; _timer = 0.0; _done = False

_alt_controller = PDController(KP_ALT, KD_ALT, MAX_THROTTLE)

def reset():
    global _phase, _timer, _done
    _phase = 0; _timer = 0.0; _done = False

def update(drone):
    global _phase, _timer, _done
    if _done: return True
    _timer += drone.get_delta_time()

    if _phase == 0:
        ##################################
        #### START PUT CODE HERE #########

        drone.flight.takeoff()
        if _timer >= TAKEOFF_WAIT:
            drone.flight.stop()
            _phase = 1
            _timer = 0.0

        ###### END PUT CODE HERE #########
        ##################################

    elif _phase == 1:
        ##################################
        #### START PUT CODE HERE #########

        _alt_controller.set_setpoint(SEARCH_ALTITUDE)
        throttle = _alt_controller.calculate(drone.physics.get_altitude(), drone.physics.get_linear_velocity()[1])
        if _alt_controller.get_error() < 0.12 and throttle < 0.05:
            drone.flight.stop()
            print("setup done")
            _done = True

        ###### END PUT CODE HERE #########
        ##################################

    return _done
