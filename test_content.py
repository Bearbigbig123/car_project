import pandas as pd
from newspaper import Article
import requests

df = pd.read_csv('final_three_news_0131.csv', encoding='utf-16')
df = df[df['來源'] != 'Top Gear UK'].head(5)

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36...'}

for idx, row in df.iterrows():
    try:
        resp = requests.get(row['連結'], headers=headers, timeout=10)
        article = Article(row['連結'])
        article.set_html(resp.text)
        article.parse()
        content = article.text[:1500] if len(article.text) > 100 else None
        status = '有內容' if content else '無內容'
        length = len(article.text) if content else 0
        print(f'{idx+1}. {row["來源"]}: {status} - {length} 字')
    except Exception as e:
        print(f'{idx+1}. {row["來源"]}: 錯誤 - {str(e)[:50]}')