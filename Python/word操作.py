import win32gui, win32ui,win32con, win32api,win32clipboard,win32com.client
word = win32com.client.Dispatch('Word.Application')
word.Visible = 0 # 0：後台運行 1：前臺運行
doc = word.Documents.Add() # 創建新的word文檔
myRange3= doc.Range(0, 0) # insertPos为数字
myRange3.InsertAfter('測試')
doc.SaveAs('test.doc') 
doc.Close() # 關閉 word 文檔
word.Quit() # 關閉 office



