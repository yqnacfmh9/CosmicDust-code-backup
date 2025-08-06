from lxml import etree
from natsort import natsorted
from concurrent.futures import ThreadPoolExecutor
import requests
import os, time


# 版本：0.1.3

def download(url,title):
    resp=requests.get(url)
    resp.encoding='GBK'
    html=resp.text
    tree=etree.HTML(html)

    # 獲取章節內容
    body = tree.xpath("/html/body/div[3]/div/div[3]/text()")
    body = '\n'.join(body).strip() # 使用strip()刪除首尾因廣告或其他元素造成的大量空格
    os.makedirs("novel",exist_ok=True) # 創建文件夾，exist_ok=True代表不存在就創建
    with open(f'novel/{title}.txt',mode='w',encoding='utf-8')as f:
        f.write('\n\n' + body) # 新章節換行

# 合並所有檔案
def combine_txt():
    file_dir = "novel"
    filenames = natsorted(os.listdir(file_dir))
    output_file = f"{book_title}.txt"

    with open(output_file, 'w', encoding='utf-8') as f:
        for filename in filenames:
            filepath = os.path.join(file_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as chapter_file:
                f.write(chapter_file.read() + '\n\n')  # 追加章節內容並換行

    # 清理臨時資料夾
    for filename in filenames:
        os.remove(os.path.join(file_dir, filename))
    os.rmdir(file_dir)


if __name__ == '__main__':
    url = "https://www.69shu.com/9916318/"
    t1 = time.time()
    resp = requests.get(url)
    resp.encoding = 'GBK'
    html = resp.text
    tree = etree.HTML(html)

    lis = tree.xpath("/html/body/div[3]/div/div[3]/ul/li") # 獲取章節元素
    book_title = tree.xpath("/html/body/div[3]/div/h3/div[1]/a[3]/text()")[0] # 獲取書名

    with ThreadPoolExecutor(100)as t:# 創建一個有100個線程的線程池
        # 遍歷所有章節
        for li in lis:
            href = li.xpath("./a/@href")[0] # 獲取章節連結
            title = li.xpath("./a/text()")[0] # 獲取章節名稱
            t.submit(download,url=href,title=title)

    combine_txt()

    t2 = time.time()
    print(f"耗時：{t2-t1}")
