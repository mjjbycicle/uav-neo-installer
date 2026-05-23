"""
Step 3 — Absolute Position
Fly to a fixed world position using dead-reckoning (velocity integration).

"Absolute" means relative to the drone's starting position at the
beginning of this step (0, 0 = where the drone was when reset() was called).

Your task:
    1. Each frame, integrate velocity to estimate position:
           _fwd += velocity[2] * dt    (vel[2] = forward speed in m/s)
           _rgt += velocity[0] * dt    (vel[0] = rightward speed in m/s)
    2. Compute error vectors to TARGET_FORWARD / TARGET_RIGHT / TARGET_ALTITUDE.
    3. Send proportional PCMD commands for pitch, roll, and throttle.
    4. Return True when within POSITION_THRESHOLD of the target.
"""

import math

import drone_core

class PDController:
    def __init__(self, kp, kd, max_output):
        self.kp = kp
        self.kd = kd
        self.max_output = max_output
        self.setpoint = 0.0
        self.prev_position = 0.0

    def set_setpoint(self, setpoint):
        self.setpoint = setpoint

    def calculate_p(self, current_position):
        self.prev_position = current_position
        return (self.setpoint - current_position) * self.kp

    def calculate_d(self, current_velocity):
        return  -current_velocity * self.kd

    def calculate_d_position(self, current_position, delta_t):
        return (self.prev_position - current_position) / delta_t * self.kd

    def _calculate(self, current_position, current_velocity):
        return self.calculate_p(current_position) + self.calculate_d(current_velocity)

    def _calculate_position(self, current_position, delta_t):
        return self.calculate_p(current_position) + self.calculate_d_position(current_position, delta_t)

    def calculate(self, current_position, current_velocity):
        return max(-self.max_output, min(self.max_output, self._calculate(current_position, current_velocity)))

    def calculate_position(self, current_position, delta_t):
        return max(-self.max_output, min(self.max_output, self._calculate_position(current_position, delta_t)))

# ── Target position (metres from start of this step) ──────────────────────────────
TARGET_FORWARD  =  5.0   # metres ahead
TARGET_RIGHT    =  0.0   # metres right (0 = fly straight ahead)
TARGET_ALTITUDE =  3.0   # metres above origin
POSITION_THRESHOLD = 0.1 # metres — close enough

# ── Flight limits ──────────────────────────────────────────────────────────────────
MAX_SPEED    = 0.75   # PCMD pitch/roll magnitude
MAX_THROTTLE = 0.5
MAX_YAW = 0.5
KP_TRANS = 0.75
KD_TRANS = 0.25
KP_ALT = 2.5
KD_ALT = 0.875
KP_YAW = 0.01

# ── Module-level state ─────────────────────────────────────────────────────────────
_fwd  = 0.0   # dead-reckoning: metres forward from reset origin
_rgt  = 0.0   # dead-reckoning: metres right   from reset origin
_done = False

# ──────────────────────────────────────────────────────────────────────────────────

def reset():
    global _fwd, _rgt, _done
    _fwd  = 0.0
    _rgt  = 0.0
    _done = False

def _shortest_yaw_error(target, current):
    """Return signed error (degrees) using the shortest rotation direction."""
    return ((target - current) + 180) % 360 - 180

def update(drone):
    """
    Fly to (TARGET_FORWARD, TARGET_RIGHT) from the reset origin.

    Dead-reckoning:
        position += velocity × delta_time   (body frame: vel[2]=fwd, vel[0]=right)

    Returns True when within POSITION_THRESHOLD of the target.
    """
    global _fwd, _rgt, _done
    if _done:
        return True

    dt  = drone.get_delta_time()
    vel = drone.physics.get_linear_velocity()   # [right, up, forward] m/s

    ##################################
    #### START PUT CODE HERE #########

    # YOUR CODE HERE
    # Step 1: Integrate velocity to update _fwd and _rgt
    #         _fwd += vel[2] * dt
    #         _rgt += vel[0] * dt

    _fwd += vel[2] * dt
    _rgt += vel[0] * dt

    #
    # Step 2: Compute error to target
    #         err_fwd = TARGET_FORWARD - _fwd
    #         err_rgt = TARGET_RIGHT   - _rgt
    #         err_alt = TARGET_ALTITUDE - drone.physics.get_altitude()
    #         distance_2d = math.sqrt(err_fwd**2 + err_rgt**2)

    err_fwd = TARGET_FORWARD - _fwd
    err_rgt = TARGET_RIGHT - _rgt
    err_alt = TARGET_ALTITUDE - drone.physics.get_altitude()
    distance_2d = math.hypot(err_fwd, err_rgt)

    #
    # Step 3: If close enough → stop, print, set _done = True, return True

    if abs(distance_2d) < POSITION_THRESHOLD and math.hypot(vel[0], vel[1], vel[2]) < 0.05:
        drone.flight.stop()
        _done = True

    #
    # Step 4: Send proportional PCMD
    #         pitch    = max(-MAX_SPEED,    min(MAX_SPEED,    err_fwd * 0.2))
    #         roll     = max(-MAX_SPEED,    min(MAX_SPEED,    err_rgt * 0.2))
    #         throttle = max(-MAX_THROTTLE, min(MAX_THROTTLE, err_alt * 2.5))
    #         drone.flight.send_pcmd(pitch, roll, 0, throttle)

    pitch_p = err_fwd * KP_TRANS
    pitch_d = vel[0] * KD_TRANS
    _pitch = pitch_p - pitch_d
    pitch = max(-MAX_SPEED, min(MAX_SPEED, _pitch))
    roll_p = err_rgt * KP_TRANS
    roll_d = -vel[2] * KD_TRANS
    _roll = roll_p - roll_d
    roll = max(-MAX_SPEED, min(MAX_SPEED, _roll))
    throttle = max(-MAX_THROTTLE, min(MAX_THROTTLE, err_alt * KP_ALT - vel[1] * KD_ALT))
    yaw = max(-MAX_YAW, min(MAX_YAW, KP_YAW * _shortest_yaw_error(0, drone.physics.get_attitude()[2])))
    drone.flight.send_pcmd(pitch, roll, yaw, throttle)
    print(f"pitch p: {pitch_p}, pitch d: {pitch_d}")
    print(f"roll p: {roll_p}, roll d: {roll_d}")

    ###### END PUT CODE HERE #########
    ##################################

    return _done


# ── Standalone runner ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    _drone = drone_core.create_drone()
    _phase = 0

    def start():
        global _phase
        _phase = 0
        reset()
        print("Step 3: Absolute Position")

    def _update():
        global _phase
        if _phase == 0:
            _drone.flight.takeoff()
            if _drone.physics.get_altitude() > 1.0:
                _phase = 1; reset()
        else:
            done = update(_drone)
            if done:
                _drone.flight.land()

    _drone.set_start_update(start, _update)
    _drone.go()
