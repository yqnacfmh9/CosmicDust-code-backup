import requests
from bs4 import BeautifulSoup
import os
import re
from time import sleep
from concurrent.futures import ThreadPoolExecutor
from natsort import natsorted


# 獲取網頁內容
def get_html(url, proxies=None):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36'
    }
    try:
        response = requests.get(url, headers=headers, proxies=proxies, timeout=10)
        response.raise_for_status()  # 檢查是否有HTTP請求錯誤
        response.encoding = response.apparent_encoding
        return response.text
    except requests.RequestException as e:
        print(f"請求失敗: {url}, 錯誤: {e}")
        return None


# 保存章節內容
def save_chapter(title, content, directory="novel"):
    if not os.path.exists(directory):
        os.mkdir(directory)
    file_path = os.path.join(directory, f"{title}.txt")
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"{title}章節爬取成功--------------------------------------")
    except Exception as e:
        print(f"保存文件失敗: {file_path}, 錯誤: {e}")


# 抓取章節內容
def fetch_chapter(href, title, proxies=None):
    max_retries = 5
    for attempt in range(max_retries):
        html = get_html(href, proxies)
        if not html:
            print(f"獲取章節頁面失敗: {href}, 嘗試重新獲取 ({attempt + 1}/{max_retries})")
            sleep(1)
            continue

        soup = BeautifulSoup(html, 'lxml')
        tag_div = soup.find('div', id='chaptercontent')
        if tag_div:
            data = list(tag_div.stripped_strings)
            content = '\n   '.join(data)
            save_chapter(title, content)
            return
        else:
            print(f"未找到章節內容: {href}, 嘗試重新獲取 ({attempt + 1}/{max_retries})")
            sleep(1)
    print(f"最終未能獲取章節內容: {href}")


# 自動獲取書名
def get_book_title(html):
    try:
        soup = BeautifulSoup(html, 'lxml')
        cover_div = soup.find('div', class_='info')
        if cover_div:
            book_title = cover_div.find('h1').get_text(strip=True)
            # 去除非法字符
            book_title = re.sub(r'[?*:"/<>|]', '', book_title)
            return book_title
        else:
            print("未找到書名信息")
            return "Unknown_Book"
    except Exception as e:
        print(f"獲取書名失敗：{e}")
        return "Unknown_Book"


# 合並所有章節
def combine_txt(book_title, directory="novel"):
    try:
        filenames = natsorted(os.listdir(directory))
        output_file = f"{book_title}.txt"

        with open(output_file, 'w', encoding='utf-8') as f:
            for filename in filenames:
                filepath = os.path.join(directory, filename)
                with open(filepath, 'r', encoding='utf-8') as chapter_file:
                    f.write(chapter_file.read() + '\n\n')  # 追加章節內容並換行

        # 清理臨時目錄
        for filename in filenames:
            os.remove(os.path.join(directory, filename))
        os.rmdir(directory)

        print(f"已成功合並為：{output_file}")
    except Exception as e:
        print(f"合並過程失敗：{e}")


# 解析目錄頁面並使用線程池爬取章節內容
def parse_html(html, proxies=None):
    soup = BeautifulSoup(html, 'lxml')
    tag_div = soup.find('div', class_='listmain')
    if not tag_div:
        print("未找到目錄信息，可能頁面結構已更改")
        return

    tag_dd = tag_div.find_all('dd')
    tasks = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        for tag in tag_dd:
            tag_a = tag.find('a')
            if not tag_a or not tag_a.string:
                continue
            title = tag_a.string.strip()
            if title == '<<---展开全部章节--->>':
                continue
            title = re.sub(r'[?*:"/<>|]', '', title)  # 替換非法字符
            href = 'https://www.3bqg.cc' + tag_a.get('href')
            tasks.append(executor.submit(fetch_chapter, href, title, proxies))


# 主函數
def main():
    url = 'https://www.3bqg.cc/book/24530/'
    proxies = None  # 如果需要代理，請在此處設置，例如：{'http': 'http://proxyserver:port'}
    html = get_html(url, proxies)
    if html:
        book_title = get_book_title(html)
        print(f"書名：{book_title}")
        parse_html(html, proxies)
        combine_txt(book_title)
    else:
        print("獲取主頁面失敗，程序終止")


if __name__ == "__main__":
    main()
