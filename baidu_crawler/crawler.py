"""
百度图片搜索 API：根据关键词搜索图片，返回图片 URL 列表。
免认证，直接请求百度图片搜索页面解析 objURL。
"""
import re
import time
from urllib.parse import unquote, quote

import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Connection": "keep-alive",
}


def search_images(keyword: str, count: int = 4) -> list[str]:
    """
    搜索百度图片，返回图片 URL 列表。

    :param keyword: 搜索关键词（支持中文）
    :param count: 需要的图片数量
    :return: 图片 URL 列表
    """
    if not keyword or count <= 0:
        return []

    results: list[str] = []
    page = 0

    while len(results) < count and page < 3:
        pn = page * 30
        url = f"https://image.baidu.com/search/flip?tn=baiduimage&ie=utf-8&word={quote(keyword)}&pn={pn}"

        try:
            resp = requests.get(url, headers=HEADERS, timeout=10)
            if resp.status_code != 200:
                break

            # 提取 objURL（原图），降级用 thumbURL
            urls = re.findall(r'"objURL":"(.*?)"', resp.text)
            if not urls:
                urls = re.findall(r'"thumbURL":"(.*?)"', resp.text)

            for u in urls:
                u = unquote(u)
                if u not in results:
                    results.append(u)
                if len(results) >= count:
                    break

        except Exception:
            break

        page += 1
        time.sleep(0.5)

    return results[:count]


def download_images(keyword: str, count: int, save_dir: str) -> list[str]:
    """
    搜索并下载图片到指定目录。

    :param keyword: 搜索关键词
    :param count: 图片数量
    :param save_dir: 保存目录
    :return: 已保存的文件路径列表
    """
    import os

    os.makedirs(save_dir, exist_ok=True)
    urls = search_images(keyword, count)
    saved: list[str] = []

    for i, img_url in enumerate(urls):
        try:
            headers = {**HEADERS, "Referer": "https://image.baidu.com/"}
            resp = requests.get(img_url, headers=headers, timeout=15)
            resp.raise_for_status()

            ext = ".jpg"
            if "." in img_url:
                ext = "." + img_url.split(".")[-1].split("?")[0]
                if len(ext) > 5:
                    ext = ".jpg"

            filename = f"{keyword}_{i + 1}{ext}"
            filepath = os.path.join(save_dir, filename)
            with open(filepath, "wb") as f:
                f.write(resp.content)
            saved.append(filepath)
        except Exception:
            continue

    return saved
