import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';

// Vercel·로컬에서는 루트 도메인(`/`)으로,
// GitHub Pages 미리보기 빌드에서는 SITE·BASE_PATH 환경변수로 하위 경로를 붙인다.
const site = process.env.SITE || 'https://richtozero.vercel.app';
const base = process.env.BASE_PATH || '/';

export default defineConfig({
  site,
  base,
  integrations: [mdx(), sitemap()],
  compressHTML: true,
  markdown: {
    shikiConfig: {
      theme: 'github-light',
      wrap: true,
    },
  },
});
