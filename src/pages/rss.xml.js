import rss from '@astrojs/rss';
import { getCollection } from 'astro:content';
import { BRAND, CATEGORIES, href } from '../utils/site';

export async function GET(context) {
  const site = context.site ?? new URL('https://richtozero.vercel.app');
  const baseSite = new URL(href('/'), site);
  const posts = (await getCollection('posts')).sort(
    (a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf(),
  );

  return rss({
    title: '리치 투 제로 (Rich to Zero)',
    description: BRAND.description,
    site: baseSite,
    items: posts.map((post) => ({
      title: post.data.title,
      pubDate: post.data.pubDate,
      description: post.data.description,
      link: href(`/posts/${post.id}/`),
      categories: [CATEGORIES[post.data.category].label, ...post.data.tags],
    })),
    customData: '<language>ko</language>',
  });
}
