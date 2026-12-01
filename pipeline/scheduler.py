"""평일 제한 연결 환경에 맞춘 미래 예약 발행 슬롯 계산기.

src/content/posts/*.md 의 pubDate를 스캔하여 이미 예약된 슬롯을 피해
다음 빈 발행 시각(주말·야간 포함)을 자동으로 계산합니다.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import yaml

KST = timezone(timedelta(hours=9))
FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def now_kst() -> datetime:
    return datetime.now(KST)


def parse_frontmatter(md_path: Path) -> dict[str, Any]:
    text = md_path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}
    data = yaml.safe_load(match.group(1))
    return data if isinstance(data, dict) else {}


def parse_pub_date(raw: Any) -> datetime | None:
    if raw is None:
        return None
    if isinstance(raw, datetime):
        return raw.astimezone(KST) if raw.tzinfo else raw.replace(tzinfo=KST)
    if hasattr(raw, "year") and hasattr(raw, "month") and hasattr(raw, "day"):
        return datetime(raw.year, raw.month, raw.day, 9, 0, tzinfo=KST)
    if isinstance(raw, str):
        cleaned = raw.strip().replace("Z", "+00:00")
        try:
            dt = datetime.fromisoformat(cleaned)
            return dt.astimezone(KST) if dt.tzinfo else dt.replace(tzinfo=KST)
        except ValueError:
            return None
    return None


def scan_posts(posts_dir: Path) -> list[dict[str, Any]]:
    if not posts_dir.exists():
        return []
    results: list[dict[str, Any]] = []
    for path in sorted(posts_dir.glob("*.md")):
        fm = parse_frontmatter(path)
        if fm.get("draft"):
            continue
        pub_dt = parse_pub_date(fm.get("pubDate"))
        if pub_dt is None:
            continue
        results.append(
            {
                "slug": path.stem,
                "path": str(path),
                "title": str(fm.get("title", path.stem)),
                "category": str(fm.get("category", "")),
                "pub_date": pub_dt,
            }
        )
    results.sort(key=lambda x: x["pub_date"])
    return results


def _slot_key(dt: datetime) -> str:
    return dt.astimezone(KST).strftime("%Y-%m-%d %H:%M")


def find_next_available_slots(
    posts_dir: Path,
    slots_kst: list[str],
    count: int = 1,
    *,
    now: datetime | None = None,
    min_lead_minutes: int = 15,
) -> list[datetime]:
    """현재 시각 이후 비어 있는 예약 발행 슬롯을 count개 찾아 반환합니다."""
    current = (now or now_kst()).astimezone(KST)
    earliest = current + timedelta(minutes=min_lead_minutes)

    existing = scan_posts(posts_dir)
    occupied = {_slot_key(item["pub_date"]) for item in existing}

    parsed_slots: list[tuple[int, int]] = []
    for s in slots_kst:
        hour_str, min_str = s.strip().split(":")
        parsed_slots.append((int(hour_str), int(min_str)))
    parsed_slots.sort()

    found: list[datetime] = []
    day_offset = 0
    while len(found) < count and day_offset < 180:
        day = (current + timedelta(days=day_offset)).date()
        for hour, minute in parsed_slots:
            candidate = datetime(day.year, day.month, day.day, hour, minute, tzinfo=KST)
            if candidate < earliest:
                continue
            key = _slot_key(candidate)
            if key not in occupied:
                found.append(candidate)
                occupied.add(key)
                if len(found) >= count:
                    break
        day_offset += 1

    return found


def build_buffer_report(
    posts_dir: Path,
    slots_kst: list[str],
    target_buffer_days: int = 4,
    friday_buffer_days: int = 5,
    *,
    now: datetime | None = None,
) -> dict[str, Any]:
    """현재 예약 발행 버퍼 현황과 추가로 필요한 글 수를 계산합니다."""
    current = (now or now_kst()).astimezone(KST)
    posts = scan_posts(posts_dir)

    published = [p for p in posts if p["pub_date"] <= current]
    scheduled = [p for p in posts if p["pub_date"] > current]

    is_friday = current.weekday() == 4
    recommended_days = friday_buffer_days if is_friday else target_buffer_days
    target_until = current + timedelta(days=recommended_days)

    # 현재 ~ target_until 사이에 있는 전체 목표 슬롯 수 계산
    occupied = {_slot_key(p["pub_date"]) for p in scheduled}
    parsed_slots = sorted(
        (int(s.split(":")[0]), int(s.split(":")[1])) for s in slots_kst
    )
    missing_slots: list[datetime] = []
    day_offset = 0
    while True:
        day = (current + timedelta(days=day_offset)).date()
        if datetime(day.year, day.month, day.day, 0, 0, tzinfo=KST) > target_until:
            break
        for hour, minute in parsed_slots:
            candidate = datetime(day.year, day.month, day.day, hour, minute, tzinfo=KST)
            if candidate <= current or candidate > target_until:
                continue
            if _slot_key(candidate) not in occupied:
                missing_slots.append(candidate)
        day_offset += 1

    last_scheduled = scheduled[-1]["pub_date"] if scheduled else None
    coverage_days = (
        round((last_scheduled - current).total_seconds() / 86400, 1)
        if last_scheduled
        else 0.0
    )

    return {
        "now_kst": current.isoformat(timespec="minutes"),
        "is_friday": is_friday,
        "recommended_days": recommended_days,
        "published_count": len(published),
        "scheduled_count": len(scheduled),
        "scheduled_posts": scheduled,
        "last_scheduled_kst": last_scheduled.isoformat(timespec="minutes") if last_scheduled else None,
        "coverage_days": coverage_days,
        "missing_slots_count": len(missing_slots),
        "next_missing_slots": [dt.isoformat(timespec="minutes") for dt in missing_slots],
    }
