import cv2
import datetime
import os
import shutil
from ultralytics import YOLO

# 載入 YOLOv8 訓練好的辨識模型
model = YOLO("yolo11s.pt")

# 設定串流網址
url = "http://192.168.1.19:81/stream"

# 建立影片儲存資料夾
save_dir = "D://recordings"
os.makedirs(save_dir, exist_ok=True)

# 開啟串流
cap = cv2.VideoCapture(url)
if not cap.isOpened():
    print("無法打開串流")
    exit()

# 取得影像大小
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
fps = 3.3  # 錄影幀率

# 指定區域 (左上, 右下)
TARGET_AREA = ((0, 100), (1000, 720))

# 初始化參數
video_writer = None
recording = False
last_Object_time = None
window_name = "esp32 cam Object Detection 0.4.0"
cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
cv2.resizeWindow(window_name, 1360, 768)

def remove_old_folders(base_dir, days=30):
    """刪除 base_dir 中早於指定天數的資料夾"""
    now = datetime.datetime.now()
    for folder in os.listdir(base_dir):
        folder_path = os.path.join(base_dir, folder)
        if os.path.isdir(folder_path):
            try:
                folder_date = datetime.datetime.strptime(folder, "%Y-%m-%d")
                if (now - folder_date).days > days:
                    shutil.rmtree(folder_path)
                    print(f"刪除過期資料夾：{folder_path}")
            except ValueError:
                pass  # 忽略不是日期格式的資料夾

# 主迴圈
while True:
    ret, frame = cap.read()
    if not ret:
        print("讀取幀失敗")
        break

    frame = cv2.flip(frame, 0)

    # YOLO 偵測
    results = model(frame, verbose=False)[0]

    Object_in_zone = False
    for box in results.boxes:
        cls_id = int(box.cls[0])
        cls_name = model.names[cls_id]
        confidence = float(box.conf[0])
        if cls_name.lower() == "person" and confidence >= 0.6:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2
            if TARGET_AREA[0][0] <= center_x <= TARGET_AREA[1][0] and \
            TARGET_AREA[0][1] <= center_y <= TARGET_AREA[1][1]:
                Object_in_zone = True
                break

    current_time = datetime.datetime.now()

    if Object_in_zone:
        last_Object_time = current_time
        if not recording:
            # 移除超過 30 天的錄影資料夾
            remove_old_folders(save_dir, days=30)

            # 建立日期資料夾
            date_folder = current_time.strftime("%Y-%m-%d")
            daily_dir = os.path.join(save_dir, date_folder)
            os.makedirs(daily_dir, exist_ok=True)

            filename = current_time.strftime("%H-%M-%S.mp4")
            filepath = os.path.join(daily_dir, filename)

            video_writer = cv2.VideoWriter(filepath, fourcc, fps, (width, height))
            recording = True
            print(f"開始錄影：{filepath}")
    else:
        if recording and last_Object_time:
            no_Object_duration = (current_time - last_Object_time).total_seconds()
            if no_Object_duration > 15:
                print("15秒內無目標，停止錄影")
                video_writer.release()
                video_writer = None
                recording = False
                last_Object_time = None

    # 寫入影片
    if recording and video_writer:
        video_writer.write(frame)

    # 標註畫面
    annotated_frame = results.plot()
    cv2.rectangle(annotated_frame, TARGET_AREA[0], TARGET_AREA[1], (0, 0, 255), 2)
    cv2.putText(annotated_frame, "Target Zone", (TARGET_AREA[0][0], TARGET_AREA[0][1] - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    label = "Recording..." if recording else "Detecting..."
    cv2.putText(annotated_frame, label, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2,
                (0, 0, 255) if recording else (0, 255, 0), 3)

    cv2.imshow(window_name, annotated_frame)

    if cv2.waitKey(5) & 0xFF == 27:  # ESC
        break

# 清理
if video_writer:
    video_writer.release()
cap.release()
cv2.destroyAllWindows()
