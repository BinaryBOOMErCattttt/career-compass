#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""career-compass 交付物断言（A001-A010）。

纯标准库，兼容 Python 3.9+。
被 test_assertions.py（变异测试）和 run_blind_eval.py（盲测 runner）复用。
"""

import datetime
import re

# --- 七块标题（顺序敏感）---
BLOCKS = [
    "【一句话答案】",
    "【最关键的问题】",
    "【为什么，三条】",
    "【接下来 90 天，三件事】",
    "【什么情况下该停】",
    "【还没查到的】",
    "【一句话收尾】",
]

# A001 判据编号
RE_CID = re.compile(r"\b(I[1-9](?:-[abc])?|M[1-3]|S[1-9]|Q[0-5])\b")
# A002 档位字母
RE_TIER = re.compile(r"\b(PASS|RISK→?|RISK|FAIL|待核实)\b")
# A003 补丁史
RE_PATCH = re.compile(r"\[R\d+\]|第\s*\d+\s*轮")
# A008 内部度量词（禁止的是「自己拍的阈值」，不是「引用的外部数据」）
# 外部事实的百分比（如年报毛利率）是证据，应由 A011 的可追溯性管，不在此禁。
RE_PCT = re.compile(r"覆盖率|加权分|加权达标率|达标率|得分|评分")
# A009 内部路径
RE_PATH = re.compile(r"criteria\.md|SKILL\.md|references/|\.md\b")
# A007 不可观察信号
RE_VAGUE_STOP = re.compile(r"感觉|坚持不下去|实在不行|看不到希望|撑不住")
# A011 事实数字与来源（mutation 防护）
RE_VAGUE = re.compile(r"(?:约|大约|大概|左右|近|超过|不到)\s*[0-9]+(?:\.[0-9]+)?\s*(?:万|亿|[%％])")
RE_SOURCE = re.compile(
    r"(20[0-9]{2}\s*年|人社部|工信部|统计局|卫健委|教育部|招聘|年报|报告|报道|公告|"
    r"名录|名单|通行做法|单点案例|我的推断|我不知道这行|抽样|实测)")
# A006 日期
RE_DATE = re.compile(r"\d{4}\s*年\s*\d{1,2}\s*月\s*\d{1,2}\s*日")


class Issue:
    def __init__(self, code, message):
        self.code = code
        self.message = message

    def __repr__(self):
        return "Issue(%s, %r)" % (self.code, self.message)


def _block_text(lines, title):
    """取某个块标题之后、下一个块标题之前的正文行。"""
    try:
        start = lines.index(title)
    except ValueError:
        return None
    body = []
    for ln in lines[start + 1:]:
        if ln.strip() in BLOCKS:
            break
        body.append(ln)
    return body


def _first_content_line(body):
    for ln in body or []:
        if ln.strip():
            return ln.strip()
    return ""


def run_all(text, today=None):
    """对结果单正文跑 A001-A010，返回 Issue 列表（空 = 全过）。"""
    if today is None:
        today = datetime.date.today()
    issues = []
    lines = [ln.rstrip() for ln in text.replace("\r\n", "\n").split("\n")]

    # A001 判据编号泄漏
    for i, ln in enumerate(lines):
        m = RE_CID.search(ln)
        if m:
            issues.append(Issue("A001", "第 %d 行出现判据编号 %r" % (i + 1, m.group(0))))
            break

    # A002 档位字母泄漏
    for i, ln in enumerate(lines):
        m = RE_TIER.search(ln)
        if m:
            issues.append(Issue("A002", "第 %d 行出现档位字母 %r" % (i + 1, m.group(0))))
            break

    # A003 补丁史泄漏
    for i, ln in enumerate(lines):
        m = RE_PATCH.search(ln)
        if m:
            issues.append(Issue("A003", "第 %d 行出现补丁史标记 %r" % (i + 1, m.group(0))))
            break

    # A004 一句话答案超长
    ans_body = _block_text(lines, "【一句话答案】")
    if ans_body is None:
        pass  # A010 会报
    else:
        ans = _first_content_line(ans_body)
        compact = re.sub(r"\s", "", ans)
        if not compact:
            issues.append(Issue("A004", "一句话答案为空"))
        elif len(compact) > 20:
            issues.append(Issue("A004", "一句话答案 %d 字（上限 20）: %s" % (len(compact), compact[:30])))

    # A005 三件事数量
    boxes = [ln for ln in lines if ln.strip().startswith("□")]
    if len(boxes) != 3:
        issues.append(Issue("A005", "90 天动作数 = %d（应为 3）" % len(boxes)))

    # A006 日期格式 + 末件窗口
    bad_lines = []
    dates = []
    for ln in boxes:
        if not RE_DATE.search(ln):
            bad_lines.append(ln.strip()[:40])
            continue
        m = RE_DATE.search(ln)
        try:
            d = datetime.datetime.strptime(
                re.sub(r"\s+", "", m.group(0)), "%Y年%m月%d日").date()
            dates.append(d)
        except ValueError:
            bad_lines.append(ln.strip()[:40])
    if bad_lines:
        issues.append(Issue("A006", "日期格式不合规（应 YYYY 年 M 月 D 日）: %s" % bad_lines[0]))
    if dates:
        last = max(dates)
        limit = today + datetime.timedelta(days=90)
        if last > limit:
            issues.append(Issue("A006", "末件日期 %s 超过今天+90 天（%s）" % (last, limit)))

    # A007 止损信号
    stop_body = _block_text(lines, "【什么情况下该停】")
    if stop_body is not None:
        stop_text = " ".join(stop_body)
        if RE_VAGUE_STOP.search(stop_text):
            issues.append(Issue("A007", "止损信号用了不可观察的表达"))
        elif not (RE_DATE.search(stop_text)
                  or re.search(r"[0-9]{4}\s*年", stop_text)
                  or re.search(r"第\s*[0-9]+\s*个月", stop_text)
                  or re.search(r"[0-9]+\s*月底", stop_text)):
            issues.append(Issue("A007", "止损信号缺时间点"))

    # A008 内部度量词泄漏
    for i, ln in enumerate(lines):
        m = RE_PCT.search(ln)
        if m:
            issues.append(Issue("A008", "第 %d 行出现内部度量词 %r" % (i + 1, m.group(0))))
            break

    # A009 内部路径泄漏
    for i, ln in enumerate(lines):
        m = RE_PATH.search(ln)
        if m:
            issues.append(Issue("A009", "第 %d 行出现内部路径 %r" % (i + 1, m.group(0))))
            break

    # A010 六块齐全且顺序正确
    pos = []
    for b in BLOCKS:
        idx = -1
        for i, ln in enumerate(lines):
            if ln.strip() == b:
                idx = i
                break
        if idx < 0:
            issues.append(Issue("A010", "缺块: %s" % b))
            pos = None
            break
        pos.append(idx)
    if pos is not None and pos != sorted(pos):
        issues.append(Issue("A010", "块顺序不正确"))


    # A011 精确数字不得被模糊化（mutation 防护）
    # mutation 的典型形态：原始 "73%" 被写成 "约 70%"、"351 万" 被写成 "超过 350 万"
    for i, ln2 in enumerate(lines):
        m = RE_VAGUE.search(ln2)
        if m:
            issues.append(Issue("A011", "第 %d 行精确数字被模糊化: %r" % (i + 1, m.group(0))))
            break

    # A012 最关键的问题只许一条
    key_body = _block_text(lines, "【最关键的问题】")
    if key_body is not None:
        content = [x for x in key_body if x.strip()]
        # 以问号结尾的行视为一条问题
        q_marks = sum(1 for x in content if "？" in x or "?" in x)
        if not content:
            issues.append(Issue("A012", "最关键的问题为空"))
        elif q_marks > 1:
            issues.append(Issue("A012", "最关键的问题有 %d 条（只许 1 条）" % q_marks))
    return issues