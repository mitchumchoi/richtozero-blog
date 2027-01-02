export type CategoryKey = 'money' | 'life' | 'travel' | 'ai';

export type ActiveNav = 'all' | 'about' | CategoryKey;

export const BRAND = {
  name: '리치 투 제로',
  englishName: 'Rich to Zero',
  shortName: '리투제',
  author: '찰리',
  title: '찰리 | 리치 투 제로',
  slogan: '돈 버는 엔진은 현실적으로,\n삶의 선택지는 낭만적으로.',
  description:
    '30대 직장인 찰리가 연금, ISA, 배당, 주식으로 선택권을 만들고 그 위에 아내와의 여행과 일상을 쌓는 기록입니다.',
  threadsCharlie: 'https://www.threads.com/@charlie.richtozero',
  threadsCloud: 'https://www.threads.com/@cloudhappinesslab',
};

export const CATEGORIES: Record<
  CategoryKey,
  {
    key: CategoryKey;
    label: string;
    menuLabel: string;
    english: string;
    kicker: string;
    description: string;
    heroImage: string;
    heroAlt: string;
  }
> = {
  money: {
    key: 'money',
    label: '돈과 투자',
    menuLabel: '돈과 투자',
    english: 'Money & Investing',
    kicker: '돈 버는 엔진',
    description:
      '주담대, RSU, 연금, ISA, 배당, 세금까지. 직접 공부하고 내 계좌에 적용해 본 숫자를 쉬운 말로 적습니다.',
    heroImage: '/images/richie-moneyplant.webp',
    heroAlt: '온실에서 돈나무 화분을 돌보는 찰리 캐릭터',
  },
  life: {
    key: 'life',
    label: '삶과 생각',
    menuLabel: '삶과 생각',
    english: 'Life & Thoughts',
    kicker: '삶의 선택지',
    description:
      '돈의 목적, 부부의 기준, 오래 남는 생각과 습관. 숫자 너머의 삶을 만드는 기록입니다.',
    heroImage: '/images/charlie-bridge.webp',
    heroAlt: '물 위에 놓인 돈 다발 다리를 건너는 사람에게 손을 내미는 찰리',
  },
  travel: {
    key: 'travel',
    label: '여행과 공간',
    menuLabel: '여행과 공간',
    english: 'Travel & Places',
    kicker: '가 본 곳, 머문 곳',
    description:
      '아내와 다녀온 근교 나들이와 해외 여행, 동네의 좋은 곳, 머무는 공간의 기억을 기록합니다.',
    heroImage: '/images/travel-shadow.webp',
    heroAlt: '노란 배경 위를 나란히 걷는 소년 소녀와 발밑에 드리운 달러 기호($) 그림자',
  },
  ai: {
    key: 'ai',
    label: 'AI와 실험',
    menuLabel: 'AI와 실험',
    english: 'AI & Experiments',
    kicker: '직접 해 본 실험',
    description:
      'AI와 함께 만들어 본 것, 도메인과 블로그 구축, 작은 자동화까지. 직접 손으로 해 본 실험을 남깁니다.',
    heroImage: '/images/charlie-laptop.webp',
    heroAlt: '책장 앞 책상에서 노트북으로 블로그를 만지는 찰리',
  },
};

/** 사이트 헤더·네비게이션·목록에 노출하는 카테고리 순서. */
export const CATEGORY_KEYS: CategoryKey[] = ['life', 'money', 'travel', 'ai'];

/** `public/images/`에 있는 WebP 이미지의 실제 픽셀 크기(CLS 방지용 width/height). */
export const IMAGE_DIMENSIONS: Record<string, { width: number; height: number }> = {
  '/images/avatar-charlie.webp': { width: 512, height: 512 },
  '/images/banner-greenhouse.webp': { width: 1280, height: 720 },
  '/images/charlie-bridge.webp': { width: 736, height: 994 },
  '/images/charlie-chamsutgama.webp': { width: 1280, height: 720 },
  '/images/charlie-laptop.webp': { width: 1280, height: 720 },
  '/images/richie-moneyplant.webp': { width: 600, height: 900 },
  '/images/richie-umbrella.webp': { width: 672, height: 1452 },
  '/images/travel-shadow.webp': { width: 832, height: 1248 },
  '/images/cloudflare-checkout.webp': { width: 945, height: 916 },
  '/images/cloudflare-dns-record.webp': { width: 945, height: 1540 },
  '/images/github-pages-https.webp': { width: 945, height: 906 },
};

export function imageDimensions(path: string): { width: number; height: number } {
  return IMAGE_DIMENSIONS[path] ?? { width: 1200, height: 630 };
}

/** 하위 경로(GitHub Pages base)를 붙여 사이트 내부 링크를 만든다. */
export function href(path = '/'): string {
  const base = import.meta.env.BASE_URL || '/';
  const normalizedBase = base.endsWith('/') ? base : `${base}/`;
  const cleanPath = path.replace(/^\/+/, '');
  return `${normalizedBase}${cleanPath}`;
}

/** 현재 경로에서 base prefix를 떼어 낸다. */
export function relativePath(pathname: string): string {
  const base = import.meta.env.BASE_URL || '/';
  const normalizedBase = base.endsWith('/') ? base.slice(0, -1) : base;
  if (normalizedBase && pathname.startsWith(normalizedBase)) {
    return pathname.slice(normalizedBase.length) || '/';
  }
  return pathname || '/';
}

export function formatDate(date: Date): string {
  return new Intl.DateTimeFormat('ko-KR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  }).format(date);
}

export function formatDateShort(date: Date): string {
  return new Intl.DateTimeFormat('ko-KR', {
    year: '2-digit',
    month: '2-digit',
    day: '2-digit',
  })
    .format(date)
    .replace(/\s/g, '')
    .replace(/\.$/, '');
}

export function estimateReadingTime(body?: string): number {
  const chars = (body || '').replace(/\s+/g, '').length;
  return Math.max(1, Math.ceil(chars / 520));
}
