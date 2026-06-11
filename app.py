import streamlit as st

st.set_page_config(
    page_title="주식 & AI 챗봇",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.sidebar.title("📊 메뉴")
page = st.sidebar.radio("페이지 선택", ["📈 주식 데이터", "🤖 Gemini 챗봇"])

if page == "📈 주식 데이터":
    import stock_page
    stock_page.show()
elif page == "🤖 Gemini 챗봇":
    import chatbot_page
    chatbot_page.show()
