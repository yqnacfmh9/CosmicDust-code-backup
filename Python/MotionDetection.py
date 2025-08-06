import cv2
import mediapipe as mp
import math
# 需修復下半身的動作判定不夠準確的問題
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

# 開啟視頻捕捉
cap = cv2.VideoCapture(0)

# 記錄初始腳踝高度
initial_ankle_y = None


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


            # 判定是否為深蹲
            if left_knee.visibility > 0.9 and right_knee.visibility > 0.9 and left_knee_angle < 160 and right_knee_angle < 160:
                cv2.putText(image, 'Squat',(50, 50), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 2, cv2.LINE_AA)
            if left_wrist.y < left_shoulder.y:
                cv2.putText(image, 'Left Hand Up', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 2, cv2.LINE_AA)
            if right_wrist.y < right_shoulder.y:
                cv2.putText(image, 'Right Hand Up', (300, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 2, cv2.LINE_AA)

            # 判定是否跳躍
            if left_ankle.visibility > 0.9 and right_ankle.visibility > 0.9: 
                current_ankle_y = (left_ankle.y + right_ankle.y) / 2
            
                # 初始化初始脚踝高度
                if initial_ankle_y is None:
                    initial_ankle_y = current_ankle_y

                if current_ankle_y < initial_ankle_y - 0.1:  # 如果腳踝高度低於初始高度的10%，認為是在跳躍
                    cv2.putText(image, 'Jumping', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 2, cv2.LINE_AA)

            # 判定左右踢
            if left_ankle.y < left_hip.y:
                cv2.putText(image, "Left Kick", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 2, cv2.LINE_AA)
            if right_ankle.y < right_hip.y:
                cv2.putText(image, "Right Kick", (300, 70), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 2, cv2.LINE_AA)
        
        except:
            pass
        
        # 繪製姿勢的關鍵點和骨架
        mp_drawing.draw_landmarks(
            image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
            mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2)
        )
        
        cv2.imshow('MediaPipe Pose v0.3.0', image)# 顯示結果圖像
        
        if cv2.waitKey(5) & 0xFF == 27:#按下esc中斷程式
            break

cap.release()
