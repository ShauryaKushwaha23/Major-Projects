import cv2
import mediapipe as mp
import pyautogui
import math
import time

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

screen_width, screen_height = pyautogui.size()

prev_x, prev_y = 0, 0
click_time = 0
dragging = False
paused = False
CLICK_DELAY = 0.4

prev_time = 0


# -----------------------------
# GESTURE RECOGNITION
# -----------------------------
def recognize_gesture(lm):
    def up(tip, pip):
        return tip.y < pip.y

    index_up = up(lm[8], lm[6])
    middle_up = up(lm[12], lm[10])
    ring_up = up(lm[16], lm[14])
    pinky_up = up(lm[20], lm[18])

    thumb_up = lm[4].y < lm[2].y
    thumb_down = lm[4].y > lm[2].y

    if not index_up and not middle_up and not ring_up and not pinky_up:
        if thumb_up:
            return "👍 Thumb Up"
        elif thumb_down:
            return "👎 Thumb Down"
        return "✊ Fist"

    if index_up and middle_up and ring_up and pinky_up:
        return "🖐 Open Palm"

    if index_up and not middle_up and not ring_up and not pinky_up:
        return "☝️ Pointing"

    if index_up and middle_up and not ring_up and not pinky_up:
        return "✌️ Peace"

    return "🤷 Unknown"


def dist(a, b):
    return math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2)


# -----------------------------
# WINDOW (FIXED: NORMAL POPUP)
# -----------------------------
cv2.namedWindow("HUD Air Mouse PRO MAX", cv2.WINDOW_NORMAL)
cv2.resizeWindow("HUD Air Mouse PRO MAX", 1000, 700)

cap = cv2.VideoCapture(0)

print("🚀 HUD Air Mouse Running (Normal Window Mode)")
print("ESC / Q / X to exit")

# -----------------------------
# MAIN LOOP
# -----------------------------
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    # FPS
    curr_time = time.time()
    fps = 1 / (curr_time - prev_time) if prev_time != 0 else 0
    prev_time = curr_time

    key = cv2.waitKey(1) & 0xFF
    if key in [27, ord('q'), ord('x')]:
        break

    gesture_text = "No Hand"
    status = "ACTIVE"

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:

            mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            lm = hand_landmarks.landmark

            gesture = recognize_gesture(lm)
            gesture_text = gesture

            # -------------------------
            # PAUSE MODE
            # -------------------------
            if gesture == "✊ Fist":
                paused = True
                status = "PAUSED ✊"
            else:
                paused = False
                status = "ACTIVE"

            if paused:
                continue

            # -------------------------
            # CURSOR CONTROL
            # -------------------------
            index = lm[8]
            thumb = lm[4]

            x = int(index.x * screen_width)
            y = int(index.y * screen_height)

            smooth_x = prev_x + (x - prev_x) * 0.3
            smooth_y = prev_y + (y - prev_y) * 0.3

            pyautogui.moveTo(smooth_x, smooth_y)

            prev_x, prev_y = smooth_x, smooth_y

            # -------------------------
            # CLICK / DRAG
            # -------------------------
            tx = int(thumb.x * screen_width)
            ty = int(thumb.y * screen_height)

            pinch = dist((x, y), (tx, ty))

            if pinch < 35 and not dragging and time.time() - click_time > CLICK_DELAY:
                pyautogui.click()
                click_time = time.time()

            if pinch < 35 and not dragging:
                pyautogui.mouseDown()
                dragging = True

            elif pinch > 50 and dragging:
                pyautogui.mouseUp()
                dragging = False

            # -------------------------
            # SCROLL
            # -------------------------
            middle = lm[12]
            mx = int(middle.x * screen_width)
            my = int(middle.y * screen_height)

            if abs(mx - x) < 30:
                if my < y:
                    pyautogui.scroll(5)
                else:
                    pyautogui.scroll(-5)

    # -------------------------
    # HUD OVERLAY
    # -------------------------
    cv2.rectangle(frame, (10, 10), (450, 160), (0, 0, 0), -1)

    cv2.putText(frame, f"Gesture: {gesture_text}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    cv2.putText(frame, f"Status: {status}", (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    cv2.putText(frame, f"FPS: {int(fps)}", (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    cv2.putText(frame, "ESC / Q / X to exit", (20, 150),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    cv2.imshow("HUD Air Mouse PRO MAX", frame)

# -----------------------------
# CLEANUP
# -----------------------------
cap.release()
cv2.destroyAllWindows()