
import cv2
import mediapipe as mp
import time
import pyautogui as p

# ------------------ Setup ------------------
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

# Finger states: 1=up, 0=down
fingers = {i: 0 for i in range(1, 6)}

# PyAutoGUI control
last_action = None
last_time = 0
cooldown = 0.5  # seconds
letters = "abcdefghijklmnopqrstuvwxyz"

# Special keys mapping (repeatable)
special_keys = {
    27: 'tab',
    28: 'space',
    30: 'enter',
    31: 'backspace',
    32: 'esc'
}

# Gesture smoothing
N = 3  # consecutive frames for stability
total_buffer = []
thumb_buffer = []

# ------------------ Helper functions ------------------
def press_special(total):
    key = special_keys.get(total)
    if key:
        p.press(key)

# ------------------ Main Loop ------------------
with mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
) as hands:

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        total = 0  # reset each frame

        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                lm = hand_landmarks.landmark

                # ---- Palm center reference for thumb ----
                palm_x = (lm[0].x + lm[9].x) / 2
                palm_y = (lm[0].y + lm[9].y) / 2

                # ---- Thumb (less sensitive) ----
                thumb_tip_x = lm[4].x
                thumb_tip_y = lm[4].y
                thumb_mcp_y = lm[2].y

                # increased threshold 0.08 → less sensitive
                if  lm[2].x - thumb_tip_x > 0.021 and thumb_tip_y < thumb_mcp_y:
                    fingers[1] = 1
                else:
                    fingers[1] = 0

                # Thumb smoothing
                thumb_buffer.append(fingers[1])
                if len(thumb_buffer) > N:
                    thumb_buffer.pop(0)
                fingers[1] = 1 if thumb_buffer.count(1) >= 2 else 0

                # ---- Other fingers ----
                tips = [8, 12, 16, 20]
                pips = [6, 10, 14, 18]
                for i, (tip, pip) in enumerate(zip(tips, pips)):
                    fingers[i + 2] = 1 if lm[tip].y < lm[pip].y else 0

                # ---- Calculate binary total ----
                for i in range(1, 6):
                    if fingers[i] == 1:
                        total += 2 ** (i - 1)

                # ---- Display on screen ----
                cv2.putText(frame, f"Total: {total}", (20, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
                binary_str = ''.join(str(fingers[i]) for i in range(5, 0, -1))
                cv2.putText(frame, f"Binary: {binary_str}", (20, 100),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 200, 255), 2)
                key = ""
                if total < 26 and total >0:
                    key = letters[total-1]
                if total > 25:
                    key = special_keys.get(total)
                cv2.putText(
                    frame,
                    key,
                    (300, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.2,
                    (0, 255, 0),
                    3
                )

        # ------------------ Gesture smoothing ------------------
        total_buffer.append(total)
        if len(total_buffer) > N:
            total_buffer.pop(0)

        # Only trigger if gesture is stable for N frames
        if total == 0:
            last_action = None

# Only trigger if gesture is stable for N frames
        if total_buffer.count(total) == N and total != 0:
            current_time = time.time()

            # Letters typed once per gesture
            if total <= 26 and (current_time - last_time) > cooldown:
                # Only type if it's a new gesture or after hand closed
                if total != last_action:
                    p.write(letters[total - 1])
                    last_action = total
                    last_time = current_time

            # Special keys can repeat while holding gesture
            elif total >= 27 and (current_time - last_time) > cooldown:
                press_special(total)
                last_time = current_time

        # ------------------ Display ------------------
        cv2.imshow("Finger Counter", frame)
        if cv2.waitKey(1) & 0xFF == 27:  # Esc to quit
            break

cap.release()
cv2.destroyAllWindows()
