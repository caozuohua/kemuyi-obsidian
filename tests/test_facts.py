"""Narrow editorial regression checks, not a legal verification engine."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def note(name):
    return (ROOT / "nodes" / (name + ".md")).read_text(encoding="utf8")


def rows(name):
    return [[c.strip().strip("*") for c in line.strip("|").split("|")]
            for line in note(name).splitlines() if line.startswith("|")]


class Facts(unittest.TestCase):
    def test_exam(self):
        exam = (ROOT / "考试须知.md").read_text(encoding="utf8")
        for fact in ("| 合格 | 90分及以上 |", "不合格可补考一次", "第32、38、47条"):
            self.assertIn(fact, exam)

    def test_visibility_cuts(self):
        limits = [(r[0].split("（")[0], r[1]) for r in rows("特殊天气")
                  if r[0].startswith("小于")]
        self.assertEqual(limits, [("小于200", "60"), ("小于100", "40"), ("小于50", "20")])
        for distance, expected in [(49, 20), (50, 40), (99, 40), (100, 60),
                                   (199, 60), (200, None)]:
            applicable = [int(v) for d, v in limits if distance < int(d[2:])]
            self.assertEqual(min(applicable, default=None), expected)

    def test_drinking_answer(self):
        answers = [r[1] for r in rows("易错题型") if "饮酒后驾驶营运机动车" in r[0]]
        self.assertEqual([a.split("，")[0] for a in answers], ["15日"])

    def test_road_exceptions(self):
        self.assertIn("城市快速路逆行记12分", note("扣分总览"))
        self.assertIn("高速公路、城市快速路以外的道路上逆行记3分", note("扣分总览"))
        self.assertIn("高速公路行驶低于规定最低时速", note("3分与1分情形"))
        self.assertNotIn("非高速逆行", note("扣分总览"))

    def test_seven_seats(self):
        selected = [(vehicle, points) for vehicle, band, points in
                    (r for r in rows("超速超载") if len(r) == 3)
                    if band == "50%以上未达100%"]
        self.assertEqual(selected, [("排除上述三类，7座及以上", "9分"),
                                    ("排除上述三类，不足7座", "6分")])

    def test_crash_and_scrap(self):
        self.assertIn("涉嫌饮酒，就要保护现场并立即报警", note("事故处理"))
        self.assertIn("移至不妨碍交通处后报警", note("事故处理"))
        self.assertIn("可并处15日以下拘留", note("事故处理"))
        self.assertIn("60万公里属于引导报废", note("机动车管理"))
        self.assertIn("连续3个检验周期", note("机动车管理"))

    def test_sign_and_light(self):
        self.assertIn("白底红圈黑数字", note("交通标志"))
        self.assertNotIn("红圈红数字", note("交通标志"))
        self.assertNotIn("站点50米", note("停车规定"))
        self.assertIn("妨碍交通又难以移动时", note("灯光使用"))
