// [data-pop-card] が画面外やヘッダーの裏に出ないようにずらす
const MARGIN = 8;

function place(trigger: Element) {
  const card = trigger.querySelector<HTMLElement>('[data-pop-card]');
  if (!card) return;

  card.style.setProperty('--pop-shift', '0px');
  card.removeAttribute('data-below');

  let rect = card.getBoundingClientRect();
  const headerBottom = document.querySelector('header')?.getBoundingClientRect().bottom ?? 0;
  // 上に出すカードがヘッダーに近すぎるときは下に出す。下も画面からはみ出すときは、隠れる量が少ない側に出す
  if (card.dataset.popCard === 'above' && rect.top < headerBottom + MARGIN) {
    const hiddenAbove = headerBottom - rect.top;
    card.setAttribute('data-below', '');
    rect = card.getBoundingClientRect();
    const hiddenBelow = rect.bottom - document.documentElement.clientHeight;
    if (hiddenBelow > 0 && hiddenAbove < hiddenBelow) {
      card.removeAttribute('data-below');
      rect = card.getBoundingClientRect();
    }
  }

  const viewportWidth = document.documentElement.clientWidth;
  let shift = 0;
  if (rect.left < MARGIN) shift = MARGIN - rect.left;
  else if (rect.right > viewportWidth - MARGIN) shift = viewportWidth - MARGIN - rect.right;
  card.style.setProperty('--pop-shift', `${shift}px`);
}

function onEnter(event: Event) {
  const trigger = event.target instanceof Element ? event.target.closest('[data-pop]') : null;
  if (trigger) place(trigger);
}

// カードの中のリンクを押したら、フォーカスを外してカードを閉じる（同じページ内の場所へ飛んだあとに残さない）
function onClick(event: Event) {
  const link = event.target instanceof Element ? event.target.closest('[data-pop-card] a') : null;
  if (link && document.activeElement instanceof HTMLElement) document.activeElement.blur();
}

document.addEventListener('pointerover', onEnter);
document.addEventListener('focusin', onEnter);
document.addEventListener('click', onClick);
