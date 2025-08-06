import cv2
import pyttsx4
import time
from ultralytics import YOLO

#版本0.2.0
# 初始化模型
model = YOLO('yolo11s.pt')

# 初始化 pyttsx4 語音引擎
engine = pyttsx4.init()
engine.setProperty('rate', 170)   #語速
engine.setProperty('volume', 0.9) #音量

# 初始化攝影機
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("無法打開攝影機")
    exit()

start_time = None
reminder_triggered = False
reminder_start = None
reminder_spoken = set()

reminder_schedule = {
    15: "不聽老人言，吃虧在眼前",
    30: "椎間盤突出就是這樣來的",
    45: "近視越來越深了",
    60: "這個孩子真是講不聽"
}

while True:
    ret, frame = cap.read()
    if not ret:
        print("讀取畫面失敗")
        break

    results = model(frame)[0]
    boxes = results.boxes
    has_person = False

    if boxes is not None:
        for box in boxes:
            cls_id = int(box.cls[0])
            class_name = model.names[cls_id]
            if class_name == "person":
                has_person = True
                break

    current_time = time.time()

    if has_person:
        if start_time is None:
            start_time = current_time
            reminder_triggered = False
            reminder_spoken.clear()
            reminder_start = None
        elif current_time - start_time >= 30 * 60 and not reminder_triggered:
            engine.say("你坐太久了，起來動一動吧。")
            engine.runAndWait()
            reminder_triggered = True
            reminder_start = current_time
        elif reminder_triggered:
            elapsed = int(current_time - reminder_start)
            for sec, message in reminder_schedule.items():
                if elapsed >= sec and sec not in reminder_spoken:
                    engine.say(message)
                    engine.runAndWait()
                    reminder_spoken.add(sec)
    else:
        start_time = None
        reminder_triggered = False
        reminder_spoken.clear()
        reminder_start = None

    time.sleep(0.1)

cap.release()
