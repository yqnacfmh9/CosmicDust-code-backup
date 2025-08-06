import aiohttp
import aiofiles
import asyncio
from bs4 import BeautifulSoup
import random
import re
#版本0.1.0

BASE_URL = 'https://www.ttkan.co'
INDEX_URL = f'{BASE_URL}/novel/chapters/shixianzhu-yingwuyaoshe'

USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.1 Safari/605.1.15',
    'Mozilla/5.0 (X11; Linux x86_64) Gecko/20100101 Firefox/89.0',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 14_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1'
]

MAX_RETRIES = 3
CONCURRENT_TASKS = 10

chapter_list = []
failed_chapters = []
total_chapters = 0

def random_headers():
    return {'User-Agent': random.choice(USER_AGENTS)}

def extract_chapter_number(name):
    match = re.search(r'第(\d+)[章回]', name)
    return int(match.group(1)) if match else float('inf')

async def fetch(session, url, retries=MAX_RETRIES):
    for attempt in range(retries):
        try:
            async with session.get(url, timeout=15) as response:
                if response.status == 200:
                    return await response.text()
        except Exception:
            await asyncio.sleep(2)
    return None

async def fetch_index():
    chapter_list.clear()
    seen = set()

    async with aiohttp.ClientSession(headers=random_headers()) as session:
        html = await fetch(session, INDEX_URL)
        soup = BeautifulSoup(html, 'lxml')

        title = soup.select_one('.novel-title h1')
        book_title = title.text.strip() if title else "小說"

        for a in soup.find_all('a', href=True):
            text = a.get_text(strip=True)
            if '第' in text and '章' in text and text not in seen:
                seen.add(text)
                href = a['href']
                url = BASE_URL + href
                chapter_list.append({'name': text, 'url': url})

        # 依章節數字排序
        chapter_list.sort(key=lambda c: extract_chapter_number(c['name']))
        return book_title

async def fetch_chapter(session, chapter, idx):
    html = await fetch(session, chapter['url'])
    if html is None:
        failed_chapters.append((idx, chapter))
        print(f"❌ [{idx+1}/{total_chapters}] 抓取失敗：{chapter['name']}")
        return None

    soup = BeautifulSoup(html, 'lxml')
    content_div = soup.find('div', class_='content')
    if not content_div:
        print(f"⚠️ [{idx+1}/{total_chapters}] 找不到內容區塊：{chapter['name']}")
        return None

    content = content_div.get_text(separator='\n', strip=True)

    # 去除開頭重複章節名稱（空白不敏感）
    lines = content.splitlines()
    if lines and re.sub(r'\s+', '', lines[0]) == re.sub(r'\s+', '', chapter['name']):
        lines = lines[1:]
    content = '\n'.join(lines)

    print(f"✅ [{idx+1}/{total_chapters}] 抓取成功：{chapter['name']}")
    return (idx, chapter['name'], content)

async def gather_chapters(_):
    global total_chapters
    title = await fetch_index()
    total_chapters = len(chapter_list)

    print(f'📖 書名：{title}')
    print(f'📦 共 {total_chapters} 章節，開始抓取...\n')

    results = []
    sem = asyncio.Semaphore(CONCURRENT_TASKS)

    i = 0
    while i < total_chapters:
        batch_size = random.randint(4, 10)
        batch = chapter_list[i:i+batch_size]
        headers = random_headers()

        async with aiohttp.ClientSession(headers=headers) as session:
            tasks = []

            async def sem_fetch(idx, chapter):
                async with sem:
                    result = await fetch_chapter(session, chapter, idx)
                    if result:
                        results.append(result)

            for offset, chap in enumerate(batch):
                idx = i + offset
                tasks.append(sem_fetch(idx, chap))

            await asyncio.gather(*tasks)

        i += batch_size

    if failed_chapters:
        print(f'\n🔁 首次抓取失敗 {len(failed_chapters)} 章，嘗試補抓...\n')
        retry_failed = []
        for idx, chapter in failed_chapters:
            async with aiohttp.ClientSession(headers=random_headers()) as session:
                result = await fetch_chapter(session, chapter, idx)
                if result:
                    results.append(result)
                else:
                    retry_failed.append((idx, chapter))
        failed_chapters[:] = retry_failed

    results.sort(key=lambda x: x[0])
    all_text = ""
    for _, name, content in results:
        all_text += f"{name}\n{'-' * 30}\n{content}\n\n"

    filename = f"{title}.txt"
    async with aiofiles.open(filename, mode='w', encoding='utf-8') as f:
        await f.write(all_text)

    print(f"\n🎉 完成！成功抓取 {len(results)} 章，失敗 {len(failed_chapters)} 章")
    print(f"📁 已儲存至檔案：{filename}")

asyncio.run(gather_chapters(""))
