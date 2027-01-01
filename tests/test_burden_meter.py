import unittest
from datetime import datetime

from burden_meter.meter import measure, measure_many
from burden_meter.render import render_csv, render_summary

NOW = datetime(2027, 1, 1, 10, 0)  # Friday morning

HEAVY = ("紧急通知\n请于今天下班前登录征管系统填报，同时在移动办公APP中再次填报，"
         "截图发至工作群，纸质版盖章后扫描PDF与Excel一并报送，逾期通报考核。")
LIGHT = "通知\n请于1月20日前将工作总结报送至办公室。"


class TestMeter(unittest.TestCase):
    def test_heavy_scores_high(self):
        report = measure(HEAVY, NOW)
        self.assertGreaterEqual(report.total, 45)
        self.assertGreater(report.dimensions["duplicate"], 0)
        self.assertGreater(report.dimensions["trace"], 0)
        self.assertGreater(report.dimensions["deadline"], 0)

    def test_light_scores_low(self):
        report = measure(LIGHT, NOW)
        self.assertLess(report.total, 25)
        self.assertEqual(report.level, "负担较轻")

    def test_every_point_has_evidence(self):
        report = measure(HEAVY, NOW)
        self.assertTrue(report.hits)
        for hit in report.hits:
            self.assertTrue(hit.evidence)
            self.assertGreater(hit.points, 0)

    def test_dimension_cap(self):
        text = "通知\n" + "截图拍照签到打卡定位留痕学习记录转发朋友圈" * 5
        report = measure(text, NOW)
        self.assertLessEqual(report.dimensions["trace"], 20)

    def test_summary_and_csv(self):
        reports = measure_many([HEAVY, LIGHT], NOW)
        summary = render_summary(reports)
        self.assertIn("平均指数", summary)
        csv_text = render_csv(reports)
        self.assertIn("total", csv_text.splitlines()[0])
        self.assertEqual(len(csv_text.strip().splitlines()), 3)


if __name__ == "__main__":
    unittest.main()
