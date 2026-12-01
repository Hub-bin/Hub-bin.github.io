"""현재 예약 발행 버퍼 및 수집 큐 상태 대시보드."""

from __future__ import annotations

from db import get_connection, get_status_summary, init_db, load_config, resolve_repo_path
from scheduler import build_buffer_report


def main() -> None:
    cfg = load_config()
    db_path = resolve_repo_path(cfg["paths"]["db_path"])
    posts_dir = resolve_repo_path(cfg["paths"]["posts_dir"])
    init_db(db_path)

    with get_connection(db_path) as conn:
        db_counts = get_status_summary(conn)

    report = build_buffer_report(
        posts_dir,
        cfg["schedule"]["slots_kst"],
        target_buffer_days=int(cfg["schedule"]["target_buffer_days"]),
        friday_buffer_days=int(cfg["schedule"]["friday_buffer_days"]),
    )

    print("========================================")
    print("  블로그 자동 예약 발행 상태 대시보드")
    print("========================================")
    print(f"현재 시각 (KST): {report['now_kst']}")
    print(f"공개 완료 글   : {report['published_count']}편")
    print(f"예약 대기 글   : {report['scheduled_count']}편 (향후 약 {report['coverage_days']}일 커버)")
    if report["last_scheduled_kst"]:
        print(f"마지막 예약일  : {report['last_scheduled_kst']}")

    day_label = "금요일(주말 대비)" if report["is_friday"] else "평일"
    if report["missing_slots_count"] == 0:
        print(f"버퍼 상태      : [충분] {day_label} 목표 {report['recommended_days']}일치 슬롯이 모두 채워져 있습니다.")
    else:
        print(
            f"버퍼 상태      : [보충 필요] {day_label} 목표 {report['recommended_days']}일치까지 "
            f"{report['missing_slots_count']}편 추가 예약 권장"
        )
        print("  다음 빈 슬롯:")
        for slot in report["next_missing_slots"][:6]:
            print(f"    - {slot}")

    if report["scheduled_posts"]:
        print("\n[예약 대기 중인 글 목록]")
        for item in report["scheduled_posts"][:10]:
            dt_str = item["pub_date"].strftime("%Y-%m-%d %H:%M")
            print(f"  - {dt_str} | {item['title']} ({item['slug']})")

    print("\n[로컬 수집 DB 현황]")
    if not db_counts:
        print("  아직 수집된 글이 없습니다. (python3 pipeline/collector.py 실행)")
    else:
        for status, cnt in sorted(db_counts.items()):
            print(f"  - {status}: {cnt}건")


if __name__ == "__main__":
    main()
