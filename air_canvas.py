import cv2
import mediapipe as mp
import numpy as np
import pyautogui
import os
import urllib.request
import time
import sys
import math

def download_model():
    model_path = 'hand_landmarker.task'
    if not os.path.exists(model_path):
        print("Downloading hand_landmarker model...")
        url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
        try:
            urllib.request.urlretrieve(url, model_path)
            print("Download complete.")
        except Exception as e:
            print(f"Failed to download the model: {e}")
            sys.exit(1)
    return model_path

def main():
    model_path = download_model()

    print("Launching Microsoft Whiteboard...")
    # 'ms-whiteboard-cmd:' is the URI scheme to launch Microsoft Whiteboard on Windows
    os.system('start ms-whiteboard-cmd:')
    
    # Give Whiteboard some time to launch and become the active window
    time.sleep(3)

    # Initialize Mediapipe Tasks API for Hand Landmarker
    BaseOptions = mp.tasks.BaseOptions
    HandLandmarker = mp.tasks.vision.HandLandmarker
    HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
    VisionRunningMode = mp.tasks.vision.RunningMode

    options = HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=model_path),
        running_mode=VisionRunningMode.VIDEO,
        num_hands=1,
        min_hand_detection_confidence=0.7,
        min_hand_presence_confidence=0.7,
        min_tracking_confidence=0.7
    )

    landmarker = HandLandmarker.create_from_options(options)

    # Screen setup
    screen_w, screen_h = pyautogui.size()
    cam_w, cam_h = 640, 480
    
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, cam_w)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, cam_h)

    # PyAutoGUI settings
    pyautogui.FAILSAFE = False # Prevent stopping if mouse goes to corner
    pyautogui.PAUSE = 0 # Remove delay for real-time tracking

    is_drawing = False
    last_wipe_time = 0

    # Smoothing configuration
    smoothening = 3
    prev_x, prev_y = 0, 0
    curr_x, curr_y = 0, 0
    
    # Frame margin: smaller margin means a larger tracking area, making the mouse more precise and less hyper-sensitive
    frame_margin = 50

    print("Starting Air Canvas... Press ESC in the camera window to exit.")

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            print("Failed to read from camera. Exiting...")
            break
        
        # Flip the frame horizontally for a selfie-view display
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Convert to Mediapipe Image format
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        timestamp = int(time.time() * 1000)
        
        # Detect landmarks
        result = landmarker.detect_for_video(mp_image, timestamp)
        
        # Draw a rectangle to show the active area
        cv2.rectangle(frame, (frame_margin, frame_margin), (cam_w - frame_margin, cam_h - frame_margin), (255, 0, 255), 2)
        
        if result.hand_landmarks:
            landmarks = result.hand_landmarks[0]
            
            # Helper function to convert normalized coordinates to pixel coordinates
            def get_coords(landmark):
                return int(landmark.x * cam_w), int(landmark.y * cam_h)
                
            index_tip = landmarks[8]
            middle_tip = landmarks[12]
            ring_tip = landmarks[16]
            pinky_tip = landmarks[20]
            
            index_pip = landmarks[6]
            middle_pip = landmarks[10]
            ring_pip = landmarks[14]
            pinky_pip = landmarks[18]
            
            # Determine if fingers are up (by checking if the tip is higher than the pip joint)
            # Higher on the screen means a smaller Y coordinate
            index_up = index_tip.y < index_pip.y
            middle_up = middle_tip.y < middle_pip.y
            ring_up = ring_tip.y < ring_pip.y
            pinky_up = pinky_tip.y < pinky_pip.y
            
            x1, y1 = get_coords(index_tip)
            x2, y2 = get_coords(middle_tip)
            
            # Convert camera coordinates to screen coordinates
            screen_x = np.interp(x1, (frame_margin, cam_w - frame_margin), (0, screen_w))
            screen_y = np.interp(y1, (frame_margin, cam_h - frame_margin), (0, screen_h))
            
            # Smooth the movement to avoid jittering
            curr_x = prev_x + (screen_x - prev_x) / smoothening
            curr_y = prev_y + (screen_y - prev_y) / smoothening
            
            if index_up and middle_up and ring_up and pinky_up:
                # 4 FINGERS UP: WIPE BOARD
                if time.time() - last_wipe_time > 2.0:
                    print("Four fingers detected! Wiping board...")
                    # Press Ctrl+A to select all, then Delete to clear Whiteboard
                    pyautogui.hotkey('ctrl', 'a')
                    time.sleep(0.1)
                    pyautogui.press('delete')
                    last_wipe_time = time.time()
                
                # Release mouse if drawing
                if is_drawing:
                    pyautogui.mouseUp(button='left')
                    is_drawing = False
                    
            elif index_up and middle_up and not ring_up and not pinky_up:
                # INDEX + MIDDLE: Hover OR Select
                pyautogui.moveTo(curr_x, curr_y)
                
                def get_dist_lm(lm1, lm2):
                    return math.hypot(lm1.x - lm2.x, lm1.y - lm2.y)
                
                palm_size = get_dist_lm(landmarks[5], landmarks[17])
                fingers_dist = get_dist_lm(index_tip, middle_tip)
                
                # If index and middle are close together, act as Select (Mouse Down)
                if fingers_dist < (palm_size * 0.5):
                    cv2.circle(frame, (x1, y1), 15, (255, 255, 0), cv2.FILLED)
                    cv2.putText(frame, "Selecting", (x1+20, y1), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                    
                    if not is_drawing:
                        pyautogui.mouseDown(button='left')
                        is_drawing = True
                else:
                    # If they are apart (V-shape), act as Hover (Mouse Up)
                    cv2.circle(frame, (x1, y1), 15, (0, 255, 0), cv2.FILLED)
                    cv2.circle(frame, (x2, y2), 15, (0, 255, 0), cv2.FILLED)
                    cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
                    cv2.putText(frame, "Hovering", (x1+20, y1), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    
                    if is_drawing:
                        pyautogui.mouseUp(button='left')
                        is_drawing = False
                    
            elif index_up and not middle_up and not ring_up and not pinky_up:
                # INDEX ONLY: Draw Mode (Mouse Down)
                pyautogui.moveTo(curr_x, curr_y)
                
                cv2.circle(frame, (x1, y1), 15, (255, 0, 255), cv2.FILLED) # Magenta for drawing
                cv2.putText(frame, "Drawing", (x1+20, y1), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 255), 2)
                
                if not is_drawing:
                    pyautogui.mouseDown(button='left')
                    is_drawing = True
                        
            else:
                # Any other case: ensure we stop drawing
                if is_drawing:
                    pyautogui.mouseUp(button='left')
                    is_drawing = False
                    
            prev_x, prev_y = curr_x, curr_y

        cv2.imshow("Air Canvas Camera View", frame)
        
        # Break loop if 'ESC' is pressed
        if cv2.waitKey(1) & 0xFF == 27: 
            break

    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    if is_drawing:
        pyautogui.mouseUp(button='left')

if __name__ == "__main__":
    main()
