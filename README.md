# AI Daily News (`ai-daily-news`)

每日 AI 全网情报静态站点（适配 GitHub Pages）：

- **归档首页**：`/`（列出所有期数，顶部直达最新一期）
- **今日最新**：`/today/`（每次更新或推送时自动同步指向最新一期 `yyyyMMdd`）
- **历史日期**：`/yyyyMMdd/`（例如 `/20261207/`）

## 新增一期新闻

1. 将当日生成的 HTML 放到仓库根目录 `YYYYMMDD/index.html`，或运行：
   ```bash
   python3 scripts/sync_today.py --date 20261208 --input /path/to/news.html
   ```
2. 提交并推送到 `main` 分支：
   ```bash
   git add .
   git commit -m "chore: add 20261208 news"
   git push
   ```
3. 推送后，GitHub Actions（`.github/workflows/pages.yml`）会自动重新扫描最新 `YYYYMMDD` 目录，将 `/today/` 指向最新日期并发布到 GitHub Pages。
