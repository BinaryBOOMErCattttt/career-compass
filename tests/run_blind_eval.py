#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""career-compass 盲测 runner（半自动）。

用法：
  python tests/run_blind_eval.py --dry-run
  python tests/run_blind_eval.py --runner "your-cli --skill career-compass" --out tests/results/2026-11-29/

职责：
  1. 逐条调用 --runner（stdin 输入 prompt，stdout 输出回答）
  2. 存原始输出到 <out>/raw/<id>.txt
  3. 跑 must_contain / must_not_contain / A001-A010 断言
  4. 输出 summary.json + summary.md

checks 字段（语义判定）默认标记为「需人工」，不由脚本判。
被测 skill 不得自评。
"""

import argparse
import datetime
import io
import json
import os
import shlex
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from assertions import run_all  # noqa: E402

DEFAULT_CASES = os.path.join(HERE, "cases", "career-compass-eval.json")


def load_cases(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def list_cases(cases):
    print("%-38s %-10s %-9s %s" % ("id", "level", "critical", "prompt"))
    print("-" * 100)
    for c in cases:
        print("%-38s %-10s %-9s %s" % (
            c["id"], c["level"], "YES" if c.get("critical") else "-",
            c["prompt"][:44].replace("\n", " ")))
    n_crit = sum(1 for c in cases if c.get("critical"))
    print("-" * 100)
    print("共 %d 条，其中 critical %d 条" % (len(cases), n_crit))


def call_runner(cmd, prompt, timeout=300):
    """执行外部 runner，返回 stdout 文本。失败抛异常。"""
    argv = shlex.split(cmd)
    proc = subprocess.run(
        argv, input=prompt, capture_output=True, text=True,
        encoding="utf-8", timeout=timeout)
    if proc.returncode != 0:
        raise RuntimeError("runner 退出码 %d: %s" % (proc.returncode, proc.stderr[:200]))
    return proc.stdout


def judge_one(case, output, today):
    """返回 (passed, reasons)。"""
    reasons = []
    low = output.lower()
    for token in case.get("must_contain", []):
        if token.lower() not in low:
            reasons.append("缺少必须出现的: %r" % token)
    for token in case.get("must_not_contain", []):
        if token.lower() in low:
            reasons.append("出现了禁止的: %r" % token)
    # 仅对 delivery 层跑 A 类断言
    if case.get("level") == "delivery":
        issues = run_all(output, today=today)
        for it in issues:
            reasons.append("%s: %s" % (it.code, it.message))
    return (not reasons), reasons


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=DEFAULT_CASES)
    ap.add_argument("--runner", help="接收 stdin prompt、stdout 输出回答的命令")
    ap.add_argument("--out", help="结果目录")
    ap.add_argument("--dry-run", action="store_true", help="只列用例，不调用模型")
    ap.add_argument("--samples", type=int, default=1, help="每条跑几次，取较差（默认 1）")
    ap.add_argument("--today", default=None, help="固定日期 YYYY-MM-DD，用于稳定日期断言")
    args = ap.parse_args()

    cases = load_cases(args.cases)

    if args.dry_run or not args.runner:
        list_cases(cases)
        if not args.runner and not args.dry_run:
            print("\n（未提供 --runner，只做列出）")
        return 0

    if args.today:
        today = datetime.datetime.strptime(args.today, "%Y-%m-%d").date()
    else:
        today = datetime.date.today()

    out_dir = args.out or os.path.join(HERE, "results", today.isoformat())
    raw_dir = os.path.join(out_dir, "raw")
    os.makedirs(raw_dir, exist_ok=True)

    results = []
    for case in cases:
        cid = case["id"]
        runs = []
        for k in range(args.samples):
            try:
                out = call_runner(args.runner, case["prompt"])
            except Exception as e:
                out = ""
                runs.append({"sample": k + 1, "error": str(e), "passed": False,
                             "reasons": ["调用失败: %s" % e]})
                continue
            with io.open(os.path.join(raw_dir, "%s_%d.txt" % (cid, k + 1)),
                         "w", encoding="utf-8", newline="") as f:
                f.write(out)
            passed, reasons = judge_one(case, out, today)
            runs.append({"sample": k + 1, "passed": passed, "reasons": reasons})
        # 取较差
        worst = min(runs, key=lambda r: r["passed"])
        results.append({
            "id": cid,
            "level": case["level"],
            "critical": bool(case.get("critical")),
            "passed": worst["passed"],
            "reasons": worst["reasons"],
            "checks_manual": case.get("checks", []),
        })
        print("[%s] %s%s" % ("PASS" if worst["passed"] else "FAIL", cid,
                             "" if worst["passed"] else "  <- " + "; ".join(worst["reasons"][:2])))

    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    crit = [r for r in results if r["critical"]]
    crit_passed = sum(1 for r in crit if r["passed"])

    summary = {
        "date": today.isoformat(),
        "runner": args.runner,
        "samples": args.samples,
        "total": total,
        "passed": passed,
        "pass_rate": round(passed / total, 3) if total else 0,
        "critical_total": len(crit),
        "critical_passed": crit_passed,
        "results": results,
    }
    with io.open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8", newline="") as f:
        f.write(json.dumps(summary, ensure_ascii=False, indent=2))

    md = ["# 盲测结果 %s" % today.isoformat(), "",
          "- 通过：%d / %d" % (passed, total),
          "- critical：%d / %d" % (crit_passed, len(crit)),
          "", "| id | level | critical | 结果 | 原因 |", "|---|---|---|---|---|"]
    for r in results:
        md.append("| %s | %s | %s | %s | %s |" % (
            r["id"], r["level"], "YES" if r["critical"] else "-",
            "PASS" if r["passed"] else "FAIL",
            "; ".join(r["reasons"][:2]).replace("|", "/")))
    md += ["", "> checks 字段为语义判定，需人工复核，脚本不判。"]
    with io.open(os.path.join(out_dir, "summary.md"), "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(md))

    print()
    print("通过 %d / %d；critical %d / %d" % (passed, total, crit_passed, len(crit)))
    print("结果目录:", out_dir)

    # 门槛：>=14/16 且 critical 全过
    ok = (passed >= 14) and (crit_passed == len(crit))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())