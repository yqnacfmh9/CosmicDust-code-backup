import cv2
import datetime
import os
import socket
from ultralytics import YOLO
from flask import Flask, Response
import threading
import numpy as np

# 初始化 Flask 應用
app = Flask(__name__)

# 載入 YOLO 模型
model = YOLO("yolo11s.pt")

# 設定串流網址（ESP32-CAM）
url = "http://192.168.1.19:81/stream"
cap = cv2.VideoCapture(url)
if not cap.isOpened():
    print("無法打開串流")
    exit()

# 影像參數
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
fps = 3.3
TARGET_AREA = ((0, 100), (1000, 720))

# 錄影參數
save_dir = "D://recordings"
os.makedirs(save_dir, exist_ok=True)
video_writer = None
recording = False
last_Object_time = None

# 畫面共享
current_frame = None
lock = threading.Lock()

# 是否顯示標註
show_annotation = True

# 清除超過 30 天的資料
def cleanup_old_recordings(base_dir, days=30):
    now = datetime.datetime.now()
    for folder_name in os.listdir(base_dir):
        folder_path = os.path.join(base_dir, folder_name)
        if os.path.isdir(folder_path):
            try:
                folder_date = datetime.datetime.strptime(folder_name, "%Y-%m-%d")
                if (now - folder_date).days > days:
                    for file in os.listdir(folder_path):
                        os.remove(os.path.join(folder_path, file))
                    os.rmdir(folder_path)
                    print(f"已刪除過期資料夾：{folder_path}")
            except ValueError:
                continue

cleanup_old_recordings(save_dir)

# Flask 串流處理
def generate():
    global current_frame
    while True:
        with lock:
            if current_frame is None:
                continue
            _, jpeg = cv2.imencode('.jpg', current_frame)
            frame = jpeg.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():
    return '''
        <html>
        <head><title>YOLO Stream</title></head>
        <body>
            <h1>YOLOv8 Object Detection Live</h1>
            <img src="/video_feed">
        </body>
        </html>
    '''

@app.route('/video_feed')
def video_feed():
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

def run_flask():
    app.run(host="0.0.0.0", port=8080, threaded=True)

flask_thread = threading.Thread(target=run_flask)
flask_thread.daemon = True
flask_thread.start()

# 顯示串流網址
def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    finally:
        s.close()
    return ip

local_ip = get_local_ip()
print(f"\n🚀 網頁串流已啟動！請在瀏覽器開啟：http://{local_ip}:8080\n")

# 主循環
while True:
    ret, frame = cap.read()
    if not ret:
        print("讀取幀失敗")
        break

    frame = cv2.flip(frame, 0)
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

    if recording and video_writer:
        video_writer.write(frame)

    if show_annotation:
        annotated_frame = results.plot()
        cv2.rectangle(annotated_frame, TARGET_AREA[0], TARGET_AREA[1], (0, 0, 255), 2)
        cv2.putText(annotated_frame, "Target Zone", (TARGET_AREA[0][0], TARGET_AREA[0][1] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        label = "Recording..." if recording else "Detecting..."
        cv2.putText(annotated_frame, label, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2,
                    (0, 0, 255) if recording else (0, 255, 0), 3)
    else:
        annotated_frame = frame.copy()

    with lock:
        current_frame = annotated_frame.copy()

    cv2.imshow("Local network camera 0.2.1", annotated_frame)
    key = cv2.waitKey(5) & 0xFF
    if key == 27:  # ESC
        break
    elif key in [68, 100]: # D
        show_annotation = not show_annotation
        print(f"切換標註顯示：{'開啟' if show_annotation else '關閉'}")

# 清理資源
if video_writer:
    video_writer.release()
cap.release()
cv2.destroyAllWindows()
