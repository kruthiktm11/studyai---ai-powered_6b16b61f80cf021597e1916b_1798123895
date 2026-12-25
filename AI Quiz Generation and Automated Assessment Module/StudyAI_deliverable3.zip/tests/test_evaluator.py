import unittest
from studyai_quiz.evaluator import grade_quiz

class EvaluatorTests(unittest.TestCase):
    def test_perfect_score(self):
        qs = [{"question":"Q1","correct_answer":"A","explanation":"Because"}]
        result = grade_quiz(qs, {"0":"A"})
        self.assertEqual(result["score"], 100)
        self.assertTrue(result["passed"])

    def test_wrong_and_blank_answers(self):
        qs = [{"question":"Q1","correct_answer":"A"}, {"question":"Q2","correct_answer":"B"}]
        result = grade_quiz(qs, {"0":"C", "1":None})
        self.assertEqual(result["correct"], 0)
        self.assertEqual(result["score"], 0)

if __name__ == "__main__":
    unittest.main()
