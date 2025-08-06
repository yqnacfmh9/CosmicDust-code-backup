import cv2
import mediapipe as mp
import math, time
from auto import Fd

# 初始化MediaPipe姿勢檢測模組
mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

def calculate_angle(a, b, c):
    """計算關節的角度"""
    a = [a.x, a.y]# 第一個點
    b = [b.x, b.y]# 第二個點（角的頂點）
    c = [c.x, c.y]# 第三個點
    
    radians = math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(a[1] - b[1], a[0] - b[0])
    angle = abs(radians * 180.0 / math.pi)
    
    if angle > 180.0:
        angle = 360.0 - angle
        
    return angle

cap = cv2.VideoCapture(0) # 開啟攝像頭

left_hand_up_triggered = False  # 左手舉起觸發標志
right_hand_up_triggered = False  # 右手舉起觸發標志
squat_triggered = False  # 深蹲觸發標志
initial_ankle_y = None # 記錄初始腳踝高度
jumping_triggered = False # 跳躍觸發標志
left_kick_triggered = False # 左踢觸發標志
right_kick_triggered = False # 右踢觸發標志

with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        # 轉換顏色為RGB
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        
        # 進行姿勢檢測
        results = pose.process(image)
        
        # 轉回BGR
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        try:
            landmarks = results.pose_landmarks.landmark

            # 提取所需的關節點，左右手腕和肩膀
            left_wrist = landmarks[mp_pose.PoseLandmark.LEFT_WRIST]
            left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
        
            right_wrist = landmarks[mp_pose.PoseLandmark.RIGHT_WRIST]
            right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]
            
            # 左右臀部、膝蓋、腳踝
            left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP.value]
            left_knee = landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value]
            left_ankle = landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value]

            right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value]
            right_knee = landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value]
            right_ankle = landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value]
            
            # 計算左右膝蓋彎曲的角度
            left_knee_angle = calculate_angle(left_hip, left_knee, left_ankle)
            right_knee_angle = calculate_angle(right_hip, right_knee, right_ankle)
                       

            # 深蹲判定
            if left_knee.visibility > 0.9 and right_knee.visibility > 0.9 and left_knee_angle < 120 and right_knee_angle < 120 and not squat_triggered:
                squat_triggered = True
                cv2.putText(image, 'Squat', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 2, cv2.LINE_AA)
            elif left_knee_angle > 120 and right_knee_angle > 120 and squat_triggered:
                squat_triggered = False

            # 舉起左手判定
            if left_wrist.y < left_shoulder.y and not left_hand_up_triggered:
                left_hand_up_triggered = True
                cv2.putText(image, 'Left Hand Up', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 2, cv2.LINE_AA)
                Fd.key_down(65)#按下A
            elif left_wrist.y > left_shoulder.y and left_hand_up_triggered:
                left_hand_up_triggered = False
                Fd.key_up(65)
                
            # 舉起右手判定
            if right_wrist.y < right_shoulder.y and not right_hand_up_triggered:
                right_hand_up_triggered = True
                cv2.putText(image, 'Right Hand Up', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 2, cv2.LINE_AA)
                Fd.key_down(68)#按下D
            elif right_wrist.y > right_shoulder.y and right_hand_up_triggered:
                right_hand_up_triggered = False
                Fd.key_up(68)

            # 跳躍判定
            if left_ankle.visibility > 0.9 and right_ankle.visibility > 0.9: # 檢查左右腳踝的關鍵點是否存在
                current_ankle_y = (left_ankle.y + right_ankle.y) / 2 # 目前腳踝高度

                # 初始化初始腳踝高度
                if initial_ankle_y is None:
                    initial_ankle_y = current_ankle_y

                # 如果腳踝高度低於初始高度的10%，判定跳躍
                if current_ankle_y < initial_ankle_y - 0.1 and not jumping_triggered:  
                    jumping_triggered = True
                    cv2.putText(image, 'Jumping', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 2, cv2.LINE_AA)
                    Fd.key_down(32) #按下空白鍵
                elif current_ankle_y > initial_ankle_y - 0.1 and jumping_triggered:
                    jumping_triggered = False
                    Fd.key_up(32)

            # 判定左右踢
            if left_ankle.y < left_hip.y and not left_kick_triggered:
                cv2.putText(image, "Left Kick", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 2, cv2.LINE_AA)
                left_kick_triggered = True
            elif left_ankle.y > left_hip.y and left_kick_triggered:
                left_kick_triggered = False

            if right_ankle.y < right_hip.y and not right_kick_triggered:
                cv2.putText(image, "Right Kick", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 2, cv2.LINE_AA)
                right_kick_triggered = True
            elif right_ankle.y < right_hip.y and right_kick_triggered:
                right_kick_triggered = False
                    
        
        except:
            pass
        
        # 繪製姿勢的關鍵點和骨架
        mp_drawing.draw_landmarks(
            image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
            mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2)
        )
        
        cv2.imshow('MediaPipe Pose v0.3.0', image)# 顯示結果圖像
        
        if cv2.waitKey(10) & 0xFF == 27:#按下esc中斷程式
            break

cap.release()
