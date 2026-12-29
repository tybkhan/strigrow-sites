import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

from preview_slug import preview_slug, slugify


class SlugifyTests(unittest.TestCase):
    def test_basic_name(self):
        self.assertEqual(slugify("Quality Home Renovation"),
                         "quality-home-renovation")

    def test_accents_become_ascii(self):
        self.assertEqual(slugify("Café Montréal"), "cafe-montreal")

    def test_ampersand_becomes_and(self):
        self.assertEqual(slugify("Wayne Kent & Sons"), "wayne-kent-and-sons")

    def test_punctuation_and_repeats_collapse(self):
        self.assertEqual(slugify("  A--B  Plumbing!! "), "a-b-plumbing")

    def test_apostrophe_dropped(self):
        self.assertEqual(slugify("Talbot's Heating"), "talbot-s-heating")

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            slugify("!!!")

    def test_none_raises(self):
        with self.assertRaises(ValueError):
            slugify(None)


class PreviewSlugTests(unittest.TestCase):
    def test_business_and_city(self):
        self.assertEqual(
            preview_slug("Quality Home Renovation", "Belleville"),
            "quality-home-renovation-belleville-preview")

    def test_city_optional(self):
        self.assertEqual(preview_slug("Eastern Shore Burner"),
                         "eastern-shore-burner-preview")

    def test_long_name_cut_at_word_boundary(self):
        slug = preview_slug(
            "A Very Long Business Name That Keeps Going And Going",
            "Somewhere", max_length=40)
        self.assertLessEqual(len(slug), 40)
        self.assertTrue(slug.endswith("-preview"))
        self.assertNotIn("--", slug)

    def test_too_small_max_length_raises(self):
        with self.assertRaises(ValueError):
            preview_slug("Acme", max_length=5)


if __name__ == "__main__":
    unittest.main()
