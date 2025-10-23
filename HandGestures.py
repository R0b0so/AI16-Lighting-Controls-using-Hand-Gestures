import cv2
import numpy as np
from math import hypot
import mediapipe as mp
from pycaw import AudioUtillities, IAudioEndpointVolume
import screen_brightness_control as sbc
from comtypes import CLSCTX_ALL

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.7,min_tracking_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

try:
    devices = AudioUtillities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_,CLSCTX_ALL,None)
    volume = interface.QueryInterface(IAudioEndpointVolume)
    volume_range = volume.GetVolumeRange
except Exception as e:
    print("error in pycaw", e)
    exit()


capture = cv2.VideoCapture(0)
if not capture.isOpened():
    print("Webcam could not be opened")
    exit()

while True:
    success,img=capture.read()
    if not success:
        print("failed to capture")
    image = cv2.flip(img,1)
    image_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(image_rgb)

    if results.multi_hand_landmarks and results.multi_handedness:
        for i, hand_landmarks in enumerate(results.multi_hand_landmarks):
            hand_label = results.multi_handedness[i].classification[0].label
            mp_draw.draw_landmarks(img,hand_landmarks,mp_hands.HAND_CONNECTIONS)
            thumb_tip = hand_landmarks.landmark[mp_hands.Handlandmark.THUMB_TIP]
            thumb_tip = hand_landmarks.landmark[mp_hands.Handlandmark.INDEX_TIP]

            h,w,_ = image.shape
            thumb_position = (int(thumb_tip.x*w), int(thumb_tip.y*h))
            index_position = (int(thumb_tip.x*w), int(thumb_tip.y*h))

            cv2.circle(image,thumb_position,10,(0,255,0),cv2.FILLED)
            cv2.circle(image,index_position,10,(0,255,0),cv2.FILLED)

            cv2.line(image,thumb_position,index_position,(255,0,0,),3)

            distance=hypot(index_position[0]-thumb_position[0],index_position[1],thumb_position[1])

            if hand_label =="Right":
                vol = np.interp(distance,[30,300],[min_vol, max_vol])
                try:
                    volume.SetMasterVolumeLevel(vol,None)
                except Exception as e:
                    print("error adjusting volume", e)
                vol_bar = np.interp(distance,[30,300],[400,150])
                cv2.rectangle(image,(50,150),(85,400),(255,0,0),2)
                cv2.rectangle(image,(50,int(vol_bar)),(85,400),(255,0,0),cv2.FILLED)
                cv2.putText(image,f"Volume: {np.interp(distance,[30,300],[400,150])}%",cv2.FONT_HERSHEY_SIMPLEX,1,(255,0,0),1)
            elif hand_label =="Left":
                brightness = np.interp(distance,[30,300],[0,100])
                try:
                    sbc.set_brightness(brightness)
                except Exception as e:
                    print("error adjusting brightness", e)
                    brightness_bar = np.interp(distance,[30,300],[400,150])
                    cv2.rectangle(image,(50,150),(135,400),(255,0,0),2)
                    cv2.rectangle(image,(100,int(brightness_bar)),(135,400),(255,0,0),cv2.FILLED)
                    cv2.putText(image,f"Brightness: {np.interp(distance,[90,450])}%",cv2.FONT_HERSHEY_SIMPLEX,1,(255,0,0),1)
    cv2.imshow("gesture control", image)

    if cv2.waitKey(1) & 0xFF==ord("q"):
        break
capture.release()
cv2.destroyAllWindows()