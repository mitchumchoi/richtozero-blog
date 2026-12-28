export type CategoryKey = 'asset' | 'happiness';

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
  asset: {
    key: 'asset',
    label: '돈과 자산 설계',
    menuLabel: '돈과 자산 설계',
    english: 'Money & Assets',
    kicker: '돈 버는 엔진',
    description:
      '연금, ISA, 세금, 배당, 대출까지. 직접 공부하고 내 계좌에 적용해 본 숫자를 쉬운 말로 적습니다.',
    heroImage: '/images/richie-moneyplant.png',
    heroAlt: '온실에서 돈나무 화분을 돌보는 찰리 캐릭터',
  },
  happiness: {
    key: 'happiness',
    label: '행복 연구와 여행',
    menuLabel: '행복 연구와 여행',
    english: 'Happiness & Travel',
    kicker: '삶의 선택지',
    description:
      '아내와 다녀온 여행, 동네의 좋은 곳, 오래 남는 취향과 행복을 만드는 작은 습관을 기록합니다.',
    heroImage: '/images/richie-umbrella.png',
    heroAlt: '돈이 쏟아지는 하늘 아래 우산을 든 찰리 캐릭터',
  },
};

export const CATEGORY_KEYS = Object.keys(CATEGORIES) as CategoryKey[];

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
