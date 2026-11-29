#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异测试：验证断言本身没有失效。

不测「AI 写得好不好」，测「断言还能不能抓住违规」。
运行：python -m unittest discover -s tests -v
"""

import datetime
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from assertions import run_all, BLOCKS  # noqa: E402

FIXTURES = os.path.join(HERE, "fixtures")
BAD = os.path.join(FIXTURES, "bad")

# fixture 里的日期是围绕这一天设计的，固定下来测试才不随时间漂移
TODAY = datetime.date(2026, 11, 29)


def load(name):
    for base in (FIXTURES, BAD):
        path = os.path.join(base, name)
        if os.path.exists(path):
            with io.open(path, encoding="utf-8", newline="") as f:
                return f.read()
    raise FileNotFoundError("fixture 不存在: %s（已试 fixtures/ 与 fixtures/bad/）" % name)


def codes(text):
    return [i.code for i in run_all(text, today=TODAY)]


class TestGoodFixture(unittest.TestCase):
    def test_good_passes_all(self):
        issues = run_all(load("report-good.md"), today=TODAY)
        self.assertEqual(
            issues, [],
            "合格结果单不应有任何断言失败，实际: %r" % issues)

    def test_good_has_six_blocks(self):
        text = load("report-good.md")
        for b in BLOCKS:
            self.assertIn(b, text, "合格结果单缺块: %s" % b)


class TestMutation(unittest.TestCase):
    """每份 bad fixture 只违反一条，断言必须精确归因。"""

    CASES = [
        ("a001-criterion-id.md", "A001"),
        ("a002-verdict-letter.md", "A002"),
        ("a003-patch-history.md", "A003"),
        ("a004-answer-too-long.md", "A004"),
        ("a005-experiment-count.md", "A005"),
        ("a006-date-format.md", "A006"),
        ("a007-stop-signal.md", "A007"),
        ("a011-number-mutation.md", "A011"),
    ]

    def test_each_bad_fixture_fires_exactly_one_code(self):
        for fn, expected in self.CASES:
            with self.subTest(fixture=fn):
                got = codes(load(fn))
                self.assertEqual(
                    got, [expected],
                    "%s 期望只触发 %s，实际 %r" % (fn, expected, got))


class TestAssertionsCatchRegressions(unittest.TestCase):
    """直接对合格文本做单点污染，验证每条断言独立有效。"""

    def setUp(self):
        self.good = load("report-good.md")

    def test_a001(self):
        bad = self.good.replace("这叫缩编。", "这叫缩编，依据 I3-b。", 1)
        self.assertEqual(codes(bad), ["A001"])

    def test_a002(self):
        bad = self.good.replace("这叫缩编。", "这叫缩编，判 PASS。", 1)
        self.assertEqual(codes(bad), ["A002"])

    def test_a003(self):
        bad = self.good.replace("这叫缩编。", "这叫缩编。[R22]", 1)
        self.assertEqual(codes(bad), ["A003"])

    def test_a008(self):
        bad = self.good.replace("这叫缩编。", "这叫缩编，本次判定覆盖率 60%。", 1)
        self.assertEqual(codes(bad), ["A008"])

    def test_a009(self):
        bad = self.good.replace("这叫缩编。", "这叫缩编，见 criteria.md。", 1)
        self.assertEqual(codes(bad), ["A009"])

    def test_a010_missing_block(self):
        bad = self.good.replace("【一句话收尾】", "【结尾】", 1)
        self.assertEqual(codes(bad), ["A010"])

    def test_a010_wrong_order(self):
        head, sep, tail = self.good.partition("【什么情况下该停】")
        # 把「该停」块挪到「一句话答案」之前
        body, sep2, rest = tail.partition("【还没查到的】")
        moved = "【什么情况下该停】" + body
        bad = self.good.replace(moved, "", 1)
        bad = bad.replace("【一句话答案】", moved + "【一句话答案】", 1)
        self.assertIn("A010", codes(bad))


class TestDateWindow(unittest.TestCase):
    def test_last_action_beyond_90_days(self):
        text = load("report-good.md").replace(
            "2027 年 2 月 20 日", "2027 年 6 月 20 日", 1)
        self.assertIn("A006", codes(text))

    def test_last_action_within_window(self):
        # good 原样的末件 2027-02-20 距 2026-11-29 为 83 天，应在窗口内
        self.assertNotIn("A006", codes(load("report-good.md")))


if __name__ == "__main__":
    unittest.main(verbosity=2)