"""새 PC/환경에서 클론 직후 블로그 파이프라인 실행 준비 상태를 점검·초기화합니다."""

from __future__ import annotations

import importlib
import subprocess
import sys
from pathlib import Path

REQUIRED_MODULES = [
    ("requests", "requests"),
    ("lxml", "lxml"),
    ("yaml", "PyYAML"),
]


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    print("=== 지구의 서재 (Earth Archive) 환경 점검 ===")
    print(f"저장소 경로 : {repo_root}")
    print(f"Python 버전 : {sys.version.split()[0]}")

    if sys.version_info < (3, 10):
        print("[경고] Python 3.10 이상을 권장합니다.", file=sys.stderr)

    missing: list[str] = []
    for mod_name, pkg_name in REQUIRED_MODULES:
        try:
            importlib.import_module(mod_name)
            print(f"  [OK] {pkg_name}")
        except ImportError:
            print(f"  [누락] {pkg_name}")
            missing.append(pkg_name)

    if missing:
        print(
            "\n필수 패키지가 누락되었습니다. 아래 명령어로 설치하세요:\n"
            "  python3 -m pip install -r pipeline/requirements.txt",
            file=sys.stderr,
        )
        sys.exit(1)

    sys.path.insert(0, str(repo_root / "pipeline"))
    from db import init_db, load_config, resolve_repo_path

    cfg = load_config()
    db_path = resolve_repo_path(cfg["paths"]["db_path"])
    work_dir = resolve_repo_path(cfg["paths"]["work_dir"])
    work_dir.mkdir(parents=True, exist_ok=True)
    init_db(db_path)
    print(f"  [OK] 로컬 SQLite DB 초기화 완료 ({db_path.relative_to(repo_root)})")

    try:
        remote = subprocess.run(
            ["git", "-C", str(repo_root), "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        print(f"  [OK] Git origin: {remote}")
    except Exception:
        print("  [안내] Git origin 원격 저장소가 아직 설정되지 않았습니다.")

    print("\n--- 파이프라인 단위 테스트 실행 ---")
    test_res = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(repo_root / "pipeline" / "tests")],
        cwd=str(repo_root),
    )
    if test_res.returncode != 0:
        sys.exit(test_res.returncode)

    print("\n--- 현재 블로그 발행 현황 ---")
    subprocess.run([sys.executable, str(repo_root / "pipeline" / "status.py")], cwd=str(repo_root), check=True)
    print("\n준비 완료! 바로 수집(pipeline/collector.py) 또는 원고 발행을 진행할 수 있습니다.")


if __name__ == "__main__":
    main()
