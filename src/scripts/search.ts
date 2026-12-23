import type { SearchEntry } from '@/data/search';
import { excerpt, highlight, prepare, search, type Doc, type Excerpt, type Hit, type Piece } from '@/scripts/search-core';

// 検索ページの画面。ヘッダーの検索ボックスへの入力に合わせて、ページに置いてある全役職のカードを並べ替え、見つかった文を入れる

// 見つかった場所の呼び名。[前, 後] のものは、あいだに能力名やボタン名が入る
const places: Record<string, string | [string, string]> = {
  faction: '陣営',
  tag: 'タグ',
  mark: 'タグ',
  group: '能力グループ',
  blurb: 'キャッチコピー',
  doc: '概要',
  intro: '概要',
  win: '勝利条件',
  tips: 'Tips',
  ability: ['能力「', '」'],
  key: ['ボタン「', '」'],
  hint: ['補足「', '」'],
  option: ['設定「', '」'],
};

// 検索用のデータは最初に検索ページを開いたときに読み込み、ページを移っても持っておく
let index: Promise<Doc[]> | undefined;

function load(url: string) {
  index ??= fetch(url)
    .then((response) => (response.ok ? (response.json() as Promise<SearchEntry[]>) : Promise.reject(new Error(`${response.status}`))))
    .then(prepare)
    .catch((error: unknown) => {
      index = undefined;
      throw error;
    });
  return index;
}

// 戻る・進むで来たときのスクロール位置。結果を並べる前はページが短くて位置を戻せないので、並べたあとに戻す
let restoreY: number = history.state?.scrollY ?? 0;

addEventListener('popstate', (event) => {
  restoreY = event.state?.scrollY ?? 0;
});

document.addEventListener('astro:before-preparation', (event) => {
  if (event.navigationType !== 'traverse') restoreY = 0;
});

const marked = (pieces: Piece[]) =>
  pieces.map(([text, hit]) => {
    if (!hit) return text;
    const mark = document.createElement('mark');
    mark.textContent = text;
    return mark;
  });

function placeOf(found: Excerpt) {
  const place = places[found.kind];
  const label = marked(found.label);
  if (typeof place === 'string') return [place];
  // 本文は、ページの見出し（能力の解説 など）で呼ぶ
  if (!place) return label.length > 0 ? label : ['説明'];
  return label.length > 0 ? [place[0], ...label, place[1]] : [place[0].slice(0, -1)];
}

function init() {
  const root = document.querySelector<HTMLElement>('[data-search]');
  const input = document.querySelector<HTMLInputElement>('#header-q');
  if (!root || !input || root.dataset.ready !== undefined) return;
  root.dataset.ready = '';

  const find = (selector: string, within: ParentNode = root) => within.querySelector<HTMLElement>(selector)!;
  const title = find('[data-search-title]');
  const suffix = find('[data-search-suffix]');
  const count = find('[data-search-count]');
  const echo = find('[data-search-query]');
  const filters = [...root.querySelectorAll<HTMLElement>('[data-search-filter]')];
  const groups = [...root.querySelectorAll<HTMLElement>('[data-search-group]')].map((box) => ({ box, byName: box.dataset.searchGroup === 'name', list: find('ul', box), n: find('[data-search-n]', box) }));
  const items = new Map([...root.querySelectorAll<HTMLElement>('[data-search-item]')].map((item) => [item.dataset.searchItem!, item]));

  // ページ名は「役職をさがす | サイト名」。検索中は前半を入れ替える
  const idleTitle = document.title;
  const site = idleTitle.slice(idleTitle.indexOf(' | '));

  const params = new URLSearchParams(location.search);
  let filter = params.get('f') ?? 'all';
  let docs: Doc[] | undefined;
  let failed = false;
  input.value = params.get('q') ?? '';

  // 今の検索語と絞り込みを URL に残す。履歴は増やさない（入力のたびに「戻る」が増えないように）
  const remember = (query: string) => {
    const url = new URL(location.href);
    if (query) url.searchParams.set('q', query);
    else url.searchParams.delete('q');
    if (query && filter !== 'all') url.searchParams.set('f', filter);
    else url.searchParams.delete('f');
    if (url.href !== location.href) history.replaceState(history.state, '', url);
  };

  // カードにもとから出ているキャッチコピーと概要。見つかった場所がそこなら、その文に目印を付ける。
  // ほかの場所なら、カードの下に場所の名前と前後の文を足す
  const texts = new Map([...items.values()].map((item) => [item, { blurb: find('[data-search-blurb]', item).textContent ?? '', doc: find('[data-search-doc]', item).textContent ?? '' }]));

  const fill = (hit: Hit, query: string) => {
    const item = items.get(hit.doc.id)!;
    const text = texts.get(item)!;
    const found = excerpt(hit, query);
    const below = found !== undefined && !['blurb', 'doc', 'intro'].includes(found.kind);

    find('[data-search-blurb]', item).replaceChildren(...(found?.kind === 'blurb' ? marked(highlight(text.blurb, query)) : [text.blurb]));
    // ページの導入文で見つかったときは、概要の代わりにその文を出す
    find('[data-search-doc]', item).replaceChildren(...(found?.kind === 'doc' ? marked(highlight(text.doc, query)) : found?.kind === 'intro' ? marked(found.text) : [text.doc]));
    find('[data-search-excerpt]', item).hidden = !below;
    if (found && below) {
      find('[data-search-where]', item).replaceChildren(...placeOf(found));
      find('[data-search-text]', item).replaceChildren(...marked(found.text));
    }
    return item;
  };

  const update = () => {
    const query = input.value.trim();
    title.textContent = query ? `「${query}」` : '役職をさがす';
    suffix.hidden = query === '';
    document.title = query ? `「${query}」の検索結果${site}` : idleTitle;
    if (query === '') {
      root.dataset.state = 'intro';
      count.textContent = '';
      remember(query);
      return;
    }
    if (!docs) {
      root.dataset.state = failed ? 'error' : 'loading';
      count.textContent = '';
      return;
    }

    const hits = search(docs, query).filter((hit) => items.has(hit.doc.id));
    count.textContent = `${hits.length} 役職`;
    if (hits.length === 0) {
      root.dataset.state = 'none';
      echo.textContent = query;
      filter = 'all';
      remember(query);
      return;
    }

    const factionOf = (hit: Hit) => items.get(hit.doc.id)!.dataset.faction!;
    const perFaction = new Map<string, number>();
    for (const hit of hits) perFaction.set(factionOf(hit), (perFaction.get(factionOf(hit)) ?? 0) + 1);
    // 絞り込んでいた陣営に当てはまる役職が無くなったら、絞り込みを外す
    if (filter !== 'all' && !perFaction.has(filter)) filter = 'all';
    for (const button of filters) {
      const key = button.dataset.searchFilter!;
      const n = key === 'all' ? hits.length : (perFaction.get(key) ?? 0);
      button.hidden = n === 0;
      button.setAttribute('aria-pressed', String(key === filter));
      find('[data-search-n]', button).textContent = String(n);
    }

    const shown = filter === 'all' ? hits : hits.filter((hit) => factionOf(hit) === filter);
    for (const group of groups) {
      const members = shown.filter((hit) => hit.byName === group.byName);
      group.list.replaceChildren(...members.map((hit) => fill(hit, query)));
      group.n.textContent = String(members.length);
      group.box.hidden = members.length === 0;
    }
    root.dataset.state = 'results';
    remember(query);
  };

  const start = () =>
    load(root.dataset.index!)
      .then(
        (ready) => {
          docs = ready;
        },
        () => {
          failed = true;
        },
      )
      .then(() => {
        if (root.isConnected) update();
      });

  // 検索語が変わったら、絞り込みを外して先頭から見せる（前の絞り込みで、いちばん近い結果が隠れないように）
  const retype = () => {
    filter = 'all';
    restoreY = 0;
    update();
    window.scrollTo({ top: 0, behavior: 'instant' });
  };

  input.addEventListener('input', () => {
    if (failed) {
      failed = false;
      start();
    }
    retype();
  });

  // 結果は入力のたびに出ているので、送信ではページを読み込み直さない。タッチ端末ではキーボードを閉じる
  input.form?.addEventListener('submit', (event) => {
    event.preventDefault();
    update();
    if (matchMedia('(pointer: coarse)').matches) input.blur();
  });

  root.addEventListener('click', (event) => {
    const target = event.target instanceof Element ? event.target : null;
    const word = target?.closest<HTMLElement>('[data-search-word]');
    const button = target?.closest<HTMLElement>('[data-search-filter]');
    if (word && !(event.metaKey || event.ctrlKey || event.shiftKey || event.altKey)) {
      // ことばの例は、検索ボックスに入力したのと同じに扱う
      event.preventDefault();
      input.value = word.dataset.searchWord!;
      retype();
    } else if (button) {
      filter = button.dataset.searchFilter!;
      update();
    }
  });

  update();
  start().then(() => {
    if (root.isConnected && restoreY > 0) window.scrollTo({ top: restoreY, behavior: 'instant' });
    restoreY = 0;
  });
}

document.addEventListener('astro:page-load', init);
init();
