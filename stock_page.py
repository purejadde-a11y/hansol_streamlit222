import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

STOCKS = {
    "애플 (AAPL)": "AAPL",
    "마이크로소프트 (MSFT)": "MSFT",
    "엔비디아 (NVDA)": "NVDA",
    "구글 (GOOGL)": "GOOGL",
    "아마존 (AMZN)": "AMZN",
    "메타 (META)": "META",
    "테슬라 (TSLA)": "TSLA",
    "삼성전자 (005930.KS)": "005930.KS",
    "SK하이닉스 (000660.KS)": "000660.KS",
    "NAVER (035420.KS)": "035420.KS",
}


@st.cache_data(ttl=300)
def fetch_stock_summary():
    rows = []
    for name, ticker in STOCKS.items():
        try:
            info = yf.Ticker(ticker).fast_info
            rows.append({
                "종목명": name,
                "티커": ticker,
                "현재가": round(info.last_price, 2) if info.last_price else None,
                "전일종가": round(info.previous_close, 2) if info.previous_close else None,
                "시가총액 (B)": round(info.market_cap / 1e9, 2) if info.market_cap else None,
                "52주 최고": round(info.year_high, 2) if info.year_high else None,
                "52주 최저": round(info.year_low, 2) if info.year_low else None,
            })
        except Exception:
            rows.append({"종목명": name, "티커": ticker})
    df = pd.DataFrame(rows)
    if "현재가" in df.columns and "전일종가" in df.columns:
        df["등락률 (%)"] = ((df["현재가"] - df["전일종가"]) / df["전일종가"] * 100).round(2)
    return df


@st.cache_data(ttl=300)
def fetch_history(ticker, period):
    return yf.Ticker(ticker).history(period=period)


def show():
    st.title("📈 주식 데이터 대시보드")
    st.markdown("글로벌 & 국내 주요 10개 종목의 실시간 주가 정보")

    with st.spinner("주식 데이터를 불러오는 중..."):
        df = fetch_stock_summary()

    # 요약 카드
    if "등락률 (%)" in df.columns:
        up = (df["등락률 (%)"] > 0).sum()
        down = (df["등락률 (%)"] < 0).sum()
        col1, col2, col3 = st.columns(3)
        col1.metric("전체 종목", len(df))
        col2.metric("상승", f"{up}개", delta=f"+{up}")
        col3.metric("하락", f"{down}개", delta=f"-{down}", delta_color="inverse")

    st.markdown("---")
    st.subheader("📋 종목 현황표")

    def color_change(val):
        if pd.isna(val):
            return ""
        color = "color: #e74c3c" if val < 0 else "color: #27ae60"
        return color

    styled = df.style.applymap(color_change, subset=["등락률 (%)"] if "등락률 (%)" in df.columns else [])
    st.dataframe(styled, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("📊 개별 종목 차트")

    col_left, col_right = st.columns([1, 3])
    with col_left:
        selected_name = st.selectbox("종목 선택", list(STOCKS.keys()))
        period = st.selectbox("기간", ["1mo", "3mo", "6mo", "1y", "2y"], index=2,
                              format_func=lambda x: {"1mo": "1개월", "3mo": "3개월", "6mo": "6개월",
                                                     "1y": "1년", "2y": "2년"}[x])
        chart_type = st.radio("차트 유형", ["캔들스틱", "라인"])

    ticker = STOCKS[selected_name]

    with col_right:
        with st.spinner("차트 데이터 로딩 중..."):
            hist = fetch_history(ticker, period)

        if hist.empty:
            st.warning("데이터를 불러올 수 없습니다.")
        else:
            if chart_type == "캔들스틱":
                fig = go.Figure(data=[go.Candlestick(
                    x=hist.index,
                    open=hist["Open"], high=hist["High"],
                    low=hist["Low"], close=hist["Close"],
                    increasing_line_color="#27ae60",
                    decreasing_line_color="#e74c3c",
                )])
            else:
                fig = go.Figure(data=[go.Scatter(
                    x=hist.index, y=hist["Close"],
                    mode="lines", line=dict(color="#3498db", width=2),
                )])

            fig.update_layout(
                title=f"{selected_name} 주가 차트",
                xaxis_title="날짜",
                yaxis_title="가격",
                height=400,
                xaxis_rangeslider_visible=False,
                template="plotly_white",
            )
            st.plotly_chart(fig, use_container_width=True)

            # 거래량
            vol_fig = px.bar(hist, x=hist.index, y="Volume",
                             title="거래량", color_discrete_sequence=["#95a5a6"])
            vol_fig.update_layout(height=200, showlegend=False, template="plotly_white")
            st.plotly_chart(vol_fig, use_container_width=True)

    st.markdown("---")
    st.subheader("📉 등락률 비교")
    if "등락률 (%)" in df.columns:
        bar_df = df.dropna(subset=["등락률 (%)"]).sort_values("등락률 (%)")
        colors = ["#e74c3c" if v < 0 else "#27ae60" for v in bar_df["등락률 (%)"]]
        fig2 = go.Figure(go.Bar(
            x=bar_df["등락률 (%)"], y=bar_df["티커"],
            orientation="h",
            marker_color=colors,
            text=bar_df["등락률 (%)"].apply(lambda x: f"{x:+.2f}%"),
            textposition="outside",
        ))
        fig2.update_layout(height=400, template="plotly_white", xaxis_title="등락률 (%)")
        st.plotly_chart(fig2, use_container_width=True)
