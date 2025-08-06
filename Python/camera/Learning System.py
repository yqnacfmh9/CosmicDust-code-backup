import cv2
import pyttsx4
from ultralytics import YOLO

# 初始化語音引擎
tts = pyttsx4.init()
tts.setProperty('rate', 150)  # 調整語速

# 指定使用 Microsoft Huihui 中文女聲
voices = tts.getProperty('voices')
for voice in voices:
    if "Huihui" in voice.name:
        tts.setProperty('voice', voice.id)
        print(f"已設定為：{voice.name}")
        break

# 載入模型
model = YOLO("yolo11s.pt")

# 串流網址
url = "http://192.168.1.50:81/stream"

# 開啟串流
cap = cv2.VideoCapture(url)
if not cap.isOpened():
    print("無法打開串流")
    exit()

# 指定區域（左上角、右下角）
TARGET_AREA = ((270, 800), (380, 1000))

# 支援的物件與語音對應中文名稱
target_classes = {
    "cell phone": "手機",
    "mouse": "滑鼠",
    "orange": "橘子",
    "cup": "杯子",
    "bottle": "瓶子",
    "scissors": "剪刀"
}

# 音效播放紀錄
last_spoken = {cls: False for cls in target_classes}

# 顯示視窗設定
window_name = "Learning System 0.1.2"
cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
cv2.resizeWindow(window_name, 1360, 768)

# 主迴圈
while True:
    ret, frame = cap.read()
    if not ret:
        print("讀取幀失敗")
        break

    frame = cv2.flip(frame, 0)

    # 物件偵測
    results = model(frame, verbose=False)[0]
    detected_items = {}

    for box in results.boxes:
        cls_id = int(box.cls[0])
        cls_name = model.names[cls_id].lower()
        confidence = float(box.conf[0])

        if cls_name in target_classes and confidence >= 0.4:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2
            if TARGET_AREA[0][0] <= center_x <= TARGET_AREA[1][0] and \
               TARGET_AREA[0][1] <= center_y <= TARGET_AREA[1][1]:
                detected_items[cls_name] = True

    # 播放語音
    for cls_name in detected_items:
        if not last_spoken[cls_name]:
            try:
                label = target_classes[cls_name]
                tts.say(f"這是{label}")
                tts.runAndWait()
                print(f"語音播放：{label}")
            except Exception as e:
                print(f"語音播放失敗：{e}")
            last_spoken[cls_name] = True

    # 重設播放紀錄（當物件離開區域）
    if not detected_items:
        for cls in last_spoken:
            last_spoken[cls] = False

    # 顯示標註畫面
    annotated_frame = results.plot()
    cv2.rectangle(annotated_frame, TARGET_AREA[0], TARGET_AREA[1], (0, 0, 255), 2)
    cv2.putText(annotated_frame, "Target Zone", (TARGET_AREA[0][0], TARGET_AREA[0][1] - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    cv2.putText(annotated_frame, "Detecting...", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2,
                (0, 255, 0), 3)

    cv2.imshow(window_name, annotated_frame)

    if cv2.waitKey(5) & 0xFF == 27:  # 按 ESC 離開
        break

# 清理資源
cap.release()
cv2.destroyAllWindows()
