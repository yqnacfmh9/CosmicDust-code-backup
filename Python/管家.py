import time, os, threading, pyttsx4

# 版本 0.3.0 使用 pyttsx4 替代 pygame

class State():
    def __init__(self):
        self.stop = False
        
foo = State()
con = threading.Condition()
engine = pyttsx4.init()
engine.setProperty('rate', 150)  # 語速設定，可依需要調整

def speak(text):
    engine.say(text)
    engine.runAndWait()

def specified_time():
    con.acquire()
    global custom_time
    custom_time = input('輸入指定時間\n').replace('：',':')
    con.notify()
    con.release()

def display_time():
    return time.strftime("%H:%M:%S", time.localtime())

def current_time():
    con.acquire()
    while 1:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(display_time())
        time.sleep(1)
        
        if foo.stop:
            con.wait()
    con.release()

def work1():
    while 1:
        if display_time() == custom_time:
            speak("指定時間到。指定時間到。指定時間到。指定時間到")
            foo.stop = True
        if foo.stop:
            specified_time()
            foo.stop = False

# 主程式入口
specified_time()    
thread1 = threading.Thread(target=current_time)
thread2 = threading.Thread(target=work1)
thread2.start()
thread1.start()
