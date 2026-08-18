"""
ROV Joystick Controller
------------------------
Reads a joystick/gamepad and sends motor + arm commands to the
Raspberry Pi over TCP. Sensor telemetry handling has been removed —
this script only deals with driving the thrusters and the arm.
"""

import pygame
import socket
import time
import sys
import threading

# =======================
# CONFIGURABLE SETTINGS
# =======================
RASPBERRY_PI_IP = '192.168.1.20'   # IP address of the Raspberry Pi
PORT = 5000                        # Port for TCP connection
MAX_SPEED = 255                    # Maximum motor speed (0-255)
DEADZONE = 0.12                    # Joystick deadzone
TRIGGER_DEADZONE = 0.05            # Deadzone for analog triggers
RECONNECT_DELAY = 3                # Seconds to wait before attempting reconnect
LOOP_DELAY = 0.05                  # Delay between control loop iterations

# Button/axis mapping (PS4-style controller)
BUTTON_SELECT = 8   # Toggles stabilization mode
BUTTON_R1 = 10       # Flips grip direction
BUTTON_L1 = 9        # Flips rotation direction
AXIS_LEFT_Y = 1      # Forward/backward
AXIS_LEFT_X = 0      # Left/right (strafe/turn)
AXIS_RIGHT_Y = 3     # Vertical thrusters
AXIS_R2_TRIGGER = 5  # Grip
AXIS_L2_TRIGGER = 4  # Rotation

# =======================
# COMMUNICATION PROTOCOL
# =======================
START_DELIMITER = b'<'
END_DELIMITER = b'>'
PACKET_TYPE_MOTOR = b'M'


def calculate_checksum(data_bytes):
    checksum = 0
    for byte_val in data_bytes:
        checksum ^= byte_val
    return checksum


def create_motor_packet(motor_values, stab_mode):
    """Builds a motor command packet: <M|m1,m2,...,m8,stab|checksum>"""
    data_payload = ",".join(str(v) for v in motor_values) + f",{stab_mode}"
    data_to_checksum = PACKET_TYPE_MOTOR + b'|' + data_payload.encode('utf-8')
    checksum = calculate_checksum(data_to_checksum)
    packet = (
        START_DELIMITER + PACKET_TYPE_MOTOR + b'|' +
        data_payload.encode('utf-8') + b'|' +
        hex(checksum)[2:].encode('utf-8') + END_DELIMITER
    )
    return packet


# =======================
# CONNECTION STATE
# =======================
sock = None
connected = False
shutdown_event = threading.Event()
socket_lock = threading.Lock()


def connect_to_raspberry_pi():
    """Blocks until a TCP connection to the Pi is established (or shutdown is requested)."""
    global sock, connected

    with socket_lock:
        if connected:
            return True
        if sock:
            sock.close()
        sock = None
        connected = False

    while not shutdown_event.is_set():
        try:
            print(f"Connecting to Raspberry Pi at {RASPBERRY_PI_IP}:{PORT}...")
            new_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            new_sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            new_sock.settimeout(1.0)
            new_sock.connect((RASPBERRY_PI_IP, PORT))

            with socket_lock:
                sock = new_sock
                connected = True
            print("Connected to Raspberry Pi.")
            return True
        except socket.error as e:
            print(f"Connection failed: {e}. Retrying in {RECONNECT_DELAY}s...")
            time.sleep(RECONNECT_DELAY)

    return False


def send_motor_data(packet):
    global sock, connected

    if not connected:
        print("Not connected. Attempting to reconnect...")
        if not connect_to_raspberry_pi():
            print("Reconnect failed, dropping packet.")
            return

    with socket_lock:
        if not connected or not sock:
            return
        try:
            sock.sendall(packet + b'\n')
        except socket.error as e:
            print(f"Send failed: {e}. Marking connection as lost.")
            connected = False
            sock.close()
            sock = None


# =======================
# JOYSTICK HELPERS
# =======================
def init_joystick():
    pygame.init()
    pygame.joystick.init()
    if pygame.joystick.get_count() == 0:
        print("No joystick detected!")
        sys.exit()
    joy = pygame.joystick.Joystick(0)
    joy.init()
    print(f"Joystick detected: {joy.get_name()}")
    return joy


def apply_deadzone(value, deadzone):
    return 0.0 if abs(value) < deadzone else value


def clamp(value, min_val, max_val):
    return max(min_val, min(value, max_val))


# =======================
# CONTROL LOGIC
# =======================
def compute_drive_motors(joy):
    """Reads the left/right sticks and returns the 6 thruster values."""
    y_axis = -apply_deadzone(joy.get_axis(AXIS_LEFT_Y), DEADZONE)
    x_axis = apply_deadzone(joy.get_axis(AXIS_LEFT_X), DEADZONE)
    z_axis = -apply_deadzone(joy.get_axis(AXIS_RIGHT_Y), DEADZONE)

    group_a = (y_axis + x_axis) * MAX_SPEED
    group_b = (y_axis - x_axis) * MAX_SPEED

    m1 = int(group_a)          # Front Left
    m2 = int(-group_b)         # Front Right
    m3 = int(-group_a)         # Rear Left
    m4 = int(-group_b)         # Rear Right
    m5 = int(z_axis * MAX_SPEED)  # Vertical Left
    m6 = int(z_axis * MAX_SPEED)  # Vertical Right

    return [clamp(m, -MAX_SPEED, MAX_SPEED) for m in (m1, m2, m3, m4, m5, m6)]


class ArmState:
    """Tracks grip/rotation direction toggles for the arm."""
    def __init__(self):
        self.grip_mode = 1
        self.rot_mode = 1
        self.r1_held = False
        self.l1_held = False

    def update_toggles(self, joy):
        r1_now = joy.get_button(BUTTON_R1)
        if r1_now and not self.r1_held:
            self.grip_mode *= -1
        self.r1_held = r1_now

        l1_now = joy.get_button(BUTTON_L1)
        if l1_now and not self.l1_held:
            self.rot_mode *= -1
        self.l1_held = l1_now

    def compute_arm_motors(self, joy):
        r2_axis = joy.get_axis(AXIS_R2_TRIGGER)
        l2_axis = joy.get_axis(AXIS_L2_TRIGGER)

        grip_val = 0
        if abs(r2_axis) > TRIGGER_DEADZONE:
            grip_val = int(((r2_axis + 1) / 2) * MAX_SPEED) * self.grip_mode

        rot_val = 0
        if abs(l2_axis) > TRIGGER_DEADZONE:
            rot_val = int(((l2_axis + 1) / 2) * MAX_SPEED) * self.rot_mode

        return [
            clamp(grip_val, -MAX_SPEED, MAX_SPEED),
            clamp(rot_val, -MAX_SPEED, MAX_SPEED),
        ]


# =======================
# MAIN LOOP
# =======================
def main():
    joy = init_joystick()
    connect_to_raspberry_pi()

    arm = ArmState()
    stab_mode = 0  # 0 = OFF, 1 = ON
    select_held = False

    print("ROV + ARM CONTROL READY")

    try:
        while not shutdown_event.is_set():
            for event in pygame.event.get():
                if event.type == pygame.JOYBUTTONDOWN and event.button == BUTTON_SELECT and not select_held:
                    stab_mode = 1 - stab_mode
                    print(f"\nStabilization Mode: {'ON' if stab_mode else 'OFF'}")
                    select_held = True
                elif event.type == pygame.JOYBUTTONUP and event.button == BUTTON_SELECT:
                    select_held = False

            drive_motors = compute_drive_motors(joy)
            arm.update_toggles(joy)
            arm_motors = arm.compute_arm_motors(joy)

            motors = drive_motors + arm_motors  # 8 values total

            packet = create_motor_packet(motors, stab_mode)
            send_motor_data(packet)

            sys.stdout.write(f"\rSending: {packet.decode('utf-8').strip()} | Stab: {'ON' if stab_mode else 'OFF'}")
            sys.stdout.flush()

            time.sleep(LOOP_DELAY)

    except KeyboardInterrupt:
        print("\nEmergency stop (Ctrl+C) detected. Stopping motors...")
    finally:
        shutdown_event.set()
        stop_packet = create_motor_packet([0] * 8, 0)
        print(f"Sending final stop command: {stop_packet.decode('utf-8').strip()}")
        send_motor_data(stop_packet)
        if sock:
            with socket_lock:
                sock.close()
        pygame.quit()
        print("System shut down.")


if __name__ == "__main__":
    main()