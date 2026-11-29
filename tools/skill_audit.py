#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""career-compass 静态审计（跨平台，纯标准库，无外部依赖）

检查项 S01-S08，退出码 0 = 全过，1 = 有失败。
兼容 Python 3.9+。
"""

import json
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "references")

# --- 权威清单 ---
# 主判据 = criteria.md 里 ## 级 [IMS] 标题；子项 = I4 拆出的 a/b
MAIN_IDS = [
    "I1", "I2", "I3", "I3-b", "I3-c", "I4", "I5", "I6", "I7", "I8", "I9",
    "M1", "M2", "M3", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9",
]
SUB_IDS = ["I4-a", "I4-b"]
ALL_IDS = MAIN_IDS + SUB_IDS

# 废止公式（只允许出现在白名单上下文）
FORBIDDEN_PATTERNS = [
    r">\s*70\s*%", r">\s*50\s*%", r">\s*60\s*%", r">\s*65\s*%",
    r"35[–-]65", r"50[–-]80\s*%", r"≥\s*15\s*点", r"30\s*分钟内", r"≥\s*20\s*小时",
]
SAFE_CONTEXT = re.compile(r"(禁止|反例|教训|历史|已废止|原来的写法|错误示范|不要再|删掉|拍出来)")

ABS_PATH = re.compile(r"(?:[A-Za-z]:[\\/]|/home/|/Users/|USERPROFILE|%USERPROFILE%)")


class Result:
    def __init__(self):
        self.fails = []
        self.notes = []

    def fail(self, code, msg):
        self.fails.append((code, msg))

    def note(self, code, msg):
        self.notes.append((code, msg))


def read_text(path):
    with open(path, "rb") as f:
        raw = f.read()
    return raw


def decode(raw, code, name, r):
    """UTF-8 无 BOM 解码；失败记为 S02。"""
    if raw.startswith(b"\xef\xbb\xbf"):
        r.fail("S02", f"{name}: 含 UTF-8 BOM")
        raw = raw[3:]
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as e:
        r.fail("S02", f"{name}: 非 UTF-8 ({e})")
        return raw.decode("utf-8", "replace")


def check_s01(r):
    """frontmatter 合法。"""
    path = os.path.join(ROOT, "SKILL.md")
    text = decode(read_text(path), "S01", "SKILL.md", r)
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        r.fail("S01", "SKILL.md: 未以 --- 开头（缺 frontmatter）")
        return
    end = None
    for i in range(1, min(len(lines), 40)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        r.fail("S01", "frontmatter 未闭合")
        return
    fm = {}
    for ln in lines[1:end]:
        if ":" in ln:
            k, v = ln.split(":", 1)
            fm[k.strip()] = v.strip()
    name = fm.get("name", "")
    if not name:
        r.fail("S01", "frontmatter 缺 name")
    elif not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        r.fail("S01", f"name 不是 kebab-case: {name!r}")
    for k in ("description", "whenToUse"):
        if not fm.get(k):
            r.fail("S01", f"frontmatter 缺 {k}")


def check_s02(r):
    """编码一致 + 换行统一 + 末尾有换行。

    注：不强制 LF。全 LF 或全 CRLF 都接受，混用才失败——
    本仓库历史文件统一为 CRLF，强制 LF 会造成无意义的全量 diff。
    """
    targets = [os.path.join(ROOT, "SKILL.md")]
    if os.path.isdir(REF):
        for fn in sorted(os.listdir(REF)):
            if fn.endswith(".md"):
                targets.append(os.path.join(REF, fn))
    for p in targets:
        name = os.path.relpath(p, ROOT).replace(os.sep, "/")
        raw = read_text(p)
        crlf = raw.count(b"\r\n")
        lf = raw.count(b"\n") - crlf
        if crlf and lf:
            r.fail("S02", f"{name}: 换行混用 (CRLF={crlf}, LF={lf})")
        if not raw.endswith(b"\n"):
            r.fail("S02", f"{name}: 文件末尾缺换行")


def load_support_table(text):
    """从 SKILL.md 的「支撑文件」表中抽取 references/*.md。"""
    ids = set()
    lines = text.split("\n")
    in_table = False
    for ln in lines:
        if ln.startswith("## 支撑文件"):
            in_table = True
            continue
        if in_table:
            if ln.startswith("## ") and "支撑文件" not in ln:
                break
            m = re.search(r"`references/([\w\-]+\.md)`", ln)
            if m:
                ids.add(m.group(1))
    return ids


def check_s03(r, skill_text):
    """references/ 下所有 .md 都登记在支撑文件表。"""
    if not os.path.isdir(REF):
        r.fail("S03", "references/ 目录不存在")
        return
    declared = load_support_table(skill_text)
    actual = {fn for fn in os.listdir(REF) if fn.endswith(".md")}
    missing = sorted(actual - declared)
    for fn in missing:
        r.fail("S03", f"references/{fn} 未登记在「支撑文件」表")


def check_s04(r, skill_text):
    """SKILL.md 引用的 references/xxx.md 必须存在。"""
    for m in re.finditer(r"`references/([\w\-]+\.md)`", skill_text):
        fn = m.group(1)
        if not os.path.exists(os.path.join(REF, fn)):
            r.fail("S04", f"悬空引用: references/{fn}")


def check_s05(r, crit_text):
    """判据编号完整：criteria.md 里每个编号都有 ## 或 ### 定义。"""
    for cid in ALL_IDS:
        pat = re.compile(r"^#{2,3} " + re.escape(cid) + r"(?:\s|：|（)", re.M)
        if not pat.search(crit_text):
            r.fail("S05", f"缺定义: {cid}")
    # 反向：criteria.md 里出现的 ## 级 [IMS] 标题必须在权威清单内
    for m in re.finditer(r"^## ([IMS][\w\-]*)", crit_text, re.M):
        cid = m.group(1).rstrip("-")
        if cid not in ALL_IDS:
            r.fail("S05", f"未登记的判据标题: {cid}")


def check_s06(r, files):
    """废止公式只允许出现在白名单上下文。

    精准判定：只抓「判定行」里的废止阈值，放过代码块、反例行、历史表格。
    判据：该行含档位字（PASS/RISK/FAIL/待核实），且上下文无白名单词。
    """
    for path, text, name in files:
        lines = text.split("\n")
        in_code = False
        for i, ln in enumerate(lines):
            if ln.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            if "❌" in ln:
                continue
            hit = [p for p in FORBIDDEN_PATTERNS if re.search(p, ln)]
            if not hit:
                continue
            if not re.search(r"(?:^|[^A-Za-z])(PASS|RISK|FAIL|待核实)(?:$|[^A-Za-z])", ln):
                continue
            ctx_parts = [ln]
            for j in range(i, -1, -1):
                if lines[j].startswith("## ") or lines[j].startswith("### "):
                    ctx_parts.append(lines[j])
                    break
            for j in range(max(0, i - 10), i):
                ctx_parts.append(lines[j])
            if SAFE_CONTEXT.search(" ".join(ctx_parts)):
                continue
            for p in hit:
                r.fail("S06", f"{name}:{i+1} 判定行里出现废止公式: {p}")


def check_s07(r, files):
    """不得出现绝对本地路径。"""
    for path, text, name in files:
        for i, ln in enumerate(text.split("\n")):
            if ABS_PATH.search(ln):
                r.fail("S07", f"{name}:{i+1} 含绝对本地路径: {ln.strip()[:60]}")


def check_s08(r, skill_text, crit_text):
    """每个 references 文件至少被 SKILL.md 或 criteria.md 引用一次。"""
    corpus = skill_text + "\n" + crit_text
    for fn in sorted(os.listdir(REF)):
        if not fn.endswith(".md"):
            continue
        if fn in corpus:
            continue
        r.fail("S08", f"references/{fn} 从未被引用（孤岛文件）")


def main():
    r = Result()

    skill_path = os.path.join(ROOT, "SKILL.md")
    crit_path = os.path.join(REF, "criteria.md")

    if not os.path.exists(skill_path):
        print("FATAL: SKILL.md 不存在，ROOT=" + ROOT)
        return 1
    if not os.path.exists(crit_path):
        print("FATAL: references/criteria.md 不存在")
        return 1

    skill_text = decode(read_text(skill_path), "S00", "SKILL.md", r)
    crit_text = decode(read_text(crit_path), "S00", "criteria.md", r)

    files = [
        (skill_path, skill_text, "SKILL.md"),
        (crit_path, crit_text, "references/criteria.md"),
    ]
    for fn in sorted(os.listdir(REF)):
        if fn.endswith(".md") and fn != "criteria.md":
            p = os.path.join(REF, fn)
            files.append((p, decode(read_text(p), "S00", "references/" + fn, r), "references/" + fn))

    check_s01(r)
    check_s02(r)
    check_s03(r, skill_text)
    check_s04(r, skill_text)
    check_s05(r, crit_text)
    check_s06(r, files)
    check_s07(r, files)
    check_s08(r, skill_text, crit_text)

    print("=" * 56)
    print("career-compass 静态审计（S01-S08）")
    print("ROOT:", ROOT)
    print("=" * 56)
    for code, msg in r.fails:
        print(f"  [FAIL] {code}  {msg}")
    if not r.fails:
        print("  全部通过（0 个问题）")
    else:
        print(f"\n  共 {len(r.fails)} 个问题")
    print("=" * 56)
    return 0 if not r.fails else 1


if __name__ == "__main__":
    sys.exit(main())