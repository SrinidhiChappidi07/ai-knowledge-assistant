import tempfile
import unittest
from pathlib import Path

from assistant.documents import load_documents, read_document, search_documents, summarize_document
from assistant.history import load_conversation, question_stats
from assistant.responder import clean_prompt, detect_intent, generate_response

DOCS = load_documents()


class AssistantTests(unittest.TestCase):
    def test_blank_rejected(self):
        with self.assertRaises(ValueError):
            clean_prompt("   ")

    def test_intents(self):
        self.assertEqual(detect_intent("summarize IT_FAQ"), "summary")
        self.assertEqual(detect_intent("history"), "history")
        self.assertEqual(detect_intent("???"), "unknown")
        self.assertEqual(detect_intent("What is the leave policy?"), "search")

    def test_sample_questions(self):
        cases = {"What is the leave policy?": "HR_Policy.txt",
                 "How many sick leave days do employees get?": "HR_Policy.txt",
                 "How do I reset my password?": "IT_FAQ.txt",
                 "When are project status reports due?": "Project_Guidelines.txt",
                 "When is Republic Day?": "Holidays.csv"}
        for question, source in cases.items():
            self.assertEqual(search_documents(question, DOCS)[0]["source"], source, question)

    def test_no_match(self):
        self.assertEqual(search_documents("Who won the cricket match?", DOCS), [])
        request = {"question": "x", "model": "demo-model", "settings": {"max_tokens": 150}}
        self.assertEqual(generate_response(request, [])["status"], "not_found")

    def test_missing_and_unsupported(self):
        with self.assertRaises(FileNotFoundError):
            summarize_document("Nothing.txt", DOCS)
        with self.assertRaises(ValueError):
            read_document(Path("image.png"))

    def test_duplicates(self):
        unique, duplicates = question_stats([{"question": "Leave policy?"},
                                             {"question": "  leave   POLICY "}])
        self.assertEqual((len(unique), duplicates), (1, 1))

    def test_bad_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "history.json"
            path.write_text("{broken")
            self.assertEqual(load_conversation(path), [])


if __name__ == "__main__":
    unittest.main()
