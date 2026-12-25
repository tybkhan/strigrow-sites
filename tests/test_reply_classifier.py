import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

from reply_classifier import classify


class ReplyClassifierTests(unittest.TestCase):
    def test_stop_is_opt_out(self):
        self.assertEqual(classify("STOP"), ("opt_out", "do_not_contact"))

    def test_opt_out_beats_polite_words(self):
        # "Thanks, but stop" must never be treated as interested.
        self.assertEqual(classify("Thanks, but please stop texting me")[0],
                         "opt_out")

    def test_remove_me_is_opt_out(self):
        self.assertEqual(classify("Remove me from your list")[0], "opt_out")

    def test_wrong_number_closes(self):
        self.assertEqual(classify("Wrong number"), ("wrong_number", "close"))

    def test_not_interested_beats_yes(self):
        self.assertEqual(classify("Yes I got it, not interested")[0],
                         "not_interested")

    def test_no_thanks_closes(self):
        self.assertEqual(classify("No thanks")[0], "not_interested")

    def test_already_have_website_closes(self):
        self.assertEqual(classify("We already have a website")[0],
                         "not_interested")

    def test_sure_send_it_is_interested(self):
        self.assertEqual(classify("Sure, send it over"),
                         ("interested", "reply"))

    def test_how_much_is_interested(self):
        self.assertEqual(classify("How much does it cost?")[0], "interested")

    def test_plain_question_replies(self):
        self.assertEqual(classify("Who is this?"), ("question", "reply"))

    def test_unknown_goes_to_human(self):
        self.assertEqual(classify("My cousin does that for us"),
                         ("unclear", "review_manually"))

    def test_empty_goes_to_human(self):
        self.assertEqual(classify("  "), ("unclear", "review_manually"))


if __name__ == "__main__":
    unittest.main()
