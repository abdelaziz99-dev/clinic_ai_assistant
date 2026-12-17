import re
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CLINIC_DATA_PATH = BASE_DIR / "data" / "clinic_info.md"


def load_clinic_data(file_path: str | Path | None = None) -> str:
    """Load clinic data from a text file using a path relative to this module when needed."""
    target_path = Path(file_path) if file_path is not None else DEFAULT_CLINIC_DATA_PATH
    if not target_path.is_absolute():
        target_path = BASE_DIR / target_path

    if not target_path.exists():
        raise FileNotFoundError(f"File not found: {target_path}")

    with open(target_path, "r", encoding="utf-8") as file:
        clinic_data = file.read()

    if not clinic_data.strip():
        raise ValueError("File is empty")

    return clinic_data


def chunk_clinic_data(markdown_text):
    """
    Chunk the clinic data into smaller pieces.

    Args:
        markdown_text (str): The clinic data in markdown format.

    Returns:
        list: A list of text chunks.
    """
    chunks = []
    sentences = markdown_text.split("## ")
    for sentence in sentences:
        cleaned = sentence.lstrip("#").strip()
        if cleaned:
            chunks.append(cleaned)
    return chunks


def build_retriever(chunks):
    """
    Build a retriever using TF-IDF vectorization.

    Args:
        chunks (list): A list of text chunks.

    Returns:
        tuple: A tuple containing the TF-IDF vectorizer and the TF-IDF matrix.
    """
    vectorizer = TfidfVectorizer()
    chunk_vectors = vectorizer.fit_transform(chunks)
    return vectorizer, chunk_vectors


def retrieve_relevant_chunks(
    query, vectorizer, chunk_vectors, chunks, top_k=4, min_score=0.0
):
    """
    Retrieve the most relevant chunks based on the query.

    Args:
        query (str): The user query.
        vectorizer (TfidfVectorizer): The TF-IDF vectorizer.
        chunk_vectors (sparse matrix): The TF-IDF matrix of chunks.
        chunks (list): A list of text chunks.
        top_k (int): Number of top relevant chunks to retrieve.
        min_score (float): Minimum similarity score for a chunk to be considered relevant.

    Returns:
        list: A list of the most relevant text chunks.
    """
    relevant_chunks = []
    query_vector = vectorizer.transform([query])
    similarities = cosine_similarity(query_vector, chunk_vectors).flatten()
    top_indices = similarities.argsort()[-top_k:][::-1]
    for i in top_indices:
        if similarities[i] >= min_score:
            relevant_chunks.append(chunks[i])
    return relevant_chunks


def _normalize_ar(text: str) -> str:
    replacements = {
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ى": "ي",
        "ة": "ه",
        "ؤ": "و",
        "ئ": "ي",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text.lower()


def extract_focused_answer(query: str, relevant_chunks: list[str]) -> str:
    not_found_msg = "عذراً، هذه المعلومة غير متوفرة في بيانات العيادة المتاحة."
    if not relevant_chunks:
        return not_found_msg

    norm_query = _normalize_ar(query)
    norm_query = _normalize_ar(query)

    medical_disclaimer_msg = (
        "عذراً، هذا المساعد مخصص للاستفسارات الإدارية والتنظيمية والمواعيد فقط، "
        "ولا يقدّم استشارات طبية أو تشخيصاً أو وصف أدوية. يُرجى استشارة الطبيب المختص."
    )

    medical_keywords = {
        "الم",
        "الام",
        "وجع",
        "يوجعني",
        "مسكن",
        "دواء",
        "ادويه",
        "علاج",
        "تشخيص",
        "اعراض",
        "مرض",
        "امراض",
        "ضرس",
        "صداع",
        "مغص",
        "سخونيه",
        "حراره",
        "التهاب",
        "جرعه",
        "روشته",
        "مضاد",
        "كحه",
        "برد",
        "ضغط",
        "سكر",
    }
    admin_override_keywords = {
        "سعر",
        "اسعار",
        "مواعيد",
        "موعد",
        "حجز",
        "تامين",
        "شركات",
        "عنوان",
        "رقم",
        "تخصص",
        "تخصصات",
        "تحضير",
        "تحضيرات",
        "تحضرات",
    }

    query_words = {w.strip("؟?.,،:؛!()[]{}\"'ـ-") for w in norm_query.split()}
    if (query_words & medical_keywords) and not (query_words & admin_override_keywords):
        return medical_disclaimer_msg

    stop_words = {
        "ما",
        "هي",
        "هو",
        "ماهو",
        "ماهي",
        "في",
        "ف",
        "العياده",
        "عيادات",
        "الشفاء",
        "التخصصيه",
        "عن",
        "من",
        "الي",
        "هل",
        "كم",
        "بكام",
        "متي",
        "اين",
        "كيف",
        "دكتور",
        "و",
        "لها",
        "مع",
    }
    tokens = [
        w.strip("؟?.,،:؛!()[]{}\"'ـ-")
        for w in norm_query.split()
        if len(w.strip("؟?.,،:؛!()[]{}\"'ـ-")) > 1
        and w.strip("؟?.,،:؛!()[]{}\"'ـ-") not in stop_words
    ]
    if not tokens:
        return not_found_msg

    is_price_q = any(k in norm_query for k in ("سعر", "اسعار", "تكلفه", "جنيه", "بكام"))
    is_ins_q = any(
        k in norm_query for k in ("تامين", "شركه", "شركات", "متعاقده", "تعاقد")
    )
    is_schedule_q = any(
        k in norm_query
        for k in ("مواعيد", "موعد", "ايام", "يوم", "ساعات", "ساعه", "عمل")
    )
    is_specialty_q = any(k in norm_query for k in ("تخصص", "تخصصات", "اقسام", "قسم"))

    is_contact_q = any(
        k in norm_query
        for k in ("رقم", "ارقام", "تواصل", "اتصال", "تليفون", "هاتف", "استقبال", "حجز")
    )

    ignored_prefixes = (
        "معلومات عامه",
        "خصوصيه البيانات",
        "الحجز والتامين والسياسات",
        "طرق الحجز",
    )
    matched = []

    for chunk in relevant_chunks:
        protected = chunk.replace("د.", "د__DOT__")
        parts = re.split(r"\n|•|\s+-\s+|\.", protected)
        for raw_part in parts:
            part = raw_part.replace("د__DOT__", "د.").strip(" -•*#\t،")
            if not part or part.startswith("[معلومة"):
                continue
            norm_part = _normalize_ar(part)
            if any(norm_part.startswith(p) for p in ignored_prefixes):
                continue

            is_prep_q = any(
                k in norm_query
                for k in (
                    "تحضيرات",
                    "تحضير",
                    "تحضيراته",
                    "سونار",
                    "صيام",
                    "تجهيزات",
                    "صوم",
                    "تجهيز",
                )
            )

            if is_price_q:
                if (
                    "تحضيرات" in norm_part
                    or norm_part.startswith("التنبيه العام")
                    or norm_part.startswith("تنبيه عام")
                ):
                    continue
                if any(k in norm_part for k in ("سعر", "جنيه", "تكلفه")):
                    if ("اسنان" in norm_query or "ساره" in norm_query) and (
                        "باطنه" in norm_part
                        or "كريم" in norm_part
                        or "400" in norm_part
                    ):
                        continue
                    if ("باطنه" in norm_query or "كريم" in norm_query) and (
                        "اسنان" in norm_part
                        or "ساره" in norm_part
                        or "300" in norm_part
                    ):
                        continue
                    if part not in matched:
                        matched.append(part)

            elif is_ins_q:
                if any(k in norm_part for k in ("تامين", "شركه", "شركات", "متعاقده")):
                    if part not in matched:
                        matched.append(part)

            # elif is_schedule_q:
            #     if "اسئله شائعه" in norm_part or "تحضيرات" in norm_part:
            #         continue
            #     asks_specific_doctor_or_dept = any(
            #         k in norm_query
            #         for k in ("دكتور", "طبيب", "ساره", "كريم", "اسنان", "باطنه")
            #     )
            #     if "ساعات العمل" in norm_part or "مواعيد العمل" in norm_part:
            #         if not asks_specific_doctor_or_dept and part not in matched:
            #             matched.append(part)
            #     elif "ساعات التواجد" in norm_part or "ايام وساعات" in norm_part:
            #         if asks_specific_doctor_or_dept:
            #             if ("اسنان" in norm_query or "ساره" in norm_query) and (
            #                 "باطنه" in norm_part or "كريم" in norm_part
            #             ):
            #                 continue
            #             if ("باطنه" in norm_query or "كريم" in norm_query) and (
            #                 "اسنان" in norm_part or "ساره" in norm_part
            #             ):
            #                 continue
            #             if part not in matched:
            #                 matched.append(part)

            elif is_schedule_q:
                if "اسئله شائعه" in norm_part or "تحضيرات" in norm_part:
                    continue
                asks_dental = any(k in norm_query for k in ("اسنان", "ساره"))
                asks_internal = any(k in norm_query for k in ("باطنه", "كريم"))
                asks_specific_doctor_or_dept = (
                    asks_dental
                    or asks_internal
                    or any(k in norm_query for k in ("دكتور", "طبيب"))
                )

                if asks_dental and any(
                    bad in norm_part
                    for bad in (
                        "باطنه",
                        "كريم",
                        "السبت",
                        "الاثنين",
                        "الاربعاء",
                        "5:00",
                        "9:00",
                    )
                ):
                    continue

                if asks_internal and any(
                    bad in norm_part
                    for bad in (
                        "اسنان",
                        "ساره",
                        "الاحد",
                        "الثلاثاء",
                        "الخميس",
                        "2:00",
                        "8:00",
                    )
                ):
                    continue

                if "ساعات العمل" in norm_part or "مواعيد العمل" in norm_part:
                    if not asks_specific_doctor_or_dept and part not in matched:
                        matched.append(part)
                elif "ساعات التواجد" in norm_part or "ايام وساعات" in norm_part:
                    if asks_specific_doctor_or_dept and part not in matched:
                        matched.append(part)
                elif any(k in norm_part for k in ("مواعيد العمل", "مواعيد")):
                    if not asks_specific_doctor_or_dept and part not in matched:
                        matched.append(part)

                # elif any(k in norm_part for k in ("مواعيد", "مواعيد العمل")):
                #     if not asks_specific_doctor_or_dept and part not in matched:
                #         matched.append(part)

            elif is_specialty_q:
                if "الطبيب والدرجه" in norm_part or "الطبيب والدرجة" in part:
                    continue
                if any(
                    k in norm_part
                    for k in ("التخصصات المتاحه", "تخصصات متاحه", "التخصصات")
                ):
                    if part not in matched:
                        matched.append(part)

            elif is_prep_q:
                if (
                    "تحضيرات" in norm_part
                    or "تحضير" in norm_part
                    or "صيام" in norm_part
                ):
                    if ("باطنه" in norm_query or "كريم" in norm_query) and (
                        "اسنان" in norm_part
                        or "ساره" in norm_part
                        or "حساسيه" in norm_part
                    ):
                        continue
                    if ("اسنان" in norm_query or "ساره" in norm_query) and (
                        "باطنه" in norm_part
                        or "كريم" in norm_part
                        or "سونار" in norm_part
                    ):
                        continue
                    if part not in matched:
                        matched.append(part)

            elif is_contact_q:
                if any(
                    bad in norm_part
                    for bad in ("اسئلة عامه", "اوقات الذروة", "مصعد", "تاكيد الموعد")
                ):
                    continue
                if any(
                    k in norm_part
                    for k in (
                        "022",
                        "010",
                        "استقبال",
                        "حجز",
                        "تواصل",
                        "اتصال",
                        "تليفون",
                        "هاتف",
                        "رقم",
                        "ارقام",
                    )
                ):
                    if part not in matched:
                        matched.append(part)

            else:
                part_words = {w.strip("؟?.,،:؛!()[]{}\"'ـ-") for w in norm_part.split()}
                if any(t in part_words for t in tokens if len(t) > 2):
                    if part not in matched:
                        matched.append(part)

    if not matched:
        return not_found_msg

    return "\n".join(f"• {item}" for item in matched)
