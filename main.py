import cv2
import mediapipe as mp
import numpy as np
import time

# ==========================================
# SYSTEM INITIALIZATION
# ==========================================
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.8, min_tracking_confidence=0.5)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0) # Change to 1 if needed
cap.set(3, 1280) 
cap.set(4, 720)  

imgCanvas = np.zeros((720, 1280, 3), np.uint8)

# Variables
xp, yp = 0, 0 
brushThickness = 15
CYAN = (255, 255, 0)
PINK = (200, 0, 255)
GREEN = (0, 255, 100)
BLACK = (0, 0, 0)

drawColor = CYAN 
saveTime = time.time() - 2 
take_screenshot = False 
ui_message = ""
message_time = 0

print("High-Performance Canvas Loaded! Press 'q' to quit.")

while True:
    success, img = cap.read()
    if not success: break
        
    img = cv2.flip(img, 1)
    
    # ==========================================
    # 1. OPTIMIZED UI DOCK (Fast Rendering)
    # ==========================================
    # We use a simple solid rectangle instead of complex transparency to boost FPS
    cv2.rectangle(img, (20, 20), (1260, 120), (30, 30, 35), cv2.FILLED)
    cv2.rectangle(img, (20, 20), (1260, 120), (150, 150, 150), 2) # Border

    # 1. Colors
    cv2.circle(img, (150, 70), 30, CYAN, cv2.FILLED)
    if drawColor == CYAN: cv2.circle(img, (150, 70), 40, (255, 255, 255), 3) 
    
    cv2.circle(img, (270, 70), 30, PINK, cv2.FILLED)
    if drawColor == PINK: cv2.circle(img, (270, 70), 40, (255, 255, 255), 3)
    
    cv2.circle(img, (390, 70), 30, GREEN, cv2.FILLED)
    if drawColor == GREEN: cv2.circle(img, (390, 70), 40, (255, 255, 255), 3)

    cv2.line(img, (470, 35), (470, 105), (100, 100, 100), 2) 
    
    # 2. Size Controls
    cv2.circle(img, (550, 70), 30, (80, 80, 80), cv2.FILLED)
    cv2.putText(img, "-", (540, 80), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
    
    cv2.circle(img, (670, 70), 30, (80, 80, 80), cv2.FILLED)
    cv2.putText(img, "+", (657, 80), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
    
    cv2.line(img, (750, 35), (750, 105), (100, 100, 100), 2) 
    
    # 3. Eraser
    cv2.circle(img, (850, 70), 30, BLACK, cv2.FILLED)
    cv2.circle(img, (850, 70), 30, (200, 200, 200), 2) 
    cv2.putText(img, "ERASE", (900, 78), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    if drawColor == BLACK: cv2.rectangle(img, (810, 35), (1000, 105), (255, 255, 255), 2) 

    # 4. Preview
    cv2.putText(img, "BRUSH:", (1060, 78), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
    preview_color = (255, 255, 255) if drawColor == BLACK else drawColor
    cv2.circle(img, (1180, 70), min(brushThickness, 35), preview_color, cv2.FILLED if drawColor != BLACK else 2)

    # ==========================================
    # 2. RELAXED AI HAND TRACKING
    # ==========================================
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    lmList = []

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            for id, lm in enumerate(hand_landmarks.landmark):
                h, w, c = img.shape
                lmList.append([id, int(lm.x * w), int(lm.y * h)])

    if len(lmList) != 0:
        x1, y1 = lmList[8][1:]  
        
        # Determine which fingers are up
        fingers = []
        fingers.append(1 if lmList[4][1] < lmList[3][1] else 0) # Thumb
        for id in range(8, 21, 4):
            fingers.append(1 if lmList[id][2] < lmList[id - 2][2] else 0) # 4 Fingers

        # Make variables easier to read
        thumb_up = fingers[0] == 1
        index_up = fingers[1] == 1
        middle_up = fingers[2] == 1
        all_five_up = sum(fingers) == 5

        # --- A. CLEAR CANVAS (Highest Priority) ---
        if all_five_up:
            imgCanvas = np.zeros((720, 1280, 3), np.uint8) 
            ui_message = "CANVAS CLEARED"
            message_time = time.time()
            
        # --- B. SAVE MASTERPIECE ---
        elif thumb_up and not index_up and not middle_up:
            if time.time() - saveTime > 2: 
                take_screenshot = True
                saveTime = time.time()
                ui_message = "MASTERPIECE SAVED"
                message_time = time.time()

        # --- C. HOVER & MENU SELECTION ---
        # FORGIVING LOGIC: We only care that Index and Middle are up. We ignore the rest.
        elif index_up and middle_up:
            xp, yp = 0, 0 
            if 20 < y1 < 150: # Expanded height hitbox
                if 80 < x1 < 220:   drawColor = CYAN 
                elif 220 < x1 < 340: drawColor = PINK   
                elif 340 < x1 < 450: drawColor = GREEN   
                elif 500 < x1 < 600: 
                    brushThickness = max(2, brushThickness - 1) 
                    time.sleep(0.05) # Adds a tiny delay so it doesn't shrink instantly
                elif 620 < x1 < 730: 
                    brushThickness = min(150, brushThickness + 1) 
                    time.sleep(0.05) # Adds a tiny delay so it doesn't grow instantly
                elif 780 < x1 < 980: drawColor = BLACK     
            
            cursor_color = (255, 255, 255) if drawColor == BLACK else drawColor
            cv2.circle(img, (x1, y1), brushThickness, cursor_color, 2 if drawColor == BLACK else cv2.FILLED)
        
        # --- D. DRAWING MODE ---
        # FORGIVING LOGIC: We only care that Index is up and Middle is down. 
        elif index_up and not middle_up:
            cursor_color = (255, 255, 255) if drawColor == BLACK else drawColor
            cv2.circle(img, (x1, y1), brushThickness, cursor_color, 2 if drawColor == BLACK else cv2.FILLED)
            
            if xp == 0 and yp == 0: xp, yp = x1, y1
            cv2.line(imgCanvas, (xp, yp), (x1, y1), drawColor, brushThickness)
            xp, yp = x1, y1 
        
        else:
            xp, yp = 0, 0
    
    # ==========================================
    # 3. CANVAS BLENDING
    # ==========================================
    imgGray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
    _, imgInv = cv2.threshold(imgGray, 10, 255, cv2.THRESH_BINARY_INV)
    imgInv = cv2.cvtColor(imgInv, cv2.COLOR_GRAY2BGR)
    img = cv2.bitwise_and(img, imgInv)
    img = cv2.bitwise_or(img, imgCanvas)

    # ==========================================
    # 4. EXECUTE SCREENSHOT 
    # ==========================================
    if take_screenshot:
        filename = f"Canvas_{int(time.time())}.png"
        cv2.imwrite(filename, img) 
        print(f"Success! {filename} saved cleanly.")
        take_screenshot = False

    # ==========================================
    # 5. RENDER UI MESSAGES
    # ==========================================
    if time.time() - message_time < 1.0:
        if ui_message == "MASTERPIECE SAVED":
            cv2.rectangle(img, (0,0), (1280, 720), (255, 255, 255), 15)
            
        text_size = cv2.getTextSize(ui_message, cv2.FONT_HERSHEY_SIMPLEX, 1.5, 4)[0]
        tx, ty = (1280 - text_size[0]) // 2, 400
        cv2.rectangle(img, (tx - 20, ty - 50), (tx + text_size[0] + 20, ty + 20), (0, 0, 0), cv2.FILLED)
        cv2.putText(img, ui_message, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, 1.5, CYAN, 4)

    cv2.imshow("Virtual Canvas Pro - Fast", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()