import type { APIRoute } from 'astro';
import { href } from '../utils/site';

export const GET: APIRoute = ({ site }) => {
  const baseSite = site ?? new URL('https://richtozero.vercel.app');
  const sitemap = new URL(href('/sitemap-index.xml'), baseSite);
  return new Response(
    `User-agent: *\nAllow: /\n\nSitemap: ${sitemap.href}\n`,
    { headers: { 'Content-Type': 'text/plain; charset=utf-8' } },
  );
};
