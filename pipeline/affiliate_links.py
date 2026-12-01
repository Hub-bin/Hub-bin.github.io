"""쿠팡 파트너스 & 아마존 어소시에이트 제휴 링크 관리 도구.

기능:
1. pipeline/affiliate_map.yaml 에 글별(slug) 쿠팡 파트너스 링크(https://link.coupang.com/a/...)를 적어두면
   한 번에 모든 해당 한국어 포스트의 affiliateItems + 쿠팡 필수 고지 문구를 일괄 반영합니다.
2. 쿠팡 파트너스 Open API 키(COUPANG_ACCESS_KEY, COUPANG_SECRET_KEY)가 발급되면
   일반 쿠팡 상품/검색 URL을 공식 딥링크(link.coupang.com)로 자동 변환할 수 있습니다.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

import requests
import yaml

from db import REPO_ROOT, load_config, resolve_repo_path

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.DOTALL)
COUPANG_API_DOMAIN = "https://api-gateway.coupang.com"
COUPANG_DEEPLINK_PATH = "/v2/providers/affiliate_open_api/apis/openapi/v1/deeplink"
COUPANG_REQUIRED_DISCLOSURE = (
    "이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."
)
DEFAULT_MAP_PATH = REPO_ROOT / "pipeline" / "affiliate_map.yaml"


def build_coupang_hmac_authorization(
    method: str,
    path: str,
    access_key: str,
    secret_key: str,
    *,
    now: datetime | None = None,
) -> str:
    """쿠팡 파트너스 Open API 공식 CEA HMAC-SHA256 인증 헤더를 생성합니다."""
    dt = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    signed_date = dt.strftime("%y%m%dT%H%M%SZ")
    path_only, _, query = path.partition("?")
    message = f"{signed_date}{method.upper()}{path_only}{query}"
    signature = hmac.new(
        secret_key.encode("utf-8"),
        message.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return f"CEA algorithm=HmacSHA256, access-key={access_key}, signed-date={signed_date}, signature={signature}"


def convert_to_coupang_deeplinks(
    urls: list[str],
    *,
    access_key: str | None = None,
    secret_key: str | None = None,
    sub_id: str = "eartharchive",
) -> list[dict[str, str]]:
    """쿠팡 파트너스 Open API를 호출해 일반 쿠팡 URL을 공식 제휴 단축 링크로 변환합니다."""
    ak = access_key or os.environ.get("COUPANG_ACCESS_KEY", "").strip()
    sk = secret_key or os.environ.get("COUPANG_SECRET_KEY", "").strip()
    if not ak or not sk:
        raise RuntimeError(
            "COUPANG_ACCESS_KEY 와 COUPANG_SECRET_KEY 환경변수가 필요합니다. "
            "(쿠팡 파트너스 승인 후 추가기능 → 파트너스 API에서 발급)"
        )

    auth_header = build_coupang_hmac_authorization("POST", COUPANG_DEEPLINK_PATH, ak, sk)
    resp = requests.post(
        f"{COUPANG_API_DOMAIN}{COUPANG_DEEPLINK_PATH}",
        headers={
            "Authorization": auth_header,
            "Content-Type": "application/json;charset=UTF-8",
        },
        json={"coupangUrls": urls, "subId": sub_id},
        timeout=15,
    )
    resp.raise_for_status()
    payload = resp.json()
    return list(payload.get("data") or [])


def build_coupang_search_url(keyword: str) -> str:
    return f"https://www.coupang.com/np/search?q={quote_plus(keyword.strip())}"


def apply_affiliate_map(
    map_path: Path | None = None,
    posts_dir: Path | None = None,
) -> int:
    """affiliate_map.yaml에 등록된 쿠팡 파트너스 링크를 해당 마크다운 포스트에 일괄 반영합니다."""
    cfg = load_config()
    target_map = map_path or DEFAULT_MAP_PATH
    target_posts = posts_dir or resolve_repo_path(cfg["paths"]["posts_dir"])

    if not target_map.exists():
        raise FileNotFoundError(f"매핑 파일이 없습니다: {target_map}")

    mapping: dict[str, Any] = yaml.safe_load(target_map.read_text(encoding="utf-8")) or {}
    posts_cfg: dict[str, list[dict[str, Any]]] = mapping.get("posts") or {}

    updated = 0
    for slug, items in posts_cfg.items():
        if not items:
            continue
        active_items = [
            item for item in items if str(item.get("url", "")).strip() and "여기에_" not in str(item.get("url", ""))
        ]
        if not active_items:
            continue

        md_path = target_posts / f"{slug}.md"
        if not md_path.exists():
            print(f"[건너뜀] 포스트 없음: {md_path.name}")
            continue

        raw = md_path.read_text(encoding="utf-8")
        match = FRONTMATTER_RE.match(raw)
        if not match:
            continue

        fm = yaml.safe_load(match.group(1)) or {}
        body = match.group(2)

        fm["affiliateItems"] = active_items
        if any("coupang.com" in str(it.get("url", "")).lower() for it in active_items):
            fm["affiliateDisclosure"] = COUPANG_REQUIRED_DISCLOSURE

        fm_yaml = yaml.safe_dump(
            fm,
            allow_unicode=True,
            sort_keys=False,
            default_flow_style=False,
        ).strip()
        md_path.write_text(f"---\n{fm_yaml}\n---\n{body}", encoding="utf-8")
        print(f"[반영 완료] {md_path.name} ({len(active_items)}개 제휴 링크)")
        updated += 1

    return updated


def main() -> None:
    parser = argparse.ArgumentParser(description="쿠팡 파트너스 제휴 링크 관리 도구")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("apply", help="pipeline/affiliate_map.yaml의 링크를 각 마크다운 포스트에 일괄 반영")

    conv = sub.add_parser("deeplink", help="쿠팡 파트너스 API로 검색어 또는 쿠팡 URL을 단축 제휴 링크로 변환")
    conv.add_argument("--keyword", help="쿠팡 검색어로 링크 생성 (예: 크리스마스 미니트리)")
    conv.add_argument("--url", help="직접 변환할 쿠팡 상품 URL")

    args = parser.parse_args()
    if args.command == "apply":
        cnt = apply_affiliate_map()
        print(f"\n총 {cnt}개 포스트의 제휴 링크를 업데이트했습니다.")
    elif args.command == "deeplink":
        target_url = args.url or (build_coupang_search_url(args.keyword) if args.keyword else "")
        if not target_url:
            raise SystemExit("--keyword 또는 --url 중 하나를 입력하세요.")
        res = convert_to_coupang_deeplinks([target_url])
        for row in res:
            print(f"원본: {row.get('originalUrl')}")
            print(f"단축: {row.get('shortenUrl')}")


if __name__ == "__main__":
    main()
