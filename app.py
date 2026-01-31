import streamlit as st
import pandas as pd
import os
import subprocess
import sys
import time

# 0. 基本配置
st.set_page_config(page_title="Dustin 全球車壇速報", page_icon="🚗", layout="wide")
ITEMS_PER_PAGE = 20
FILE_PATH = 'Daily_Auto_Report_Final.csv'

# 加入一點自定義 CSS
st.markdown("""
    <style>
    body { background-color: #ffffff; }
    .news-card {
        background-color: #f8f9fa;
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 15px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        transition: transform 0.2s;
    }
    .news-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.15);
    }
    .stImage > img {
        border-radius: 8px;
        object-fit: cover;
        width: 100%;
        height: 150px;
    }
    .banner-image {
        margin-top: -20px !important;
        margin-bottom: -10px !important;
        height: 180px !important;
        object-fit: cover !important;
    }
    .news-source {
        font-size: 12px;
        color: #7f8c8d;
        margin-bottom: 10px;
    }
    </style>
    """, unsafe_allow_html=True)



# --- 頂部 Banner 區 ---
# 使用你選定的 Audi R26 Concept 圖片連結
banner_url = "https://uploads.audi-mediacenter.com/system/production/media/129046/images/a64a293f6932b0ce2e919fcf94400bd4b7a800ae/A251846_web_1920.jpg?1763038249"
# 備註：若上述網址無法直接顯示，建議使用該圖的直接圖源連結 (通常以 .jpg 結尾)
# 這裡先幫你放上一個高品質的替代圖源，或者你可以直接下載後放在資料夾讀取

st.markdown(f'<img src="{banner_url}" class="banner-image" style="width:100%; border-radius:8px;">', unsafe_allow_html=True)

st.title("🚗 Dustin 全球車壇速報")
st.caption("AI 自動化摘要系統 - 每日精選 50 篇")

# 初始化頁面狀態
if 'current_page' not in st.session_state:
    st.session_state.current_page = 0

# --- 側邊欄控制中心 (最優先載入) ---
with st.sidebar:
    st.title("🕹️ 控制中心")
    
    if st.button("🔥 執行今日更新 (50篇精選)", use_container_width=True, type="primary"):
        with st.status("🚀 啟動自動化流程...", expanded=True) as status:
            try:
                status.write("📡 正在從 Car and Driver / Motor1 / Carscoops 抓取...")
                subprocess.run([sys.executable, "main.py"], check=True)
                
                status.write("🤖 正在生成 AI 摘要 (自動跳過重複項)...")
                subprocess.run([sys.executable, "ai_news_reporter.py"], check=True)
                
                status.update(label="✨ 更新完成！", state="complete", expanded=False)
                time.sleep(1)
                st.rerun() 
            except Exception as e:
                st.error(f"自動化執行失敗: {e}")

    st.divider()

# --- 資料讀取與顯示邏輯 ---
if not os.path.exists(FILE_PATH):
    # 當檔案不存在時
    st.info("👋 歡迎使用 Dustin 全球車壇速報！")
    st.warning("目前尚未有新聞資料。請點擊左側「控制中心」的按鈕來啟動首次抓取。")
    st.image("https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&q=80&w=1000", caption="準備好掌握全球車壇脈動了嗎？")
    
    # 建立空的 Sidebar 佔位資訊，防止報錯
    with st.sidebar:
        st.metric("總新聞量", 0)
        st.info("等待首次資料抓取...")
else:
    # 正常讀取檔案
    df = pd.read_csv(FILE_PATH, encoding='utf-16')
    
    # 側邊欄篩選功能
    with st.sidebar:
        st.header("🔍 篩選與導覽")
        sources = ["全部"] + list(df['來源'].unique())
        selected_source = st.selectbox("選擇新聞來源", sources, index=0)
        
        if selected_source != "全部":
            df = df[df['來源'] == selected_source]

        total_items = len(df)
        total_pages = (total_items + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE
        
        # 頁碼安全檢查
        if st.session_state.current_page >= total_pages:
            st.session_state.current_page = max(0, total_pages - 1)

        # 數據統計
        st.markdown("### 📊 數據概覽")
        m1, m2 = st.columns(2)
        m1.metric("總量", total_items)
        m2.metric("頁碼", f"{st.session_state.current_page + 1}/{max(1, total_pages)}")
        
        st.divider()

        # 分頁控制
        with st.expander("📄 分頁控制", expanded=True):
            if total_pages > 1:
                nav1, nav2 = st.columns(2)
                with nav1:
                    if st.button("上頁 ◀", use_container_width=True, disabled=(st.session_state.current_page == 0)):
                        st.session_state.current_page -= 1
                        st.rerun()
                with nav2:
                    if st.button("▶ 下頁", use_container_width=True, disabled=(st.session_state.current_page >= total_pages - 1)):
                        st.session_state.current_page += 1
                        st.rerun()
            else:
                st.info("內容僅有一頁")

    # 主頁面新聞網格呈現
    start_idx = st.session_state.current_page * ITEMS_PER_PAGE
    end_idx = min(start_idx + ITEMS_PER_PAGE, len(df))
    current_page_df = df.iloc[start_idx:end_idx]

    cols_per_row = 3
    rows = (len(current_page_df) + cols_per_row - 1) // cols_per_row

    for r in range(rows):
        cols = st.columns(cols_per_row)
        for c in range(cols_per_row):
            idx = r * cols_per_row + c
            if idx < len(current_page_df):
                row = current_page_df.iloc[idx]
                with cols[c]:
                    st.markdown('<div class="news-card">', unsafe_allow_html=True)
                    # 處理圖片缺失的情況
                    img_url = row['圖片連結'] if pd.notna(row['圖片連結']) and row['圖片連結'] != "" else "https://via.placeholder.com/300x150?text=No+Image"
                    st.image(img_url, width='stretch')
                    
                    title = row['標題'][:60] + "..." if len(row['標題']) > 60 else row['標題']
                    st.markdown(f"**{title}**")
                    st.markdown(f"<p class='news-source'>📍 {row['來源']} | 📅 {row['時間']}</p>", unsafe_allow_html=True)
                    
                    with st.expander("查看 AI 摘要", expanded=True):
                        summary = row['AI中文摘要']
                        if pd.notna(summary) and len(str(summary)) > 10:
                            st.write(summary)
                        else:
                            st.info("🚧 摘要準備中，請執行左側更新...")
                        
                        st.link_button("閱讀原文", row['連結'], use_container_width=True)
                    st.markdown('</div>', unsafe_allow_html=True)

# 系統底部資訊
with st.sidebar:
    st.divider()
    with st.expander("🛠️ 系統資訊"):
        st.caption(f"數據檔案：`{FILE_PATH}`")
        if st.button("手動清除快取並刷新"):
            st.cache_data.clear()
            st.rerun()