// data-keep-scroll のリンクではスクロール位置を保つ（タグの切り替え用）
let keepY: number | null = null;

document.addEventListener('astro:before-preparation', (event) => {
  keepY = event.sourceElement?.closest('[data-keep-scroll]') ? window.scrollY : null;
});

document.addEventListener('astro:after-swap', () => {
  if (keepY !== null) window.scrollTo({ top: keepY, behavior: 'instant' });
  keepY = null;
});
