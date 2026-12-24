// ТЕСТОВА СТРАНИЦА: лентата „ТЕСТ“, долната лента и обновяването. Слага се след таблото.
(() => {
  const T = window.FIN_TEST, $ = id => document.getElementById(id), KEY = 'finance_dashboard_v16';
  const el = (tag, id) => { const e = document.createElement(tag); e.id = id; e.setAttribute('data-notr', ''); document.body.appendChild(e); return e; };
  const ver = document.querySelector('meta[name="finance-version"]')?.content || '';
  const at = new Date(T.build), when = isNaN(at) ? '' : at.toLocaleString('bg-BG', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }).replace(' г.', '').replace(',', '');

  // ---------- „Работи само в приложението“ ----------
  const tip = el('div', 'tstTip'); tip.setAttribute('role', 'status'); let tipT;
  const only = what => { tip.textContent = what + ': работи само в приложението'; tip.classList.add('on'); clearTimeout(tipT); tipT = setTimeout(() => tip.classList.remove('on'), 3600); };
  window.openBrokerForm = () => only('Брокери');   // ключ за брокер не се въвежда на страница в интернет
  window.brokerErr = () => T.msg;
  try { FS_ERRS.test = () => T.msg; } catch (e) {}
  try { window.icloudSet = () => { only('iCloud'); renderICloud(); }; window.icloudNow = window.icloudStartOver = window.icloudRestore = () => only('iCloud'); } catch (e) {}

  // ---------- долната лента ----------
  const NAMES = { money: ['Пари', 'wallet'], wallets: ['Сметки', 'bank'], pockets: ['Джобове', 'pocket'], stats: ['Анализ', 'pie'], invest: ['Портфолио', 'chart'], journal: ['Дневник', 'journal'],
    contracts: ['Договори', 'contract'], budgets: ['Бюджети', 'target'], debts: ['Дългове', 'debts'], bitcoin: ['Биткойн', 'btc'], tax: ['Данъци', 'tax'] };
  let slots = ['money', 'stats', 'invest', 'journal'], tab = 'home';
  const svg = d => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
  const nav = el('nav', 'tstNav');
  const draw = () => {
    const b = t => `<button type="button" data-t="${t}" class="${t === tab ? 'on' : ''}">${svg(ICO[NAMES[t][1]][0])}<span>${NAMES[t][0]}</span></button>`;
    nav.innerHTML = `<button type="button" class="plus" aria-label="Нов запис">${svg('M12 5v14M5 12h14')}</button><div class="bar">${slots.slice(0, 2).map(b).join('')}<i class="gap"></i>${slots.slice(2).map(b).join('')}</div>
      <button type="button" class="home${tab === 'home' ? ' on' : ''}" data-t="home">${svg(ICO.home[0])}<span>Начало</span></button>`;
  };
  const go = t => { tab = t; draw(); window.appShowTab?.(t); };
  nav.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.classList.contains('plus')) window.appQuickAdd?.('plus'); else go(b.dataset.t); });
  T.on = m => {
    if (m.type === '_only') return only(m.what);
    if (m.type === 'overlay') nav.classList.toggle('hide', !!m.on);
    if (m.type === 'fab') nav.classList.toggle('nofab', !m.on);
    if (m.type === 'tabs' && Array.isArray(m.slots) && m.slots.length === 4 && m.slots.every(x => NAMES[x])) { slots = m.slots; if (tab !== 'home' && !slots.includes(tab)) go('home'); else draw(); }
    if (m.type === 'tab' && m.tab !== tab && (m.tab === 'home' || NAMES[m.tab])) go(m.tab);
  };
  draw(); T.q.splice(0).forEach(T.on); go('home');

  // ---------- лентата „ТЕСТ“ ----------
  const bar = el('button', 'tstBar'); bar.type = 'button'; let fresh = '';
  const isDemo = () => { try { return !!JSON.parse(localStorage.getItem(KEY) || '{}').testDemo; } catch (e) { return false; } };
  const paint = () => { bar.className = fresh ? 'new' : ''; bar.innerHTML = fresh ? `<b>ТЕСТ</b><span>Има нова версия. Натисни</span>` : `<b>ТЕСТ ${ver}</b><span>· ${when} · ${isDemo() ? 'измислени данни' : 'твоите данни'}</span>`; };
  paint(); document.addEventListener('visibilitychange', paint); setInterval(paint, 4000);
  const icon = navigator.standalone === true || matchMedia('(display-mode: standalone)').matches;
  T.info = () => openModal('Тестова страница', `<ul class="tst-l">
      <li><b>Версия ${ver}</b>Качена ${when}. Обновява се сама.</li>
      <li><b>${isDemo() ? 'Данните са измислени' : 'Данните са твои'}</b>Стоят само в този телефон. Не отиват в GitHub и не влизат в приложението.</li>
      ${icon ? '' : '<li><b>Сложи я на началния екран</b>Safari › Сподели › Към начален екран. Копието внеси там, след като я отвориш от иконата: тя пази данните си отделно.</li>'}
      <li><b>Работи само в приложението</b>Брокери, iCloud, споделена папка, Umbrel, скенер и бележки, QR, известия, часовник, уиджет, PDF, Face ID, цени на акции и ETF.</li></ul>
    <div class="modal-actions" style="flex-direction:column;gap:8px"><button type="button" class="btn-primary" onclick="FIN_TEST.pick()">Внеси копие</button>
      <button type="button" class="btn-secondary" onclick="FIN_TEST.reset()">Върни измислените данни</button></div>`);
  T.pick = () => $('importFile').click();
  T.reset = () => {
    if (!confirm('Да сложа ли измислените данни? Това, което е тук сега, се изтрива от тестовата страница. Приложението не се пипа.')) return;
    const lang = localStorage.getItem('finance_lang'); localStorage.clear(); if (lang) localStorage.setItem('finance_lang', lang);
    localStorage.setItem(KEY, JSON.stringify(T.demo())); location.reload();
  };
  bar.onclick = () => fresh ? reload(true) : T.info();

  // ---------- нова версия: сама при отваряне; ако пишеш нещо — само се показва в лентата ----------
  const idle = () => !$('modal')?.classList.contains('show') && !document.body.classList.contains('ov-lock') && !document.activeElement?.matches?.('input,textarea,select');
  const reload = force => { const tried = new URLSearchParams(location.search).get('v'); if (tried === fresh && !force) return; location.replace('./?v=' + encodeURIComponent(fresh)); };
  const check = async auto => {
    try {
      const r = await fetch('version.json?t=' + Date.now(), { cache: 'no-store' }); if (!r.ok) return;
      const v = (await r.json()).build; if (!v || !(Date.parse(v) > Date.parse(T.build))) return;
      fresh = v; paint(); if (auto && idle()) reload();
    } catch (e) {}
  };
  check(true);
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') check(true); });
  setInterval(() => { if (document.visibilityState === 'visible') check(false); }, 120000);
})();
