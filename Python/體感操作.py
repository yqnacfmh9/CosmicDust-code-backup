import cv2
import mediapipe as mp
from auto import Fd  

# 初始化 MediaPipe Pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_drawing = mp.solutions.drawing_utils

# 初始化 MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(model_complexity=1, min_detection_confidence=0.5, min_tracking_confidence=0.5)

# 開啟攝像頭
cap = cv2.VideoCapture(0)

# 動作觸發狀態
left_move_triggered = False
right_move_triggered = False
left_punch_triggered = False
right_punch_triggered = False
jump_triggered = False
jump_blocked = False

# 儲存上一幀手腕 Z 座標
prev_left_wrist_z = None
prev_right_wrist_z = None
punch_threshold = 0.15  # 設定偵測揮動直拳的最小深度變化

while cap.isOpened():
    success, image = cap.read()
    if not success:
        break

    image = cv2.flip(image, 1)  # 翻轉影像，鏡像顯示
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)  # 轉換為 RGB 格式

    # ---- 姿勢偵測 ----
    results = pose.process(image_rgb)
    if results.pose_landmarks:
        mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        # 取得手部與身體關鍵點
        left_wrist = results.pose_landmarks.landmark[mp_pose.PoseLandmark.LEFT_WRIST]
        right_wrist = results.pose_landmarks.landmark[mp_pose.PoseLandmark.RIGHT_WRIST]
        left_shoulder = results.pose_landmarks.landmark[mp_pose.PoseLandmark.LEFT_SHOULDER]
        right_shoulder = results.pose_landmarks.landmark[mp_pose.PoseLandmark.RIGHT_SHOULDER]
        left_elbow = results.pose_landmarks.landmark[mp_pose.PoseLandmark.LEFT_ELBOW]
        right_elbow = results.pose_landmarks.landmark[mp_pose.PoseLandmark.RIGHT_ELBOW]

        # ---- 偵測左右移動 ----
        if left_elbow.x < left_shoulder.x and right_elbow.x < right_shoulder.x and not right_move_triggered:
            cv2.putText(image, 'Move Left', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            Fd.key_down(65)# A 鍵
            left_move_triggered = True
        elif left_elbow.x > left_shoulder.x or right_elbow.x > right_shoulder.x:
            left_move_triggered = False  # 重置
            Fd.key_up(65)

        
        if left_elbow.x > left_shoulder.x and right_elbow.x > right_shoulder.x and not left_move_triggered:
            cv2.putText(image, 'Move Right', (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            Fd.key_down(68)  # D 鍵
            right_move_triggered = True
        
        elif left_elbow.x < left_shoulder.x or right_elbow.x < right_shoulder.x:
            right_move_triggered = False
            Fd.key_up(68)

        # ---- 跳躍判定 ----
        if left_wrist.y < left_shoulder.y and right_wrist.y < right_shoulder.y and not jump_triggered and not jump_blocked:
            cv2.putText(image, 'Jump!', (50, 300), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2, cv2.LINE_AA)
            Fd.key_down(32)  # Space 鍵
            jump_triggered = True
            jump_blocked = True
        elif left_wrist.y >= left_shoulder.y and right_wrist.y >= right_shoulder.y:
            jump_triggered = False
            jump_blocked = False
            Fd.key_up(32)

    # ---- 手部偵測 ----
    hand_results = hands.process(image_rgb)
    if hand_results.multi_hand_landmarks:
        for hand_landmarks, handedness in zip(hand_results.multi_hand_landmarks, hand_results.multi_handedness):
            label = handedness.classification[0].label  # 'Left' 或 'Right'
            wrist_z = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST].z  # Z 軸表示深度

            # 左手直拳檢測
            if label == "Left":
                if prev_left_wrist_z is not None:
                    movement = prev_left_wrist_z - wrist_z  # 向前出拳應該 Z 軸減少
                    if movement > punch_threshold and not left_punch_triggered:
                        print("偵測到揮動左直拳！")
                        cv2.putText(image, "Left Punch!", (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                        Fd.keypress(74, 0.3)  # J 鍵 (左拳)
                        left_punch_triggered = True
                prev_left_wrist_z = wrist_z

            # 右手直拳檢測
            if label == "Right":
                if prev_right_wrist_z is not None:
                    movement = prev_right_wrist_z - wrist_z  # 向前出拳應該 Z 軸減少
                    if movement > punch_threshold and not right_punch_triggered:
                        print("偵測到揮動右直拳！")
                        cv2.putText(image, "Right Punch!", (50, 250), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
                        Fd.keypress(75, 0.3)  # K 鍵 (右拳)
                        right_punch_triggered = True
                prev_right_wrist_z = wrist_z

            # 重置揮拳狀態
            if prev_left_wrist_z and abs(prev_left_wrist_z - wrist_z) < 0.02:
                left_punch_triggered = False
            if prev_right_wrist_z and abs(prev_right_wrist_z - wrist_z) < 0.02:
                right_punch_triggered = False

            # 繪製手部關鍵點
            mp_drawing.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    # 顯示影像
    cv2.imshow('MediaPipe Pose & Hands 0.1.0', image)

    # 按下 ESC 退出
    if cv2.waitKey(5) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
