import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';

// 커스텀 도메인(https://richtozero.com) 루트 경로(`/`) 기준으로 빌드한다.
// 하위 경로 미리보기 빌드에서만 SITE·BASE_PATH 환경변수로 덮어쓴다.
const site = process.env.SITE || 'https://richtozero.com';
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
