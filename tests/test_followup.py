import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from followup import Enquiry, band, build_plan, clean_email, score

NOW = datetime(2026, 12, 25, 10, 0, tzinfo=timezone.utc)


class FollowupTests(unittest.TestCase):
    def test_clean_email(self):
        self.assertEqual(clean_email(" A@Example.COM "), "a@example.com")
        self.assertEqual(clean_email("not-an-email"), "")

    def test_hot_viewing_scores_high(self):
        enquiry = Enquiry("Sam", "sam@example.com", "+441234", "REF1",
                          "Can I book a viewing today?", NOW)
        self.assertGreaterEqual(score(enquiry, NOW), 60)
        self.assertEqual(band(score(enquiry, NOW)), "hot")

    def test_plan_sorts_hot_first(self):
        cold = Enquiry("Jo", "jo@example.com", "", "", "Details please", NOW)
        hot = Enquiry("Sam", "sam@example.com", "+441234", "REF1",
                      "Urgent viewing today", NOW)
        plan = build_plan([cold, hot], NOW)
        self.assertEqual(plan[0]["name"], "Sam")
        self.assertIn("REF1", plan[0]["draft_message"])


if __name__ == "__main__":
    unittest.main()
