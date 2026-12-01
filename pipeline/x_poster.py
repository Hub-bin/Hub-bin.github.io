"""공식 X (Twitter) API v2 자동 포스팅 모듈 (OAuth 1.0a, 외부 추가 라이브러리 불필요).

동작 방식:
- src/content/posts/*.md 중 현재 공개 상태(pubDate <= 현재 시각, draft != true)이면서
  pipeline/x_posted.json 에 아직 기록되지 않은 최신 글을 선별해 X에 자동 게시합니다.
- 한 번 실행당 최대 --max-per-run 편(기본 2편)만 게시해 스팸성 폭주를 방지합니다.
- X API 키 4종이 설정되지 않았으면 오류 없이 안전하게 건너뜁니다.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

import requests

from db import REPO_ROOT, load_config, resolve_repo_path
from scheduler import KST, now_kst, parse_frontmatter, parse_pub_date

X_TWEETS_ENDPOINT = "https://api.x.com/2/tweets"
DEFAULT_STATE_PATH = REPO_ROOT / "pipeline" / "x_posted.json"
DEFAULT_SITE_BASE = "https://hub-bin.github.io"
T_CO_URL_LEN = 23


def _percent_encode(value: str) -> str:
    return quote(str(value), safe="-._~")


def build_oauth1_header(
    method: str,
    url: str,
    *,
    api_key: str,
    api_secret: str,
    access_token: str,
    access_token_secret: str,
    nonce: str | None = None,
    timestamp: str | None = None,
) -> str:
    """RFC 5849 OAuth 1.0a HMAC-SHA1 Authorization 헤더 생성."""
    oauth_params = {
        "oauth_consumer_key": api_key,
        "oauth_nonce": nonce or secrets.token_hex(16),
        "oauth_signature_method": "HMAC-SHA1",
        "oauth_timestamp": timestamp or str(int(time.time())),
        "oauth_token": access_token,
        "oauth_version": "1.0",
    }

    sorted_pairs = sorted(
        (_percent_encode(k), _percent_encode(v)) for k, v in oauth_params.items()
    )
    param_string = "&".join(f"{k}={v}" for k, v in sorted_pairs)
    base_string = "&".join(
        [
            method.upper(),
            _percent_encode(url),
            _percent_encode(param_string),
        ]
    )
    signing_key = f"{_percent_encode(api_secret)}&{_percent_encode(access_token_secret)}"
    digest = hmac.new(
        signing_key.encode("utf-8"),
        base_string.encode("utf-8"),
        hashlib.sha1,
    ).digest()
    signature = base64.b64encode(digest).decode("ascii")
    oauth_params["oauth_signature"] = signature

    header_parts = ", ".join(
        f'{_percent_encode(k)}="{_percent_encode(v)}"'
        for k, v in sorted(oauth_params.items())
    )
    return f"OAuth {header_parts}"


def _weighted_tweet_len(text: str, url_count: int = 1) -> int:
    """X의 가중 글자 수 계산 (한글/CJK=2, 영문/기호=1, URL=23 고정)."""
    # URL 길이를 제외한 본문 가중치 + URL 1개당 23
    non_url = text
    weight = 0
    for ch in non_url:
        weight += 2 if ord(ch) > 0x1100 else 1
    return weight


def compose_tweet_text(
    frontmatter: dict[str, Any],
    slug: str,
    *,
    site_base: str = DEFAULT_SITE_BASE,
) -> str:
    """X 280 가중 글자 제한에 맞춰 제목·한줄요약·URL·해시태그를 조합합니다."""
    lang = str(frontmatter.get("lang", "ko")).strip().lower()
    title = str(frontmatter.get("title", slug)).strip()
    desc = str(frontmatter.get("description", "")).strip()
    tags = [str(t).strip().lstrip("#") for t in (frontmatter.get("tags") or []) if str(t).strip()]

    clean_slug = slug[3:] if (lang == "en" and slug.startswith("en-")) else slug
    url = (
        f"{site_base.rstrip('/')}/en/posts/{clean_slug}/"
        if lang == "en"
        else f"{site_base.rstrip('/')}/posts/{clean_slug}/"
    )
    hashtags = " ".join(f"#{t}" for t in tags[:3])

    # X 정책상 URL은 실제 길이와 무관하게 23자로 계산됨
    def calc_len(body_without_url: str) -> int:
        return _weighted_tweet_len(body_without_url) + 1 + T_CO_URL_LEN

    # 1순위: 제목 + 짧은 요약 + 해시태그 + URL
    short_desc = desc.split(".")[0].strip()
    if short_desc and len(short_desc) > 75:
        short_desc = short_desc[:72].rstrip() + "..."

    candidates = [
        f"{title}\n\n{short_desc}\n\n{hashtags}".strip() if short_desc else "",
        f"{title}\n\n{hashtags}".strip(),
        title,
    ]
    for cand in candidates:
        if cand and calc_len(cand) <= 275:
            return f"{cand}\n{url}"

    # 제목 자체가 매우 긴 경우 안전하게 자름
    trimmed = title
    while trimmed and calc_len(trimmed + "...") > 275:
        trimmed = trimmed[:-1]
    return f"{trimmed.rstrip()}...\n{url}"


def load_posted_state(state_path: Path) -> dict[str, Any]:
    if not state_path.exists():
        return {}
    data = json.loads(state_path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def save_posted_state(state_path: Path, state: dict[str, Any]) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(
        json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def find_unposted_live_posts(
    posts_dir: Path,
    state: dict[str, Any],
    *,
    lang_filter: str = "all",
    now: datetime | None = None,
) -> list[dict[str, Any]]:
    current = (now or now_kst()).astimezone(KST)
    candidates: list[dict[str, Any]] = []

    if not posts_dir.exists():
        return []

    for md_path in sorted(posts_dir.glob("*.md")):
        slug = md_path.stem
        if slug in state:
            continue
        # 블로그 오픈 안내 샘플 글은 X 자동 홍보에서 제외
        if slug in {"welcome-sample", "en-welcome-sample"}:
            continue

        fm = parse_frontmatter(md_path)
        if not fm or fm.get("draft"):
            continue
        post_lang = str(fm.get("lang", "ko")).strip().lower()
        if lang_filter != "all" and post_lang != lang_filter:
            continue

        pub_dt = parse_pub_date(fm.get("pubDate"))
        if pub_dt is None or pub_dt > current:
            continue

        candidates.append(
            {
                "slug": slug,
                "lang": post_lang,
                "pub_date": pub_dt,
                "frontmatter": fm,
            }
        )

    # 가장 최근에 공개된 글부터 우선 게시
    candidates.sort(key=lambda x: x["pub_date"], reverse=True)
    return candidates


def post_tweet(
    text: str,
    *,
    api_key: str,
    api_secret: str,
    access_token: str,
    access_token_secret: str,
    timeout: float = 15.0,
) -> dict[str, Any]:
    auth_header = build_oauth1_header(
        "POST",
        X_TWEETS_ENDPOINT,
        api_key=api_key,
        api_secret=api_secret,
        access_token=access_token,
        access_token_secret=access_token_secret,
    )
    resp = requests.post(
        X_TWEETS_ENDPOINT,
        headers={
            "Authorization": auth_header,
            "Content-Type": "application/json",
        },
        json={"text": text},
        timeout=timeout,
    )
    if resp.status_code >= 400:
        raise RuntimeError(f"X API 오류 (HTTP {resp.status_code}): {resp.text[:400]}")
    return resp.json()


def run_auto_post(
    *,
    posts_dir: Path | None = None,
    state_path: Path | None = None,
    lang_filter: str = "all",
    max_per_run: int = 2,
    dry_run: bool = False,
    site_base: str = DEFAULT_SITE_BASE,
) -> int:
    cfg = load_config()
    target_posts = posts_dir or resolve_repo_path(cfg["paths"]["posts_dir"])
    target_state = state_path or DEFAULT_STATE_PATH

    api_key = os.environ.get("X_API_KEY", "").strip()
    api_secret = os.environ.get("X_API_SECRET", "").strip()
    access_token = os.environ.get("X_ACCESS_TOKEN", "").strip()
    access_token_secret = os.environ.get("X_ACCESS_TOKEN_SECRET", "").strip()

    if not dry_run and not all([api_key, api_secret, access_token, access_token_secret]):
        print(
            "[건너뜀] X API 인증 키 4종(X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_TOKEN_SECRET)이 "
            "아직 설정되지 않았습니다. X_API_GUIDE.md를 참고해 GitHub Secrets에 등록하세요."
        )
        return 0

    state = load_posted_state(target_state)
    pending = find_unposted_live_posts(target_posts, state, lang_filter=lang_filter)
    if not pending:
        print("새로 X에 게시할 공개 글이 없습니다.")
        return 0

    posted_count = 0
    for item in pending[:max_per_run]:
        slug = item["slug"]
        tweet_text = compose_tweet_text(item["frontmatter"], slug, site_base=site_base)
        if dry_run:
            print(f"\n--- [DRY-RUN] {slug} ({item['lang']}) ---")
            print(tweet_text)
            posted_count += 1
            continue

        result = post_tweet(
            tweet_text,
            api_key=api_key,
            api_secret=api_secret,
            access_token=access_token,
            access_token_secret=access_token_secret,
        )
        tweet_id = str((result.get("data") or {}).get("id") or "")
        state[slug] = {
            "tweet_id": tweet_id,
            "lang": item["lang"],
            "posted_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        save_posted_state(target_state, state)
        print(f"[X 게시 완료] {slug} -> https://x.com/dudqls103/status/{tweet_id}")
        posted_count += 1
        time.sleep(2)

    return posted_count


def main() -> None:
    parser = argparse.ArgumentParser(description="공식 X API v2 블로그 글 자동 포스팅 도구")
    parser.add_argument("--lang", choices=["all", "ko", "en"], default="ko", help="게시할 언어 선택 (기본: ko)")
    parser.add_argument("--max-per-run", type=int, default=2, help="1회 실행당 최대 트윗 수 (기본: 2)")
    parser.add_argument("--dry-run", action="store_true", help="실제 전송 없이 트윗 문구만 미리 보기")
    args = parser.parse_args()

    cnt = run_auto_post(lang_filter=args.lang, max_per_run=args.max_per_run, dry_run=args.dry_run)
    print(f"\n처리 완료: {cnt}건")


if __name__ == "__main__":
    main()
