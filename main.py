import requests
import feedparser
import pandas as pd
from datetime import datetime, timezone
from time import mktime
import os

SOURCES = [
    {"來源": "Car and Driver", "URL": "https://www.caranddriver.com/rss/all.xml", "limit": 17},
    {"來源": "Motor1", "URL": "https://www.motor1.com/rss/news/all/", "limit": 17},
    {"來源": "Carscoops", "URL": "https://www.carscoops.com/feed/", "limit": 16}
]

class CarNewsScraper:
    def __init__(self):
        self.news_list = []
        self.headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36'}

    def fetch_all(self):
        for src in SOURCES:
            try:
                resp = requests.get(src["URL"], headers=self.headers, timeout=10)
                feed = feedparser.parse(resp.content)
                for entry in feed.entries[:src["limit"]]:
                    pub_time = datetime.now().strftime('%Y-%m-%d %H:%M')
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        dt = datetime.fromtimestamp(mktime(entry.published_parsed), timezone.utc)
                        pub_time = dt.strftime('%Y-%m-%d %H:%M')
                    
                    self.news_list.append({
                        '來源': src["來源"],
                        '標題': entry.title,
                        '連結': entry.link,
                        '時間': pub_time,
                        '圖片連結': entry.get('media_content', [{}])[0].get('url', '') # 嘗試抓圖
                    })
            except Exception as e:
                print(f"❌ {src['來源']} 錯誤: {e}")

    def save(self):
        df = pd.DataFrame(self.news_list)
        # 讀取舊資料進行合併去重，確保不漏掉之前的摘要
        if os.path.exists("Daily_Auto_Report_Final.csv"):
            old_df = pd.read_csv("Daily_Auto_Report_Final.csv", encoding='utf-16')
            df = pd.concat([df, old_df]).drop_duplicates(subset=['連結'], keep='last')
        
        df.to_csv("Daily_Auto_Report_Final.csv", index=False, encoding='utf-16')

if __name__ == "__main__":
    bot = CarNewsScraper()
    bot.fetch_all()
    bot.save()