from ctypes import windll, byref
from ctypes.wintypes import HWND, POINT
import string
import time

PostMessageW = windll.user32.PostMessageW
MapVirtualKeyW = windll.user32.MapVirtualKeyW
VkKeyScanA = windll.user32.VkKeyScanA
ClientToScreen = windll.user32.ClientToScreen


# 按鍵
WM_KEYDOWN = 0x100
WM_KEYUP = 0x101


# https://docs.microsoft.com/en-us/windows/win32/inputdev/virtual-key-codes
VkCode = {
    "back":  0x08,
    "tab":  0x09,
    "return":  0x0D,
    "shift":  0x10,
    "control":  0x11,
    "menu":  0x12,
    "pause":  0x13,
    "capital":  0x14,
    "escape":  0x1B,
    "space":  0x20,
    "end":  0x23,
    "home":  0x24,
    "left":  0x25,
    "up":  0x26,
    "right":  0x27,
    "down":  0x28,
    "print":  0x2A,
    "snapshot":  0x2C,
    "insert":  0x2D,
    "delete":  0x2E,
    "lwin":  0x5B,
    "rwin":  0x5C,
    "numpad0":  0x60,
    "numpad1":  0x61,
    "numpad2":  0x62,
    "numpad3":  0x63,
    "numpad4":  0x64,
    "numpad5":  0x65,
    "numpad6":  0x66,
    "numpad7":  0x67,
    "numpad8":  0x68,
    "numpad9":  0x69,
    "multiply":  0x6A,
    "add":  0x6B,
    "separator":  0x6C,
    "subtract":  0x6D,
    "decimal":  0x6E,
    "divide":  0x6F,
    "f1":  0x70,
    "f2":  0x71,
    "f3":  0x72,
    "f4":  0x73,
    "f5":  0x74,
    "f6":  0x75,
    "f7":  0x76,
    "f8":  0x77,
    "f9":  0x78,
    "f10":  0x79,
    "f11":  0x7A,
    "f12":  0x7B,
    "numlock":  0x90,
    "scroll":  0x91,
    "lshift":  0xA0,
    "rshift":  0xA1,
    "lcontrol":  0xA2,
    "rcontrol":  0xA3,
    "lmenu":  0xA4,
    "rmenu":  0XA5
}



# 滑鼠
WM_MOUSEMOVE = 0x0200
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x202
WM_MOUSEWHEEL = 0x020A
WHEEL_DELTA = 120

def get_virtual_keycode(key: str):
    """根據按鍵名獲取虛擬按鍵碼

    參數:
        key (str): 按鍵名

    Returns:
        int: 虛擬按鍵碼
    """
    if len(key) == 1 and key in string.printable:
        # https://docs.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-vkkeyscana
        return VkKeyScanA(ord(key)) & 0xff
    else:
        return VkCode[key]


# 按下指定按鍵，keydown(handle, 'w')
def keydown(handle: HWND, key: str):
    vk_code = get_virtual_keycode(key)
    scan_code = MapVirtualKeyW(vk_code, 0)
    # https://docs.microsoft.com/en-us/windows/win32/inputdev/wm-keydown
    wparam = vk_code
    lparam = (scan_code << 16) | 1
    PostMessageW(handle, WM_KEYDOWN, wparam, lparam)

# 鬆開指定按鍵，https://docs.microsoft.com/en-us/windows/win32/inputdev/wm-keyup
def keyup(handle: HWND, key: str):
    vk_code = get_virtual_keycode(key)
    scan_code = MapVirtualKeyW(vk_code, 0)
    wparam = vk_code
    lparam = (scan_code << 16) | 0XC0000001
    PostMessageW(handle, WM_KEYUP, wparam, lparam)



def moveto(handle: HWND, x: int, y: int):
    """移動鼠標到坐標（x, y)

    Args:
        handle (HWND): 窗口句柄
        x (int): 橫坐標
        y (int): 縱坐標
    """
    # https://docs.microsoft.com/en-us/windows/win32/inputdev/wm-mousemove
    wparam = 0
    lparam = y << 16 | x
    PostMessageW(handle, WM_MOUSEMOVE, wparam, lparam)

# 在坐標(x, y)按下鼠標左鍵，leftdown(handle, 119, 395)
def leftdown(handle: HWND, x: int, y: int):
    # https://docs.microsoft.com/en-us/windows/win32/inputdev/wm-lbuttondown
    wparam = 0
    lparam = y << 16 | x
    PostMessageW(handle, WM_LBUTTONDOWN, wparam, lparam)

# 在坐標(x, y)放開鼠標左鍵
def leftup(handle: HWND, x: int, y: int):
    # https://docs.microsoft.com/en-us/windows/win32/inputdev/wm-lbuttonup
    wparam = 0
    lparam = y << 16 | x
    PostMessageW(handle, WM_LBUTTONUP, wparam, lparam)


def scroll(handle: HWND, delta: int, x: int, y: int):
    """在坐標(x, y)滾動鼠標滾輪

    Args:
        handle (HWND): 窗口句柄
        delta (int): 為正向上滾動，為負向下滾動
        x (int): 橫坐標
        y (int): 縱坐標
    """
    move_to(handle, x, y)
    # https://docs.microsoft.com/en-us/windows/win32/inputdev/wm-mousewheel
    wparam = delta << 16
    p = POINT(x, y)
    ClientToScreen(handle, byref(p))
    lparam = p.y << 16 | p.x
    PostMessageW(handle, WM_MOUSEWHEEL, wparam, lparam)


def scrollup(handle: HWND, x: int, y: int):
    """在坐標(x, y)向上滾動鼠標滾輪

    Args:
        handle (HWND): 窗口句柄
        x (int): 橫坐標
        y (int): 縱坐標
    """
    scroll(handle, WHEEL_DELTA, x, y)


def scrolldown(handle: HWND, x: int, y: int):
    """在坐標(x, y)向下滾動鼠標滾輪

    Args:
        handle (HWND): 窗口句柄
        x (int): 橫坐標
        y (int): 縱坐標
    """
    scroll(handle, -WHEEL_DELTA, x, y)








handle = windll.user32.FindWindowW(None, "Dead Cells")




