import streamlit as st

from llm_service import (
    generate_clinic_response,
    generate_clinic_response,
)
from rag_engine import (
    build_retriever,
    chunk_clinic_data,
    load_clinic_data,
    retrieve_relevant_chunks,
    extract_focused_answer,
)
from ui_theme import (
    apply_custom_theme,
    # render_disclaimer_banner,
    render_clinic_header,
    render_clear_chat_button,
    render_quick_prompts,
)

st.set_page_config(
    page_title="عيادات الشفاء التخصصية",
    page_icon="🏥",
    layout="centered",
)

apply_custom_theme()
render_clinic_header(
    title="عيادات الشفاء التخصصية",
    subtitle="مساعد إداري وتنظيمي للمواعيد",
    notice_text="هذا المساعد يوفر معلومات إدارية وتنظيمية حول مواعيد العيادة والأسعار والتخصصات."
)
# render_disclaimer_banner()
quick_items = [
    ( "🕒 المواعيد", "ما هي مواعيد عمل العيادة؟",),
    ( "💰 الأسعار", "ما هو سعر كشف دكتور الأسنان؟",),
    ( "🛡️ التأمين", "ما هي الشركات المتعاقدة مع العيادة ولها تأمين؟",),
    ( "🏥 التخصصات", "ما هي التخصصات المتاحة في العيادة؟",),
]
clicked_prompt = render_quick_prompts(quick_items)
if clicked_prompt:
    st.session_state["pending_query"] = clicked_prompt
    st.rerun()
render_clear_chat_button()


@st.cache_resource
def init_rag_system():
    raw_text = load_clinic_data("data/clinic_info.md")
    chunks = chunk_clinic_data(raw_text)
    vectorizer, chunk_vectors = build_retriever(chunks)
    return chunks, vectorizer, chunk_vectors


chunks, vectorizer, chunk_vectors = init_rag_system()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("اكتب استفسارك الإداري أو الخاص بالمواعيد...")
user_query = st.session_state.pop("pending_query", None) or prompt

if user_query:
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    relevant_chunks = retrieve_relevant_chunks(
        user_query, vectorizer, chunk_vectors, chunks, top_k=5, min_score=0.0
    )

    # try:
    #     client = get_llm_client()
    #     reply = generate_clinic_response(user_query, relevant_chunks, client=client)
    # except Exception:
    reply = generate_clinic_response(user_query, relevant_chunks)
    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.markdown(reply)
