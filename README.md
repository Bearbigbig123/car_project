# 🚗 Dustin 全球車壇速報

一個全自動化的車壇新聞聚合與 AI 摘要系統，每天從多個權威來源抓取最新車訊，並使用 Google Gemini 生成專業的台灣汽車新聞風格摘要。

## ✨ 特色功能

- **精準抓取**: 每日從 Car and Driver、Motor1、Carscoops 抓取 50 篇精選新聞
- **智慧摘要**: Google Gemini AI 生成專業台灣汽車新聞風格的 3 點式摘要
- **自動去重**: 系統會自動跳過已處理過的新聞，避免重複摘要和 API 浪費
- **一鍵更新**: Streamlit 網頁介面提供一鍵自動化更新功能
- **美觀介面**: 響應式網格布局，支援分頁、篩選、展開式摘要

## 🏗️ 系統架構

```
main.py              # 新聞抓取模組
ai_news_reporter.py  # AI 摘要處理模組
app.py               # Streamlit 網頁介面
requirements.txt     # Python 依賴
```

## 🚀 快速開始

### 1. 環境準備

```bash
# 克隆專案
git clone https://github.com/your-username/car-news-aggregator.git
cd car-news-aggregator

# 建立虛擬環境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安裝依賴
pip install -r requirements.txt
```

### 2. 設定 API 金鑰

編輯 `ai_news_reporter.py`，將 `GOOGLE_API_KEY` 替換為您的 Google Gemini API 金鑰：

```python
GOOGLE_API_KEY = "your-api-key-here"
```

### 3. 啟動系統

```bash
# 啟動網頁介面
streamlit run app.py
```

在瀏覽器中開啟 http://localhost:8501，點擊左側「🔥 執行今日更新」按鈕開始首次抓取。

## 📊 工作流程

1. **首次執行**: 系統會抓取 50 篇新新聞並全部生成 AI 摘要 (約 1-2 分鐘)
2. **後續執行**: 只處理新新聞，已有摘要的自動跳過 (幾秒鐘完成)
3. **每日更新**: 建議設定排程任務每日自動執行

## 🎨 介面預覽

- **歡迎頁面**: 無數據時顯示引導介面
- **控制中心**: 側邊欄一鍵更新和統計資訊
- **新聞網格**: 3 列響應式布局，每頁 20 篇
- **摘要展開**: 點擊查看完整 AI 生成摘要

## 🛠️ 技術棧

- **後端**: Python 3.8+
- **新聞抓取**: requests, feedparser, newspaper3k
- **AI 摘要**: Google Generative AI (Gemini)
- **網頁介面**: Streamlit
- **數據處理**: pandas

## 📈 效能特點

- **平行處理**: AI 摘要使用 5 線程平行處理
- **智慧快取**: 自動跳過重複項目節省 API 費用
- **錯誤處理**: 強韌的網路請求和解析錯誤處理
- **記憶體優化**: 分頁載入避免大數據量問題

## 🤝 貢獻

歡迎提交 Issue 和 Pull Request！

## 📄 授權

MIT License

## 🙏 致謝

- Google Gemini AI 提供強大的摘要能力
- Car and Driver、Motor1、Carscoops 提供優質新聞來源
- Streamlit 提供優秀的網頁框架