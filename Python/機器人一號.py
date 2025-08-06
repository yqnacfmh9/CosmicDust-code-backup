# coding:utf-8
import win32com.client, time, os, glob, shutil
from auto import Fd

# 版本0.11.3

month_category = input('輸入單月或是雙月\n')
t = time.localtime()
last_month = t.tm_mon - 1
month = t.tm_mon
day = t.tm_mday
year = t.tm_year - 1911

if month < 10:
    month = f'0{month}'
if last_month < 10:
    last_month = f'0{last_month}'
if day < 10:
    day = f'0{day}'

if month_category == '雙月':
    last_month = '11-12'

user_path = os.path.join(os.path.expanduser('~')) # 取得使用者路徑
user_path_split = user_path.split('\\') # 分割使用者路徑

def new_taipei_allowance():
    institution_name = input('輸入豐禾或靜園\n')
    if institution_name == '靜園':
        os.system('cls')
        print('執行靜園住宿式補助流程')
    elif institution_name == '豐禾':
        os.system('cls')
        print('執行豐禾住宿式補助流程')
    else:
        os.system('cls')
        print('機構名稱輸入錯誤')
        exit()

    downloads_path = f'C:\\Users\\{user_path_split[2]}\\Downloads'
    template_path = f'G:\\我的雲端硬碟\\豐禾靜園\\1社工組\\補助\\0住宿式補助\\{institution_name}\\範本'
    save_file_path = f'G:\\我的雲端硬碟\\豐禾靜園\\1社工組\\補助\\0住宿式補助\\{institution_name}\\{year}\\{year}{last_month}'
    
    # 移動檔案
    shutil.move(f'{downloads_path}\\{institution_name}住宿式補助請領清冊.xlsx', f'{template_path}\\{institution_name}住宿式補助請領清冊.xlsx') 
    shutil.move(f'{downloads_path}\\{institution_name}住宿式補助請領清冊.pdf', f'{template_path}\\{institution_name}住宿式補助請領清冊.pdf')

    # 複製範本
    shutil.copytree(template_path, f'{save_file_path}')

    # 取得補助請領清冊的資料
    excel = win32com.client.Dispatch('excel.Application') # 取得 Excel COMObject
    excel.Visible = False # 顯示視窗，True：顯示  False：不顯示
    book = excel.Workbooks.Open(f'{save_file_path}\\{institution_name}住宿式補助請領清冊.xlsx') # 開啟指定Excel檔案
    sheet = book.Worksheets(1) # 取得指定的工作表（可用索引或名稱）

    # 取得起始編號所在的列
    for start_row in range(3,150):
        try:
            if int(sheet.Cells(start_row, 1)):
                break
        except:
            pass

    # 取得結尾編號所在的列
    for p in range(3,150):
        try:
            if int(sheet.Cells(p, 1)):
                end_row = p
        except:
            pass

    # 取得姓名
    resident_name = []
    for n in range(start_row, end_row + 1):
        try:
            if int(sheet.Cells(n, 1)):
                globals()[f'{n}_name'] = str(sheet.Cells(n, 1).offset(1,4))
                globals()[f'{n}_date'] = str(sheet.Cells(n, 1).offset(1,6))
                globals()[f'{n}_sum'] = str(sheet.Cells(n, 1).offset(1,9))
                globals()[f'{n}_remark'] = str(sheet.Cells(n, 1).offset(1,12))
                resident_name.append(globals()[f'{n}_name'])
        except:
            pass

    book.Close(False)


    # 將資料寫入住宿式補助名冊
    excel = win32com.client.Dispatch('excel.Application')
    excel.Visible = False
    book = excel.Workbooks.Open(f'{save_file_path}\\{institution_name}住宿式補助名冊.xlsx')
    sheet = book.Worksheets(1)
    sheet.Cells(1, 1).value = f'{institution_name}-{year}{last_month}身心障礙補助名冊'
    sheet.Range('A2:E80').value = '' # 清除範圍內容
    for q in range(7,13):
        sheet.Range('A2:E80').Borders(q).LineStyle = 0 # 清除範圍邊框
    write_row = 3
    number_of_people = 0
    for x in range(start_row, end_row + 1):
        try:
            if int(x):
                jyl = {'陳翁阿闖':'A01', '陳文雄':'A02', '林月桂':'A03', '陳林淑女':'A05', '張郭玉梅':'A06', '唐黃謹':'A07', '李詹玉英':'A08', '黃陳甚':'A09', '吳陳滿':'A11', '陳枝旺':'A12', '林義雄':'A13', '黃陳不子':'A15', '謝金條':'A16', '陳玉玲':'A17', '陳楊寶珍':'A18', '陳秀卿':'B01', '劉雲卿':'B02', '林培卿':'B03', '何春娘':'B05', '許玉珠':'B06', '郭淑汝':'B07', '王李淑貞':'B08', '陳炳銓':'B09', '徐陳生妹':'B11', '周蔡英花':'B12', '郭陳愛':'B13', '蕭陳秋菊':'B15', '林貴鶴':'B16', '楊梅鳳':'B17', '林吳呂秀琴':'B18', '劉江春梅':'C01', '陳烱瑅':'C02', '陳隆志':'C03', '吳玉真':'C05', '侯賴月霞':'C06', '吳月裡':'C07', '張賴紂':'C08', '蔡豐聯':'C09', '林富義':'C11', '李陳秀碧':'C12', '楊正吉':'C13', '方吳及':'C15', '蕭聰男':'C16', '吳銀庫':'C17', '林月櫻':'C18', '林香君':'D01', '徐宜妹':'D02'}
                fhl = {'蕭黃雪子':'E01', '巫金來':'E02', '陳劉玉珠':'E03', '蕭啓照':'E05', '楊素娥':'E06', '楊梅':'E07', '蔡林和英':'E08', '孫信一':'E09', '陳春亭':'E11', '陳阿雄':'E12', '嚴羅月妹':'E13', '江李亦妹':'E15', '甯家慶':'E16', '楊先進':'E17', '張梅':'E18', '賴齡莉':'F01', '杜元壽':'F02', '韋高月江':'F03', '楊顏貴':'F05', '江素枝':'F06', '蔡滿足':'F07', '陳灯地':'F08', '鍾郭金鳳':'F09', '劉美鳳':'F11', '林三郎':'F12', '林王月琴':'F13', '林妙蓮':'F15', '張清揚':'F16', '蕭麗枝':'F17', '梁國芬':'F18', '王幼玲':'G01', '林陳玉貴':'G02', '許雅雯':'G03', '湯孫枝櫻':'G05', '李專':'G06', '梁林疋':'G07', '蘇日香':'G08', '布錦鶴':'G09', '王張敏':'G11', '簡素蓮':'G12', '趙廖月香':'G13', '張秀枝':'G15', '簡素紅':'G16', '江政遙':'G17', '陳林敏貞':'G18', '蔡金抽':'H05'}
                if institution_name == '靜園':
                    resident_data = jyl
                else:
                    resident_data = fhl
                sheet.Cells(write_row, 2).value = globals()[f'{x}_name']
                sheet.Cells(write_row, 3).value = globals()[f'{x}_date']
                sheet.Cells(write_row, 4).value = globals()[f'{x}_sum']
                if '全月' in globals()[f'{x}_remark']:
                    pass
                else:
                    sheet.Cells(write_row, 5).value = globals()[f'{x}_remark']
                sheet.Cells(write_row, 1).value = resident_data[globals()[f'{x}_name']]
                write_row += 1
                number_of_people += 1
        except:
            pass

    title_name = ['編號', '姓名', '日期', '補助金額', '備註']
    order = 0
    for r in range(1, 6):
        sheet.Cells(2, r).value = title_name[order]
        order += 1

    # Borders(7到10)分別對應左/上/下/右框線，Borders(11到12)分別對應內垂直/內水平框線，7到12合起來就是範圍內的所有框線
    for o in range(7,13):
        sheet.Range(f'A2:E{number_of_people + 2}').Borders(o).weight = 2
        sheet.Cells(number_of_people + 3, 2).Borders(o).weight = 2
        sheet.Cells(number_of_people + 3, 4).Borders(o).weight = 2
    sheet.Cells(number_of_people + 3, 2).value = '總計'
    sheet.Cells(number_of_people + 3, 4).value = f'=SUM(D3:D{number_of_people + 2})'
    sheet.Cells(2, 7).value = f'=NUMBERSTRING(D{number_of_people + 3},2)' # excel金額轉國字公式
    sum_str = sheet.Cells(2, 7).value

    # Key1：第一個要排序的字段  Order1：順序（1=升序 2=降序）  Orientation：排序方式（1=按列排序 2=按行排序）
    sheet.Range(f'A3:E{number_of_people + 2}').Sort(Key1=sheet.Range('A3'), Order1 = 1, Orientation = 1)
    sheet.PrintOut()
    book.Close(True)

    # 修改住宿式補助收據
    excel = win32com.client.Dispatch('excel.Application')
    excel.Visible = False
    book = excel.Workbooks.Open(f'{save_file_path}\\{institution_name}住宿式補助收據.xlsx')
    sheet = book.Worksheets(1)
    sheet.Cells(3, 2).value = f'茲收到新北市政府社會局 {year} 年 {last_month} 月身心障礙者日間照顧及住宿式照顧補助'
    sheet.Cells(4, 2).value = f'共計新臺幣 {sum_str} 元整'
    sheet.Cells(16, 2).value = f'中華民國 {year} 年 {month} 月 {day} 日'
    sheet.PrintOut()
    book.Close(True)

    # 修改住宿式補助函
    excel = win32com.client.Dispatch('excel.Application')
    excel.Visible = False
    book = excel.Workbooks.Open(f'{save_file_path}\\{institution_name}住宿式補助（函）.xlsx')
    sheet = book.Worksheets(1)
    new_resident_name = list(dict.fromkeys(resident_name)) # 列表中只保留不重複的值
    resident_name_format = '、'.join(new_resident_name)

    sheet.Cells(11, 1).value = f'發文日期：中華民國 {year} 年 {month} 月 {day} 號'
    sheet.Cells(12, 1).value = f'發文字號：新北市{institution_name}字第 {year}{month}{day}-1 號'
    sheet.Cells(18, 2).value = f'檢送本中心住民，請領身心障礙者日間照顧及住宿式照顧費用之請領清冊及收據，請 查照。'
    sheet.Cells(20, 2).value = f'檢送本中心住民，請領身心障礙者日間照顧及住宿式照顧費用（{year}年{last_month}月），合計新臺幣{sum_str}元整，請領清冊、收據各乙份。'
    sheet.PrintOut()
    book.Close(True)

    # 修改住宿式補助函稿
    excel = win32com.client.Dispatch('excel.Application')
    excel.Visible = False
    book = excel.Workbooks.Open(f'{save_file_path}\\{institution_name}住宿式補助（函稿）.xlsx')
    sheet = book.Worksheets(1)
    sheet.Cells(10, 1).value = f'發文日期：中華民國 {year} 年 {month} 月 {day} 號'
    sheet.Cells(11, 1).value = f'發文字號：新北市{institution_name}字第 {year}{month}{day}-1 號'
    sheet.Cells(17, 2).value = f'檢送本中心住民，請領身心障礙者日間照顧及住宿式照顧費用之請領清冊及收據，請 查照。'
    sheet.Cells(19, 2).value = f'檢送本中心住民，請領身心障礙者日間照顧及住宿式照顧費用（{year}年{last_month}月），合計新臺幣{sum_str}元整，請領清冊、收據各乙份。'
    sheet.PrintOut()
    book.Close(True)
    excel.Application.Quit() # 離開 Excel

    # 列印請款檢核表
    word = win32com.client.Dispatch('Word.Application')
    word.Visible = 0
    doc = word.Documents.Open(f'{save_file_path}\\{institution_name}請款檢核表.doc')
    doc.Tables(1).Cell(6,1).Range.Text =f'核對日期:{year} 年 {month} 月 {day} 日'
    doc.PrintOut()
    doc.Close()
    word.Quit()

    time.sleep(1)
    Fd.open_file(save_file_path)

def new_taipei_allowance2():

    institution_name = input('輸入豐禾或靜園\n')
    if institution_name == '靜園':
        os.system('cls')
        print('執行靜園失能老人補助流程')
    elif institution_name == '豐禾':
        os.system('cls')
        print('執行豐禾失能老人補助流程')
    else:
        os.system('cls')
        print('機構名稱輸入錯誤')
        exit()

    downloads_path = f'C:\\Users\\{user_path_split[2]}\\Downloads'
    template_path = f'G:\\我的雲端硬碟\\豐禾靜園\\1社工組\\補助\\1失能老人安置補助\\{institution_name}\\範本'
    save_file_path = f'G:\\我的雲端硬碟\\豐禾靜園\\1社工組\\補助\\1失能老人安置補助\\{institution_name}\\{year}\\{year}{last_month}'

    # 修改下載檔案的名稱
    detailed_list = glob.glob(f'{downloads_path}\\25A4List*')
    os.rename(''.join(detailed_list),f"{downloads_path}\\{institution_name}失能老人補助請領清冊.xls")
    shutil.move(f'{downloads_path}\\{institution_name}失能老人補助請領清冊.xls', f'{template_path}\\{institution_name}失能老人補助請領清冊.xls') # 移動檔案

    # 複製範本
    shutil.copytree(template_path, f'{save_file_path}')

    # 取得失能老人補助請領清冊的資料
    excel = win32com.client.Dispatch('excel.Application')
    excel.Visible = False
    book = excel.Workbooks.Open(f'{save_file_path}\\{institution_name}失能老人補助請領清冊.xls')
    sheet = book.Worksheets(1)

    # 取得起始編號所在的列
    for start_row in range(3,150):
        try:
            if int(sheet.Cells(start_row, 1)):
                break
        except:
            pass

    # 取得結尾編號所在的列
    for p in range(3,150):
        try:
            if int(sheet.Cells(p, 1)):
                end_row = p
        except:
            pass

    # 取得姓名
    resident_name = []
    for n in range(start_row, end_row + 1):
        try:
            if int(sheet.Cells(n, 1)):
                globals()[f'{n}_name'] = str(sheet.Cells(n, 1).offset(1,4)).strip() # 使用strip()刪除空格
                globals()[f'{n}_date'] = str(sheet.Cells(n, 1).offset(1,6))
                globals()[f'{n}_sum'] = str(sheet.Cells(n, 1).offset(1,9))
                globals()[f'{n}_remark'] = str(sheet.Cells(n, 1).offset(1,12))
                resident_name.append(globals()[f'{n}_name'])
        except:
            pass
    sheet.PrintOut()
    book.Close(False)

    # 修改失能老人補助名冊
    excel = win32com.client.Dispatch('excel.Application')
    excel.Visible = False
    book = excel.Workbooks.Open(f'{save_file_path}\\{institution_name}失能老人補助名冊.xlsx')
    sheet = book.Worksheets(1)
    sheet.Cells(1, 1).value = f'{institution_name}-{year}{last_month}老人安置補助名冊'
    sheet.Range('A2:E80').value = ''
    for q in range(7,13):
        sheet.Range('A2:E80').Borders(q).LineStyle = 0
    write_row = 3
    number_of_people = 0
    for x in range(start_row, end_row + 1):
        try:
            if int(x):
                jyl = {'陳翁阿闖':'A01', '陳文雄':'A02', '林月桂':'A03', '陳林淑女':'A05', '張郭玉梅':'A06', '唐黃謹':'A07', '李詹玉英':'A08', '黃陳甚':'A09', '吳陳滿':'A11', '陳枝旺':'A12', '林義雄':'A13', '黃陳不子':'A15', '謝金條':'A16', '陳玉玲':'A17', '陳楊寶珍':'A18', '陳秀卿':'B01', '劉雲卿':'B02', '林培卿':'B03', '何春娘':'B05', '許玉珠':'B06', '郭淑汝':'B07', '王李淑貞':'B08', '陳炳銓':'B09', '徐陳生妹':'B11', '周蔡英花':'B12', '郭陳愛':'B13', '蕭陳秋菊':'B15', '林貴鶴':'B16', '楊梅鳳':'B17', '吳呂秀琴':'B18', '劉江春梅':'C01', '陳烱瑅':'C02', '陳隆志':'C03', '吳玉真':'C05', '侯賴月霞':'C06', '吳月裡':'C07', '張賴紂':'C08', '蔡豐聯':'C09', '林富義':'C11', '李陳秀碧':'C12', '楊正吉':'C13', '方吳及':'C15', '蕭聰男':'C16', '吳銀庫':'C17', '林月櫻':'C18', '林香君':'D01', '徐宜妹':'D02'}
                fhl = {'蕭黃雪子':'E01', '巫金來':'E02', '陳劉玉珠':'E03', '蕭啓照':'E05', '楊素娥':'E06', '楊梅':'E07', '蔡林和英':'E08', '孫信一':'E09', '陳春亭':'E11', '陳阿雄':'E12', '嚴羅月妹':'E13', '江李亦妹':'E15', '甯家慶':'E16', '楊先進':'E17', '張梅':'E18', '賴齡莉':'F01', '杜元壽':'F02', '韋高月江':'F03', '楊顏貴':'F05', '江素枝':'F06', '蔡滿足':'F07', '陳灯地':'F08', '鍾郭金鳳':'F09', '劉美鳳':'F11', '林三郎':'F12', '林王月琴':'F13', '林妙蓮':'F15', '張清揚':'F16', '蕭麗枝':'F17', '梁國芬':'F18', '王幼玲':'G01', '林陳玉貴':'G02', '許雅雯':'G03', '湯孫枝櫻':'G05', '李專':'G06', '梁林疋':'G07', '蘇日香':'G08', '布錦鶴':'G09', '王張敏':'G11', '簡素蓮':'G12', '趙廖月香':'G13', '張秀枝':'G15', '簡素紅':'G16', '江政遙':'G17', '陳林敏貞':'G18', '蔡金抽':'H05'}
                if institution_name == '靜園':
                    resident_data = jyl
                else:
                    resident_data = fhl
                
                sheet.Cells(write_row, 1).value = resident_data[globals()[f'{x}_name']] # 待修改
                sheet.Cells(write_row, 2).value = globals()[f'{x}_name']
                sheet.Cells(write_row, 3).value = globals()[f'{x}_date']
                sheet.Cells(write_row, 4).value = globals()[f'{x}_sum']
                if '系統核算' in globals()[f'{x}_remark']:
                    pass
                else:
                    sheet.Cells(write_row, 5).value = globals()[f'{x}_remark']
                write_row += 1
                number_of_people += 1
        except:
            pass

    title_name = ['編號', '姓名', '日期', '補助金額', '備註']
    order = 0
    for r in range(1, 6):
        sheet.Cells(2, r).value = title_name[order]
        order += 1

    for o in range(7,13):
        sheet.Range(f'A2:E{number_of_people + 2}').Borders(o).weight = 2
        sheet.Cells(number_of_people + 3, 2).Borders(o).weight = 2
        sheet.Cells(number_of_people + 3, 4).Borders(o).weight = 2
    sheet.Cells(number_of_people + 3, 2).value = '總計'
    sheet.Cells(number_of_people + 3, 4).value = f'=SUM(D3:D{number_of_people + 2})'
    sheet.Cells(2, 7).value = f'=NUMBERSTRING(D{number_of_people + 3},2)'
    sum_str = sheet.Cells(2, 7).value

    sheet.Range(f'A3:E{number_of_people + 2}').Sort(Key1=sheet.Range('A3'), Order1 = 1, Orientation = 1)
    sheet.PrintOut()
    book.Close(True)

    # 修改失能老人補助收據
    excel = win32com.client.Dispatch('excel.Application')
    excel.Visible = False
    book = excel.Workbooks.Open(f'{save_file_path}\\{institution_name}失能老人補助收據.xlsx')
    sheet = book.Worksheets(1)
    sheet.Cells(3, 2).value = f'茲收到新北市政府社會局 {year} 年 {last_month} 月份低收入戶老人安置養護費用。'
    sheet.Cells(4, 2).value = f'共計新臺幣 {sum_str} 元整'
    sheet.Cells(16, 2).value = f'中華民國 {year} 年 {month} 月 {day} 日'
    sheet.PrintOut()
    book.Close(True)

    # 修改失能老人補助函
    excel = win32com.client.Dispatch('excel.Application')
    excel.Visible = False
    book = excel.Workbooks.Open(f'{save_file_path}\\{institution_name}失能老人補助（函）.xlsx')
    sheet = book.Worksheets(1)
    new_resident_name = list(dict.fromkeys(resident_name))
    resident_name_format = '、'.join(new_resident_name)
    sheet.Cells(11, 1).value = f'發文日期：中華民國 {year} 年 {month} 月 {day} 號'
    sheet.Cells(12, 1).value = f'發文字號：新北市{institution_name}字第 {year}{month}{day}-1 號'
    sheet.Cells(18, 2).value = f'檢送本中心住民{resident_name_format}，請領低收入戶、中低收入失能老人接受長期照顧機構安置補助之請領清冊及收據，請  查照。'
    sheet.Cells(20, 2).value = f'檢送本中心住民{resident_name_format}，請領低收入戶、中低收入失能老人接受長期照顧機構安置補助（{year}年{last_month}月），合計新臺幣{sum_str}元整，請領清冊及收據各乙份。'
    sheet.PrintOut()
    book.Close(True)

    # 修改失能老人補助函稿
    excel = win32com.client.Dispatch('excel.Application')
    excel.Visible = False
    book = excel.Workbooks.Open(f'{save_file_path}\\{institution_name}失能老人補助（函稿）.xlsx')
    sheet = book.Worksheets(1)
    sheet.Cells(10, 1).value = f'發文日期：中華民國 {year} 年 {month} 月 {day} 號'
    sheet.Cells(11, 1).value = f'發文字號：新北市{institution_name}字第 {year}{month}{day}-1 號'
    sheet.Cells(17, 2).value = f'檢送本中心住民{resident_name_format}，請領低收入戶、中低收入失能老人接受長期照顧機構安置補助之請領清冊及收據，請  查照。'
    sheet.Cells(19, 2).value = f'檢送本中心住民{resident_name_format}，請領低收入戶、中低收入失能老人接受長期照顧機構安置補助（{year}年{last_month}月），合計新臺幣{sum_str}元整，請領清冊及收據各乙份。'
    sheet.PrintOut()
    book.Close(True)
    excel.Application.Quit()

def taipei_allowance():
  if month_category == '單月':
    taipei_subsidy = '柒仟貳佰'
    taipei_sum = 7200
  else:
    taipei_subsidy = '壹萬肆仟肆佰'
    taipei_sum = 14400

  template_path = f'G:\\我的雲端硬碟\\豐禾靜園\\1社工組\\補助\\2臺北市補助\\範本'
  save_file_path = f'G:\\我的雲端硬碟\\豐禾靜園\\1社工組\\補助\\2臺北市補助\\{year}\\{year}{last_month}'
  
  # 複製範本
  shutil.copytree(template_path, f'{save_file_path}')

  # 修改臺北市補助名冊
  excel = win32com.client.Dispatch('excel.Application')
  excel.Visible = False
  book = excel.Workbooks.Open(f'{save_file_path}\\臺北市補助名冊.xlsx')
  sheet = book.Worksheets(1)
  sheet.Cells(1, 1).value = f'豐禾-{year}{last_month}臺北市補助名冊'
  sheet.Cells(4, 1).value = 'E8'
  sheet.Cells(4, 2).value = '蔡林和英'
  sheet.Cells(4, 3).value = f'{year}{last_month}'
  sheet.Cells(5, 2).value = '總計'
  sheet.Cells(5, 4).value = taipei_sum

  sheet.PrintOut()
  book.Close(True)

  # 修改臺北市補助
  excel = win32com.client.Dispatch('excel.Application')
  excel.Visible = False
  book = excel.Workbooks.Open(f'{save_file_path}\\臺北市補助收據及請領清冊.xlsx')

  # 修改臺北市補助請領清冊
  sheet = book.Worksheets(1)
  sheet.Cells(2, 1).value = f'{year}年{last_month}月老人收容安置補助/特別處遇費請領清冊'
  sheet.Cells(28, 7).value = f'{taipei_sum}'
  sheet.Cells(32, 1).value = f'民國{year}年{month}月{day}日'
  sheet.PrintOut()

  # 修改臺北市補助收據
  sheet = book.Worksheets(2)
  sheet.Cells(3, 1).value = f'/失能長者  蔡林和英君， {year}年{last_month}月份老人收容安置補助'
  sheet.PrintOut()
  book.Close(True)

  # 修改臺北市補助函
  excel = win32com.client.Dispatch('excel.Application')
  excel.Visible = False
  book = excel.Workbooks.Open(f'{save_file_path}\\豐禾臺北市補助（函）.xlsx')
  sheet = book.Worksheets(1)
  sheet.Cells(11, 1).value = f'發文日期：中華民國 {year} 年 {month} 月 {day} 號'
  sheet.Cells(12, 1).value = f'發文字號：新北市豐禾字第 {year}{month}{day}-2 號'
  sheet.Cells(20, 2).value = f'檢送本中心住民蔡林和英，請領老人收容安置補助/特別處遇費用（{year}年{last_month}月），合計新臺幣{taipei_subsidy}元整，請領清冊及收據各乙份。'
  sheet.PrintOut()
  book.Close(True)

  # 修改臺北市補助函稿
  excel = win32com.client.Dispatch('excel.Application')
  excel.Visible = False
  book = excel.Workbooks.Open(f'{save_file_path}\\豐禾臺北市補助（函稿）.xlsx')
  sheet = book.Worksheets(1)
  sheet.Cells(10, 1).value = f'發文日期：中華民國 {year} 年 {month} 月 {day} 號'
  sheet.Cells(11, 1).value = f'發文字號：新北市豐禾字第 {year}{month}{day}-2 號'
  sheet.Cells(19, 2).value = f'檢送本中心住民蔡林和英，請領老人收容安置補助/特別處遇費用（{year}年{last_month}月），合計新臺幣{taipei_subsidy}元整，請領清冊及收據各乙份。'
  sheet.PrintOut()
  book.Close(True)
  excel.Application.Quit()

os.system('cls')
allowance = input('輸入補助類別\n')
if allowance == '住宿式':
    os.system('cls')
    new_taipei_allowance()
elif allowance == '失能老人':
    os.system('cls')
    new_taipei_allowance2()
elif allowance == '臺北市':
    os.system('cls')
    taipei_allowance()
