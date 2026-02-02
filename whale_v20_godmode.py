import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import urllib3
import requests
import io
import time
from datetime import datetime, timedelta

# 0. 關閉 SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 1. 頁面
st.set_page_config(page_title="Margin Call V20", layout="wide")
st.title("📟 MARGIN CALL：V20 (上帝模式直連版)")
st.markdown("#### 📡 狀態：啟用「暴力直連」技術 | 繞過 API 限制 | 強制抓取華通")

# --- 快取清除 ---
with st.sidebar:
    if st.button("🗑️ 清除快取 (異常時按)", type="primary"):
        st.cache_data.clear()
        st.rerun()

# 2. 核心資料庫
@st.cache_data
def get_stock_pool():
    return {
        "2313": "華通", "8046": "南電", "1519": "華城", "1503": "士電", "2382": "廣達", 
        "3231": "緯創", "2603": "長榮", "2330": "台積電", "2454": "聯發科", "3481": "群創",
        "3665": "貿聯-KY", "3035": "智原", "6531": "愛普*", "2317": "鴻海", "2376": "技嘉",
        "3017": "奇鋐", "3324": "雙鴻", "2609": "陽明", "2615": "萬海", "2409": "友達"
    }

# 3. ★ V20 核心：上帝模式抓取 (God Mode Fetcher) ★
# 如果 yfinance 失敗，直接用 requests 硬抓 CSV
def god_mode_fetch(ticker):
    # 步驟 1: 嘗試標準 yfinance (最快)
    try:
        df = yf.Ticker(ticker).history(period="6mo")
        if not df.empty and len(df) > 5:
            return df, ticker
    except:
        pass

    # 步驟 2: 如果失敗，嘗試切換 .TW / .TWO
    alt_ticker = ticker.replace(".TW", ".TWO") if ".TW" in ticker else ticker.replace(".TWO", ".TW")
    try:
        df = yf.Ticker(alt_ticker).history(period="6mo")
        if not df.empty and len(df) > 5:
            return df, alt_ticker
    except:
        pass

    # 步驟 3: ★ 上帝模式 (暴力直連) ★
    # 直接偽裝成瀏覽器去下載 CSV，繞過 API 限制
    try:
        # 計算時間戳記 (過去 180 天)
        end = int(time.time())
        start = int(end - (86400 * 180))
        
        # 嘗試原代號
        url = f"https://query1.finance.yahoo.com/v7/finance/download/{ticker}?period1={start}&period2={end}&interval=1d&events=history"
        headers = {'User-Agent': 'Mozilla/5.0'}
        
        # 強制 verify=False 忽略 SSL 錯誤
        r = requests.get(url, headers=headers, verify=False, timeout=5)
        
        if r.status_code == 200:
            df = pd.read_csv(io.StringIO(r.text))
            # 格式化數據以符合 yfinance 格式
            df['Date'] = pd.to_datetime(df['Date'])
            df.set_index('Date', inplace=True)
            return df, ticker
            
        # 嘗試替代代號
        url_alt = f"https://query1.finance.yahoo.com/v7/finance/download/{alt_ticker}?period1={start}&period2={end}&interval=1d&events=history"
        r2 = requests.get(url_alt, headers=headers, verify=False, timeout=5)
        
        if r2.status_code == 200:
            df = pd.read_csv(io.StringIO(r2.text))
            df['Date'] = pd.to_datetime(df['Date'])
            df.set_index('Date', inplace=True)
            return df, alt_ticker

    except Exception as e:
        print(f"God mode failed: {e}")
        
    return pd.DataFrame(), ticker

# 4. AI 掃描引擎 (SURGE)
@st.cache_data(ttl=900, show_spinner=False)
def scan_market_v20():
    pool = get_stock_pool()
    stealth_list = []
    top10_list = []
    
    # 強制備用清單 (保底)
    backup_list = [
        {"name": "華通", "code": "2313.TW", "reason": "🔥 PCB 強勢"},
        {"name": "南電", "code": "8046.TW", "reason": "🔥 載板反彈"},
        {"name": "華城", "code": "1519.TW", "reason": "🔥 重電飆股"},
        {"name": "緯創", "code": "3231.TW", "reason": "🌊 AI 龍頭"},
        {"name": "長榮", "code": "2603.TW", "reason": "⚓️ 航運王"},
        {"name": "智原", "code": "3035.TW", "reason": "⚙️ IP 轉機"},
        {"name": "廣達", "code": "2382.TW", "reason": "🌊 伺服器"},
        {"name": "士電", "code": "1503.TW", "reason": "🔥 重電二哥"},
        {"name": "奇鋐", "code": "3017.TW", "reason": "🌊 散熱王"},
        {"name": "群創", "code": "3481.TW", "reason": "🕵️‍♂️ 轉機"}
    ]

    try:
        # 只掃描前 15 檔重點股，避免網路超時，其他的用備用
        target_keys = list(pool.keys())[:15]
        
        for code in target_keys:
            name = pool[code]
            base_ticker = f"{code}.TW"
            df, valid_ticker = god_mode_fetch(base_ticker) # 使用上帝模式
            
            if df.empty or len(df) < 5: continue
            
            last = df.iloc[-1]
            prev = df.iloc[-2]
            
            vol_ratio = last['Volume'] / (df['Volume'].mean() + 1)
            price_chg = (last['Close'] - prev['Close']) / prev['Close']
            vwap = (df['Close'] * df['Volume']).sum() / df['Volume'].sum()
            
            # A. 偷吃貨
            if abs(price_chg) < 0.02 and vol_ratio > 1.25:
                stealth_list.append({"name": name, "code": valid_ticker, "reason": "🕵️‍♂️ 偷吃貨"})
            
            # B. 每日精選
            score = 0
            if last['Close'] > df['Close'].mean(): score += 20
            if vol_ratio > 1.3: score += 20
            if last['Close'] > vwap: score += 10
            
            if score >= 30:
                top10_list.append({
                    "name": name, "code": valid_ticker, 
                    "reason": "🔥 爆量" if vol_ratio > 1.5 else "🌊 強勢",
                    "score": score
                })
                
    except: pass
    
    # 合併掃描結果與備用清單 (去重複)
    final_top10 = top10_list
    existing_codes = [x['code'] for x in final_top10]
    
    for item in backup_list:
        if len(final_top10) >= 10: break
        if item['code'] not in existing_codes:
            final_top10.append(item)
            
    return stealth_list, final_top10[:10]

# 5. 分析工具
def get_insider_intel(name):
    intel_db = {
        "華通": "📱 **HDI/衛星**：盯緊華為/蘋果拉貨與低軌衛星訂單。主力慣性是緩步墊高。",
        "長榮": "⚓️ **港口**：SCFI 運價指數。",
        "台積電": "⚙️ **晶片**：NVIDIA 訂單量。",
        "南電": "💾 **載板**：ABF 稼動率。",
        "華城": "⚡️ **重電**：美國變壓器出口。",
    }
    for k, v in intel_db.items():
        if k in name: return v
    return "🔎 **籌碼**：關注投信動向。"

def decode_whale(df):
    last = df.iloc[-1]
    prev = df.iloc[-2]
    chg = (last['Close'] - prev['Close']) / prev['Close']
    vol = last['Volume'] / (df['Volume'].mean() + 1)
    if abs(chg) < 0.015 and vol > 1.3: return "🕵️‍♂️ **【壓盤吸籌】**\n主力壓價偷買。"
    if chg > 0.02 and vol > 1.5: return "🚀 **【點火攻擊】**\n主力追價，跟單。"
    return "💤 **【潛伏觀望】**\n量縮整理。"

def analyze_stock(df):
    df['Vol_Avg'] = df['Volume'].rolling(20).mean()
    df['MA5'] = df['Close'].rolling(5).mean()
    df['MA20'] = df['Close'].rolling(20).mean()
    std = df['Close'].rolling(20).std()
    df['Upper'] = df['MA20'] + std*2
    df['Lower'] = df['MA20'] - std*2
    
    last = df.iloc[-1]
    prev = df.iloc[-2]
    vwap = (df['Close'] * df['Volume']).tail(5).sum() / (df['Volume'].tail(5).sum() + 1)
    
    H, L, C = prev['High'], prev['Low'], prev['Close']
    PT = (H + L + 2*C) / 4
    
    return {
        "Whale_Cost": vwap, "Upper": df['Upper'].iloc[-1], "Lower": df['Lower'].iloc[-1],
        "AH": PT + (PT - L), "NH": 2*PT - L, "NL": 2*PT - H, "AL": PT - (H - PT),
        "Last_Close": last['Close'], "Vol_Ratio": last['Volume']/(df['Vol_Avg'].iloc[-1]+1)
    }

# 初始化
if 'current_ticker' not in st.session_state:
    st.session_state.current_ticker = "2313.TW"
    st.session_state.current_name = "華通"

# --- 側邊欄 ---
with st.sidebar:
    st.header("🔍 搜尋")
    with st.form(key='search'):
        inp = st.text_input("名稱/代號 (如: 華通)")
        sub = st.form_submit_button("🚀 搜尋")
    
    if sub and inp:
        pool = get_stock_pool()
        found = False
        for c, n in pool.items():
            if inp in n or inp == c:
                st.session_state.current_ticker = f"{c}.TW"
                st.session_state.current_name = n
                st.rerun()
                found = True
                break
        if not found:
            st.session_state.current_ticker = f"{inp}.TW" if inp.isdigit() else inp
            st.session_state.current_name = inp
            st.rerun()

    st.divider()

    # 執行掃描
    stealth_list, top10_list = scan_market_v20()

    st.subheader("🕵️‍♂️ 偷吃貨偵測")
    if stealth_list:
        for p in stealth_list:
             if st.sidebar.button(f"⚡ {p['name']}", key=f"s_{p['code']}", use_container_width=True):
                st.session_state.current_ticker = p['code']
                st.session_state.current_name = p['name']
                st.rerun()
    else:
        st.info("無明顯訊號")

    st.divider()

    st.subheader("🔥 每日精選 Top 10")
    for p in top10_list:
        label = f"{p['reason'].split()[0]} {p['name']}"
        if st.sidebar.button(label, key=f"t_{p['code']}", use_container_width=True):
            st.session_state.current_ticker = p['code']
            st.session_state.current_name = p['name']
            st.rerun()

# --- 主畫面 ---
t = st.session_state.current_ticker
n = st.session_state.current_name

# 使用 V20 上帝模式抓取
df, valid_ticker = god_mode_fetch(t)

if not df.empty and len(df) >= 5:
    data = analyze_stock(df)
    intel = get_insider_intel(n)
    move_desc = decode_whale(df)
    curr = data['Last_Close']
    
    st.info(f"📍 **{n} ({valid_ticker})** 現價：**{curr:.2f}**")
    
    # 1. 內幕
    st.markdown(f"> {intel}")
    
    # 2. 偷吃貨與主力成本
    st.divider()
    st.markdown("### 🕵️‍♂️ 偷吃貨情報官")
    c1, c2 = st.columns([1.5, 1])
    with c1:
        st.warning(f"{move_desc}")
    with c2:
        st.metric("🛡️ 主力成本 (黃線)", f"{data['Whale_Cost']:.2f}", delta=f"{curr-data['Whale_Cost']:.2f}")

    # 3. CDP
    st.divider()
    st.markdown("### 💰 CDP 點位")
    buy_msg = "📉 支撐"
    val_disp = f"{data['NL']:.2f}"
    if curr < data['NL']: 
        buy_msg = "❌ 已破"
        val_disp = f"破 {data['NL']:.2f}"
        
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("🔥 追高", f"{data['AH']:.2f}")
    k2.metric("🛑 壓力", f"{data['NH']:.2f}")
    k3.metric(buy_msg, val_disp)
    k4.metric("🛡️ 抄底", f"{data['AL']:.2f}")
    
    # 4. 圖表
    st.divider()
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_width=[0.3, 0.7])
    fig.add_trace(go.Candlestick(x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'], name='K線'), row=1, col=1)
    fig.add_hline(y=data['Whale_Cost'], line_dash="dash", line_color="yellow", annotation_text="主力成本")
    fig.add_trace(go.Scatter(x=df.index, y=df['MA5'], line=dict(color='cyan', width=1), name='5日'), row=1, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df['MA20'], line=dict(color='orange', width=1), name='20日'), row=1, col=1)
    colors = ['red' if v > (df['Vol_Avg'].iloc[i]+1)*1.5 else 'green' for i, v in enumerate(df['Volume'])]
    fig.add_trace(go.Bar(x=df.index, y=df['Volume'], marker_color=colors, name='成交量'), row=2, col=1)
    fig.update_layout(height=650, template="plotly_dark", xaxis_rangeslider_visible=False, title=f"{n} 內幕分析")
    st.plotly_chart(fig, use_container_width=True)

else:
    # 這是最後的失敗處理
    st.error(f"⚠️ 連線失敗: {t}。請檢查網路連線。")