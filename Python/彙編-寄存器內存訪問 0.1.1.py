import win32gui, win32api,win32process, win32ui,win32con
import ctypes # 調用系統內核模塊，可調用動態連結函式庫（例如.dll）

# 查找窗口句柄，('類名','窗口名')，類名填 None 則不使用
hwnd = win32gui.FindWindow(None, "Plants vs. Zombies")
print(f'窗口句柄： {hwnd}\n')

# 查找進程id，返回值[線程id, 進程id]
process_id = win32process.GetWindowThreadProcessId(hwnd)

# 查找進程句柄，[所有進程地址, 進程句柄是否可被子程序繼承, 進程id]
process_hwnd = win32api.OpenProcess(0x1F0FFF, False, process_id[1])
print(f'進程句柄：{process_hwnd}\n')

# 讀寫內存
kernel32 = ctypes.windll.LoadLibrary(r'C:\Windows\System32\kernel32.dll')

data1 = ctypes.c_long() # 定義data1數據類型為長數據
# 讀取內存(進程句柄, 基址-需轉換為十進制, 緩衝區-用來保存數據, 數值型別, 讀取的內容尺寸)
kernel32.ReadProcessMemory(int(process_hwnd), 0x006A9EC0, ctypes.byref(data1), 4, None)

data2 = ctypes.c_long()
kernel32.ReadProcessMemory(int(process_hwnd), data1.value+0x768, ctypes.byref(data2), 4, None)

data3 = ctypes.c_long()
kernel32.ReadProcessMemory(int(process_hwnd), data2.value+0x5560, ctypes.byref(data3), 4, None)
print(f'目前陽光值：{data3.value}\n')

sun = input('輸入要修改的陽光值\n')
# 寫入內存
kernel32.WriteProcessMemory(int(process_hwnd), data2.value+0x5560, ctypes.byref(ctypes.c_long(int(sun))), 4, None)
