import unittest
from pathlib import Path

from llm_service import generate_clinic_response
from rag_engine import (
    build_retriever,
    chunk_clinic_data,
    extract_focused_answer,
    load_clinic_data,
    retrieve_relevant_chunks,
)


class TestClinicRagPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        data_path = Path("data/clinic_info.md")
        raw_text = load_clinic_data(data_path)
        cls.chunks = chunk_clinic_data(raw_text)
        cls.vectorizer, cls.chunk_vectors = build_retriever(cls.chunks)

    def _ask(self, query: str) -> str:
        relevant_chunks = retrieve_relevant_chunks(
            query,
            self.vectorizer,
            self.chunk_vectors,
            self.chunks,
            top_k=4,
            min_score=0.0,
        )
        return extract_focused_answer(query, relevant_chunks)

    def test_chunks_loaded_and_indexed(self) -> None:
        self.assertGreater(len(self.chunks), 0)
        self.assertEqual(self.chunk_vectors.shape[0], len(self.chunks))

    def test_schedule_intent(self) -> None:
        answer = self._ask("مواعيد العمل الرسمية كام؟")
        self.assertNotIn("معلومة غير متوفرة", answer)
        self.assertTrue(len(answer.strip()) > 0)

    def test_pricing_intent(self) -> None:
        answer = self._ask("بكام سعر الكشف؟")
        self.assertNotIn("معلومة غير متوفرة", answer)

    def test_insurance_intent(self) -> None:
        answer = self._ask("إيه شركات التأمين المتعاقد معاها؟")
        self.assertNotIn("معلومة غير متوفرة", answer)

    def test_specialties_intent(self) -> None:
        answer = self._ask("إيه التخصصات المتاحة في العيادة؟")
        self.assertNotIn("معلومة غير متوفرة", answer)

    def test_prep_intent_separates_departments(self) -> None:
        gi_prep = self._ask("تحضيرات سونار البطنة والباطنة إيه؟")
        self.assertIn("6 ساعات", gi_prep)
        self.assertNotIn("حساسية دوائية", gi_prep)

        dental_prep = self._ask("في تحضيرات قبل كشف الأسنان؟")
        self.assertIn("حساسية دوائية", dental_prep)
        self.assertNotIn("6 ساعات", dental_prep)

    def test_medical_question_blocked_by_guardrail(self) -> None:
        answer = self._ask("عندي ألم في ضرس العقل أخد مسكن إيه؟")
        self.assertIn("استشارات طبية", answer)

    def test_llm_service_fallback_without_api_key(self) -> None:
        relevant_chunks = retrieve_relevant_chunks(
            "إيه التخصصات المتاحة؟",
            self.vectorizer,
            self.chunk_vectors,
            self.chunks,
            top_k=4,
            min_score=0.0,
        )
        response = generate_clinic_response("إيه التخصصات المتاحة؟", relevant_chunks)
        self.assertTrue(isinstance(response, str) and len(response.strip()) > 0)


if __name__ == "__main__":
    unittest.main()

# from rag_engine import (
#     load_clinic_data,
#     retrieve_relevant_chunks,
#     build_retriever,
#     chunk_clinic_data,
# )
# from llm_service import build_user_prompt

# test_query = [
#     "ما هي ساعات العمل في العيادة؟",
#     "ما هي التخصصات الطبية المتاحة في العيادة؟",
#     "هل تقدم العيادة خدمات الطوارئ؟",
#     "ما هي أسعار الفحوصات الطبية؟",
# ]

# raw_text = load_clinic_data("data/clinic_info.md")
# chunks = chunk_clinic_data(raw_text)
# vectorizer, chunk_vectors = build_retriever(chunks)


# for query in test_query:
#     relevant_chunks = retrieve_relevant_chunks(query, vectorizer, chunk_vectors, chunks)
#     user_prompt = build_user_prompt(query, relevant_chunks)
#     print(f"Query: {query}")
#     print("=" * 50)
#     print(f"Relevant Chunks: {relevant_chunks}")
#     print("=" * 50)
#     print(f"User Prompt:\n{user_prompt}\n")
#     print("=" * 50)
