import unittest

from lektor_plandalf import render, settings


class Tests(unittest.TestCase):
    def test_settings(self):
        self.assertEqual(settings({}), ("admin.plandalf.dev", "live", False))
        for bad in (
            "x",
            "plandalf.dev",
            ".plandalf.dev",
            "x.plandalf.dev/",
            "a\n.plandalf.dev",
            'a".plandalf.dev',
        ):
            with self.assertRaises(ValueError):
                settings({"host": bad})

    def test_bad(self):
        for slug in (None, "", "../x", "x y", "https://a/", "https://user@a/b", "<b>"):
            with self.assertRaises(ValueError):
                render("buy", slug, "live", {})
        for key in ("timer", "align", "mode", "frame", "size"):
            with self.assertRaises(ValueError):
                render("buy", "x", "live", {key: '" onload="'})

    def test_elements(self):
        html = render(
            "buy",
            "https://shop.test/o/abc-1/?q=x",
            "test",
            {"label": "<b>", "css": '"', "timer": "end", "align": "center"},
        )
        for token in (
            'present="abc-1"',
            'mode="test"',
            "&lt;b&gt;",
            'class="&quot;"',
            'apply-promo="end"',
            "text-align:center",
        ):
            self.assertIn(token, html)
        self.assertIn('mount="a"', render("checkout", "a", "live", {}))
        self.assertNotIn("margin", render("timer", "spring", "live", {"frame": "bar"}))
