import streamlit as st
import yfinance as yf
import plotly.express as px
import requests
from bs4 import BeautifulSoup
from datetime import datetime

# 1. 페이지 기본 설정
st.set_page_config(page_title="원장님 전용 통합 대시보드", layout="wide")
st.title("📊 실시간 주식 & 경제 뉴스 통합 대시보드")
st.markdown("---")

# 2. 사이드바 - 종목 및 기간 설정
st.sidebar.header("⚙️ 설정")
tickers = st.sidebar.multiselect(
    "분석할 종목", 
    ["QQQ", "QQQM", "SOXX", "SCHD", "AAPL", "NVDA"], 
    default=["QQQ", "SOXX", "SCHD"]
)
days = st.sidebar.slider("조회 기간(일)", min_value=7, max_value=365, value=30)

# ==========================================
# [영역 1] 금융 데이터 시각화 (기존 로직)
# ==========================================
if tickers:
    st.subheader("📈 실시간 ETF 및 주식 추이")
    cols = st.columns(len(tickers))
    
    for i, ticker in enumerate(tickers):
        stock = yf.Ticker(ticker)
        data = stock.history(period=f"{days}d")
        
        if not data.empty:
            current_price = float(data['Close'].iloc[-1])
            prev_price = float(data['Close'].iloc[-2])
            delta = current_price - prev_price
            
            with cols[i]:
                st.metric(label=f"{ticker} 현재가", value=f"${current_price:.2f}", delta=f"{delta:.2f}")
            
            plot_data = data.reset_index()
            fig = px.line(plot_data, x='Date', y='Close', title=f"{ticker} 추이", color_discrete_sequence=['#deff9a'])
            fig.update_layout(template="plotly_dark", margin=dict(l=0, r=0, t=40, b=0))
            st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("종목을 하나 이상 선택해 주십시오.")

st.markdown("---")

# ==========================================
# [영역 2] 웹 크롤링을 통한 실시간 뉴스 수집
# ==========================================
st.subheader("📰 실시간 네이버 경제 주요 뉴스")

url = "https://news.naver.com/section/101"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

try:
    # 네이버 서버에 접속하여 데이터 가져오기
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")
    headlines = soup.select("a.sa_text_title")
    
    if headlines:
        # 가져온 기사 중 상위 10개만 화면에 출력
        for index, article in enumerate(headlines[:10], start=1):
            title = article.get_text().strip()
            # a 태그 안에 있는 href(클릭 시 이동할 주소) 속성을 추출합니다.
            link = article['href'] 
            
            # 마크다운 문법을 사용하여 텍스트에 하이퍼링크를 입힙니다.
            st.markdown(f"**{index}.** [{title}]({link})")
    else:
        st.info("현재 뉴스를 불러올 수 없습니다.")
except Exception as e:
    st.error(f"뉴스 수집 중 오류가 발생했습니다: {e}")