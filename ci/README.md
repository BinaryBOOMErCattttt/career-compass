# CI 配置

`skill-check.yml` 是 GitHub Actions 配置，**故意放在这里，不在 `.github/workflows/`**。

## 为什么放这儿

推送 `.github/workflows/` 下的文件需要 token 具备 `workflow` scope。
当前环境的 token 只有 `gist, read:org, repo`，所以推送会被服务端拒绝：

```
refusing to allow an OAuth App to create or update workflow
`.github/workflows/skill-check.yml` without `workflow` scope
```

## 怎么启用（二选一）

### 办法 A：网页移动（一步）

1. 打开这个文件在 GitHub 上的页面
2. 点右上角铅笔图标（Edit）
3. 文件名改成 `.github/workflows/skill-check.yml`
4. Commit changes

**网页操作走的是你的登录 session，不受 token scope 限制。**

### 办法 B：刷新 token 权限（本地）

```bash
gh auth refresh --hostname github.com -s workflow
```

授权后把这个文件复制回 `.github/workflows/` 再推送：

```bash
mkdir -p .github/workflows
cp ci/skill-check.yml .github/workflows/skill-check.yml
git add -f .github/workflows/skill-check.yml
git commit -m 'ci: enable skill-check workflow'
git push
```

## 启用前，CI 检查照样能跑

```bash
python tools/skill_audit.py                  # 静态审计 S01-S08
python -m unittest discover -s tests -v      # 断言变异测试 A001-A012
python tests/run_blind_eval.py --dry-run     # 列出 21 条盲测用例
```

或者 `make check`（Windows 需先装 make）。