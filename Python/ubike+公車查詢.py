import requests

def ubike_site_query():
    url = 'https://data.ntpc.gov.tw/api/datasets/010e5b15-3823-4b20-b401-b1cf000550c5/json?page=1&size=50'
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        for site in data:
            if site['sna'] == 'YouBike2.0_集成成功路口' or site['sna'] == 'YouBike2.0_中正北路193巷(愛買三重店)':
                print(f"{site['sna']}\n總數：{site['tot']}  可借：{site['sbi']}\n")
    else:
        print('取得數據時出錯：', response.status_code)


def bus_site_query():
    url = 'https://data.ntpc.gov.tw/api/datasets/07f7ccb3-ed00-43c4-966d-08e9dab24e95/json?page=7&size=110'
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        site_name = {'36569':'重新大橋(去程)', '36561':'仙公廟(去程)', '36586':'重新大橋(返程)', '36593':'仙公廟(返程)'}
        
        for site in data:
            if site['StopID'] in site_name:
                try:
                    estimate_time = int(site['EstimateTime']) // 60  # 轉換為整數並計算分鐘
                except ValueError:
                    print(f"無法轉換 EstimateTime: {site['EstimateTime']}")
                    continue
                
                if int(site['EstimateTime']) == -1:
                    arrival_time = '未發車'
                elif estimate_time < 1:
                    arrival_time = '將到站'
                else:
                    arrival_time = f'{estimate_time}分'
                
                print(f"{site_name[site['StopID']]}  {arrival_time}\n")
    else:
        print(f'取得數據時出錯：{response.status_code}')


ubike_site_query()
bus_site_query()
input('按 Enter 退出')
