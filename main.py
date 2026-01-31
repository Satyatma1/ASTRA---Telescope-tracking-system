import cv2
import serial, time

# ----------- SETTINGS -----------
PORT = 'COM7'       # your ESP32 COM port
BAUD = 115200
CAM_INDEX = 1
FRAME_W, FRAME_H = 640, 480

# Stronger low-speed torque:
JOG_STEPS = 30        # was 10 -> bigger nudge per press
STEP_PULSE_US = 2000  # was 900 -> slower pulse = more torque

# For finder-scope inversion (flip if motions feel reversed)
INVERT_AZ  = True
INVERT_ALT = True

# IMPORTANT (hardware):
# Use FULL-STEP mode for max holding torque:
#   Leave MS1, MS2, MS3 UNCONNECTED on A4988/DRV8825.

# --------------------------------

def open_serial(port, baud):
    ser = serial.Serial(port, baud, timeout=0.1)
    time.sleep(2.0)
    ser.write(f"SPEED {STEP_PULSE_US}\n".encode())  # tell ESP32 to use slower pulse
    time.sleep(0.05)
    ser.write(b"EN 0\n")  # enable drivers
    return ser

def main():
    global JOG_STEPS, INVERT_AZ, INVERT_ALT

    ser = open_serial(PORT, BAUD)

    cap = cv2.VideoCapture(CAM_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)
    if not cap.isOpened():
        try: ser.write(b"EN 1\n"); ser.close()
        except: pass
        raise RuntimeError("Camera not detected. Try CAM_INDEX=1 or start Iriun.")

    VIS_MIRROR_X = False
    VIS_FLIP_Y   = False

    print("Manual control: WASD move | Z/X invert | H/K jog size | M/N flip view | Q quit")
    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        if VIS_MIRROR_X:
            frame = cv2.flip(frame, 1)
        if VIS_FLIP_Y:
            frame = cv2.flip(frame, 0)

        # Draw crosshair
        cx0, cy0 = FRAME_W // 2, FRAME_H // 2
        cv2.drawMarker(frame, (cx0, cy0), (0,255,0), cv2.MARKER_CROSS, 20, 2)

        status = f"JOG={JOG_STEPS}  INV(AZ={INVERT_AZ},ALT={INVERT_ALT})  PULSE_US={STEP_PULSE_US}"
        cv2.putText(frame, status, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255,255,255), 2)
        cv2.imshow("Manual Telescope Control", frame)

        k = cv2.waitKey(1) & 0xFF
        if k == ord('q'):
            break

        # ---- movement ----
        if k == ord('a'):  # AZ left
            steps = -JOG_STEPS if not INVERT_AZ else JOG_STEPS
            ser.write(f"AZ {steps}\n".encode())
        elif k == ord('d'):  # AZ right
            steps = JOG_STEPS if not INVERT_AZ else -JOG_STEPS
            ser.write(f"AZ {steps}\n".encode())
        elif k == ord('w'):  # ALT up
            steps = -JOG_STEPS if not INVERT_ALT else JOG_STEPS
            ser.write(f"ALT {steps}\n".encode())
        elif k == ord('s'):  # ALT down
            steps = JOG_STEPS if not INVERT_ALT else -JOG_STEPS
            ser.write(f"ALT {steps}\n".encode())

        # ---- toggles ----
        elif k == ord('z'):
            INVERT_AZ = not INVERT_AZ
            print("Invert AZ:", INVERT_AZ)
        elif k == ord('x'):
            INVERT_ALT = not INVERT_ALT
            print("Invert ALT:", INVERT_ALT)
        elif k == ord('h'):
            JOG_STEPS = max(1, JOG_STEPS // 2)
            print("JOG:", JOG_STEPS)
        elif k == ord('k'):
            JOG_STEPS = min(200, JOG_STEPS * 2)
            print("JOG:", JOG_STEPS)
        elif k == ord('m'):
            VIS_MIRROR_X = not VIS_MIRROR_X
        elif k == ord('n'):
            VIS_FLIP_Y = not VIS_FLIP_Y

    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    ser.write(b"EN 1\n")  # disable drivers
    ser.close()

if __name__ == "__main__":
    main()
