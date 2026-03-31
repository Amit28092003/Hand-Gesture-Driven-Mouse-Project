import cv2 
import numpy as np 
import HandTrackingModule as htm 
import time 
import autopy 
import pyautogui 
 
######### 
wCam, hCam = 640, 480 
frameR = 100 
smoothening = 3 
###### 
pTime = 0 
plocX, plocY = 0, 0 
clocX, clocY = 0, 0 
 
cap = cv2.VideoCapture(0) 
cap.set(3, wCam) 
cap.set(4, hCam) 
detector = htm.handDetector(maxHands=1) 
wScr, hScr = autopy.screen.size() 
 
dragging = False  # For Drag & Drop 
 
while True: 
    # Hand landmarks 
    success, img = cap.read() 
    img = detector.findHands(img) 
    lmList, bbox = detector.findPosition(img) 
 
    if len(lmList) != 0: 
        x1, y1 = lmList[8][1:]  # Index Finger Tip 
        x2, y2 = lmList[12][1:]  # Middle Finger Tip 
        x3, y3 = lmList[16][1:]  # Ring Finger Tip 
        x4, y4 = lmList[4][1:]  # Thumb Tip 
 
        # Check which fingers are up 
        fingers = detector.fingersUp() 
        cv2.rectangle(img, (frameR, frameR), (wCam - frameR, hCam - frameR), (255, 0, 255), 2) 
 
        # **1⃣ Cursor Movement (Index Finger Only)** 
        if fingers[1] == 1 and fingers[2] == 0: 
            x3 = np.interp(x1, (frameR, wCam - frameR), (0, wScr)) 
            y3 = np.interp(y1, (frameR, hCam - frameR), (0, hScr)) 
 
            # Smoothing 
            clocX = plocX + (x3 - plocX) / smoothening 
            clocY = plocY + (y3 - plocY) / smoothening 
 
            # Move Mouse 
            autopy.mouse.move(wScr - clocX, clocY) 
            cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED) 
            plocX, plocY = clocX, clocY 
 
        # **2⃣ Left Click (Index + Middle Finger Touch)** 
        if fingers[1] == 1 and fingers[2] == 1: 
            length, img, lineInfo = detector.findDistance(8, 12, img) 
            if length < 25: 
                cv2.circle(img, (lineInfo[4], lineInfo[5]), 15, (0, 255, 0), cv2.FILLED) 
                autopy.mouse.click() 
 
        # **3⃣ Right Click (Ring Finger + Thumb Touch)** 
        if fingers[3] == 1 and fingers[0] == 1: 
            length, img, lineInfo = detector.findDistance(4, 16, img) 
            if length < 25: 
                cv2.circle(img, (lineInfo[4], lineInfo[5]), 15, (0, 0, 255), cv2.FILLED) 
                autopy.mouse.click(autopy.mouse.Button.RIGHT) 
 
        # **4⃣ Scroll Up & Down (Index + Middle Finger Move)** 
        # Scroll Up & Down (Index + Middle Finger Move) 
        # Scroll Up & Down (Index + Middle Finger Move) 
        if fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 0: 
            if y1 < y2:  # Move Up 
                pyautogui.scroll(5)  # Scroll Up 
            elif y1 > y2:  # Move Down 
                pyautogui.scroll(-5)  # Scroll Down 
 
        # **5⃣ Drag & Drop (Thumb + Index Pinch)** 
        if fingers[0] == 1 and fingers[1] == 1 and fingers[2] == 0: 
            length, img, lineInfo = detector.findDistance(4, 8, img) 
            if length < 25: 
                if not dragging: 
                    autopy.mouse.toggle(autopy.mouse.Button.LEFT, down=True) 
                    dragging = True 
            else: 
                if dragging: 
                    autopy.mouse.toggle(autopy.mouse.Button.LEFT, down=False) 
                    dragging = False 
 
    # **Frame Rate Display** 
    cTime = time.time() 
    fps = 1 / (cTime - pTime) 
    pTime = cTime 
    cv2.putText(img, str(int(fps)), (20, 50), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3) 
 
    # **Display Output** 
    cv2.imshow("Image", img) 
    if cv2.waitKey(1) & 0xFF == ord('q'): 
        break 