import threading
import time
 
def thread_consumers():
    con.acquire() # 線程獲得鎖
    global meat_num # 全局變量聲明關鍵字 global
 
    # 等待肉片下鍋煮熟
    con.wait()
    while True:
        print("我來一塊肉片...")
        meat_num -= 1
        print(f"剩餘肉片數量：{meat_num}")
        time.sleep(0.5)
        if meat_num == 0:
            # 肉片吃光了，通知老板添加肉片
            print("老板，再來一份老肉片...")
            con.notify()
            # 肉片吃光了，等待肉片
            con.wait()
    con.release() # 線程釋放鎖
 
 
def thread_producer():
    con.acquire()
    global meat_num
    meat_num = 10
    print("肉片熟了，可以開始吃了...")
    con.notify()
    while True:
        # 阻塞函數,等待肉片吃完的通知
        con.wait()
        meat_num = 10
        # 添加肉片完成，可以繼續開吃
        print(f"添加肉片成功！當前肉片數量：{meat_num}")
        time.sleep(1)
        con.notify()
    con.release()

# 創建條件變量
con = threading.Condition()
meat_num = 0

# 創建並初始化線程
t1 = threading.Thread(target=thread_producer)
t2 = threading.Thread(target=thread_consumers)

# 按順序啟動線程
t2.start()
t1.start()

# 阻塞主線程，等待子線程結束
t1.join()
t2.join()

print("程序結束！")
