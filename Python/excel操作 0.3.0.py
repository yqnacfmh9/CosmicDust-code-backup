import win32com.client

# 取得 Excel COMObject
excel = win32com.client.Dispatch('excel.Application')

# 顯示視窗
excel.Visible = False

# 開啟 Excel
book = excel.Workbooks.Open("C:\\Users\\88692\\Desktop\\1.xls")

# 新增活頁簿
#newBook = excel.Workbooks.Add()

# 取得指定的工作表（可用索引或名稱）
sheet = book.Worksheets(1)

# 讀取儲存格的值
sheet.Cells(1, 1).Value

# 讀取使用範圍的值
sheet.UsedRange

# 讀取使用範圍的列數
sheet.UsedRange.Rows.Count

# 讀取使用範圍的欄數
sheet.UsedRange.Columns.Count

# 在範圍內查找文字
range = sheet.Range('A1:D10').Find('E12')

# 替換文字
sheet.Range('A1:C1').Replace('5月', '6月')

# 以查找的儲存格(1,1)為基準，使用offset(列,欄)設定偏移
range.offset(1,2).Value = '往右偏移'

# 寫入資料
sheet.Cells(2, 1).Value = "第二行"

# 將文字設定為綠色
sheet.Cells(2, 1).Font.Color = 0x00FF00

# 將文字設定為粗體
sheet.Cells(2, 1).Font.Bold = True

# 設定文字字型
sheet.Cells(2, 1).Font.Name = '標楷體'

# 儲存檔案
book.Save()

# 另存新檔
#newBook.SaveAs("C:OfficeGuidedemo.xlsx")

# 關閉該文件，並保存。不保存就是False
book.Close(True)

# 離開 Excel
excel.Application.Quit()
