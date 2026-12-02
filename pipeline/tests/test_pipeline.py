"""파이프라인 핵심 모듈 단위 테스트 (외부 네트워크 없이 오프라인 실행 가능)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PIPELINE_DIR))

from affiliate_links import (  # noqa: E402
    COUPANG_REQUIRED_DISCLOSURE,
    apply_affiliate_map,
    build_coupang_hmac_authorization,
)
from collector import (  # noqa: E402
    evaluate_prefilter,
    parse_article_html,
    parse_fmkorea_article_html,
    parse_fmkorea_list_html,
    parse_list_html,
    parse_rss_xml,
)
from db import (  # noqa: E402
    article_exists,
    fetch_by_status,
    get_connection,
    init_db,
    insert_article,
    normalize_title_key,
    similar_title_exists,
)
from media_finder import is_commercial_safe_license  # noqa: E402
from publish_post import fix_korean_markdown_bold, publish_from_payload, sanitize_slug  # noqa: E402
from scheduler import KST, build_buffer_report, find_next_available_slots  # noqa: E402
from x_poster import (  # noqa: E402
    build_oauth1_header,
    compose_tweet_text,
    find_unposted_live_posts,
)

SAMPLE_LIST_HTML = """
<table>
  <tbody>
    <tr class="ub-content us-post" data-type="icon_notice">
      <td class="gall_num">공지</td>
      <td class="gall_tit"><a href="/mgallery/board/view/?id=singlebungle1472&no=1">필독 공지</a></td>
      <td class="gall_writer">운영자</td>
      <td class="gall_date" title="2026-12-01 09:00:00">12.01</td>
      <td class="gall_count">9999</td>
      <td class="gall_recommend">100</td>
    </tr>
    <tr class="ub-content us-post" data-type="icon_pic">
      <td class="gall_num">12345</td>
      <td class="gall_tit">
        <a href="/mgallery/board/view/?id=singlebungle1472&no=12345">북유럽 사람들이 겨울에 커피를 엄청 마시는 이유</a>
        <span class="reply_num">[42]</span>
      </td>
      <td class="gall_writer">지구인</td>
      <td class="gall_date" title="2026-12-01 11:30:00">11:30</td>
      <td class="gall_count">4,520</td>
      <td class="gall_recommend">87</td>
    </tr>
  </tbody>
</table>
"""

SAMPLE_ARTICLE_HTML = """
<html><body>
<div class="write_div">
  <p>핀란드와 노르웨이 등 북유럽 국가는 전 세계에서 1인당 커피 소비량이 가장 높은 지역으로 꼽힙니다.</p>
  <p>겨울철 일조량이 극도로 짧아 실내에서 보내는 시간이 길어지면서 자연스럽게 따뜻한 음료를 나누는 문화가 발달했습니다.</p>
  <img src="https://example.invalid/pic1.jpg" />
  <script>console.log('ignore me');</script>
  <p>특히 스웨덴의 피카(Fika) 문화처럼 커피와 함께 잠깐의 휴식을 갖는 습관이 직장과 일상 깊숙이 자리 잡았습니다.</p>
  <p>- dc official App</p>
</div>
</body></html>
"""


class PipelineTests(unittest.TestCase):
    def test_list_and_article_parsing(self) -> None:
        gallery = {"id": "singlebungle1472", "name": "싱글벙글지구촌", "type": "mgallery"}
        items = parse_list_html(SAMPLE_LIST_HTML, gallery)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].post_no, "12345")
        self.assertEqual(items[0].views, 4520)
        self.assertEqual(items[0].recommends, 87)
        self.assertEqual(items[0].comments_count, 42)

        body, img_count = parse_article_html(SAMPLE_ARTICLE_HTML)
        self.assertEqual(img_count, 1)
        self.assertIn("북유럽 국가", body)
        self.assertNotIn("ignore me", body)
        self.assertNotIn("dc official App", body)

    def test_prefilter_rules(self) -> None:
        cfg = {
            "min_body_chars": 100,
            "max_images_for_short_text": 8,
            "short_text_threshold": 300,
            "blocked_keywords": ["19금", "웹툰"],
        }
        body, img_count = parse_article_html(SAMPLE_ARTICLE_HTML)
        ok, _ = evaluate_prefilter("북유럽 커피 문화", body, img_count, cfg)
        self.assertTrue(ok)

        ok_kw, reason_kw = evaluate_prefilter("인기 웹툰 모음", body, 1, cfg)
        self.assertFalse(ok_kw)
        self.assertIn("차단 키워드", reason_kw)

        ok_short, _ = evaluate_prefilter("웃긴 짤", "ㅋㅋㅋ 이거 웃기네", 1, cfg)
        self.assertFalse(ok_short)

        ok_imgs, _ = evaluate_prefilter("만화 캡처", "가" * 150, 10, cfg)
        self.assertFalse(ok_imgs)

    def test_scheduler_and_publisher_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            posts_dir = tmp_path / "posts"
            posts_dir.mkdir()
            db_path = tmp_path / "pipeline.db"
            init_db(db_path)

            with get_connection(db_path) as conn:
                art_id = insert_article(
                    conn,
                    {
                        "gallery_id": "singlebungle1472",
                        "gallery_name": "싱글벙글지구촌",
                        "post_no": "12345",
                        "url": "https://gall.dcinside.com/mgallery/board/view/?id=singlebungle1472&no=12345",
                        "title": "북유럽 커피 문화",
                        "views": 4520,
                        "recommends": 87,
                        "body_text": "테스트 본문",
                        "status": "collected",
                    },
                )
                self.assertIsNotNone(art_id)
                self.assertTrue(article_exists(conn, "singlebungle1472", "12345"))

            # 금요일 오후 14:00 KST 기준 테스트
            friday_now = datetime(2026, 12, 4, 14, 0, tzinfo=KST)
            slots = find_next_available_slots(
                posts_dir, ["09:00", "18:00"], count=4, now=friday_now
            )
            self.assertEqual(slots[0], datetime(2026, 12, 4, 18, 0, tzinfo=KST))
            self.assertEqual(slots[1], datetime(2026, 12, 5, 9, 0, tzinfo=KST))
            self.assertEqual(slots[2], datetime(2026, 12, 5, 18, 0, tzinfo=KST))
            self.assertEqual(slots[3], datetime(2026, 12, 6, 9, 0, tzinfo=KST))

            cfg = {
                "paths": {"db_path": str(db_path), "posts_dir": str(posts_dir)},
                "schedule": {"slots_kst": ["09:00", "18:00"]},
                "publishing": {"min_body_chars": 800, "min_images": 5},
            }

            long_body = (
                "## 핵심 배경\n\n"
                + ("북유럽의 커피 소비 문화는 역사적·기후적 요인이 맞물려 발전했습니다. " * 25)
                + "\n\n![img1](/images/1.jpg)\n![img2](/images/2.jpg)\n![img3](/images/3.jpg)\n![img4](/images/4.jpg)\n"
            )
            out_md = publish_from_payload(
                {
                    "article_id": art_id,
                    "slug": "nordic-coffee-culture",
                    "title": "북유럽이 세계 최고 커피 소비국이 된 의외의 이유",
                    "description": "핀란드와 스웨덴 등 북유럽 국가에서 커피가 일상 문화로 자리 잡은 기후적·역사적 배경을 정리했습니다.",
                    "category": "세계·문화",
                    "tags": ["북유럽", "커피문화", "피카"],
                    "heroImage": "/images/hero.jpg",
                    "sourceNote": "해외 문화 화제를 바탕으로 배경지식을 보강해 재구성했습니다.",
                    "body": long_body,
                    "pubDate": (friday_now + timedelta(hours=4)).isoformat(),
                },
                config=cfg,
            )
            self.assertTrue(out_md.exists())
            content = out_md.read_text(encoding="utf-8")
            self.assertIn("nordic-coffee-culture", str(out_md))
            self.assertIn("북유럽이 세계 최고 커피 소비국이 된 의외의 이유", content)

            report = build_buffer_report(
                posts_dir,
                ["09:00", "18:00"],
                target_buffer_days=4,
                friday_buffer_days=5,
                now=friday_now,
            )
            self.assertTrue(report["is_friday"])
            self.assertEqual(report["recommended_days"], 5)
            self.assertEqual(report["scheduled_count"], 1)

            with get_connection(db_path) as conn:
                published_rows = fetch_by_status(conn, ["published"], limit=10)
                self.assertEqual(len(published_rows), 1)
                self.assertEqual(published_rows[0]["published_slug"], "nordic-coffee-culture")

    def test_sanitize_slug(self) -> None:
        self.assertEqual(sanitize_slug("  Hello World!! 2026 "), "hello-world-2026")
        with self.assertRaises(ValueError):
            sanitize_slug("한글만있는슬러그")

    def test_korean_bold_fixer_and_license_check(self) -> None:
        raw = "최근 **'제2의 아타리 쇼크(Atari Shock)'**라는 말이 돕니다. 일반 **강조** 는 유지."
        fixed = fix_korean_markdown_bold(raw)
        self.assertIn("<strong>'제2의 아타리 쇼크(Atari Shock)'</strong>라는", fixed)
        self.assertIn("**강조**", fixed)

        self.assertTrue(is_commercial_safe_license("Public domain"))
        self.assertTrue(is_commercial_safe_license("CC BY-SA 4.0"))
        self.assertTrue(is_commercial_safe_license("CC0"))
        self.assertFalse(is_commercial_safe_license("CC BY-NC 4.0"))
        self.assertFalse(is_commercial_safe_license("Copyrighted"))

    def test_cross_gallery_title_dedup(self) -> None:
        k1 = normalize_title_key("싱글벙글 제2의 아타리쇼크가 왔다는 게임업계")
        k2 = normalize_title_key("[싱갤] 싱글벙글 제2의 아타리쇼크가 왔다는 게임업계")
        self.assertEqual(k1, k2)

        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "dedup.db"
            init_db(db_path)
            with get_connection(db_path) as conn:
                insert_article(
                    conn,
                    {
                        "gallery_id": "singlebungle1472",
                        "gallery_name": "싱글벙글지구촌",
                        "post_no": "100",
                        "url": "https://example.invalid/100",
                        "title": "싱글벙글 제2의 아타리쇼크가 왔다는 게임업계",
                    },
                )
                self.assertTrue(
                    similar_title_exists(conn, "[싱갤] 싱글벙글 제2의 아타리쇼크가 왔다는 게임업계")
                )
                self.assertFalse(similar_title_exists(conn, "전혀 다른 새로운 주제 글"))

    def test_fmkorea_list_and_article_parsing(self) -> None:
        sample_fm_list = """
        <div class="fm_best_widget">
          <ul>
            <li class="li li_best2_pop1 li_best2_hotdeal0 li_best2_politics0">
              <a href="/index.php?mid=best2&amp;document_srl=10613078541" class="pc_voted_count">
                <span class="label">추천 </span><span class="count">1755</span>
              </a>
              <h3 class="title">
                <a href="/index.php?mid=best2&amp;document_srl=10613078541">
                  <span class="ellipsis-target">마운자로 이후 북미 헬스장 회원 역대 최다</span>
                  <span class="comment_count">[816]</span>
                </a>
              </h3>
              <span class="regdate">6 시간 전</span>
              <span class="author"> / 다이다마</span>
            </li>
            <li class="li li_best2_pop1 li_best2_hotdeal1 li_best2_politics0">
              <h3 class="title"><a href="/10613099999"><span class="ellipsis-target">[알리딜] 보조배터리</span></a></h3>
            </li>
            <li class="li li_best2_pop0 li_best2_hotdeal0 li_best2_politics1">
              <h3 class="title"><a href="/10613088888"><span class="ellipsis-target">정치글 예시</span></a></h3>
            </li>
          </ul>
        </div>
        """
        gallery = {"id": "fmkorea_best", "name": "에펨코리아 포텐 최신순", "site": "fmkorea", "type": "best_latest"}
        items = parse_fmkorea_list_html(sample_fm_list, gallery)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].post_no, "10613078541")
        self.assertEqual(items[0].recommends, 1755)
        self.assertEqual(items[0].comments_count, 816)
        self.assertEqual(items[0].author, "다이다마")
        self.assertEqual(items[0].url, "https://www.fmkorea.com/10613078541")

        sample_fm_post = """
        <html><body>
          <div class="side"><span>조회 수 <b>492654</b></span></div>
          <article><div class="xe_content">
            <p>북미에서는 비만 치료제 확산 이후 오히려 피트니스 클럽 등록자가 급증하고 있습니다.</p>
            <img src="https://example.invalid/a.jpg" />
          </div></article>
        </body></html>
        """
        body, imgs, views = parse_fmkorea_article_html(sample_fm_post)
        self.assertIn("피트니스 클럽", body)
        self.assertEqual(imgs, 1)
        self.assertEqual(views, 492654)

    def test_rss_xml_parsing(self) -> None:
        sample_rss = """<?xml version="1.0" encoding="UTF-8"?>
        <rss version="2.0"><channel><title>ScienceDaily</title>
          <item>
            <title>New battery chemistry doubles winter EV range</title>
            <link>https://example.com/battery-news</link>
            <guid>battery-2026-01</guid>
            <pubDate>Tue, 01 Dec 2026 06:00:00 GMT</pubDate>
            <description>&lt;p&gt;Researchers discovered a cold-resistant electrolyte.&lt;/p&gt;</description>
          </item>
        </channel></rss>
        """
        gallery = {"id": "sciencedaily_top", "name": "ScienceDaily 과학 뉴스", "site": "rss", "type": "rss"}
        items = parse_rss_xml(sample_rss, gallery)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "New battery chemistry doubles winter EV range")
        self.assertEqual(items[0].url, "https://example.com/battery-news")
        self.assertIn("cold-resistant electrolyte", items[0].body_text)

    def test_english_post_and_social_snippet(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            posts_dir = tmp_path / "posts"
            posts_dir.mkdir()
            cfg = {
                "paths": {"db_path": str(tmp_path / "p.db"), "posts_dir": str(posts_dir)},
                "schedule": {"slots_kst": ["09:00", "18:00"]},
                "publishing": {"min_body_chars": 200, "min_images": 1},
            }
            body = "## Overview\n\n" + ("Composite metal foam absorbs impact energy efficiently. " * 10)
            out_md = publish_from_payload(
                {
                    "lang": "en",
                    "slug": "metal-foam-safety",
                    "translationSlug": "metal-foam-safety",
                    "title": "How Composite Metal Foam Cuts Crash Severity",
                    "description": "Engineering breakthrough in lightweight automotive safety.",
                    "category": "Science & Tech",
                    "tags": ["AutoSafety", "Materials"],
                    "heroImage": "/images/hero.jpg",
                    "pubDate": "2026-12-01T17:00:00+09:00",
                    "body": body,
                },
                config=cfg,
            )
            self.assertEqual(out_md.name, "en-metal-foam-safety.md")
            snippet = tmp_path / "social" / "en-metal-foam-safety.txt"
            self.assertTrue(snippet.exists())
            self.assertIn("/en/posts/metal-foam-safety/", snippet.read_text(encoding="utf-8"))

    def test_coupang_hmac_and_affiliate_map_apply(self) -> None:
        dt = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
        header = build_coupang_hmac_authorization(
            "POST",
            "/v2/providers/affiliate_open_api/apis/openapi/v1/deeplink",
            "test-ak",
            "test-sk",
            now=dt,
        )
        self.assertIn("CEA algorithm=HmacSHA256", header)
        self.assertIn("access-key=test-ak", header)
        self.assertIn("signed-date=261201T100000Z", header)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            posts_dir = tmp_path / "posts"
            posts_dir.mkdir()
            md_path = posts_dir / "sample-post.md"
            md_path.write_text(
                "---\nlang: ko\ntitle: 테스트\ndescription: 설명\npubDate: '2026-12-01T09:00:00+09:00'\n---\n\n본문입니다.\n",
                encoding="utf-8",
            )
            map_path = tmp_path / "affiliate_map.yaml"
            map_path.write_text(
                """
posts:
  sample-post:
    - badge: 추천
      title: 쿠팡 상품
      url: https://link.coupang.com/a/test123
""",
                encoding="utf-8",
            )
            updated = apply_affiliate_map(map_path=map_path, posts_dir=posts_dir)
            self.assertEqual(updated, 1)
            result = md_path.read_text(encoding="utf-8")
            self.assertIn("https://link.coupang.com/a/test123", result)
            self.assertIn(COUPANG_REQUIRED_DISCLOSURE, result)

    def test_x_poster_oauth_and_tweet_composer(self) -> None:
        header = build_oauth1_header(
            "POST",
            "https://api.x.com/2/tweets",
            api_key="ck",
            api_secret="cs",
            access_token="at",
            access_token_secret="ats",
            nonce="fixednonce",
            timestamp="1796100000",
        )
        self.assertTrue(header.startswith("OAuth "))
        self.assertIn('oauth_consumer_key="ck"', header)
        self.assertIn('oauth_token="at"', header)
        self.assertIn('oauth_signature_method="HMAC-SHA1"', header)
        self.assertIn("oauth_signature=", header)

        ko_tweet = compose_tweet_text(
            {
                "lang": "ko",
                "title": "철갑탄도 막아내는 복합 금속 폼, 자동차 충돌 심각도를 94% 낮출까?",
                "description": "노스캐롤라이나 주립대 연구진이 개발한 신소재 시뮬레이션 결과를 정리했습니다.",
                "tags": ["복합금속폼", "자동차안전", "신소재"],
            },
            "composite-metal-foam-car-safety",
        )
        self.assertIn("https://hub-bin.github.io/posts/composite-metal-foam-car-safety/", ko_tweet)
        self.assertIn("#복합금속폼", ko_tweet)

        en_tweet = compose_tweet_text(
            {
                "lang": "en",
                "title": "How Bullet-Stopping Composite Metal Foam Could Cut Car Crash Severity by 94%",
                "description": "Engineering simulations from NC State show major safety gains.",
                "tags": ["AutoSafety", "Materials"],
            },
            "en-composite-metal-foam-car-safety",
        )
        self.assertIn("https://hub-bin.github.io/en/posts/composite-metal-foam-car-safety/", en_tweet)

        with tempfile.TemporaryDirectory() as tmp:
            posts_dir = Path(tmp)
            (posts_dir / "live-post.md").write_text(
                "---\nlang: ko\ntitle: 공개글\ndescription: 설명\npubDate: '2026-12-01T10:00:00+09:00'\n---\n본문\n",
                encoding="utf-8",
            )
            (posts_dir / "future-post.md").write_text(
                "---\nlang: ko\ntitle: 미래글\ndescription: 설명\npubDate: '2026-12-05T10:00:00+09:00'\n---\n본문\n",
                encoding="utf-8",
            )
            now = datetime(2026, 12, 1, 15, 0, tzinfo=KST)
            found = find_unposted_live_posts(posts_dir, {}, lang_filter="ko", now=now)
            self.assertEqual([f["slug"] for f in found], ["live-post"])
            found_after = find_unposted_live_posts(
                posts_dir, {"live-post": {"tweet_id": "123"}}, lang_filter="ko", now=now
            )
            self.assertEqual(found_after, [])

    def test_x_share_flag_and_x_select_toggle(self) -> None:
        from x_select import set_x_share, split_frontmatter

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            posts_dir = tmp_path / "posts"
            posts_dir.mkdir()
            cfg = {
                "paths": {"db_path": str(tmp_path / "p.db"), "posts_dir": str(posts_dir)},
                "schedule": {"slots_kst": ["09:00", "18:00"]},
                "publishing": {"min_body_chars": 20, "min_images": 1},
            }
            out_path = publish_from_payload(
                {
                    "lang": "ko",
                    "slug": "x-share-test-post",
                    "title": "X 선별 피드 테스트 글",
                    "description": "설명 텍스트",
                    "category": "이슈·트렌드",
                    "heroImage": "/images/test.jpg",
                    "pubDate": "2026-12-02T12:00:00+09:00",
                    "xShare": True,
                    "body": "충분한 길이의 테스트 본문 내용입니다. X 선별 피드에 포함되는지 확인합니다.",
                },
                config=cfg,
            )
            fm, _ = split_frontmatter(out_path.read_text(encoding="utf-8"))
            self.assertTrue(fm.get("xShare"))

            fm_off = set_x_share(out_path, False)
            self.assertNotIn("xShare", fm_off)

            fm_on = set_x_share(out_path, True)
            self.assertTrue(fm_on.get("xShare"))

    def test_gallery_keyword_filtering_for_dart_and_industry(self) -> None:
        from collector import matches_gallery_keywords

        dart_gallery = {
            "include_keywords": ["단일판매", "공급계약", "한화에어로스페이스", "자기주식"],
            "exclude_keywords": ["소유상황보고서"],
        }
        self.assertTrue(
            matches_gallery_keywords("(유가)한화에어로스페이스 - 단일판매·공급계약체결", "", dart_gallery)
        )
        self.assertFalse(
            matches_gallery_keywords("(유가)한화에어로스페이스 - 임원ㆍ주요주주특정증권등소유상황보고서", "", dart_gallery)
        )
        self.assertFalse(
            matches_gallery_keywords("(코스닥)알멕 - 타인에대한채무보증결정", "", dart_gallery)
        )


if __name__ == "__main__":
    unittest.main()
