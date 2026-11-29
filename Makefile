# career-compass 回归测试入口
#
# Windows 默认没有 make，直接跑这三条：
#   py -3 tools/skill_audit.py
#   py -3 -m unittest discover -s tests -v
#   py -3 tests/run_blind_eval.py --dry-run
#
# 用法：make check / make eval / make fixtures

PY ?= python

.PHONY: check audit test eval fixtures clean

check: audit test

audit:
	$(PY) tools/skill_audit.py

test:
	$(PY) -m unittest discover -s tests -v

eval:
	$(PY) tests/run_blind_eval.py --cases tests/cases/career-compass-eval.json --dry-run

fixtures:
	@echo "合格样本: tests/fixtures/report-good.md"
	@echo "违规样本: tests/fixtures/bad/ （7 份，每份只违反一条）"

clean:
	rm -rf tests/results/*/raw 2>/dev/null || true