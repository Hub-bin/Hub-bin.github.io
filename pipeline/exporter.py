"""방식 A(Antigravity) 또는 추후 로컬 LLM 어댑터가 처리할 대기 큐 내보내기 도구."""

from __future__ import annotations

import argparse
import json

from db import (
    fetch_by_status,
    get_connection,
    init_db,
    load_config,
    resolve_repo_path,
    update_article_status,
)
from scheduler import find_next_available_slots


def export_pending(limit: int = 8, include_exported: bool = True) -> dict:
    cfg = load_config()
    db_path = resolve_repo_path(cfg["paths"]["db_path"])
    work_dir = resolve_repo_path(cfg["paths"]["work_dir"])
    posts_dir = resolve_repo_path(cfg["paths"]["posts_dir"])
    work_dir.mkdir(parents=True, exist_ok=True)
    init_db(db_path)

    statuses = ["collected", "exported"] if include_exported else ["collected"]
    with get_connection(db_path) as conn:
        rows = fetch_by_status(conn, statuses, limit=limit)
        for row in rows:
            if row["status"] == "collected":
                update_article_status(conn, int(row["id"]), "exported")

    slots = find_next_available_slots(
        posts_dir,
        cfg["schedule"]["slots_kst"],
        count=max(len(rows), 1),
    )

    payload = {
        "count": len(rows),
        "suggested_slots_kst": [dt.isoformat(timespec="seconds") for dt in slots],
        "items": [
            {
                "article_id": row["id"],
                "gallery_name": row["gallery_name"],
                "gallery_id": row["gallery_id"],
                "post_no": row["post_no"],
                "url": row["url"],
                "title": row["title"],
                "views": row["views"],
                "recommends": row["recommends"],
                "comments_count": row["comments_count"],
                "image_count": row["image_count"],
                "body_text": row["body_text"][:4500],
            }
            for row in rows
        ],
    }

    out_path = work_dir / "batch_pending.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"대기 큐 {len(rows)}건을 내보냈습니다 -> {out_path}")
    return payload


def reject_article(article_id: int, reason: str) -> None:
    cfg = load_config()
    db_path = resolve_repo_path(cfg["paths"]["db_path"])
    init_db(db_path)
    with get_connection(db_path) as conn:
        update_article_status(conn, article_id, "rejected", reject_reason=reason)
    print(f"article_id={article_id} 반려 처리 완료: {reason}")


def main() -> None:
    parser = argparse.ArgumentParser(description="AI 가공 대기 큐 내보내기 / 반려 도구")
    sub = parser.add_subparsers(dest="command", required=True)

    exp = sub.add_parser("export", help="가공 대기 글을 JSON으로 내보냅니다")
    exp.add_argument("--limit", type=int, default=8, help="내보낼 최대 글 수")
    exp.add_argument("--only-new", action="store_true", help="이미 exported 된 글은 제외")

    rej = sub.add_parser("reject", help="부적합한 수집 글을 반려 처리합니다")
    rej.add_argument("article_id", type=int, help="반려할 DB article_id")
    rej.add_argument("--reason", required=True, help="반려 사유")

    args = parser.parse_args()
    if args.command == "export":
        export_pending(limit=args.limit, include_exported=not args.only_new)
    elif args.command == "reject":
        reject_article(args.article_id, args.reason)


if __name__ == "__main__":
    main()
