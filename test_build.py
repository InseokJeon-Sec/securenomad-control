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

    def test_kr_laws(self):    # 국내 특화 항목에는 법령 링크와 법령 카드 연결이 붙는다
        back = build.law_backlinks(self.mp)
        for k, v in self.mp["map"].items():
            if v["flag"] == "kr":
                self.assertTrue(v.get("laws"), k)
                self.assertTrue(all(x["url"].startswith("https://") for x in v["laws"]))
                self.assertTrue(back.get(k), k)

    def test_guide(self):      # 101개 항목 모두 요지가 있고, CSV에 한 줄씩 들어간다
        import csv, io
        build.check(self.isms, self.iso, self.mp)
        rows = list(csv.reader(io.StringIO(build.mapping_csv(self.isms, self.iso, self.mp).lstrip("\ufeff"))))
        self.assertEqual(len(rows), 102)
        self.assertEqual(sum(r[4] == "ISMS-P만" for r in rows[1:]), 21)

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


class TestSummary(unittest.TestCase):
    def test_summary(self):   # 대문이 가져가는 숫자와 찾기 목록
        isms, iso, mp = build.load()
        items = build.check(isms, iso, mp)
        count, find = build.summary(isms, iso, mp, items)
        self.assertEqual((count["isms"], count["annex"]), (101, 93))
        self.assertEqual(len(find), 101 + 93 + count["laws"])
        self.assertTrue(all(x["u"].startswith(build.URL + "#") for x in find))


if __name__ == "__main__":
    unittest.main()
