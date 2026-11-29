/* Seoul Bites V3 — jump nav, saved pre-trip checklist, recently viewed, smart guide filter. */
(function () {
  'use strict';
  var doc = document;
  var CHECK_KEY = 'bites.checklist.v3';
  var RECENT_KEY = 'bites.recent.v3';
  var SAVED_KEY = 'bites.saved.v2';

  function store(key, fallback) {
    var v = fallback;
    try {
      var raw = localStorage.getItem(key);
      if (raw) v = JSON.parse(raw);
    } catch (e) { /* private mode / disabled storage */ }
    return v;
  }
  function save(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); return true; } catch (e) { return false; }
  }
  function slug(text) {
    return String(text).toLowerCase().replace(/[^a-z0-9가-힣]+/g, '-').replace(/^-|-$/g, '').slice(0, 60);
  }

  /* ---------------- jump nav ---------------- */
  function buildJumpNav() {
    // Not on the homepage: it is a hub page, not a long article.
    if (/(^|\/)index\.html$|\/$/.test(location.pathname)) return;
    var main = doc.querySelector('main');
    if (!main) return;
    var skip = '.v3-takeaways, .v3-recent, .read-next, .related-guides, .subscribe-box, .share-bar, .ad-slot, .post-nav, .v3-checklist, #guide-phrasebook, #phrasebook, .address-toolkit, .trip-toolkit, footer';
    var heads = [].slice.call(main.querySelectorAll('h2')).filter(function (h) {
      return !h.closest(skip) && h.textContent.trim().length > 1;
    });
    if (heads.length < 3) return;

    var nav = doc.createElement('nav');
    nav.className = 'v3-jump notranslate';
    nav.setAttribute('aria-label', 'On this page');
    var title = doc.createElement('p');
    title.className = 'v3-jump-title';
    title.textContent = 'On this page';
    var links = doc.createElement('div');
    links.className = 'v3-jump-links';
    nav.append(title, links);

    heads.forEach(function (h, i) {
      if (!h.id) h.id = 'v3-sec-' + (slug(h.textContent) || i);
      var a = doc.createElement('a');
      a.href = '#' + h.id;
      a.textContent = h.textContent.trim().replace(/\s+/g, ' ');
      links.appendChild(a);
    });

    var anchor = doc.querySelector('.v3-takeaways') || main.firstElementChild;
    if (anchor && anchor.parentNode) anchor.parentNode.insertBefore(nav, anchor.nextSibling);

    var items = [].slice.call(links.children);
    function mark(id) {
      items.forEach(function (a) {
        a.setAttribute('aria-current', a.getAttribute('href') === '#' + id ? 'true' : 'false');
      });
    }
    if ('IntersectionObserver' in window) {
      var seen = new WeakMap();
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { seen.set(en.target, en.isIntersecting); });
        var active = heads.filter(function (h) { return seen.get(h); })[0];
        if (active) mark(active.id);
      }, { rootMargin: '-72px 0px -60% 0px', threshold: 0 });
      heads.forEach(function (h) { io.observe(h); });
    }
    links.addEventListener('click', function (e) {
      var a = e.target.closest('a');
      if (a) mark(a.getAttribute('href').slice(1));
    });
  }

  /* ---------------- saved checklist ---------------- */
  function initChecklists() {
    var all = store(CHECK_KEY, {});
    [].slice.call(doc.querySelectorAll('[data-v3-checklist]')).forEach(function (box) {
      var id = box.getAttribute('data-v3-checklist');
      var boxes = [].slice.call(box.querySelectorAll('input[data-check]'));
      var status = box.querySelector('.v3-check-status');
      var saved = all[id] || {};

      function paint() {
        var done = boxes.filter(function (b) { return b.checked; }).length;
        if (status) status.textContent = done + ' of ' + boxes.length + ' done' +
          (done === boxes.length ? ' — you are ready.' : '');
      }
      boxes.forEach(function (b) {
        b.checked = !!saved[b.getAttribute('data-check')];
        b.addEventListener('change', function () {
          saved[b.getAttribute('data-check')] = b.checked;
          all[id] = saved;
          save(CHECK_KEY, all);
          paint();
        });
      });
      var reset = box.querySelector('.v3-check-reset');
      if (reset) reset.addEventListener('click', function () {
        boxes.forEach(function (b) { b.checked = false; });
        saved = {}; all[id] = saved; save(CHECK_KEY, all); paint();
        if (boxes[0]) boxes[0].focus();
      });
      paint();
    });
  }

  /* ---------------- recently viewed ---------------- */
  function initRecent() {
    var path = location.pathname.replace(location.origin, '');
    var isGuide = /\.html$/.test(path) && !/index\.html$|about|contact|privacy|advertise/.test(path);
    var list = store(RECENT_KEY, []);
    if (!Array.isArray(list)) list = [];

    if (isGuide) {
      var h1 = doc.querySelector('main h1');
      var title = h1 ? h1.textContent.trim() : doc.title.replace(/\s*\|.*$/, '');
      list = list.filter(function (x) { return x && x.path !== path; });
      list.unshift({ path: path, href: './' + path.split('/').pop(), title: title, t: Date.now() });
      list = list.slice(0, 8);
      save(RECENT_KEY, list);
    }

    var rails = [].slice.call(doc.querySelectorAll('[data-v3-recent]'));
    if (!rails.length) return;
    var shown = list.filter(function (x) { return x.path !== path; }).slice(0, 5);
    rails.forEach(function (rail) {
      if (!shown.length) { rail.hidden = true; return; }
      var ul = doc.createElement('ul');
      ul.className = 'v3-recent-list';
      shown.forEach(function (item) {
        var li = doc.createElement('li');
        var a = doc.createElement('a');
        a.href = item.href;
        a.textContent = item.title;
        var small = doc.createElement('small');
        small.textContent = 'Open';
        a.appendChild(small);
        li.appendChild(a);
        ul.appendChild(li);
      });
      var keep = rail.querySelector('.v3-h2, h2');
      [].slice.call(rail.querySelectorAll('.v3-recent-list')).forEach(function (n) { n.remove(); });
      if (keep && keep.parentNode === rail) rail.appendChild(ul); else rail.appendChild(ul);
      rail.hidden = false;
    });
  }

  /* ---------------- homepage smart filter ---------------- */
  function initFilter() {
    var root = doc.getElementById('guides');
    if (!root) return;
    var grid = root.querySelector('.card-grid');
    if (!grid) return;
    var cards = [].slice.call(grid.querySelectorAll('.card'));
    if (!cards.length) return;

    // Put the smart bar above the existing category pills.
    var bar = doc.createElement('div');
    bar.className = 'v3-filterbar';
    bar.innerHTML =
      '<div class="v3-filterbar-row">' +
      '<label for="v3-search">Find a guide</label>' +
      '<input id="v3-search" type="search" placeholder="e.g. market, BBQ, vegan, breakfast" autocomplete="off">' +
      '<label class="v3-sr-only" for="v3-budget">Budget</label>' +
      '<select id="v3-budget"><option value="all">Any budget</option>' +
      '<option value="cheap">Under ₩10,000</option>' +
      '<option value="mid">₩10,000–25,000</option>' +
      '<option value="high">Over ₩25,000</option></select>' +
      '<button type="button" class="v3-filter-toggle" aria-pressed="false">★ Saved only</button>' +
      '<button type="button" class="v3-filter-clear" hidden>Clear</button>' +
      '</div>' +
      '<p class="v3-filter-status" role="status" aria-live="polite"></p>' +
      '<p class="v3-empty" hidden>No guide matches that filter yet. Try “market”, “BBQ” or clear the filter.</p>';
    var pills = root.querySelector('.filter-pills');
    if (pills && pills.parentNode) pills.parentNode.insertBefore(bar, pills);

    var input = bar.querySelector('#v3-search');
    var budget = bar.querySelector('#v3-budget');
    var savedBtn = bar.querySelector('.v3-filter-toggle');
    var clearBtn = bar.querySelector('.v3-filter-clear');
    var statusEl = bar.querySelector('.v3-filter-status');
    var emptyEl = bar.querySelector('.v3-empty');
    var legacyCount = root.querySelector('.district-count');
    var savedOnly = false;

    var data = cards.map(function (card) {
      var a = card.querySelector('h3 a');
      var href = a ? a.getAttribute('href') || '' : '';
      return {
        card: card,
        text: (card.textContent || '').toLowerCase(),
        budget: (card.dataset.budget || '').toLowerCase(),
        path: href.replace(/^\.\//, '')
      };
    });

    function apply() {
      var q = input.value.trim().toLowerCase();
      var band = budget.value;
      var saved = savedOnly ? store(SAVED_KEY, []) : [];
      var savedPaths = (Array.isArray(saved) ? saved : []).map(function (s) { return String(s.path || '').split('/').pop(); });
      var shown = 0;
      data.forEach(function (d) {
        var ok = true;
        if (q) ok = d.text.indexOf(q) !== -1;
        if (ok && band !== 'all') ok = d.budget === band;
        if (ok && savedOnly) ok = savedPaths.indexOf(d.path) !== -1;
        if (ok) { d.card.removeAttribute('data-v3-hidden'); shown++; }
        else { d.card.setAttribute('data-v3-hidden', '1'); }
      });
      var filtering = !!q || band !== 'all' || savedOnly;
      clearBtn.hidden = !filtering;
      emptyEl.hidden = shown !== 0;
      if (legacyCount) legacyCount.hidden = filtering;
      statusEl.textContent = filtering
        ? shown + ' of ' + data.length + ' guides match' + (savedOnly && !shown ? ' — save a guide first with the ☆ button on any guide.' : '')
        : '';
    }

    input.addEventListener('input', apply);
    budget.addEventListener('change', apply);
    savedBtn.addEventListener('click', function () {
      savedOnly = !savedOnly;
      savedBtn.setAttribute('aria-pressed', String(savedOnly));
      apply();
    });
    clearBtn.addEventListener('click', function () {
      input.value = ''; budget.value = 'all'; savedOnly = false;
      savedBtn.setAttribute('aria-pressed', 'false');
      apply(); input.focus();
    });
    // Re-apply after the category/district pills change the base visibility.
    root.addEventListener('click', function (e) {
      if (e.target.closest('[data-filter],[data-district-filter]')) setTimeout(apply, 0);
    });
    window.addEventListener('storage', apply);
    apply();
  }

  function ready(fn) {
    if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', fn);
    else fn();
  }

  ready(function () {
    buildJumpNav();
    initChecklists();
    initRecent();
    initFilter();
  });
})();
