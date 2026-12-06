// @ts-check
import { defineConfig } from 'astro/config';

// https://astro.build/config
export default defineConfig({
  site: 'https://dolly1016.github.io',
  base: '/NebulaWiki/',
  trailingSlash: 'always',
  server: {
    host: '127.0.0.1',
    port: 80,
  },
});
