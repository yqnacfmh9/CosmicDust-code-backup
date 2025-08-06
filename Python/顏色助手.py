import auto, win32gui,win32con
from tkinter import *
import win32clipboard as wc
#版本0.1.0

window = Tk()
window.title('顏色助手')
window.geometry(f"350x100") # 窗口寬x高

#隱藏python窗口
hwnd = win32gui.FindWindow(None, "顏色助手") 
win32gui.ShowWindow(hwnd, win32con.SW_HIDE)

#設定剪貼板文字
def copy_text(text):
    wc.OpenClipboard()
    wc.EmptyClipboard()
    wc.SetClipboardData(win32con.CF_UNICODETEXT, text)
    wc.CloseClipboard()

def button_mod(width, height, text, custom_function, font_size=18):
    return Button(window, width=width, height=height, text = text, font=('DFKai-sb', font_size), command = custom_function)

def grid_mod(name, row, column, padx=10, pady=10):
    return name.grid(row=row, column=column, padx=padx, pady=pady)

def get_HEX():
    clolr1 = auto.mouse_getHEX(2)
    btn1.configure(text= clolr1)
    copy_text(clolr1)
    
btn1 = button_mod(8, 1, '獲取顏色', get_HEX)
grid_mod(btn1, 0, 0)
window.mainloop()


