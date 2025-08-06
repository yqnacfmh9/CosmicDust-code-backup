import win32gui, win32con, win32api,win32process
import time
    
# 查找窗口句柄，('類名','窗口名')，類名填 None 則不使用
hwnd = win32gui.FindWindow(None, "窗口名")

# 查找進程id，返回值[線程id, 進程id]
process_id = win32process.GetWindowThreadProcessId(hwnd)

# 查找進程句柄，[所有進程地址, 進程句柄是否可被子程序繼承, 進程id]
process_hwnd = win32api.OpenProcess(0x1F0FFF, False, process_id[1])

# 獲取滑鼠位置的窗口句柄
def get_hwnd():
    point = win32gui.GetCursorPos()#獲取滑鼠坐標
    hwnd = win32gui.WindowFromPoint(point)#獲取滑鼠點擊位置的窗口句柄
    print(hwnd)
    time.sleep(1)

# 獲取所有窗口句柄
def get_all_hwnd():
    hwnd_title = {}
    def get_all_window_handle(hwnd, mouse):
        if (win32gui.IsWindow(hwnd)
                and win32gui.IsWindowEnabled(hwnd)
                and win32gui.IsWindowVisible(hwnd)):
            hwnd_title.update({hwnd: win32gui.GetWindowText(hwnd)})

    win32gui.EnumWindows(get_all_window_handle, 0)
    for h, t in hwnd_title.items():
        if t :
            print (h, t)

# 列印文件，print_file("C:/Users/yqnac/Desktop/測試.txt")
def print_file(a):
    from win32con import SW_HIDE, SW_SHOWNORMAL
    win32api.ShellExecute(None, "print", a, None, None, SW_HIDE)

# 打開檔案，open_file("C:/Users/yqnac/Desktop/測試.txt")
# 打開瀏覽器，open_file("http://www.j4.com.tw/big-gb/")
def open_file(a):
    from win32con import SW_HIDE, SW_SHOWNORMAL
    win32api.ShellExecute(None, "open", a, None, None, SW_SHOWNORMAL)

#後臺滑鼠左鍵單擊，left_click(640,370)
def left_click(x,y):
    win32api.SendMessage(hwnd, win32con.WM_LBUTTONDOWN, 0, ((y) << 16 | (x)))
    win32api.SendMessage(hwnd, win32con.WM_LBUTTONUP, 0, ((y) << 16 | (x)))

#後臺滑鼠右鍵單擊
def right_click(x,y):
    win32api.SendMessage(hwnd, win32con.WM_RBUTTONDOWN, 0, ((y) << 16 | (x)))
    win32api.SendMessage(hwnd, win32con.WM_RBUTTONUP, 0, ((y) << 16 | (x)))

# 後臺按鍵，keypress(按鍵代碼,按下X秒後鬆開)，keypress(68,2)
def keypress(a,b):
       win32api.SendMessage(hwnd, win32con.WM_KEYDOWN, a, 0)
       time.sleep(b)
       win32api.SendMessage(hwnd, win32con.WM_KEYUP, a, 0)

# 窗口置頂
def top_window():
    win32gui.SetForegroundWindow(hwnd)
        
# 窗口最小化
def mini_window():
    win32gui.ShowWindow(hwnd, win32con.SW_SHOWMINIMIZED)

# 窗口最大化
def max_window():
    win32gui.ShowWindow(hwnd, win32con.SW_SHOWMAXIMIZED)

# 窗口隱藏
def hide_window():
    win32gui.ShowWindow(hwnd, win32con.SW_HIDE)

# 窗口顯示(隱藏後顯示，非置頂)
def show_window():
    win32gui.ShowWindow(hwnd, win32con.SW_SHOW)

# 窗口關閉
def close_window():
    win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)

# 窗口透明度,參數a是透明度，數值為 0-250
def window_transparency(a):
    win32gui.SetWindowLong (hwnd, win32con.GWL_EXSTYLE, win32gui.GetWindowLong (hwnd, win32con.GWL_EXSTYLE ) | win32con.WS_EX_LAYERED )
    win32gui.SetLayeredWindowAttributes(hwnd, win32api.RGB(0,0,0), a, win32con.LWA_ALPHA)

# 設置窗口標題
def set_window_title():
    win32gui.SendMessage(hwnd, win32con.WM_SETTEXT, None, '設置窗口標題')

# 設置窗口大小，set_window_size(0,0,400,300)
def set_window_size(start_x, start_y, size_x, size_y):
        win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, start_x, start_y, size_x, size_y, win32con.SWP_SHOWWINDOW)

# 後臺文字，str('測試')
def str(text):
    astrToint = [ord(c) for c in text]
    for item in astrToint:
        win32api.PostMessage(hwnd, win32con.WM_CHAR, item, 0)

# 調用筆記本
def notebook():
    from win32con import SW_HIDE, SW_SHOWNORMAL
    win32api.ShellExecute(None, "open", "NOTEPAD.EXE", None, None, SW_SHOWNORMAL)

# 獲取絕對座標
def getpoint():
    hwnd = win32gui.GetForegroundWindow() # 聚焦當前窗口
    win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST,0,0,150,100, win32con.SWP_SHOWWINDOW) # 設置窗口大小
    while True:
        point = win32api.GetCursorPos()
        print(point)
        time.sleep(0.5)

# 獲取相對座標
def getpoint2():
    windowRec = win32gui.GetWindowRect(66608) # 目標窗口的坐標，GetWindowRect(句柄)
    hwnd = win32gui.GetForegroundWindow() # 聚焦當前窗口
    win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST,0,0,150,100, win32con.SWP_SHOWWINDOW) # 設置窗口大小
    while True:
        point = win32api.GetCursorPos() # 記錄鼠標所處位置的坐標
        x = point[0]-windowRec[0] # 計算相對x坐標
        y = point[1]-windowRec[1] # 計算相對y坐標
        print(x,y)
        time.sleep(0.5) # 每0.5s輸出一次

