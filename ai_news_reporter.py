import pandas as pd
import requests
from newspaper import Article
import google.generativeai as genai
import time
import os
from concurrent.futures import ThreadPoolExecutor # 引入平行處理工具

# ================= 設定區 =================
GOOGLE_API_KEY = "" 
genai.configure(api_key=GOOGLE_API_KEY)

model = genai.GenerativeModel('gemini-2.5-flash')

class ParallelCarNewsAI:
    def __init__(self):
        self.headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36...'}

    def fetch_and_summarize(self, row):
        """ 單篇新聞的完整處理流程：抓取 + 摘要 """
        url = row['連結']
        title = row['標題']
        source = row['來源']
        
        try:
            # 1. 抓取網頁
            resp = requests.get(url, headers=self.headers, timeout=10)
            article = Article(url)
            article.set_html(resp.text)
            article.parse()
            content = article.text[:2000]
            image_url = article.top_image if article.top_image else "https://via.placeholder.com/400"
            
            # 2. 判斷是否有內容可摘要
            if len(content) > 100:
                prompt = f"你是一位台灣資深汽車編輯。請閱讀以下新聞撰寫繁體中文摘要。\n標題：{title}\n內容：{content}\n要求：3個清晰列點，總字數100字內，語氣專業。"
                
                # Paid Tier 穩定性高，通常不需要太複雜的重試
                response = model.generate_content(prompt)
                summary = response.text.strip()
            else:
                summary = "⚠️ 內文長度不足，無法生成摘要。"
                
            print(f"✅ 完成: {source} - {title[:20]}...")
            return summary, image_url

        except Exception as e:
            print(f"❌ 失敗: {source} - {title[:20]} | 錯誤: {e}")
            return "❌ 處理過程中發生錯誤。", "https://via.placeholder.com/400"

    def run(self):
        # 1. 讀取 CSV
        latest_csv = 'Daily_Auto_Report_Final.csv'
        if not os.path.exists(latest_csv):
            print("❌ 找不到原始文件")
            return
        df = pd.read_csv(latest_csv, encoding='utf-16')
        
        # 添加 AI中文摘要 和 圖片連結 欄位如果不存在
        if 'AI中文摘要' not in df.columns:
            df['AI中文摘要'] = None
        if '圖片連結' not in df.columns:
            df['圖片連結'] = None
        
        print(f"🏎️ [平行模式] 啟動！同時開啟 5 個線程處理新聞...")
        start_time = time.time()

        # 2. 過濾需要處理的新聞（沒有摘要或摘要太短的）
        df_work = df[df['AI中文摘要'].isna() | (df['AI中文摘要'].str.len() <= 10)].copy().reset_index(drop=True)
        
        if len(df_work) == 0:
            print("✅ 所有新聞已有摘要，無需處理。")
            return
        
        print(f"📝 需要處理 {len(df_work)} 則新聞...")

        # 3. 使用 ThreadPoolExecutor 進行平行處理
        with ThreadPoolExecutor(max_workers=5) as executor:
            rows = [row for _, row in df_work.iterrows()]
            results = list(executor.map(self.fetch_and_summarize, rows))

        # 4. 更新結果
        for i, (summary, image_url) in enumerate(results):
            idx = df_work.index[i]
            df.at[idx, 'AI中文摘要'] = summary
            df.at[idx, '圖片連結'] = image_url
        
        # 5. 儲存
        out_file = "Daily_Auto_Report_Final.csv"
        df.to_csv(out_file, index=False, encoding='utf-16')
        
        total_time = time.time() - start_time
        print(f"\n✨ 任務完成！")
        print(f"⏱️ 總耗時: {total_time:.1f} 秒 (平均每篇 {total_time/len(df_work):.2f} 秒)")
        print(f"📊 結果已存至: {out_file}")

if __name__ == "__main__":
    ParallelCarNewsAI().run()