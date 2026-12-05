import streamlit as st


def apply_custom_theme():
    st.markdown(
        """
        <style>
        /* حركة التدرجات الطبية الناعمة في الخلفية */
        @keyframes medicalWaveShift {
            0% {
                background-position: 0% 35%;
            }
            50% {
                background-position: 100% 65%;
            }
            100% {
                background-position: 0% 35%;
            }
        }

        /* حركة طافية خفيفة جداً لأيقونات الخلفية الطبية */
        @keyframes medicalIconFloat {
            0%, 100% {
                transform: translateY(0px) rotate(0deg);
            }
            50% {
                transform: translateY(-8px) rotate(3deg);
            }
        }

        /* نبض هادئ لمؤشر الحالة */
        @keyframes clinicPulse {
            0%, 100% {
                transform: scale(1);
                opacity: 0.75;
            }
            50% {
                transform: scale(1.28);
                opacity: 1;
            }
        }

        /* الخلفية العامة للواجهة */
        .stApp {
            direction: rtl;
            text-align: right;
            font-family: "Segoe UI", Tahoma, "Noto Kufi Arabic", Arial, sans-serif;
            background:
                radial-gradient(circle at 12% 18%, rgba(15, 118, 110, 0.08), transparent 36%),
                radial-gradient(circle at 88% 22%, rgba(2, 132, 199, 0.07), transparent 38%),
                linear-gradient(-45deg, rgba(15, 118, 110, 0.04), rgba(240, 253, 250, 0.25), rgba(224, 242, 254, 0.22), rgba(15, 118, 110, 0.04));
            background-size: 100% 100%, 100% 100%, 280% 280%;
            animation: medicalWaveShift 20s ease-in-out infinite;
        }

        /* طبقة رموز طبية خفيفة جداً خلف المحتوى */
        .medical-bg-layer {
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: 0;
            overflow: hidden;
        }

        .medical-bg-glyph {
            position: absolute;
            font-size: 2.3rem;
            opacity: 0.055;
            user-select: none;
            animation: medicalIconFloat 11s ease-in-out infinite;
        }

        .glyph-1 { top: 14%; right: 6%; animation-delay: 0s; }
        .glyph-2 { top: 26%; left: 7%; animation-delay: 2.2s; }
        .glyph-3 { bottom: 24%; right: 8%; animation-delay: 4.1s; }
        .glyph-4 { bottom: 16%; left: 9%; animation-delay: 6.3s; }

        /* رفع محتوى التطبيق فوق طبقة الخلفية */
        .block-container {
            position: relative;
            z-index: 1;
            max-width: 920px;
            padding-top: 1.65rem;
            padding-bottom: 5.5rem;
        }

        /* كارت الهيدر الطبي */
        .clinic-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1.1rem;
            background: linear-gradient(135deg, rgba(15, 118, 110, 0.13), rgba(2, 132, 199, 0.06));
            border: 1px solid rgba(15, 118, 110, 0.26);
            border-radius: 18px;
            padding: 1.3rem 1.5rem;
            margin-bottom: 0.95rem;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.04);
        }

        .clinic-title-row {
            display: flex;
            align-items: center;
            gap: 0.65rem;
            margin-bottom: 0.35rem;
        }

        .clinic-title-row h1 {
            margin: 0;
            font-size: 1.65rem;
            font-weight: 700;
            line-height: 1.3;
        }

        .clinic-header p {
            margin: 0;
            font-size: 0.95rem;
            opacity: 0.9;
            line-height: 1.65;
        }

        .clinic-emblem {
            width: 58px;
            height: 58px;
            border-radius: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.8rem;
            background: rgba(15, 118, 110, 0.14);
            border: 1px solid rgba(15, 118, 110, 0.28);
            flex-shrink: 0;
        }

        .clinic-meta-row {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.5rem;
            margin-top: 0.75rem;
        }

        .clinic-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.28rem 0.78rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            background-color: rgba(15, 118, 110, 0.14);
            color: teal;
        }

        .clinic-tag {
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
            padding: 0.24rem 0.68rem;
            border-radius: 999px;
            font-size: 0.78rem;
            background-color: rgba(148, 163, 184, 0.14);
            border: 1px solid rgba(148, 163, 184, 0.25);
        }

        .pulse-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: teal;
            display: inline-block;
            animation: clinicPulse 2.4s ease-in-out infinite;
        }

        /* تنبيه النطاق والخصوصية */
        .scope-notice {
            display: flex;
            align-items: flex-start;
            gap: 0.65rem;
            border-right: 4px solid teal;
            background-color: rgba(15, 118, 110, 0.06);
            border-radius: 12px;
            padding: 0.8rem 1rem;
            margin-bottom: 1.15rem;
            font-size: 0.88rem;
            line-height: 1.65;
        }

        /* فقاعات الرسائل */
        [data-testid="stChatMessage"] {
            border-radius: 14px;
            padding: 0.85rem 1.05rem;
            margin-bottom: 0.7rem;
            border: 1px solid rgba(148, 163, 184, 0.22);
            transition: border-color 0.2s ease;
        }

        [data-testid="stChatMessage"]:hover {
            border-color: rgba(15, 118, 110, 0.42);
        }

        [data-testid="stChatMessage"] p,
        [data-testid="stChatMessage"] li {
            line-height: 1.75;
            font-size: 0.96rem;
        }

        /* أزرار التحكم */
        .stButton > button {
            border-radius: 10px;
            font-weight: 600;
            padding: 0.45rem 1rem;
            border: 1px solid rgba(15, 118, 110, 0.35);
            transition: all 0.2s ease;
        }

        .stButton > button:hover {
            border-color: teal;
            transform: translateY(-1px);
        }

        /* شريط إدخال الاستفسار */
        [data-testid="stChatInput"] textarea {
            direction: rtl;
            text-align: right;
            border-radius: 12px !important;
        }

        [data-testid="stChatInput"] button {
            color: teal !important;
        }

        @media (prefers-reduced-motion: reduce) {
            .stApp,
            .medical-bg-glyph,
            .pulse-dot,
            [data-testid="stChatMessage"],
            .stButton > button {
                animation: none !important;
                transition: none !important;
            }
        }
    .quick-prompts-label {
        font-size: 0.85rem;
        font-weight: 600;
        opacity: 0.85;
        margin-bottom: 0.45rem;
    }
    
    .stApp::before {
        content: "🩺   💊   📋   🕒";
        position: fixed;
        inset: 0;
        font-size: 3rem;
        letter-spacing: 5rem;
        line-height: 14rem;
        word-spacing: 6rem;
        opacity: 0.045;
        pointer-events: none;
        z-index: 0;
        overflow: hidden;
        animation: medicalIconFloat 14s ease-in-out infinite;
        }
        </style>


        """,
        unsafe_allow_html=True,
    )


def render_clinic_header(title: str, subtitle: str, notice_text: str):
    st.markdown(
        f"""
        <div class="clinic-header">
            <div>
                <div class="clinic-title-row">
                    <span aria-hidden="true" style="font-size: 1.45rem;">🏥</span>
                    <h1>{title}</h1>
                </div>
                <p>{subtitle}</p>
                <div class="clinic-meta-row">
                    <span class="clinic-badge">
                        <span class="pulse-dot"></span>
                        مساعد إداري وتنظيمي للمواعيد
                    </span>
                    <span class="clinic-tag">🦷 الأسنان</span>
                    <span class="clinic-tag">🫀 الباطنة</span>
                    <span class="clinic-tag">🛡️ التأمين والحجز</span>
                </div>
            </div>
            <div class="clinic-emblem" aria-hidden="true">🩺</div>
        </div>
        <div class="scope-notice">
            <span aria-hidden="true">ℹ️</span>
            <div>{notice_text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_quick_prompts(prompts: list[tuple[str, str]]) -> str | None:
    """
    يعرض أزرار أسئلة سريعة تحت الهيدر.
    كل عنصر في prompts عبارة عن (نص الزر المعروض, السؤال الفعلي الذي يُرسل للمساعد).
    """
    if not prompts:
        return None

    st.markdown(
        '<div class="quick-prompts-label">⚡ استفسارات سريعة:</div>',
        unsafe_allow_html=True,
    )
    cols = st.columns(len(prompts))
    selected_query = None

    for col, (label, query_text) in zip(cols, prompts):
        with col:
            if st.button(label, key=f"quick_prompt_{label}", use_container_width=True):
                selected_query = query_text

    return selected_query


def render_clear_chat_button(label: str = "🗑️ مسح المحادثة"):
    """
    يعرض زر مسح المحادثة، وعند الضغط عليه يفرغ سجل الرسائل ويعيد تحميل الصفحة.
    """
    if st.button(label, key="clear_chat_btn"):
        st.session_state.messages = []
        st.session_state.pop("pending_query", None)
        st.rerun()
