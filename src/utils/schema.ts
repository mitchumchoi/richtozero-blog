import { BRAND, CATEGORIES, href, type CategoryKey } from './site';

type PostSchemaInput = {
  id: string;
  title: string;
  description: string;
  pubDate: Date;
  updatedDate?: Date;
  heroImage: string;
  tags: string[];
  category: CategoryKey;
};

function absoluteUrl(site: URL, path: string): string {
  return new URL(href(path), site).href;
}

const LOGO_PATH = '/images/avatar-charlie.webp';

function organizationNode(site: URL) {
  const home = absoluteUrl(site, '/');
  return {
    '@type': 'Organization',
    '@id': `${home}#organization`,
    name: BRAND.name,
    alternateName: BRAND.englishName,
    url: home,
    logo: {
      '@type': 'ImageObject',
      url: absoluteUrl(site, LOGO_PATH),
      width: 512,
      height: 512,
    },
  };
}

/** 홈(`/`)용 WebSite 스키마. */
export function websiteSchema(site: URL) {
  const home = absoluteUrl(site, '/');
  return {
    '@context': 'https://schema.org',
    '@type': 'WebSite',
    '@id': `${home}#website`,
    name: `${BRAND.name} (${BRAND.englishName})`,
    alternateName: [BRAND.name, BRAND.englishName, BRAND.shortName],
    url: home,
    description: BRAND.description,
    inLanguage: 'ko',
    publisher: organizationNode(site),
  };
}

/** 글 상세 페이지용 BlogPosting + BreadcrumbList 스키마. */
export function blogPostingSchemas(site: URL, post: PostSchemaInput, canonicalPath: string) {
  const url = absoluteUrl(site, canonicalPath);
  const home = absoluteUrl(site, '/');
  const category = CATEGORIES[post.category];
  const categoryUrl = absoluteUrl(site, `/category/${post.category}/`);
  const image = absoluteUrl(site, post.heroImage);
  const modified = post.updatedDate ?? post.pubDate;

  return [
    {
      '@context': 'https://schema.org',
      '@type': 'BlogPosting',
      '@id': `${url}#article`,
      headline: post.title,
      description: post.description,
      image: [image],
      datePublished: post.pubDate.toISOString(),
      dateModified: modified.toISOString(),
      author: {
        '@type': 'Person',
        name: BRAND.author,
        url: absoluteUrl(site, '/about/'),
      },
      publisher: organizationNode(site),
      mainEntityOfPage: {
        '@type': 'WebPage',
        '@id': url,
      },
      url,
      inLanguage: 'ko',
      articleSection: category.label,
      keywords: post.tags.join(', '),
      isPartOf: {
        '@type': 'Blog',
        '@id': `${home}#website`,
        name: `${BRAND.name} (${BRAND.englishName})`,
        url: home,
      },
    },
    {
      '@context': 'https://schema.org',
      '@type': 'BreadcrumbList',
      '@id': `${url}#breadcrumb`,
      itemListElement: [
        {
          '@type': 'ListItem',
          position: 1,
          name: '홈',
          item: home,
        },
        {
          '@type': 'ListItem',
          position: 2,
          name: category.label,
          item: categoryUrl,
        },
        {
          '@type': 'ListItem',
          position: 3,
          name: post.title,
          item: url,
        },
      ],
    },
  ];
}
