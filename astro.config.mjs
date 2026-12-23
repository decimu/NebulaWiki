// @ts-check
import { defineConfig, fontProviders } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';

// https://astro.build/config
export default defineConfig({
  // フォークで公開するときは Actions から SITE が渡される
  site: process.env.SITE ?? 'https://dolly1016.github.io',
  base: '/NebulaWiki/',
  trailingSlash: 'always',

  fonts: [
    {
      name: 'Noto Sans JP',
      cssVariable: '--font-noto-sans-jp',
      provider: fontProviders.google(),
      // 使う太さは 500・700・900。可変フォントなので範囲で1回だけ定義する
      // （太さごとに分けて書くと、同じファイルの定義が3回ずつ全ページの HTML に入る）
      weights: ['500 900'],
      styles: ['normal'],
      subsets: ['japanese', 'latin'],
      formats: ['woff2'],
      fallbacks: ['sans-serif'],
      // 和文の字幅で計算されて Arial が倍近くになるので切る
      optimizedFallbacks: false,
    },
    {
      name: 'Red Hat Display',
      cssVariable: '--font-red-hat-display',
      provider: fontProviders.google(),
      weights: ['600'],
      styles: ['normal'],
      subsets: ['latin'],
      formats: ['woff2'],
      fallbacks: ['sans-serif'],
    },
  ],

  server: {
    host: '127.0.0.1',
    port: 80,
  },

  vite: {
    plugins: [tailwindcss()],
  },
});