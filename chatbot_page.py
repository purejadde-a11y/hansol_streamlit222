import streamlit as st
import google.generativeai as genai

SYSTEM_PROMPT = """당신은 주식 및 금융 전문 AI 어시스턴트입니다.
사용자의 질문에 친절하고 명확하게 답변하세요.
주식, 투자, 경제, 금융 관련 질문에 특히 전문적으로 답변하세요.
한국어로 답변하되, 사용자가 영어로 질문하면 영어로 답변하세요."""


def get_api_key() -> str:
    """st.secrets에서 API 키를 읽어옴 (Streamlit Cloud 배포 시 사용)."""
    try:
        return st.secrets["GEMINI_API_KEY"]
    except (KeyError, FileNotFoundError):
        return ""


def get_model(api_key: str):
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=SYSTEM_PROMPT,
    )


def show():
    st.title("🤖 Gemini AI 챗봇")
    st.markdown("Gemini AI와 주식 및 금융 관련 대화를 나눠보세요.")

    api_key = get_api_key()

    if not api_key:
        st.error("⚠️ Gemini API 키가 설정되지 않았습니다.")
        st.info(
            "Streamlit Cloud 배포 시: App Settings → Secrets에 `GEMINI_API_KEY`를 추가하세요.\n\n"
            "로컬 실행 시: `.streamlit/secrets.toml` 파일에 `GEMINI_API_KEY = \"AIza...\"` 를 추가하세요."
        )
        return

    # 채팅 히스토리 초기화
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "chat_session" not in st.session_state:
        st.session_state.chat_session = None

    # 채팅 세션 생성
    if st.session_state.chat_session is None:
        try:
            model = get_model(api_key)
            st.session_state.chat_session = model.start_chat(history=[])
        except Exception as e:
            st.error(f"API 연결 오류: {e}")
            return

    # 상단 버튼
    col1, col2 = st.columns([6, 1])
    with col2:
        if st.button("🗑️ 초기화", use_container_width=True):
            st.session_state.messages = []
            try:
                model = get_model(api_key)
                st.session_state.chat_session = model.start_chat(history=[])
            except Exception:
                pass
            st.rerun()

    st.markdown("---")

    # 빠른 질문 버튼
    st.markdown("**💡 빠른 질문:**")
    quick_cols = st.columns(4)
    quick_questions = [
        "📈 현재 주목할 만한 투자 전략은?",
        "💹 ETF 투자란 무엇인가요?",
        "🏦 포트폴리오 분산 방법",
        "📊 PER, PBR 지표 설명",
    ]
    for i, q in enumerate(quick_questions):
        if quick_cols[i].button(q, use_container_width=True):
            st.session_state["quick_input"] = q

    st.markdown("---")

    # 대화 내용 표시
    with st.container():
        if not st.session_state.messages:
            st.info("👋 안녕하세요! 주식, 투자, 금융에 관해 무엇이든 질문해보세요.")
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"], avatar="🧑" if msg["role"] == "user" else "🤖"):
                st.markdown(msg["content"])

    # 입력
    default_input = st.session_state.pop("quick_input", "")
    user_input = st.chat_input("메시지를 입력하세요...", key="chat_input")

    if not user_input and default_input:
        user_input = default_input

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(user_input)

        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Gemini가 답변 중..."):
                try:
                    response = st.session_state.chat_session.send_message(user_input)
                    answer = response.text
                except Exception as e:
                    answer = f"❌ 오류가 발생했습니다: {e}"

            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})

    # 사이드바 대화 통계
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 💬 대화 현황")
    total = len(st.session_state.get("messages", []))
    st.sidebar.markdown(f"총 메시지: **{total}개**")
