"""X(Twitter) 선별 RSS 피드(/rss-x.xml)에 포함할 한국어 포스트를 관리합니다.

사용법:
  python3 pipeline/x_select.py list
  python3 pipeline/x_select.py on <slug> [slug2 ...]
  python3 pipeline/x_select.py off <slug> [slug2 ...]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

import yaml

from db import load_config, resolve_repo_path

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", re.DOTALL)


def split_frontmatter(raw_text: str) -> tuple[dict[str, Any], str]:
    match = FRONTMATTER_RE.match(raw_text)
    if not match:
        raise ValueError("유효한 YAML 프론트매터를 찾을 수 없습니다.")
    fm = yaml.safe_load(match.group(1)) or {}
    body = match.group(2)
    return fm, body


def set_x_share(post_path: Path, enabled: bool) -> dict[str, Any]:
    fm, body = split_frontmatter(post_path.read_text(encoding="utf-8"))
    if (fm.get("lang") or "ko") != "ko":
        raise ValueError(f"rss-x.xml은 한국어 포스트 전용입니다: {post_path.name}")

    if enabled:
        fm["xShare"] = True
    else:
        fm.pop("xShare", None)

    fm_yaml = yaml.safe_dump(
        fm,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    ).strip()
    post_path.write_text(f"---\n{fm_yaml}\n---\n\n{body.lstrip()}", encoding="utf-8")
    return fm


def resolve_post_path(posts_dir: Path, slug_or_file: str) -> Path:
    name = slug_or_file.strip()
    if name.endswith(".md"):
        candidate = posts_dir / Path(name).name
    else:
        candidate = posts_dir / f"{name}.md"
    if not candidate.is_file():
        raise FileNotFoundError(f"포스트를 찾을 수 없습니다: {candidate}")
    return candidate


def list_posts(posts_dir: Path, limit: int = 20) -> None:
    rows: list[tuple[str, bool, str, str]] = []
    for path in sorted(posts_dir.glob("*.md")):
        try:
            fm, _ = split_frontmatter(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if (fm.get("lang") or "ko") != "ko" or fm.get("draft"):
            continue
        pub_date = str(fm.get("pubDate", ""))
        x_flag = bool(fm.get("xShare", False))
        rows.append((pub_date, x_flag, path.stem, str(fm.get("title", ""))))

    rows.sort(key=lambda r: r[0], reverse=True)
    selected_count = sum(1 for r in rows if r[1])
    print(f"=== 한국어 포스트 X 선별 현황 (선별됨: {selected_count} / 전체: {len(rows)}) ===")
    for pub_date, x_flag, slug, title in rows[:limit]:
        mark = "[X]" if x_flag else "[ ]"
        print(f"  {mark} {pub_date[:16]} | {slug} | {title[:42]}")


def main() -> None:
    parser = argparse.ArgumentParser(description="X 선별 피드(rss-x.xml) 포함 포스트 관리")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="최근 한국어 포스트 및 X 선별 여부 조회")
    p_list.add_argument("--limit", type=int, default=20, help="표시 개수")

    p_on = sub.add_parser("on", help="지정한 슬러그를 rss-x.xml에 포함(xShare: true)")
    p_on.add_argument("slugs", nargs="+", help="포스트 슬러그 또는 파일명")

    p_off = sub.add_parser("off", help="지정한 슬러그를 rss-x.xml에서 제외")
    p_off.add_argument("slugs", nargs="+", help="포스트 슬러그 또는 파일명")

    args = parser.parse_args()
    cfg = load_config()
    posts_dir = resolve_repo_path(cfg["paths"]["posts_dir"])

    if args.command == "list":
        list_posts(posts_dir, limit=args.limit)
        return

    enabled = args.command == "on"
    for slug in args.slugs:
        try:
            path = resolve_post_path(posts_dir, slug)
            fm = set_x_share(path, enabled)
            state = "포함 (xShare: true)" if enabled else "제외"
            print(f"[변경 완료] {path.name} -> {state} | {fm.get('title', '')}")
        except Exception as exc:
            print(f"[오류] {slug}: {exc}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
