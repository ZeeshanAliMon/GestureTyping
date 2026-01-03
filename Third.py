import cv2, time, pyautogui
import mediapipe as mp

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
cap = cv2.VideoCapture(0)

last_run = 0

def open_palm(lm):
    tips = [8,12,16,20]
    return all(lm[t].y < lm[t-2].y for t in tips)

def peace_sign(lm):
    return (lm[8].y < lm[6].y and lm[12].y < lm[10].y and
            lm[16].y > lm[14].y and lm[20].y > lm[18].y)

while True:
    ret, frame = cap.read()
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    res = hands.process(rgb)

    if res.multi_hand_landmarks:
        lm = res.multi_hand_landmarks[0].landmark

        if (open_palm(lm) or peace_sign(lm)) and time.time() - last_run > 3:
            last_run = time.time()

            # YOUR PYAUTOGUI TASK
            pyautogui.hotkey('win', 's')
            pyautogui.write('whatsapp')
            pyautogui.press('enter')
            time.sleep(2)
            pyautogui.hotkey('ctrl', 'f')
            
            pyautogui.write('zeeshan')
            time.sleep(1)
            
            pyautogui.hotkey('ctrl', '1')
            pyautogui.press("enter")
            pyautogui.write('.')
            pyautogui.press('enter')

    cv2.imshow("cam", frame)
    if cv2.waitKey(1) == 27:
        break