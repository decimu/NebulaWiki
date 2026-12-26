// 関連動画のカルーセル。動画が2本以上あるページでだけ読み込まれる
// 大きな動画の並びと、その下の小さな画像の並びを、同じ番号で動かす
import EmblaCarousel from 'embla-carousel';

function init() {
  for (const root of document.querySelectorAll<HTMLElement>('[data-videos]:not([data-ready])')) {
    const main = root.querySelector<HTMLElement>('[data-videos-main]');
    const strip = root.querySelector<HTMLElement>('[data-videos-thumbs]');
    if (!main || !strip) continue;
    const thumbs = [...strip.querySelectorAll<HTMLButtonElement>('[data-videos-thumb]')];

    // 動きを減らす設定の人には、滑らせずに切り替える
    const calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    strip.hidden = false;
    const big = EmblaCarousel(main, { duration: calm ? 0 : 25 });
    const small = EmblaCarousel(strip, { containScroll: 'keepSnaps', dragFree: true, duration: calm ? 0 : 25 });
    main.toggleAttribute('data-ready', true);
    root.toggleAttribute('data-ready', true);

    const select = () => {
      const now = big.selectedScrollSnap();
      thumbs.forEach((t, i) => (i === now ? t.setAttribute('aria-current', 'true') : t.removeAttribute('aria-current')));
      small.scrollTo(now);
    };

    thumbs.forEach((t, i) => t.addEventListener('click', () => big.scrollTo(i)));
    big.on('select', select).on('reInit', select);
    select();
  }
}

// ページを切り替えて来たとき（ClientRouter）にも動かす
document.addEventListener('astro:page-load', init);
init();
