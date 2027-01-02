# 리치 투 제로 (Rich to Zero) — 찰리의 개인 블로그

> 돈 버는 엔진은 현실적으로, 삶의 선택지는 낭만적으로.

30대 직장인 **찰리**의 통합 콘텐츠 브랜드 《리치 투 제로(Rich to Zero, 리투제)》 개인 블로그입니다. Astro + MDX 기반의 정적 사이트로, `돈과 투자`, `삶과 생각`, `여행과 공간`, `AI와 실험` 네 카테고리의 글을 쌓습니다.

## 기술 스택

- [Astro 7](https://astro.build/) (정적 빌드)
- `@astrojs/mdx` — MDX 글과 인터랙티브 컴포넌트
- `@astrojs/sitemap` — `sitemap-index.xml` 자동 생성
- `@astrojs/rss` — `/rss.xml` 피드
- Pretendard 웹폰트 (jsDelivr CDN)
- CSS 변수 기반 라이트/다크 테마, 별도 UI 프레임워크 없음

## 로컬 실행

Node.js 22.12 이상(개발 당시 v26.15.1 LTS에서 검증)이 필요합니다.

```bash
npm install
npm run dev       # http://localhost:4321
npm run build     # dist/ 정적 빌드
npm run preview   # 빌드 결과 미리보기
```

## 폴더 구조

```
.
├── astro.config.mjs              # site / base 환경변수, MDX·sitemap 통합
├── public/
│   ├── favicon.svg
│   └── images/                   # 브랜드 삽화와 글 스크린샷
├── src/
│   ├── components/
│   │   ├── Callout.astro         # MDX용 강조 박스
│   │   ├── CoveredCallHedgeCalculator.astro  # 글 2호 인터랙티브 위젯
│   │   ├── FilterBar.astro       # 카테고리 필터
│   │   ├── Footer.astro
│   │   ├── Header.astro          # 브랜드·카테고리·다크모드 토글
│   │   ├── Newsletter.astro      # 뉴스레터 구독 폼 자리
│   │   ├── PostCard.astro
│   │   └── Stats.astro           # 숫자 카드 묶음
│   ├── content.config.ts         # posts 컬렉션 스키마
│   ├── content/posts/            # MDX 글
│   │   ├── 01-why-rich-to-zero.mdx
│   │   ├── 02-mortgage-covered-call-hedge.mdx
│   │   ├── 03-jangheung-chamsutgama-guide.mdx
│   │   ├── 04-custom-domain-blog-build.mdx
│   │   └── 05-die-with-zero-to-rich-to-zero.mdx
│   ├── layouts/BaseLayout.astro  # SEO, 테마 초기화, 헤더/푸터
│   ├── pages/
│   │   ├── index.astro
│   │   ├── about.astro
│   │   ├── privacy.astro          # 개인정보처리방침 (/privacy/)
│   │   ├── contact.astro          # 문의 및 안내 (/contact/)
│   │   ├── category/[category].astro
│   │   ├── posts/[...slug].astro
│   │   ├── rss.xml.js
│   │   └── robots.txt.ts
│   ├── styles/global.css
│   └── utils/site.ts             # 브랜드·카테고리·base 경로·날짜 유틸
├── scripts/verify_playwright.py  # 로컬 Playwright 검증 스크립트
├── scripts/deploy-gh-pages.sh    # gh-pages 브랜치 대체 배포 스크립트
└── deploy/github-pages/deploy.workflow.yml  # GitHub Pages 배포 워크플로 원본(아래 'GitHub Pages 미리보기' 참고)
```

## 새 글 쓰기

`src/content/posts/`에 `.mdx` 파일을 추가하면 됩니다. 파일명이 URL slug가 됩니다. (예: `04-my-post.mdx` → `/posts/04-my-post/`)

```mdx
---
title: "글 제목"
description: "목록과 검색 결과에 보여 줄 한두 문장 요약"
pubDate: 2026-12-28
category: money            # money | life | travel | ai
tags: ["태그1", "태그2"]
heroImage: "/images/richie-moneyplant.webp"
heroAlt: "대표 이미지 대체 텍스트"
featured: false            # true면 홈의 대표 글로 크게 노출
---

본문...
```

### 카테고리

| 키 | 이름 | 영문 라벨 | 설명 |
|---|---|---|---|
| `money` | 돈과 투자 | Money & Investing | 주담대, RSU, 연금, ISA, 세금, 배당 등 현실적인 투자 |
| `life` | 삶과 생각 | Life & Thoughts | 돈의 목적, 부부의 기준, 오래 남는 생각과 습관 |
| `travel` | 여행과 공간 | Travel & Places | 아내와 다녀온 나들이와 여행, 동네의 좋은 곳, 머무는 공간 |
| `ai` | AI와 실험 | AI & Experiments | AI 활용, 도메인·블로그 구축, 작은 자동화 |

### MDX 컴포넌트

```mdx
import Callout from '../../components/Callout.astro';
import Stats from '../../components/Stats.astro';
import CoveredCallHedgeCalculator from '../../components/CoveredCallHedgeCalculator.astro';

<Stats items={[
  { value: '18.4만 원', label: '월 원리금 인상분', note: '참고 메모' }
]} />

<Callout tone="warm" label="제목">   {/* tone: warm | sage | note */}
- 목록 항목
</Callout>

<CoveredCallHedgeCalculator />
```

### `<CoveredCallHedgeCalculator />` 위젯

글 2호 중간에 들어간 인터랙티브 계산기입니다.

- 입력: 월 대출 인상분, 목표 월 현금흐름, 예상 연 분배율(%), 비과세율(%) — 숫자 입력값도 천 단위 쉼표(`184,000`)로 표시됩니다.
- 고정 가정: 과세 분배금 세율 15.4%(배당소득세 14% + 지방소득세 1.4%)
- 출력: 필요 투자 원금, 세전/세후 월 분배금, 연 예상 세금, 실효세율, 대출 인상분 커버율, 월 50만 원 참고 원금
- 슬라이더 대신 숫자 입력으로도 조절할 수 있고, `대출 인상분 적용`·`월 50만 원` 프리셋과 초기값 복원 버튼이 있습니다.
- 예상 연 분배율·비과세율은 종목 유형 프리셋(`국내 커버드콜` 연 15% · 비과세 95%, `국내 고배당 ETF` 연 5% · 비과세 0%, `미국 커버드콜/배당` 연 10% · 비과세 0%)으로 한 번에 맞출 수 있고, 슬라이더 아래에 두 값의 의미를 풀어 쓴 해설이 붙습니다.
- 별도 프레임워크 없이 Astro 컴포넌트 내부 클라이언트 스크립트로 동작합니다.

## 이미지

`public/images/`의 이미지는 `href('/images/...')` 헬퍼로 불러옵니다. GitHub Pages 하위 경로에서도 자동으로 base가 붙습니다. 2026-12-29에 모든 이미지를 WebP로 변환했습니다(`scripts/optimize-images.py`). 원본 PNG·JPG는 git 이력에 남아 있습니다.

| 파일 | 용도 | 실제 크기 |
|---|---|---|
| `avatar-charlie.webp` | 헤더·푸터·About 프로필 아바타 | 512×512 |
| `banner-greenhouse.webp` | 홈 히어로 배너, 글 2호 대표 이미지 | 1280×720 |
| `charlie-laptop.webp` | AI와 실험 대표 삽화, 글 4호 대표 이미지 | 1280×720 |
| `charlie-bridge.webp` | 삶과 생각 대표 삽화, 글 5호 대표 이미지 | 736×994 |
| `richie-moneyplant.webp` | 돈과 투자 대표 삽화, 글 1호 대표 이미지 | 600×900 |
| `richie-umbrella.webp` | About 삽화 | 672×1452 |
| `travel-shadow.webp` | 여행과 공간 대표 삽화 | 832×1248 |
| `cloudflare-checkout.webp` | 글 4호 본문 스크린샷(Cloudflare 주문 요약) | 945×916 |
| `cloudflare-dns-record.webp` | 글 4호 본문 스크린샷(DNS 레코드, DNS only) | 945×1540 |
| `github-pages-https.webp` | 글 4호 본문 스크린샷(GitHub Pages HTTPS 완료) | 945×906 |

이미지의 실제 픽셀 크기는 `src/utils/site.ts`의 `IMAGE_DIMENSIONS`에 두고 `width`/`height`(CLS 방지)로 씁니다. 새 이미지를 추가하면 이 표에도 크기를 적어 주세요.

## 배포

`astro.config.mjs`는 환경변수 두 개를 읽습니다.

- `SITE`: 사이트 도메인 (기본값 `https://richtozero.com`)
- `BASE_PATH`: 하위 경로 배포용 base (기본값 `/`, 커스텀 도메인 루트)

### Vercel (추후 연결)

저장소 루트를 그대로 Vercel에 연결하면 환경변수 없이 루트 도메인 기준으로 빌드됩니다.

- Framework Preset: Astro
- Build Command: `npm run build`
- Output Directory: `dist`

### GitHub Pages · 커스텀 도메인 `richtozero.com`

2026-12-28부터 커스텀 도메인 <https://richtozero.com/> 루트 경로(`/`) 기준으로 빌드·배포합니다. `public/CNAME`에 `richtozero.com`이 들어 있어 빌드 결과 `dist/CNAME`에도 그대로 포함됩니다. 저장소 Pages Source는 `Deploy from a branch` → `gh-pages` / `(root)`(`build_type: legacy`)입니다. 글을 고친 뒤에는 아래 `scripts/deploy-gh-pages.sh`를 다시 실행하거나, Actions 워크플로로 전환하세요.

GitHub Pages 배포 워크플로 원본은 `deploy/github-pages/deploy.workflow.yml`에 있습니다.
(작업 환경의 GitHub App 토큰에 `workflows` 쓰기 권한이 없어 `.github/workflows/deploy.yml` 경로로는 push할 수 없어서, 원본 파일만 이 위치에 둡니다.)

활성화는 GitHub 웹에서 한 번만 하면 됩니다.

1. 저장소의 `.github/workflows/deploy.yml` 파일로 `deploy/github-pages/deploy.workflow.yml` 내용을 그대로 붙여넣어 커밋
   (Add file → Create new file → 파일 이름 `.github/workflows/deploy.yml`)
2. Settings → Pages → Build and deployment → Source를 **GitHub Actions**로 선택
3. 이후 `main`에 push할 때마다 자동으로 빌드·배포됩니다. 활성화 후에는 `deploy/github-pages/` 폴더는 지워도 됩니다.

- `SITE=https://richtozero.com`
- `BASE_PATH=""` (루트 `/`)
- 결과 URL: <https://richtozero.com/>

#### 대체 경로: `gh-pages` 브랜치 배포 (클릭 한 번)

워크플로를 아직 못 넣었을 때는 `scripts/deploy-gh-pages.sh`로 빌드 결과를 `gh-pages` 브랜치에 올려 둡니다. (이미 한 번 올려 둠)

```bash
PATH=/workspace/.local/node/bin:$PATH ./scripts/deploy-gh-pages.sh
```

- 저장소 Settings → Pages → Build and deployment → Source를 **Deploy from a branch** → `gh-pages` / `(root)`로 저장하면 바로 배포됩니다.
- 저장소 Settings → Pages → Custom domain에 `richtozero.com`을 입력하고 저장하세요. DNS는 apex 도메인용 GitHub Pages A 레코드(`185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`)와 AAAA 레코드(`2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`)를 `richtozero.com`에 연결해야 합니다. DNS 확인 후 **Enforce HTTPS**를 켜세요.
- 나중에 Actions 배포로 바꿀 때는 Source를 **GitHub Actions**로 바꾸고 `.github/workflows/deploy.yml`을 추가하면 됩니다.
- `gh-pages` 브랜치는 빌드 결과 전용입니다(소스를 고치지 않음, `.nojekyll` 포함).

## Playwright 검증

```bash
npm run build
npm run preview -- --host 127.0.0.1 --port 4321 &
python3 scripts/verify_playwright.py
```

스크린샷과 `verification-results.json`이 `screenshots/`에 저장됩니다(`.gitignore`에 포함되어 저장소에는 올라가지 않음).

검증 항목: 홈 데스크톱(1280px)·모바일(375px), 카테고리 4개, About, 글 상세, 계산기 초기값·목표 50만 원·프리셋·복원 동작, 다크모드 토글 및 페이지 이동 후 유지, 콘솔·페이지·네트워크 오류, 가로 넘침.

### 모바일 접이식 목차 검증

글 상세의 목차는 PC(1021px 이상)에서는 오른쪽 사이드바 `.toc-card`로, 그 이하(≤1020px)에서는 대표 이미지 아래·본문 시작 전의 `<details class="toc-collapse">`(기본 접힘, `<summary>` 탭으로 펼침)로 보입니다. 한쪽은 항상 숨겨져 중복되지 않고, 목차 항목이 2개 미만인 글에서는 둘 다 렌더링하지 않습니다.

```bash
npm run build
npm run preview -- --host 127.0.0.1 --port 4321 &
python3 scripts/verify_toc_mobile.py
```

검증 항목: 모바일 390×844(라이트/다크)에서 상단 접이식 목차 노출·초기 접힘·열고 닫기·앵커 이동·하단 사이드바 목차 숨김(작성자 카드 유지), PC 1280×800에서 우측 사이드바 목차 유지·접이식 목차 숨김, 글 5편 전체 스윕, 콘솔 오류 0·가로 넘침 0. 결과는 `screenshots/toc-mobile-verification.json`, 스크린샷은 `screenshots/toc-*.png`에 저장됩니다.

## 글쓰기 원칙

- 담백한 `-다` 평어체를 기본으로 하고, 행복·여행 글은 따뜻한 톤을 허용합니다.
- 가운뎃점(`·`)은 남발하지 않고 쉼표로 풀어 씁니다.
- 숫자는 실제 계좌·공식 자료에서 확인한 것만 적고, 투자 글 끝에는 권유가 아님을 밝힙니다.
- 개인 식별 정보(회사명, 아파트명 등)는 공개 글에 직접 쓰지 않습니다.
