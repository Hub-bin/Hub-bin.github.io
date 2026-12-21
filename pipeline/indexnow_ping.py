"""IndexNow 자동 색인 알림 스크립트 (Bing · DuckDuckGo · Yahoo · Copilot/AI 검색).

배포 직후 라이브 sitemap-0.xml의 URL 목록(영문 /en/ 및 인터랙티브 도구 /tools/ 포함)을
IndexNow API(https://api.indexnow.org/indexnow)에 전송해 빠른 해외·검색엔진 색인을 유도합니다.
"""

from __future__ import annotations

import argparse
import os
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

import requests

INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
DEFAULT_SITE = "https://hub-bin.github.io"
DEFAULT_KEY = "f4c8e2b7a9134d6580e1c2f7a4b9d306"
USER_AGENT = "EarthArchiveIndexNowBot/1.0 (https://hub-bin.github.io)"


def parse_sitemap_urls(xml_text: str, host: str) -> list[str]:
    """sitemap-0.xml 문자열에서 동일 호스트의 고유 URL 목록을 추출합니다."""
    root = ET.fromstring(xml_text)
    urls: list[str] = []
    seen: set[str] = set()
    for elem in root.iter():
        if elem.tag.endswith("loc") and elem.text:
            url = elem.text.strip()
            if urlparse(url).netloc == host and url not in seen:
                seen.add(url)
                urls.append(url)
    return urls


def build_indexnow_payload(site_url: str, key: str, url_list: list[str]) -> dict:
    base = site_url.rstrip("/")
    host = urlparse(base).netloc
    return {
        "host": host,
        "key": key,
        "keyLocation": f"{base}/{key}.txt",
        "urlList": url_list,
    }


def submit_indexnow(
    site_url: str = DEFAULT_SITE,
    key: str = DEFAULT_KEY,
    max_urls: int = 500,
    dry_run: bool = False,
) -> int:
    base = site_url.rstrip("/")
    host = urlparse(base).netloc
    sitemap_url = f"{base}/sitemap-0.xml"

    resp = requests.get(sitemap_url, headers={"User-Agent": USER_AGENT}, timeout=20)
    resp.raise_for_status()
    urls = parse_sitemap_urls(resp.text, host)[:max_urls]
    if not urls:
        print("[IndexNow] 제출할 URL이 없습니다.")
        return 0

    payload = build_indexnow_payload(base, key, urls)
    if dry_run:
        print(f"[IndexNow][DRY-RUN] host={payload['host']} urls={len(urls)} keyLocation={payload['keyLocation']}")
        return len(urls)

    post_resp = requests.post(
        INDEXNOW_ENDPOINT,
        json=payload,
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": USER_AGENT},
        timeout=20,
    )
    print(f"[IndexNow] 제출 완료: HTTP {post_resp.status_code} ({len(urls)}개 URL)")
    if post_resp.status_code not in (200, 202):
        print(f"[IndexNow] 응답 본문: {post_resp.text[:300]}")
    return len(urls)


def main() -> None:
    parser = argparse.ArgumentParser(description="Submit sitemap URLs to IndexNow")
    parser.add_argument("--site", default=os.environ.get("SITE_URL", DEFAULT_SITE))
    parser.add_argument("--key", default=os.environ.get("INDEXNOW_KEY", DEFAULT_KEY))
    parser.add_argument("--max-urls", type=int, default=500)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    try:
        submit_indexnow(
            site_url=args.site,
            key=args.key,
            max_urls=args.max_urls,
            dry_run=args.dry_run,
        )
    except Exception as exc:
        print(f"[IndexNow] 경고: 알림 전송 중 예외 발생 (배포는 계속 진행): {exc}")


if __name__ == "__main__":
    main()
