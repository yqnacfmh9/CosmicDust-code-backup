import requests
from datetime import datetime

# API URL 和參數
url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-D0047-069"
params = {
    "Authorization": "CWA-7824989B-4D2F-4830-A40F-9CDCEA3CE697",
    "limit": 2
}

response = requests.get(url, params=params)
data = response.json()

try:
    locations = data["records"]["Locations"][0]["Location"]
    sanchong = next(loc for loc in locations if loc["LocationName"] == "三重區")

    # 取得「天氣預報綜合描述」的元素
    weather_element = next(
        elem for elem in sanchong["WeatherElement"] if elem["ElementName"] == "天氣預報綜合描述"
    )

    print("三重區今天的天氣描述：")

    today_str = datetime.now().strftime("%Y-%m-%d")

    found = False
    for time_entry in weather_element["Time"]:
        start_raw = time_entry.get("StartTime", "")
        start_date = start_raw.split("T")[0]

        if start_date == today_str:
            # 格式化為 "HH:MM"
            def format_time(t):
                return datetime.fromisoformat(t.replace("+08:00", "")).strftime("%H:%M")

            # 只保留 XX度 前面的內容
            raw_desc = time_entry["ElementValue"][0].get("WeatherDescription", "無資料")
            if "度。" in raw_desc:
                idx = raw_desc.find("度。")
                description = raw_desc[:idx+1]  # 保留到度。"
            else:
                description = raw_desc

            start = format_time(start_raw)
            end = format_time(time_entry.get("EndTime", ""))
            print(f"{start} ~ {end}  {description}")
            found = True

    if not found:
        print("今天沒有天氣描述資料。")

except StopIteration:
    print("找不到三重區或天氣描述資料。")
except KeyError as e:
    print(f"資料結構異常，缺少欄位：{e}")
    
input('按 Enter 退出')
