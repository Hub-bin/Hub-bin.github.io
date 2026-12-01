"""디시인사이드 인기글 수집기 (텍스트 중심 + 1차 안전/저작권 프리필터).

주의:
- 원문 이미지를 무단 복제하거나 핫링크하지 않고 텍스트 소재와 반응 지표만 수집합니다.
- 요청 간 충분한 간격(2.5~4초)을 두며, 차단/캡차 응답 시 우회를 시도하지 않고 즉시 중단합니다.
"""

from __future__ import annotations

import argparse
import random
import re
import sys
import time
from dataclasses import dataclass
from typing import Any
from urllib.parse import urljoin

import requests
from lxml import html as lxml_html

from db import (
    article_exists,
    get_connection,
    init_db,
    insert_article,
    load_config,
    resolve_repo_path,
    similar_title_exists,
)

BASE_HOST = "https://gall.dcinside.com"


@dataclass
class ListItem:
    gallery_id: str
    gallery_name: str
    gallery_type: str
    post_no: str
    title: str
    url: str
    author: str
    created_raw: str
    views: int
    recommends: int
    comments_count: int


def _parse_int(text: str) -> int:
    digits = re.sub(r"[^\d]", "", text or "")
    return int(digits) if digits else 0


def build_list_url(gallery: dict[str, Any], page: int) -> str:
    prefix = "/mgallery/board/lists/" if gallery["type"] == "mgallery" else "/board/lists/"
    url = f"{BASE_HOST}{prefix}?id={gallery['id']}&page={page}"
    if gallery.get("recommend_only"):
        url += "&exception_mode=recommend"
    return url


def build_view_url(gallery: dict[str, Any], post_no: str) -> str:
    prefix = "/mgallery/board/view/" if gallery["type"] == "mgallery" else "/board/view/"
    return f"{BASE_HOST}{prefix}?id={gallery['id']}&no={post_no}"


def parse_list_html(raw_html: str, gallery: dict[str, Any]) -> list[ListItem]:
    """갤러리 목록 HTML에서 일반 인기 게시글 메타데이터를 추출합니다."""
    if not raw_html.strip():
        return []
    doc = lxml_html.fromstring(raw_html)
    rows = doc.xpath("//tr[contains(@class, 'ub-content')]")
    items: list[ListItem] = []

    for row in rows:
        data_type = (row.get("data-type") or "").strip()
        if data_type in {"icon_notice", "icon_survey", "icon_ad"}:
            continue

        num_text = "".join(row.xpath(".//td[contains(@class, 'gall_num')]//text()")).strip()
        if not num_text.isdigit():
            continue

        title_links = row.xpath(".//td[contains(@class, 'gall_tit')]/a[1]")
        if not title_links:
            continue

        title_el = title_links[0]
        title = re.sub(r"\s+", " ", "".join(title_el.xpath(".//text()"))).strip()
        if not title:
            continue

        href = (title_el.get("href") or "").strip()
        url = urljoin(BASE_HOST, href) if href else build_view_url(gallery, num_text)

        reply_text = "".join(
            row.xpath(".//td[contains(@class, 'gall_tit')]//span[contains(@class, 'reply_num')]//text()")
        )
        comments_count = _parse_int(reply_text)

        author = re.sub(
            r"\s+",
            " ",
            "".join(row.xpath(".//td[contains(@class, 'gall_writer')]//text()")),
        ).strip()
        created_raw = "".join(
            row.xpath(".//td[contains(@class, 'gall_date')]//@title | .//td[contains(@class, 'gall_date')]//text()")
        ).strip()
        views = _parse_int("".join(row.xpath(".//td[contains(@class, 'gall_count')]//text()")))
        recommends = _parse_int("".join(row.xpath(".//td[contains(@class, 'gall_recommend')]//text()")))

        items.append(
            ListItem(
                gallery_id=gallery["id"],
                gallery_name=gallery["name"],
                gallery_type=gallery["type"],
                post_no=num_text,
                title=title,
                url=url,
                author=author,
                created_raw=created_raw,
                views=views,
                recommends=recommends,
                comments_count=comments_count,
            )
        )

    return items


def parse_article_html(raw_html: str) -> tuple[str, int]:
    """본문 HTML에서 텍스트만 깔끔히 추출하고 이미지 개수만 기록합니다."""
    if not raw_html.strip():
        return "", 0
    doc = lxml_html.fromstring(raw_html)
    containers = doc.xpath("//div[contains(@class, 'write_div')]")
    if not containers:
        return "", 0

    container = containers[0]
    image_count = len(container.xpath(".//img"))

    # 스크립트, 스타일, 광고/시리즈 위젯 제거
    for bad in container.xpath(".//script | .//style | .//iframe | .//*[contains(@class, 'dc_series')]"):
        parent = bad.getparent()
        if parent is not None:
            parent.remove(bad)

    lines: list[str] = []
    for text in container.itertext():
        cleaned = re.sub(r"\s+", " ", text).strip()
        if cleaned and cleaned != "- dc official App":
            lines.append(cleaned)

    body_text = "\n".join(lines).strip()
    return body_text, image_count


def evaluate_prefilter(
    title: str, body_text: str, image_count: int, prefilter_cfg: dict[str, Any]
) -> tuple[bool, str]:
    """1차 안전/저작권/품질 필터링."""
    combined = f"{title}\n{body_text}".lower()
    for kw in prefilter_cfg.get("blocked_keywords", []):
        if kw.lower() in combined:
            return False, f"차단 키워드 포함: {kw}"

    min_chars = int(prefilter_cfg.get("min_body_chars", 160))
    plain_len = len(re.sub(r"\s+", "", body_text))
    if plain_len < min_chars:
        return False, f"본문 텍스트 부족({plain_len}자 < {min_chars}자, 단순 짤방 가능성)"

    max_imgs = int(prefilter_cfg.get("max_images_for_short_text", 8))
    short_threshold = int(prefilter_cfg.get("short_text_threshold", 350))
    if image_count >= max_imgs and plain_len < short_threshold:
        return (
            False,
            f"이미지 과다 대비 텍스트 부족(이미지 {image_count}장, 텍스트 {plain_len}자 — 만화/캡처 위주 가능성)",
        )

    return True, ""


def _check_blocked_response(resp: requests.Response) -> str | None:
    if resp.status_code in {403, 429, 503}:
        return f"HTTP {resp.status_code} 응답으로 수집을 안전하게 중단합니다."
    lowered = resp.text[:4000].lower()
    if "captcha" in lowered or "recaptcha" in lowered or "접근이 차단" in resp.text[:4000]:
        return "보안 확인(캡차) 또는 접근 제한 페이지가 감지되어 수집을 중단합니다."
    return None


def collect(
    config: dict[str, Any],
    *,
    only_gallery: str | None = None,
    max_articles: int | None = None,
    dry_run: bool = False,
) -> dict[str, int]:
    db_path = resolve_repo_path(config["paths"]["db_path"])
    init_db(db_path)

    req_cfg = config["request"]
    prefilter_cfg = config["prefilter"]
    limit = max_articles if max_articles is not None else int(req_cfg.get("max_articles_per_run", 12))
    delay_min = float(req_cfg.get("delay_min_seconds", 2.5))
    delay_max = float(req_cfg.get("delay_max_seconds", 4.0))
    timeout = float(req_cfg.get("timeout_seconds", 12))

    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": req_cfg["user_agent"],
            "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
            "Referer": BASE_HOST,
        }
    )

    stats = {"scanned": 0, "collected": 0, "prefilter_rejected": 0, "skipped_existing": 0, "errors": 0}

    with get_connection(db_path) as conn:
        for gallery in config["galleries"]:
            if only_gallery and gallery["id"] != only_gallery:
                continue
            fetched_count = 0

            min_rec = int(gallery.get("min_recommends", 20))
            min_views = int(gallery.get("min_views", 500))
            max_pages = int(gallery.get("max_pages", 1))

            for page in range(1, max_pages + 1):
                if fetched_count >= limit:
                    break
                list_url = build_list_url(gallery, page)
                print(f"[목록 요청] {gallery['name']} (page {page}): {list_url}")
                try:
                    resp = session.get(list_url, timeout=timeout)
                except requests.RequestException as exc:
                    print(f"[오류] 목록 요청 실패: {exc}", file=sys.stderr)
                    stats["errors"] += 1
                    return stats

                blocked_msg = _check_blocked_response(resp)
                if blocked_msg:
                    print(f"[중단] {blocked_msg}", file=sys.stderr)
                    stats["errors"] += 1
                    return stats

                items = parse_list_html(resp.text, gallery)
                print(f"  -> 목록 항목 {len(items)}건 파싱 완료")

                for item in items:
                    if fetched_count >= limit:
                        break
                    stats["scanned"] += 1

                    if item.recommends < min_rec or item.views < min_views:
                        continue
                    if article_exists(conn, item.gallery_id, item.post_no) or similar_title_exists(conn, item.title):
                        stats["skipped_existing"] += 1
                        continue

                    time.sleep(random.uniform(delay_min, delay_max))
                    try:
                        art_resp = session.get(item.url, timeout=timeout)
                    except requests.RequestException as exc:
                        print(f"  [경고] 본문 요청 실패 ({item.post_no}): {exc}", file=sys.stderr)
                        stats["errors"] += 1
                        continue

                    blocked_msg = _check_blocked_response(art_resp)
                    if blocked_msg:
                        print(f"[중단] {blocked_msg}", file=sys.stderr)
                        stats["errors"] += 1
                        return stats

                    body_text, image_count = parse_article_html(art_resp.text)
                    passed, reason = evaluate_prefilter(
                        item.title, body_text, image_count, prefilter_cfg
                    )
                    status = "collected" if passed else "prefilter_rejected"
                    fetched_count += 1

                    label = "PASS" if passed else f"FILTERED({reason})"
                    print(
                        f"  [{label}] [{item.gallery_name}] #{item.post_no} "
                        f"추천:{item.recommends} 조회:{item.views} | {item.title[:45]}"
                    )

                    if passed:
                        stats["collected"] += 1
                    else:
                        stats["prefilter_rejected"] += 1

                    if not dry_run:
                        insert_article(
                            conn,
                            {
                                "gallery_id": item.gallery_id,
                                "gallery_name": item.gallery_name,
                                "post_no": item.post_no,
                                "url": item.url,
                                "title": item.title,
                                "author": item.author,
                                "created_raw": item.created_raw,
                                "views": item.views,
                                "recommends": item.recommends,
                                "comments_count": item.comments_count,
                                "body_text": body_text,
                                "image_count": image_count,
                                "status": status,
                                "reject_reason": reason,
                            },
                        )

                time.sleep(random.uniform(delay_min, delay_max))

    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="디시인사이드 인기글 수집기")
    parser.add_argument("--gallery", help="특정 갤러리 ID만 수집 (예: singlebungle1472)")
    parser.add_argument("--limit", type=int, help="이번 실행에서 가져올 최대 본문 수")
    parser.add_argument("--dry-run", action="store_true", help="DB에 저장하지 않고 테스트 실행")
    args = parser.parse_args()

    cfg = load_config()
    stats = collect(cfg, only_gallery=args.gallery, max_articles=args.limit, dry_run=args.dry_run)
    print("\n=== 수집 결과 요약 ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
