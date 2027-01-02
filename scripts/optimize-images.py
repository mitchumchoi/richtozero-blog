#!/usr/bin/env python3
"""public/images/ 의 대용량 PNG·JPG를 WebP로 경량화한다.

- 큰 삽화(1344px)는 가로 1280px로 줄이고 q=83~85로 저장한다.
- 아바타(1024px)는 512px로 줄여 헤더·푸터·About에서 쓰는 크기에 맞춘다.
- 원본은 git 이력에 남아 있으므로 변환 후 public/images/에서 제거한다.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "public" / "images"

# (원본 파일, 출력 파일, 가로 크기(0이면 원본 유지), 품질)
JOBS = [
    ("avatar-charlie.png", "avatar-charlie.webp", 512, 85),
    ("banner-greenhouse.png", "banner-greenhouse.webp", 1280, 83),
    ("charlie-chamsutgama.png", "charlie-chamsutgama.webp", 1280, 83),
    ("charlie-laptop.png", "charlie-laptop.webp", 1280, 85),
    # 삶과 생각 대표·글 5호 대표. 최신 원본: downloads/post5-hero-blackhair.png
    # (2027-01-02 여자아이 흑발·하늘색 계열 리컬러 교체본, 736x994)
    ("charlie-bridge.png", "charlie-bridge.webp", 0, 85),
    ("richie-moneyplant.png", "richie-moneyplant.webp", 0, 85),
    ("richie-umbrella.png", "richie-umbrella.webp", 0, 84),
    # 여행과 공간 대표. 최신 원본: downloads/clean-08-shadow-blackhair.png
    # (2027-01-02 흑발·하늘색 리컬러 교체, 832x1248)
    ("travel-shadow.png", "travel-shadow.webp", 0, 85),
    ("cloudflare-checkout.jpg", "cloudflare-checkout.webp", 0, 88),
    ("cloudflare-dns-record.jpg", "cloudflare-dns-record.webp", 0, 88),
    ("github-pages-https.jpg", "github-pages-https.webp", 0, 88),
]


def main() -> None:
    for src_name, dst_name, target_w, quality in JOBS:
        src = IMAGES / src_name
        dst = IMAGES / dst_name
        if not src.exists():
            print(f"skip (missing): {src_name}")
            continue
        with Image.open(src) as im:
            rgb = im.convert("RGB")
            if target_w and rgb.width > target_w:
                target_h = round(rgb.height * target_w / rgb.width)
                rgb = rgb.resize((target_w, target_h), Image.LANCZOS)
            rgb.save(dst, "WEBP", quality=quality, method=6)
            print(
                f"{src_name} ({src.stat().st_size // 1024} KB) -> "
                f"{dst_name} {rgb.width}x{rgb.height} ({dst.stat().st_size // 1024} KB, q={quality})"
            )


if __name__ == "__main__":
    main()
