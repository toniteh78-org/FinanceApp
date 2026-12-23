// ТЕСТОВА СТРАНИЦА (GitHub Pages) — заместител на телефона. Не влиза в приложението.
// Слага се преди таблото: дава му същите „мостове“ като iPhone, за да се покаже телефонната подредба,
// а всичко, което иска истинския телефон, отговаря „Работи само в приложението“.
(() => {
  const MSG = 'Работи само в приложението';
  const T = window.FIN_TEST = { msg: MSG, build: '__BUILD__', q: [], on: null };
  // съобщенията от таблото към „телефона“ идват след текущия код, както в приложението
  const tell = m => { if (T.on) setTimeout(() => T.on(m), 0); else T.q.push(m); };
  T.only = what => { tell({ type: '_only', what }); };
  const no = (what, code) => async () => { T.only(what); throw new Error(code || MSG); };

  window.FINANCE_APP = true; window.FINANCE_LOCAL = 1; window.FINANCE_ICLOUD = 1;
  const save = (blob, name) => {
    const f = new File([blob], name, { type: blob.type });
    const load = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(f); a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); };
    try { if (navigator.canShare?.({ files: [f] })) return navigator.share({ files: [f] }).catch(e => { if (e.name !== 'AbortError') load(); }); } catch (e) {}
    load();
  };
  const bytes = b64 => Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  const finance = m => {
    const n = 'TEST-' + (m.name || 'finance');   // да не се обърка с истинско копие
    switch (m.type) {
      case 'export': return save(new Blob([m.json], { type: /\.json$/.test(n) ? 'application/json' : 'text/plain' }), n);
      case 'exportB64': return save(new Blob([bytes(m.b64)], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }), n);
      case 'shareImage': return save(new Blob([bytes(m.png)], { type: 'image/png' }), n);
      case 'shareText': return navigator.share ? navigator.share({ text: m.text }).catch(() => {}) : navigator.clipboard?.writeText(m.text);
      case 'pdf': return T.only('PDF');
      case 'icon': return T.only('Иконата');
      case 'reloadPage': return location.reload();
      case 'icloud':
        if (m.action !== 'status') T.only('iCloud');
        return setTimeout(() => window.icloudReply?.('status', { on: false, icloud: false, files: [] }), 0);
      // известия, уиджет, часовник, вибрация, копие във файл: тихо — таблото ги праща само при всяка промяна
      case 'notify': case 'widget': case 'persist': case 'haptic': case 'lang': case 'ready': case 'shown': return;
      default: tell(m);   // тема, долна лента, раздел, цял екран
    }
  };
  window.webkit = { messageHandlers: {
    finance: { postMessage: finance },
    net: { postMessage: async () => { throw new Error('test'); } },   // Yahoo не пуска браузър → остава последната цена
    brokers: { postMessage: async m => { if (m.action === 'list') return { brokers: {} }; T.only('Брокери'); throw new Error('test'); } },
    receipts: { postMessage: no('Бележки и скенер') },
    fsync: { postMessage: async m => { if (m.action === 'status') return { folder: '' }; T.only('Споделена папка'); throw new Error('test'); } },
    qrscan: { postMessage: no('QR скенер') },
    umbrel: { postMessage: async m => { if (m.action !== 'load') T.only('Umbrel'); throw new Error('test'); } }
  } };

  // ---------- измислени данни (само ако страницата е празна) ----------
  const KEY = 'finance_dashboard_v16';
  T.demo = () => {
    const now = new Date(), p2 = n => String(n).padStart(2, '0');
    const iso = d => `${d.getFullYear()}-${p2(d.getMonth() + 1)}-${p2(d.getDate())}`;
    const ago = n => iso(new Date(now.getFullYear(), now.getMonth(), now.getDate() - n));
    let seed = 7; const rnd = (a, b) => { seed = (seed * 48271) % 2147483647; return Math.round((a + (b - a) * seed / 2147483647) * 100) / 100; };
    const pick = l => l[Math.floor(rnd(0, l.length - .01))];
    const tx = []; const add = (date, name, category, amount, more = {}) => tx.push({ id: 'd' + tx.length, type: 'expense', name, category, amount, date, walletId: 'w1', ...more });
    for (let k = 14; k >= 0; k--) {
      const y = new Date(now.getFullYear(), now.getMonth() - k, 1), last = k ? 28 : Math.max(1, now.getDate());
      const on = q => iso(new Date(y.getFullYear(), y.getMonth(), q)), km = 60000 + (14 - k) * 1100;
      const put = (q, ...a) => { if (q <= last) add(on(q), ...a); };
      add(on(1), 'Заплата', 'salary', 2400, { type: 'income' });
      put(2, 'Наем', 'housing', 640);
      [4, 9, 14, 20, 26].forEach(q => put(q, pick(['Супермаркет', 'Пазар', 'Пекарна']), 'food', rnd(28, 96), { walletId: 'w2' }));
      put(7, 'Гориво', 'car', rnd(48, 72), { walletId: 'w2', car: { id: 'c1', kind: 'fuel', km, liters: rnd(30, 42), full: true } });
      put(22, 'Гориво', 'car', rnd(48, 72), { walletId: 'w2', car: { id: 'c1', kind: 'fuel', km: km + 550, liters: rnd(30, 42), full: true } });
      put(12, 'Кино', 'fun', rnd(18, 55), { walletId: 'w2' });
      put(17, 'Храна за кучето', 'pets', rnd(22, 48), { walletId: 'w2', pet: 'p1' });
      if (k % 5 === 2) put(11, 'Сервиз', 'car', rnd(120, 280), { car: { id: 'c1', kind: 'repair', km: km + 200 } });
    }
    add(ago(3), 'Обща вечеря', 'food', 84, { split: { me: 42, 'x:1': 42 } });
    add(ago(-4), 'Подаръци', 'fun', 60);   // бъдещ запис → ред „Предстоят“
    const buy = (id, a, days, qty, price, place) => ({ id, assetId: a, type: 'buy', date: ago(days), qty, price, place });
    return {
      version: 16, testDemo: 1, consent: { v: 'L4', at: iso(now) }, newsSeen: '2099', tourSeen: 1, privacyOnOpen: false, hiddenSecs: [],
      monthlyExpense: 1500, autoExpense: true, btcPrice: 60000, transactions: tx,
      wallets: [
        { id: 'w1', name: 'Основна', icon: '🏦', balance: 4321.09, group: 'bank', color: '#7c3aed' },
        { id: 'w2', name: 'Карта', icon: '💳', balance: 765.43, group: 'bank', color: '#0ea5e9' },
        { id: 'w3', name: 'Спестявания', icon: '🏦', balance: 12345.67, group: 'bank', color: '#14b8a6' },
        { id: 'w4', name: 'В брой', icon: '💵', balance: 150, group: 'cash', color: '#22a06b' }],
      pockets: [], history: [], wishlist: [], recurring: [],
      budgets: { food: { amount: 450, period: 'monthly' }, fun: { amount: 120, period: 'monthly' }, car: { amount: 2600, period: 'yearly' } },
      contracts: [{ id: 'k1', name: 'Интернет', amount: 29.99, day: 5, period: 'monthly', category: 'subscriptions', walletId: 'w1', start: ago(400), active: true },
        { id: 'k2', name: 'Телефон', amount: 14.99, day: 27, period: 'monthly', category: 'subscriptions', walletId: 'w1', start: ago(400), active: true }],
      assets: [{ id: 'a1', name: 'Bitcoin', symbol: 'BTC', type: 'crypto', currentPrice: 60000 }, { id: 'a2', name: 'Ethereum', symbol: 'ETH', type: 'crypto', currentPrice: 2500 },
        { id: 'a3', name: 'Примерен ETF', symbol: 'TEST.ETF', type: 'etf', currentPrice: 120 }],
      assetTxs: [buy('b1', 'a1', 500, .02, 52000, 'Strike'), buy('b2', 'a1', 90, .01, 58000, 'Bitget'), buy('b3', 'a2', 200, .5, 2300, 'Bitget'), buy('b4', 'a3', 420, 8, 98, 'Trading 212'), buy('b5', 'a3', 60, 4, 112, 'Trading 212'),
        ...Array.from({ length: 200 }, (_, i) => buy('s' + i, 'a1', 3 + i * 3, .0001, 48000 + (i * 37) % 9000, 'Strike'))],
      cars: [{ id: 'c1', make: '', model: '', name: 'Пробна кола', color: '#4C3BB8', fuel: 'petrol' }], carDefault: 'c1',
      pets: [{ id: 'p1', name: 'Рекс', kind: 'dog' }], contacts: [{ id: 'x:1', name: 'Приятел' }]
    };
  };
  try { if (!localStorage.getItem(KEY)) localStorage.setItem(KEY, JSON.stringify(T.demo())); } catch (e) {}
  try { if (!localStorage.getItem('finance_lang')) localStorage.setItem('finance_lang', 'bg'); } catch (e) {}
  try { navigator.storage?.persist?.(); } catch (e) {}
})();
