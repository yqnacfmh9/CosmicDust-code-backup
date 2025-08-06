from tkinter import *
from auto import Bw, Fd

bw = Bw('夜神模擬器')
bw.window_locate()

window = Tk()
window.title('爆肝方舟')
window.geometry(f"350x100+{bw.left-5}+{bw.top-125}") # 窗口寬x高，窗口x坐標，窗口y坐標


#Fd.getpoint()

# 自訂函式
def hide_hwnd():
    if hide_btn['text'] == "隱藏":
        hide_btn.configure(text= '顯示')
        bw.hidewd()
    elif hide_btn['text'] == "顯示":
        bw.showwd()
        hide_btn.configure(text= '隱藏')
    
def button_mod(width, height, text, custom_function, font_size=18):
    return Button(window, width=width, height=height, text = text, font=('DFKai-sb', font_size), command = custom_function)

def grid_mod(name, row, column, padx=10, pady=10):
    return name.grid(row=row, column=column, padx=padx, pady=pady)


# 按鈕
hide_btn = button_mod(8, 1, '隱藏', hide_hwnd)
grid_mod(hide_btn, 0, 0)


window.mainloop() # Tkinter 主迴圈

'''
# 文字標籤
quantity = Label(window , text='數量：25', font=('DFKai-sb', '18'))
quantity.grid(row=1, column=1)

# 自訂函式
def fun1():
    btn1.configure(text= '工作中')

def fun2():
    quantity.configure(text= '數量：3', fg= 'red', bg= 'blue')

# 輸入框
nameEntry = Entry(window, width=5, font=('DFKai-sb', '18'))
nameEntry.grid(row=1, column=0)

# 按鈕
btn1 = Button(window, width=7, height=1, text = '工作', font=('DFKai-sb', '18'), command = fun1)
btn1.grid(row=0, column=0, padx=10, pady=10) # padx：水平間距  pady：垂直間距
'''
