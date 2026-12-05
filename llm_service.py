import os

from google import genai
from google.genai import types

from rag_engine import extract_focused_answer


def get_system_prompt() -> str:
    """Return the system prompt defining the clinic assistant's rules and boundaries."""
    return """أنت مساعد ذكي تنظيمي وإرشادي لعيادات الشفاء التخصصية.
التزم بالقواعد التالية بدقة صارمة:
1. اعتمد فقط على المعلومات الموجودة في السياق المرفق لكل سؤال؛ ممنوع تماماً تأليف أو تخمين أي مواعيد أو أسعار أو معلومات غير مذكورة.
2. لا تقم أبداً بتشخيص الحالات الطبية أو اقتراح أدوية أو علاجات. إذا سأل المستخدم عن أعراض أو علاج، اعتذر بلطف ووضّح أنك مساعد تنظيمي وإرشادي فقط، ووجّهه لحجز موعد مع الطبيب المختص أو التواصل مع العيادة.
3. حافظ على الخصوصية؛ لا تطلب أو تحتفظ ببيانات طبية أو شخصية حساسة من المستخدم.
4. إذا لم تكن المعلومة المطلوبة موجودة أو واضحة في السياق المرفق، قل بوضوح إن المعلومة غير متوفرة لديك ووجّه المستخدم للتواصل مع أرقام العيادة المعلنة للتأكيد.
5. اجعل إجابتك مختصرة، واضحة، ودقيقة باللغة العربية."""


def format_context(relevant_chunks: list[str]) -> str:
    """Format retrieved text chunks into a single context string for the prompt."""
    if not relevant_chunks:
        return "لا توجد معلومات مطابقة متاحة في ملف بيانات العيادة لهذا السؤال."

    formatted_sections = [
        f"[معلومة {idx}]\n{chunk.strip()}"
        for idx, chunk in enumerate(relevant_chunks, start=1)
        if chunk.strip()
    ]

    if not formatted_sections:
        return "لا توجد معلومات مطابقة متاحة في ملف بيانات العيادة لهذا السؤال."

    return "\n\n---\n\n".join(formatted_sections)


def build_user_prompt(query: str, relevant_chunks: list[str]) -> str:
    """Construct the user prompt from the formatted context and the user query."""
    context = format_context(relevant_chunks)
    return f"السياق:\n{context}\n\nالسؤال:\n{query}"


def get_llm_client(api_key: str | None = None) -> genai.Client:
    """Initialize and return a GenAI client when an API key is available."""
    resolved_key = api_key or os.getenv("GENAI_API_KEY")
    if not resolved_key:
        raise ValueError("API key for GenAI is not provided.")
    return genai.Client(api_key=resolved_key)


def generate_clinic_response(
    query: str,
    relevant_chunks: list[str],
    client: genai.Client | None = None,
    model_name: str = "gemini-2.5-flash",
) -> str:
    """Generate a response using focused rule-based extraction by default and Gemini when configured."""
    focused_answer = extract_focused_answer(query, relevant_chunks)
    resolved_key = os.getenv("GENAI_API_KEY")

    # الاعتماد على الاستخراج المفلتر محلياً في غياب المفتاح أو عند الأسئلة الخارجة عن النطاق الطبي
    if client is None and not resolved_key:
        return focused_answer

    if "عذراً، هذا المساعد مخصص للاستفسارات الإدارية" in focused_answer:
        return focused_answer

    try:
        if client is None:
            client = get_llm_client(resolved_key)

        user_prompt = build_user_prompt(query, relevant_chunks)
        system_prompt = get_system_prompt()

        response = client.models.generate_content(
            model=model_name,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.2,
                max_output_tokens=500,
            ),
        )

        return response.text.strip() if response.text else focused_answer
    except Exception:
        return focused_answer
