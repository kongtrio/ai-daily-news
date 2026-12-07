#!/usr/bin/env python3
"""Sync `today/index.html`, root archive `index.html`, and `days.json` to the latest YYYYMMDD edition."""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
from pathlib import Path

DATE_DIR_RE = re.compile(r"^\d{8}$")
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.IGNORECASE | re.DOTALL)


def format_date(day: str) -> str:
    return f"{day[:4]}-{day[4:6]}-{day[6:8]}"


def extract_title(html_path: Path, day: str) -> str:
    try:
        text = html_path.read_text(encoding="utf-8", errors="ignore")
        m = TITLE_RE.search(text)
        if m:
            return html.unescape(m.group(1).strip())
    except OSError:
        pass
    return f"AI 每日全网情报汇总 · {format_date(day)}"


def find_days(root: Path) -> list[str]:
    days = []
    for entry in root.iterdir():
        if entry.is_dir() and DATE_DIR_RE.match(entry.name) and (entry / "index.html").is_file():
            days.append(entry.name)
    return sorted(days, reverse=True)


def render_archive_html(days: list[str], titles: dict[str, str]) -> str:
    latest = days[0]
    latest_fmt = format_date(latest)
    cards = []
    for idx, day in enumerate(days):
        day_fmt = format_date(day)
        title = html.escape(titles[day])
        badge = '<span class="badge latest">最新</span>' if idx == 0 else '<span class="badge">归档</span>'
        cards.append(
            f'''      <a class="day-card" href="./{day}/">
        <div class="day-top">
          <span class="day-code">/{day}</span>
          {badge}
        </div>
        <div class="day-title">{title}</div>
        <div class="day-date">发布日期：{day_fmt}</div>
      </a>'''
        )
    cards_html = "\n".join(cards)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>AI 每日全网情报归档 · Daily AI News</title>
<style>
  *, *::before, *::after {{ box-sizing: border-box; }}
  html, body {{
    margin: 0;
    padding: 0;
    background: #09090b;
    color: #e4e4e7;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    line-height: 1.55;
  }}
  .wrap {{
    max-width: 920px;
    margin: 0 auto;
    padding: 32px 18px 56px;
  }}
  .hero {{
    background: #141418;
    border: 1px solid rgba(255,255,255,0.1);
    border-left: 3px solid #3b82f6;
    border-radius: 12px;
    padding: 22px;
    margin-bottom: 24px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }}
  .hero h1 {{
    margin: 0 0 6px 0;
    font-size: 20px;
    color: #fafafa;
  }}
  .hero p {{
    margin: 0;
    font-size: 13px;
    color: #a1a1aa;
  }}
  .cta-group {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .btn {{
    text-decoration: none;
    font-size: 13px;
    font-weight: 600;
    padding: 9px 15px;
    border-radius: 8px;
    border: 1px solid rgba(255,255,255,0.12);
    color: #fafafa;
    background: #222228;
  }}
  .btn.primary {{
    background: #3b82f6;
    border-color: #3b82f6;
    color: #ffffff;
  }}
  .btn:hover {{ opacity: 0.92; }}
  .section-title {{
    margin: 0 0 12px 0;
    font-size: 15px;
    font-weight: 700;
    color: #fafafa;
  }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }}
  @media (max-width: 640px) {{
    .grid {{ grid-template-columns: 1fr; }}
  }}
  .day-card {{
    text-decoration: none;
    background: #141418;
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 10px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    transition: border-color 0.15s ease;
  }}
  .day-card:hover {{ border-color: #3b82f6; }}
  .day-top {{
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .day-code {{
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 13px;
    font-weight: 700;
    color: #60a5fa;
  }}
  .badge {{
    font-size: 11px;
    font-weight: 600;
    padding: 2px 7px;
    border-radius: 5px;
    background: #222228;
    color: #a1a1aa;
  }}
  .badge.latest {{
    background: rgba(34, 197, 94, 0.16);
    color: #4ade80;
  }}
  .day-title {{
    font-size: 14px;
    font-weight: 600;
    color: #fafafa;
  }}
  .day-date {{
    font-size: 12px;
    color: #a1a1aa;
  }}
</style>
</head>
<body>
<div class="wrap">
  <section class="hero">
    <div>
      <h1>AI 每日全网情报归档</h1>
      <p>每日固定 URI：<code>/yyyyMMdd/</code> · 最新一期固定入口：<code>/today/</code>（当前指向 {latest_fmt}）</p>
    </div>
    <div class="cta-group">
      <a class="btn primary" href="./today/">⚡ 打开今日最新 ({latest_fmt})</a>
      <a class="btn" href="./{latest}/">📅 直达 /{latest}</a>
    </div>
  </section>

  <h2 class="section-title">往期目录（共 {len(days)} 期）</h2>
  <div class="grid">
{cards_html}
  </div>
</div>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync /today and archive index to latest YYYYMMDD folder.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent), help="Repository root directory.")
    parser.add_argument("--output-dir", default=None, help="Optional build output directory (e.g. _site).")
    parser.add_argument("--date", default=None, help="Optional YYYYMMDD date to import --input into.")
    parser.add_argument("--input", default=None, help="Optional HTML file path to copy into <root>/<date>/index.html.")
    args = parser.parse_args()

    root = Path(args.root).resolve()

    if args.input:
        if not args.date or not DATE_DIR_RE.match(args.date):
            raise SystemExit("Error: --date YYYYMMDD is required when using --input.")
        target_dir = root / args.date
        target_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(Path(args.input).resolve(), target_dir / "index.html")

    days = find_days(root)
    if not days:
        raise SystemExit(f"Error: No YYYYMMDD/index.html directories found in {root}")

    titles = {day: extract_title(root / day / "index.html", day) for day in days}
    latest = days[0]

    target_root = Path(args.output_dir).resolve() if args.output_dir else root
    if args.output_dir:
        if target_root.exists():
            shutil.rmtree(target_root)
        target_root.mkdir(parents=True, exist_ok=True)
        for day in days:
            shutil.copytree(root / day, target_root / day)
        nojekyll = root / ".nojekyll"
        if nojekyll.is_file():
            shutil.copy2(nojekyll, target_root / ".nojekyll")

    today_dir = target_root / "today"
    today_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root / latest / "index.html", today_dir / "index.html")

    (target_root / "index.html").write_text(render_archive_html(days, titles), encoding="utf-8")
    (target_root / "days.json").write_text(
        json.dumps(
            {
                "latest": latest,
                "todayUrl": "./today/",
                "days": [{"date": d, "formattedDate": format_date(d), "title": titles[d], "url": f"./{d}/"} for d in days],
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Synced today -> {latest} ({len(days)} total editions) in {target_root}")


if __name__ == "__main__":
    main()
