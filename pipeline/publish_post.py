"""가공된 블로그 원고(JSON)를 검증 후 Astro 마크다운 포스트로 예약 발행합니다."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

from db import (
    REPO_ROOT,
    get_connection,
    init_db,
    load_config,
    resolve_repo_path,
    update_article_status,
)
from scheduler import find_next_available_slots, parse_pub_date
from social_snippet import save_social_snippet

ALLOWED_KO_CATEGORIES = {
    "세계·문화",
    "이슈·트렌드",
    "과학·테크",
    "사람·사연",
    "지식·상식",
}
ALLOWED_EN_CATEGORIES = {
    "Science & Tech",
    "World & Culture",
    "Trends & Economy",
    "Human Stories",
    "Knowledge",
}
ALLOWED_CATEGORIES = ALLOWED_KO_CATEGORIES | ALLOWED_EN_CATEGORIES

# CommonMark에서 **'...'**라는 / **...)**은 처럼 따옴표·괄호와 한글 조사가 맞닿을 때
# 볼드 처리가 풀려 ** 기호가 그대로 노출되는 문제를 방지합니다.
BOLD_SPAN_RE = re.compile(r"\*\*(.+?)\*\*")
EDGE_PUNCT_CHARS = set("'\"()[]{}<>‘’“”.,!?;:·~")


def fix_korean_markdown_bold(markdown_text: str) -> str:
    """문장부호+한글 조사 충돌로 깨지는 **강조** 문법을 안전한 <strong> 태그로 정규화합니다."""
    lines = markdown_text.splitlines()
    in_code_block = False
    fixed_lines: list[str] = []

    def _replace(match: re.Match[str]) -> str:
        inner = match.group(1)
        if not inner.strip():
            return match.group(0)
        # 시작/끝이 문장부호이거나 바로 뒤에 공백이 아닌 문자(한글 조사 등)가 붙는 경우 안전하게 <strong> 변환
        end_idx = match.end()
        next_char = line[end_idx] if end_idx < len(line) else ""
        starts_or_ends_punct = (inner[0] in EDGE_PUNCT_CHARS) or (inner[-1] in EDGE_PUNCT_CHARS)
        tight_korean_suffix = bool(next_char) and not next_char.isspace()
        if starts_or_ends_punct or tight_korean_suffix:
            return f"<strong>{inner}</strong>"
        return match.group(0)

    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            fixed_lines.append(line)
            continue
        if in_code_block:
            fixed_lines.append(line)
            continue
        fixed_lines.append(BOLD_SPAN_RE.sub(_replace, line))

    return "\n".join(fixed_lines)


def sanitize_slug(raw_slug: str) -> str:
    slug = raw_slug.strip().lower()
    slug = re.sub(r"[^a-z0-9-]+", "-", slug)
    slug = re.sub(r"-+", "-", slug).strip("-")
    if not slug:
        raise ValueError("유효한 영문/숫자 slug가 필요합니다 (예: japan-vending-machine-culture).")
    return slug


MARKDOWN_IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")


def count_post_images(payload: dict[str, Any]) -> int:
    count = 1 if str(payload.get("heroImage", "")).strip() else 0
    body = str(payload.get("body", ""))
    count += len(MARKDOWN_IMAGE_RE.findall(body))
    return count


def validate_post_payload(
    payload: dict[str, Any],
    *,
    min_body_chars: int = 800,
    min_images: int = 5,
    force: bool = False,
) -> None:
    for field in ("slug", "title", "description", "body"):
        if not str(payload.get(field, "")).strip():
            raise ValueError(f"필수 필드가 비어 있습니다: {field}")

    lang = str(payload.get("lang", "ko")).strip().lower()
    if lang not in {"ko", "en"}:
        raise ValueError(f"허용되지 않은 언어 코드입니다: {lang} (허용: ko, en)")

    default_cat = "Science & Tech" if lang == "en" else "이슈·트렌드"
    category = str(payload.get("category", default_cat)).strip()
    allowed_cats = ALLOWED_EN_CATEGORIES if lang == "en" else ALLOWED_KO_CATEGORIES
    if category not in allowed_cats:
        raise ValueError(f"허용되지 않은 카테고리입니다({lang}): {category} (허용: {sorted(allowed_cats)})")

    plain_body = re.sub(r"\s+", "", str(payload["body"]))
    if not force and len(plain_body) < min_body_chars:
        raise ValueError(
            f"본문 길이가 너무 짧습니다 ({len(plain_body)}자 < {min_body_chars}자). "
            "애드센스/SEO 품질을 위해 배경 설명을 보강하거나 --force 를 사용하세요."
        )

    img_count = count_post_images(payload)
    if not force and min_images > 0 and img_count < min_images:
        raise ValueError(
            f"이미지 수가 부족합니다 ({img_count}장 < 최소 {min_images}장). "
            "대표 삽화 + 본문 참고 사진(media_finder.py)을 최소 5장 이상 포함하거나 --force 를 사용하세요."
        )


def render_markdown(frontmatter: dict[str, Any], body: str) -> str:
    fm_yaml = yaml.safe_dump(
        frontmatter,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    ).strip()
    normalized_body = fix_korean_markdown_bold(body.strip())
    return f"---\n{fm_yaml}\n---\n\n{normalized_body}\n"


def publish_from_payload(
    payload: dict[str, Any],
    *,
    config: dict[str, Any] | None = None,
    force: bool = False,
    x_share: bool = False,
) -> Path:
    cfg = config or load_config()
    pub_cfg = cfg.get("publishing", {})
    validate_post_payload(
        payload,
        min_body_chars=int(pub_cfg.get("min_body_chars", 800)),
        min_images=int(pub_cfg.get("min_images", 5)),
        force=force,
    )

    lang = str(payload.get("lang", "ko")).strip().lower()
    slug = sanitize_slug(str(payload["slug"]))
    if lang == "en" and not slug.startswith("en-"):
        slug = f"en-{slug}"
    posts_dir = resolve_repo_path(cfg["paths"]["posts_dir"])
    posts_dir.mkdir(parents=True, exist_ok=True)
    out_path = posts_dir / f"{slug}.md"

    if out_path.exists() and not force:
        raise FileExistsError(f"이미 존재하는 포스트입니다: {out_path}")

    raw_pub_date = payload.get("pubDate")
    if not raw_pub_date or str(raw_pub_date).strip().lower() == "auto":
        next_slots = find_next_available_slots(posts_dir, cfg["schedule"]["slots_kst"], count=1)
        pub_dt = next_slots[0]
    else:
        parsed = parse_pub_date(raw_pub_date)
        if parsed is None:
            raise ValueError(f"pubDate 형식이 올바르지 않습니다: {raw_pub_date}")
        pub_dt = parsed

    pub_date_iso = pub_dt.isoformat(timespec="seconds")

    tags = payload.get("tags") or []
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",") if t.strip()]

    default_cat = "Science & Tech" if lang == "en" else "이슈·트렌드"
    frontmatter: dict[str, Any] = {
        "lang": lang,
        "title": str(payload["title"]).strip(),
        "description": str(payload["description"]).strip(),
        "pubDate": pub_date_iso,
        "category": str(payload.get("category", default_cat)).strip(),
        "tags": [str(t).strip().lstrip("#") for t in tags if str(t).strip()],
    }

    if payload.get("translationSlug"):
        frontmatter["translationSlug"] = sanitize_slug(str(payload["translationSlug"]))
    if payload.get("heroImage"):
        frontmatter["heroImage"] = str(payload["heroImage"]).strip()
    if payload.get("heroAlt"):
        frontmatter["heroAlt"] = str(payload["heroAlt"]).strip()
    if payload.get("sourceNote"):
        frontmatter["sourceNote"] = str(payload["sourceNote"]).strip()
    if payload.get("affiliateItems"):
        frontmatter["affiliateItems"] = payload["affiliateItems"]
    if payload.get("affiliateDisclosure"):
        frontmatter["affiliateDisclosure"] = str(payload["affiliateDisclosure"]).strip()
    if payload.get("recommendedTool"):
        frontmatter["recommendedTool"] = str(payload["recommendedTool"]).strip()
    is_x_share = bool(x_share or payload.get("xShare", False))
    if is_x_share and lang == "ko":
        frontmatter["xShare"] = True
    frontmatter["draft"] = bool(payload.get("draft", False))

    out_path.write_text(render_markdown(frontmatter, str(payload["body"])), encoding="utf-8")

    # OSMU 홍보 문구 자동 생성 (실제 레포 내 발행 시 pipeline/work/social/에 저장)
    social_dir = posts_dir.parent / "social" if posts_dir.parent != REPO_ROOT / "src" / "content" else None
    snippet_path = save_social_snippet(frontmatter, str(payload["body"]), slug, out_dir=social_dir)

    article_id = payload.get("article_id")
    if article_id is not None:
        db_path = resolve_repo_path(cfg["paths"]["db_path"])
        init_db(db_path)
        with get_connection(db_path) as conn:
            update_article_status(
                conn,
                int(article_id),
                "published",
                published_slug=slug,
                scheduled_pub_date=pub_date_iso,
            )

    try:
        display_path = out_path.relative_to(REPO_ROOT)
    except ValueError:
        display_path = out_path

    print(f"[예약 발행 완료] {display_path}")
    print(f"  제목: {frontmatter['title']}")
    print(f"  공개 예정 시각(KST): {pub_date_iso}")
    if frontmatter.get("xShare"):
        print("  X 선별 피드(rss-x.xml): 포함 (xShare: true)")
    print(f"  SNS 홍보 문구: {snippet_path}")
    return out_path


def git_commit_and_push(message: str) -> None:
    subprocess.run(["git", "-C", str(REPO_ROOT), "add", "src/content/posts", "public/images"], check=True)
    status = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "status", "--porcelain"],
        capture_output=True,
        text=True,
        check=True,
    )
    if not status.stdout.strip():
        print("커밋할 변경 사항이 없습니다.")
        return
    subprocess.run(["git", "-C", str(REPO_ROOT), "commit", "-m", message], check=True)
    subprocess.run(["git", "-C", str(REPO_ROOT), "push"], check=True)
    print("Git 커밋 및 푸시 완료!")


def main() -> None:
    parser = argparse.ArgumentParser(description="가공된 원고 JSON을 Astro 예약 포스트로 발행")
    parser.add_argument("input_json", help="원고 JSON 파일 경로 ('-' 입력 시 stdin 사용)")
    parser.add_argument("--force", action="store_true", help="길이 검증 완화 및 기존 파일 덮어쓰기")
    parser.add_argument("--x-share", action="store_true", help="X 선별 RSS 피드(rss-x.xml)에 포함 (xShare: true)")
    parser.add_argument("--git-push", action="store_true", help="저장 후 즉시 git commit & push")
    parser.add_argument("--commit-msg", default="chore: schedule curated blog post", help="Git 커밋 메시지")
    args = parser.parse_args()

    raw_text = sys.stdin.read() if args.input_json == "-" else Path(args.input_json).read_text(encoding="utf-8")
    payload = json.loads(raw_text)

    if isinstance(payload, list):
        for item in payload:
            publish_from_payload(item, force=args.force, x_share=args.x_share)
    else:
        publish_from_payload(payload, force=args.force, x_share=args.x_share)

    if args.git_push:
        git_commit_and_push(args.commit_msg)


if __name__ == "__main__":
    main()
