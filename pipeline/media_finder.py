"""저작권 안전한 실제 사진 수집기 (Wikimedia Commons API 기반).

- Public Domain / CC0 / CC BY / CC BY-SA 등 재사용·상업적 이용이 허용된 라이선스만 자동 선별합니다.
- 선택된 이미지를 public/images/에 로컬 저장하고, 법적 요건을 충족하는 출처·라이선스 캡션을 자동 생성합니다.
"""

from __future__ import annotations

import argparse
import html
import io
import re
from pathlib import Path
from typing import Any

import requests

try:
    from PIL import Image, ImageOps
except Exception:  # pragma: no cover - optional optimization dependency
    Image = None
    ImageOps = None

from db import REPO_ROOT, load_config, resolve_repo_path

COMMONS_API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "EarthArchiveBlogBot/1.0 (https://hub-bin.github.io)"

# 상업적 블로그(애드센스 포함)에서도 출처 표기 시 안전하게 사용할 수 있는 라이선스 패턴
SAFE_LICENSE_PREFIXES = (
    "public domain",
    "pd",
    "cc0",
    "cc-zero",
    "cc by",
    "cc-by",
)
DISALLOWED_LICENSE_TOKENS = ("nc", "nd", "noncommercial", "noderivs", "copyrighted", "fair use")


def _strip_html(raw: str) -> str:
    text = re.sub(r"<[^>]+>", "", raw or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def is_commercial_safe_license(license_short: str) -> bool:
    norm = (license_short or "").strip().lower()
    if not norm:
        return False
    if any(tok in norm for tok in DISALLOWED_LICENSE_TOKENS):
        return False
    return any(norm.startswith(prefix) or prefix in norm for prefix in SAFE_LICENSE_PREFIXES)


def search_commons_images(query: str, limit: int = 8) -> list[dict[str, Any]]:
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrnamespace": 6,  # File: namespace
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrlimit": limit,
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": 1200,
    }
    resp = requests.get(
        COMMONS_API,
        params=params,
        headers={"User-Agent": USER_AGENT},
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()
    pages = (data.get("query") or {}).get("pages") or {}

    results: list[dict[str, Any]] = []
    for page in pages.values():
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        if mime not in {"image/jpeg", "image/png", "image/webp"}:
            continue
        width = int(info.get("width", 0))
        height = int(info.get("height", 0))
        if width < 600 or height < 350:
            continue

        meta = info.get("extmetadata") or {}
        license_short = _strip_html((meta.get("LicenseShortName") or {}).get("value", ""))
        if not is_commercial_safe_license(license_short):
            continue

        artist = _strip_html((meta.get("Artist") or {}).get("value", "")) or "Wikimedia Commons 기여자"
        license_url = _strip_html((meta.get("LicenseUrl") or {}).get("value", ""))
        desc = _strip_html((meta.get("ImageDescription") or {}).get("value", ""))
        thumb_url = info.get("thumburl") or info.get("url")
        page_url = info.get("descriptionurl", "")

        results.append(
            {
                "title": page.get("title", ""),
                "width": width,
                "height": height,
                "mime": mime,
                "license": license_short,
                "license_url": license_url,
                "artist": artist[:80],
                "description": desc[:180],
                "download_url": thumb_url,
                "source_page": page_url,
            }
        )

    results.sort(key=lambda x: x["width"], reverse=True)
    return results


def _optimize_image_bytes(raw: bytes, ext: str, max_width: int = 1200) -> bytes:
    """Pillow가 설치된 환경에서 이미지를 웹 로딩용으로 안전하게 경량화합니다."""
    if Image is None or ImageOps is None or not raw:
        return raw
    try:
        lanczos = getattr(getattr(Image, "Resampling", Image), "LANCZOS")
        mediancut = getattr(getattr(Image, "Quantize", Image), "MEDIANCUT")
        with Image.open(io.BytesIO(raw)) as im:
            im = ImageOps.exif_transpose(im)
            w, h = im.size
            if w > max_width:
                new_h = max(1, int(round(h * (max_width / w))))
                im = im.resize((max_width, new_h), lanczos)
            buf = io.BytesIO()
            if ext == ".png":
                has_alpha = im.mode in ("RGBA", "LA") or ("transparency" in im.info)
                if not has_alpha and len(raw) > 700 * 1024:
                    im.convert("RGB").quantize(colors=256, method=mediancut).save(
                        buf, format="PNG", optimize=True
                    )
                else:
                    im.save(buf, format="PNG", optimize=True, compress_level=9)
            else:
                if im.mode not in ("RGB", "L"):
                    im = im.convert("RGB")
                im.save(buf, format="JPEG", quality=82, optimize=True, progressive=True)
            out = buf.getvalue()
            return out if 0 < len(out) < len(raw) else raw
    except Exception:
        return raw


def download_image(item: dict[str, Any], filename_stem: str) -> tuple[Path, str]:
    cfg = load_config()
    images_dir = resolve_repo_path(cfg["paths"]["images_dir"])
    images_dir.mkdir(parents=True, exist_ok=True)

    ext = ".png" if item["mime"] == "image/png" else ".jpg"
    safe_stem = re.sub(r"[^a-z0-9-]+", "-", filename_stem.lower()).strip("-")
    out_path = images_dir / f"{safe_stem}{ext}"

    resp = requests.get(
        item["download_url"],
        headers={"User-Agent": USER_AGENT},
        timeout=20,
    )
    resp.raise_for_status()
    out_path.write_bytes(_optimize_image_bytes(resp.content, ext))

    web_path = f"/images/{out_path.name}"
    caption = (
        f"사진: {item['artist']} ({item['license']}, Wikimedia Commons)"
    )
    return out_path, f"![{item['description'] or safe_stem}]({web_path})\n*{caption}*"


def main() -> None:
    parser = argparse.ArgumentParser(description="Wikimedia Commons 저작권 안전 이미지 검색/다운로드")
    parser.add_argument("query", help="영문 검색어 권장 (예: Atari 2600 console)")
    parser.add_argument("--limit", type=int, default=8, help="검색 개수")
    parser.add_argument("--download-first", metavar="SLUG", help="지정한 번호(기본 1번)의 이미지를 public/images/<SLUG>로 저장")
    parser.add_argument("--index", type=int, default=1, help="다운로드할 검색 결과 번호 (1부터 시작)")
    args = parser.parse_args()

    items = search_commons_images(args.query, limit=args.limit)
    if not items:
        print("조건(상업적 이용 가능 라이선스 + 고해상도)에 맞는 이미지를 찾지 못했습니다.")
        return

    for idx, item in enumerate(items, start=1):
        print(f"[{idx}] {item['title']} ({item['width']}x{item['height']}) | {item['license']} | {item['artist']}")
        print(f"    URL: {item['download_url']}")

    if args.download_first:
        pick_idx = max(0, min(args.index - 1, len(items) - 1))
        saved, md = download_image(items[pick_idx], args.download_first)
        print(f"\n저장 완료: {saved.relative_to(REPO_ROOT)}")
        print(f"마크다운 삽입 코드:\n{md}")


if __name__ == "__main__":
    main()
