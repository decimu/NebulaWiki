// Ko-fi ボタンは右下に浮いていて本文に重なるので、下へ読み進めているあいだは隠し、
// 上へ戻したときと、ページの最後（フッターの下の余白に収まる）で出す
const STEP = 16; // 同じ向きにこれだけ動いたら、向きが決まったとみなす（指の細かい揺れでは切り替えない）
const END = 96; // ページの最後からこの距離までは、いつも出す

let last = 0;
let moved = 0;

const button = () => document.querySelector<HTMLElement>('[data-kofi]');

function hide(hidden: boolean) {
  const el = button();
  // キーボードで選ばれているあいだは隠さない
  el?.toggleAttribute('data-hidden', hidden && document.activeElement !== el);
}

function follow() {
  const max = document.documentElement.scrollHeight - window.innerHeight;
  // 端で跳ね返る動き（スマホ）を、スクロールとして数えない
  const y = Math.min(Math.max(window.scrollY, 0), Math.max(max, 0));
  const step = y - last;
  if (step === 0) return;
  last = y;
  moved = Math.sign(step) === Math.sign(moved) ? moved + step : step;
  if (max - y <= END || moved <= -STEP) hide(false);
  else if (moved >= STEP) hide(true);
}

function reset() {
  last = Math.max(window.scrollY, 0);
  moved = 0;
  hide(false);
}

window.addEventListener('scroll', follow, { passive: true });
document.addEventListener('focusin', (event) => {
  if (event.target === button()) hide(false);
});
// ページを移るたびに、出した状態から始める
document.addEventListener('astro:page-load', reset);
