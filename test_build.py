import unittest

import build


class TestMapping(unittest.TestCase):
    def setUp(self):
        self.isms, self.iso, self.mp = build.load()

    def test_complete(self):   # 101개 항목이 모두 매핑되고, 없는 통제를 가리키지 않는다
        items = build.check(self.isms, self.iso, self.mp)
        self.assertEqual(len(items), 101)

    def test_flags(self):      # 표시 값은 정해진 것만
        self.assertTrue(all(v["flag"] in ("", "kr", "partial") for v in self.mp["map"].values()))

    def test_kr_laws(self):    # 국내 특화 항목에는 법령 링크가 붙는다
        for k, v in self.mp["map"].items():
            if v["flag"] == "kr":
                self.assertTrue(v.get("laws"), k)
                self.assertTrue(all(x["url"].startswith("https://") for x in v["laws"]))

    def test_laws(self):       # 법령 카드: 조문마다 연결이 있고, 모든 카드가 페이지에 있다
        items = build.check(self.isms, self.iso, self.mp)
        html = build.page(self.isms, self.iso, self.mp, items)
        for x in self.mp["lawdb"]["laws"]:
            self.assertTrue(x["articles"], x["id"])
            self.assertTrue(all(a["isms"] or a["iso"] for a in x["articles"]), x["id"])
            self.assertIn(f'id="law-{x["id"]}"', html)
        self.assertIn('href="#law-pipa-safety"', html)   # ISMS-P 항목에서 법령 카드로 가는 연결

    def test_bad_law_ref(self):  # 없는 항목을 가리키면 빌드가 멈춘다
        import copy
        mp = copy.deepcopy(self.mp)
        mp["lawdb"]["laws"][0]["articles"][0]["isms"].append("9.9.9")
        with self.assertRaises(SystemExit):
            build.check(self.isms, self.iso, mp)

    def test_page(self):       # 모든 항목에 바로 가는 주소가 있다
        items = build.check(self.isms, self.iso, self.mp)
        html = build.page(self.isms, self.iso, self.mp, items)
        for i in items:
            self.assertIn(f'id="isms-{build.anchor(i["id"])}"', html)
        for a in self.iso["annex"]:
            self.assertIn(f'id="iso-{build.anchor(a["id"])}"', html)


if __name__ == "__main__":
    unittest.main()
