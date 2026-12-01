"""OSMU 홍보 문구 자동 생성기 (Threads / X / 숏폼 대본 초안).

블로그 글이 발행될 때 외부 유입과 초기 백링크 확보를 위해
바로 복사·게시할 수 있는 SNS 요약 카드를 pipeline/work/social/ 에 자동 생성합니다.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from db import REPO_ROOT

DEFAULT_SITE_BASE = "https://hub-bin.github.io/earth-archive"


def _extract_headings(body: str) -> list[str]:
    headings: list[str] = []
    for line in body.splitlines():
        m = re.match(r"^##\s+(.+)$", line.strip())
        if m:
            clean = re.sub(r"^\d+\.\s*", "", m.group(1)).strip()
            headings.append(clean)
    return headings


def build_social_snippets(
    frontmatter: dict[str, Any],
    body: str,
    slug: str,
    *,
    site_base: str = DEFAULT_SITE_BASE,
) -> str:
    lang = str(frontmatter.get("lang", "ko")).strip().lower()
    title = str(frontmatter.get("title", "")).strip()
    desc = str(frontmatter.get("description", "")).strip()
    tags = [str(t).strip().lstrip("#") for t in (frontmatter.get("tags") or []) if str(t).strip()]
    clean_slug = slug[3:] if (lang == "en" and slug.startswith("en-")) else slug
    url = (
        f"{site_base.rstrip('/')}/en/posts/{clean_slug}/"
        if lang == "en"
        else f"{site_base.rstrip('/')}/posts/{clean_slug}/"
    )
    hashtags = " ".join(f"#{t}" for t in tags[:5])
    headings = _extract_headings(body)[:3]

    if lang == "en":
        bullets = "\n".join(f"- {h}" for h in headings) or f"- {desc}"
        return (
            f"=== [X / Twitter Post] ===\n"
            f"{title}\n\n"
            f"{desc}\n\n"
            f"Full deep dive: {url}\n"
            f"{hashtags}\n\n"
            f"=== [Threads / LinkedIn Post] ===\n"
            f"{title}\n\n"
            f"Key takeaways:\n{bullets}\n\n"
            f"Read the full fact-checked story:\n{url}\n"
            f"{hashtags}\n"
        )

    bullets = "\n".join(f"• {h}" for h in headings) or f"• {desc}"
    return (
        f"=== [스레드(Threads) / X 홍보용] ===\n"
        f"{title}\n\n"
        f"{desc}\n\n"
        f"핵심 포인트:\n{bullets}\n\n"
        f"전문 읽기 👉 {url}\n"
        f"{hashtags}\n\n"
        f"=== [숏폼(릴스·쇼츠) 30초 오프닝 대본] ===\n"
        f"[후킹] {title}\n"
        f"[요약] {desc}\n"
        f"[전개] {' / '.join(headings)}\n"
        f"[CTA] 자세한 배경과 비교 표는 프로필 링크 '지구의 서재'에서 확인해 보세요!\n"
    )


def save_social_snippet(
    frontmatter: dict[str, Any],
    body: str,
    slug: str,
    *,
    out_dir: Path | None = None,
) -> Path:
    target_dir = out_dir or (REPO_ROOT / "pipeline" / "work" / "social")
    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / f"{slug}.txt"
    content = build_social_snippets(frontmatter, body, slug)
    out_path.write_text(content, encoding="utf-8")
    return out_path
