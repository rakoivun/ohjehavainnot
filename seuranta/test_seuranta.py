"""Rajakokeet käyttävät kuvitteellisia syötteitä."""
import json
import unittest

from tarkista import check, digest, excerpt, sources


class Vertailu(unittest.TestCase):
    def setUp(self):
        self.item = dict(url="https://example.org/", poimi="päivää", sha256=digest("7 päivää"))

    def test_muutos_ja_puuttuminen(self):
        def status(page):
            return check(self.item, lambda _: page.encode())[0]
        self.assertEqual(status("<p>7&nbsp;päivää</p><p>Muuta</p>"), "Ennallaan")
        self.assertEqual(status("<p>8 päivää</p>"), "Muuttunut")
        self.assertIn("ei löytynyt", status("<p>Muuta</p>"))
        self.item["lomake"] = "https://example.org/a.pdf"
        self.assertIn("ei löytynyt", status("<p>7 päivää</p>"))

    def test_lukuvirhe(self):
        def down(_):
            raise TimeoutError("Yksityiskohtia ei tulosteta")
        self.assertEqual(check(self.item, down), ("Lukuvirhe (TimeoutError)", ""))

    def test_saadoksen_tunniste_ja_teksti(self):
        item = dict(self.item, url="https://www.finlex.fi/test#sec_1")
        chunk = '{"headingId":"sec_1"},{"className":"highlightable","children":"7 päivää"}'
        html = "".join("<script>self.__next_f.push(" + json.dumps([1, part], separators=(",", ":"))
                       + ")</script>" for part in (chunk[:36], chunk[36:])).encode()
        self.assertEqual(excerpt(item, html), "7 päivää")
        item["url"] += "0"
        self.assertFalse(excerpt(item, html))

    def test_kattavuus(self):
        rows = sources()
        self.assertEqual({row["havainto"] for row in rows}, set(range(1, 8)))
        self.assertGreaterEqual(len(rows), 19)
        self.assertEqual(len({row["url"] for row in rows}), len(rows))
        for row in rows:
            self.assertRegex(row["sha256"], r"^[0-9a-f]{64}$")
            self.assertTrue(row["url"].startswith("https://"))

    def test_tasan_vahintaan_ja_yli(self):
        # Havainnollistaa sanojen eroa. Ei päättele oikeutta etuuteen.
        for limit in [120, 180]:
            data = [(minutes == limit, minutes >= limit, minutes > limit)
                    for minutes in (limit - 1, limit, limit + 1)]
            self.assertEqual(data, [(False, False, False), (True, True, False), (False, True, True)])
