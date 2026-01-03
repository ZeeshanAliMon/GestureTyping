import cv2
import mediapipe as mp

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
fingers = {1:0,
    2:0,
           3:0,
           4:0,
           5:0,
           }
with mp_hands.Hands(
    max_num_hands=1,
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

        finger_count = 0

        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:

                mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

                lm = hand_landmarks.landmark
                h, w, _ = frame.shape

                # ---- THUMB ----
                if lm[4].x < lm[2].x:
                    fingers[1] = 1
                else:
                    fingers[1] = 0 
                # ---- OTHER 4 FINGERS ----
                tips = [8, 12, 16, 20]
                pips = [6, 10, 14, 18]

                for i, [tip, pip] in enumerate(zip(tips, pips)):
                    if lm[tip].y < lm[pip].y:
                        fingers[i+2] = 1
                    else:
                        
                        fingers[i+2] = 0
                    
                total = 0 
                for i in range (1,6):
                    if fingers[i] == 1:
                        total = total + 2**(i-1)
                    
                        

                # Show count
                cv2.putText(
                    frame,
                    f"total: {total}",
                    (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.2,
                    (0, 255, 0),
                    3
                )
                

        cv2.imshow("Finger Counter", frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

cap.release()
cv2.destroyAllWindows()
