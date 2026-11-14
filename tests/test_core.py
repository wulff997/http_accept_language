import unittest

from http_accept_language import LanguageRange, parse


class ParseTests(unittest.TestCase):
    def test_empty_header(self):
        self.assertEqual(parse(""), [])

    def test_simple_tag(self):
        self.assertEqual(parse("en"), [LanguageRange("en", 1.0)])

    def test_multiple_tags_sorted_by_quality(self):
        result = parse("en;q=0.5, fr;q=0.9, de;q=0.7")
        self.assertEqual([r.tag for r in result], ["fr", "de", "en"])
        self.assertEqual([r.quality for r in result], [0.9, 0.7, 0.5])

    def test_quality_defaults_to_one(self):
        result = parse("en, fr;q=0.5")
        self.assertEqual(result[0], LanguageRange("en", 1.0))

    def test_wildcard(self):
        result = parse("en;q=0.8, *;q=0.1")
        self.assertEqual(result, [LanguageRange("en", 0.8), LanguageRange("*", 0.1)])

    def test_tag_is_lowercased(self):
        self.assertEqual(parse("EN-US"), [LanguageRange("en-us", 1.0)])

    def test_whitespace_is_tolerated(self):
        result = parse("  en ; q=0.5 , fr ")
        self.assertEqual([r.tag for r in result], ["fr", "en"])
        self.assertEqual(result[1].quality, 0.5)

    def test_malformed_quality_drops_entry(self):
        result = parse("en;q=abc, fr;q=0.5")
        self.assertEqual(result, [LanguageRange("fr", 0.5)])

    def test_out_of_range_quality_drops_entry(self):
        result = parse("en;q=1.5, fr;q=-0.1, de;q=0.5")
        self.assertEqual(result, [LanguageRange("de", 0.5)])

    def test_empty_entry_is_skipped(self):
        result = parse("en,,fr")
        self.assertEqual([r.tag for r in result], ["en", "fr"])

    def test_ties_keep_original_order(self):
        result = parse("en;q=0.5, fr;q=0.5, de;q=0.5")
        self.assertEqual([r.tag for r in result], ["en", "fr", "de"])

    def test_unknown_parameter_is_ignored(self):
        result = parse("en;level=1;q=0.5")
        self.assertEqual(result, [LanguageRange("en", 0.5)])

    def test_invalid_tag_characters_drop_entry(self):
        result = parse("en@us, fr")
        self.assertEqual(result, [LanguageRange("fr", 1.0)])

    def test_quality_zero_is_kept(self):
        result = parse("en;q=0")
        self.assertEqual(result, [LanguageRange("en", 0.0)])

    def test_equality_and_hash(self):
        self.assertEqual(LanguageRange("en", 0.5), LanguageRange("en", 0.5))
        self.assertNotEqual(LanguageRange("en", 0.5), LanguageRange("en", 0.6))
        self.assertEqual(hash(LanguageRange("en", 0.5)), hash(LanguageRange("en", 0.5)))


if __name__ == "__main__":
    unittest.main()
