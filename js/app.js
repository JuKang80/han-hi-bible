/* 한·히 대조 성경 — 마태복음 웹뷰 리더 (app.js)
   All dynamic text is written with textContent; no HTML-string injection for data. */
(function () {
  'use strict';

  var HE_MARKS_RE = /[\u0591-\u05BD\u05BF\u05C1\u05C2\u05C4\u05C5\u05C7]/g;
  var STORE_SETTINGS = 'hhb.settings.v1';
  var STORE_BOOKMARKS = 'hhb.bookmarks.v1';
  var FONT_MIN = -4;
  var FONT_MAX = 8;
  var LANGS = ['both', 'ko', 'he'];

  var state = {
    index: null,
    book: null,
    verseMap: {},
    chapter: 1,
    lang: 'both',
    niqqud: true,
    fontStep: 0,
    filter: false,
    bookmarks: {}
  };

  function $(id) { return document.getElementById(id); }

  var els = {
    side: $('side'), sideBackdrop: $('sideBackdrop'), sideToggle: $('sideToggle'), sideClose: $('sideClose'),
    chapterGrid: $('chapterGrid'), bookmarkList: $('bookmarkList'), bmListEmpty: $('bmListEmpty'), bmCount: $('bmCount'),
    infoOpenSide: $('infoOpenSide'),
    topbar: $('topbar'), bookBtn: $('bookBtn'), bookChLabel: $('bookChLabel'), verseCount: $('verseCount'),
    badgeTranslation: $('badgeTranslation'), pptOpen: $('pptOpen'),
    niqToggle: $('niqToggle'), fontDown: $('fontDown'), fontUp: $('fontUp'), fontLevel: $('fontLevel'), bmFilter: $('bmFilter'), bmFilterLabel: $('bmFilterLabel'),
    loadingBox: $('loadingBox'), errorBox: $('errorBox'), errorMsg: $('errorMsg'), retryBtn: $('retryBtn'),
    reader: $('reader'), chapterTitle: $('chapterTitle'), chapterMeta: $('chapterMeta'),
    prevChapter: $('prevChapter'), nextChapter: $('nextChapter'),
    prevChapLabel: $('prevChapLabel'), nextChapLabel: $('nextChapLabel'),
    prevChapterFoot: $('prevChapterFoot'), nextChapterFoot: $('nextChapterFoot'),
    prevChapLabelFoot: $('prevChapLabelFoot'), nextChapLabelFoot: $('nextChapLabelFoot'),
    colheads: $('colheads'), verseList: $('verseList'), filterEmpty: $('filterEmpty'), filterEmptyText: $('filterEmptyText'), filterClear: $('filterClear'),
    infoOpen: $('infoOpen'), infoModal: $('infoModal'), infoClose: $('infoClose'),
    toast: $('toast'), srStatus: $('srStatus')
  };

  /* ── 저장소 (private 모드·WebView에서도 안전하게 try/catch) ── */
  function lsGet(key, fallback) {
    try { var v = window.localStorage.getItem(key); return v === null ? fallback : v; } catch (e) { return fallback; }
  }
  function lsSet(key, value) {
    try { window.localStorage.setItem(key, String(value)); return true; } catch (e) { return false; }
  }

  function loadSettings() {
    var raw = lsGet(STORE_SETTINGS, null);
    if (!raw) return;
    try {
      var o = JSON.parse(raw);
      if (!o || typeof o !== 'object') return;
      if (LANGS.indexOf(o.lang) >= 0) state.lang = o.lang;
      if (typeof o.niqqud === 'boolean') state.niqqud = o.niqqud;
      if (typeof o.fontStep === 'number' && isFinite(o.fontStep)) {
        state.fontStep = Math.max(FONT_MIN, Math.min(FONT_MAX, Math.round(o.fontStep)));
      }
    } catch (e) { /* 무시하고 기본값 사용 */ }
  }
  function saveSettings() {
    lsSet(STORE_SETTINGS, JSON.stringify({ lang: state.lang, niqqud: state.niqqud, fontStep: state.fontStep }));
  }

  function loadBookmarks() {
    var raw = lsGet(STORE_BOOKMARKS, null);
    if (!raw) return;
    try {
      var o = JSON.parse(raw);
      if (!o || typeof o !== 'object' || Array.isArray(o)) return;
      Object.keys(o).forEach(function (slug) {
        if (!Array.isArray(o[slug])) return;
        var clean = [];
        o[slug].forEach(function (k) {
          if (typeof k === 'string' && /^\d+:\d+$/.test(k) && clean.indexOf(k) < 0) clean.push(k);
        });
        state.bookmarks[slug] = clean;
      });
    } catch (e) { /* 무시하고 빈 책갈피로 시작 */ }
  }
  function saveBookmarks() {
    lsSet(STORE_BOOKMARKS, JSON.stringify(state.bookmarks));
  }

  function slug() { return (state.book && state.book.book && state.book.book.slug) ? state.book.book.slug : 'mat'; }
  function getBm() {
    var s = slug();
    if (!Array.isArray(state.bookmarks[s])) state.bookmarks[s] = [];
    return state.bookmarks[s];
  }
  function isBookmarked(ch, v) { return getBm().indexOf(ch + ':' + v) >= 0; }
  function compareRef(a, b) {
    var pa = a.split(':').map(Number), pb = b.split(':').map(Number);
    return (pa[0] - pb[0]) || (pa[1] - pb[1]);
  }
  function toggleBookmark(ch, v) {
    var arr = getBm();
    var key = ch + ':' + v;
    var i = arr.indexOf(key);
    var on;
    if (i >= 0) { arr.splice(i, 1); on = false; } else { arr.push(key); arr.sort(compareRef); on = true; }
    saveBookmarks();
    return on;
  }

  function stripNiqqud(text) {
    return String(text).replace(HE_MARKS_RE, '');
  }

  /* ── 토스트 · 상태 알림 ── */
  var toastTimer = null;
  function showToast(msg) {
    els.toast.textContent = msg;
    els.toast.classList.add('show');
    if (toastTimer) window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () { els.toast.classList.remove('show'); }, 1600);
  }
  function announce(msg) {
    els.srStatus.textContent = '';
    window.setTimeout(function () { els.srStatus.textContent = msg; }, 30);
  }

  /* ── 설정 반영 ── */
  function applySettings() {
    document.documentElement.setAttribute('data-lang', state.lang);
    document.documentElement.style.setProperty('--fstep', String(state.fontStep));

    var btns = document.querySelectorAll('.lang-btn');
    for (var i = 0; i < btns.length; i++) {
      var on = btns[i].getAttribute('data-lang') === state.lang;
      btns[i].setAttribute('aria-pressed', on ? 'true' : 'false');
    }
    els.niqToggle.textContent = '니쿠드 ' + (state.niqqud ? 'ON' : 'OFF');
    els.niqToggle.setAttribute('aria-pressed', state.niqqud ? 'true' : 'false');
    els.fontDown.disabled = state.fontStep <= FONT_MIN;
    els.fontUp.disabled = state.fontStep >= FONT_MAX;
    if (els.fontLevel) {
      els.fontLevel.textContent = (100 + state.fontStep * 10) + '%';
    }
    els.bmFilter.setAttribute('aria-pressed', state.filter ? 'true' : 'false');
    els.verseList.classList.toggle('filter-only', state.filter);
    els.bookBtn.setAttribute('aria-label', '장 선택 (현재 ' + (state.book ? state.book.book.name : '마태복음') + ' ' + state.chapter + '장)');
  }

  /* ── 상단 높이 측정 (sticky 보정) ── */
  function updateStickyHeights() {
    var hdr = els.topbar ? els.topbar.offsetHeight : 0;
    document.documentElement.style.setProperty('--hdr-h', hdr + 'px');
    var sub = 0;
    if (els.colheads) {
      try {
        if (window.getComputedStyle(els.colheads).display !== 'none') sub = els.colheads.offsetHeight;
      } catch (e) { sub = 0; }
    }
    document.documentElement.style.setProperty('--sub-h', sub + 'px');
  }

  /* ── 절 DOM 만들기 (textContent만 사용) ── */
  function buildVerseEl(vr) {
    var marked = isBookmarked(state.chapter, vr.v);
    var art = document.createElement('article');
    art.className = 'verse' + (vr.ko_omitted ? ' is-omitted' : '') + (marked ? ' is-bookmarked' : '');
    art.id = 'v-' + vr.v;
    art.setAttribute('data-v', String(vr.v));
    art.setAttribute('aria-label', '마태복음 ' + state.chapter + '장 ' + vr.v + '절');

    var num = document.createElement('span');
    num.className = 'vnum';
    num.setAttribute('aria-hidden', 'true');
    num.textContent = String(vr.v);

    var ko = document.createElement('p');
    ko.className = 'ko';
    ko.setAttribute('lang', 'ko');
    if (vr.ko_omitted || typeof vr.ko !== 'string') {
      ko.classList.add('omitted-note');
      ko.textContent = vr.ko_note || '개역한글(1961)에 수록되지 않은 절입니다.';
    } else {
      ko.textContent = vr.ko;
    }

    var he = document.createElement('p');
    he.className = 'he';
    he.setAttribute('lang', 'he');
    he.setAttribute('dir', 'rtl');
    he.textContent = state.niqqud ? vr.he : stripNiqqud(vr.he);

    var bm = document.createElement('button');
    bm.type = 'button';
    bm.className = 'bm';
    bm.setAttribute('data-bm', String(vr.v));
    bm.setAttribute('aria-label', vr.v + '절 책갈피');
    bm.setAttribute('aria-pressed', marked ? 'true' : 'false');
    bm.textContent = marked ? '★' : '☆';

    art.appendChild(num);
    art.appendChild(ko);
    art.appendChild(he);
    art.appendChild(bm);
    return art;
  }

  /* ── 장 그리드 ── */
  function buildChapterGrid() {
    var total = state.book.book.chapters;
    els.chapterGrid.textContent = '';
    var frag = document.createDocumentFragment();
    for (var i = 1; i <= total; i++) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'chapter-btn';
      b.setAttribute('data-chapter', String(i));
      b.setAttribute('aria-label', state.book.book.name + ' ' + i + '장');
      b.textContent = String(i);
      frag.appendChild(b);
    }
    els.chapterGrid.appendChild(frag);
  }

  function syncChapterGrid() {
    var arr = getBm();
    var bmChapters = {};
    for (var k = 0; k < arr.length; k++) bmChapters[Number(arr[k].split(':')[0])] = true;

    var btns = els.chapterGrid.children;
    for (var i = 0; i < btns.length; i++) {
      var chNum = Number(btns[i].getAttribute('data-chapter'));
      var cur = chNum === state.chapter;
      btns[i].classList.toggle('is-current', cur);
      btns[i].classList.toggle('has-bm', !!bmChapters[chNum]);
      if (cur) btns[i].setAttribute('aria-current', 'true');
      else btns[i].removeAttribute('aria-current');
    }
  }

  function countChapterBookmarks(ch) {
    var arr = getBm(), n = 0;
    for (var i = 0; i < arr.length; i++) {
      if (Number(arr[i].split(':')[0]) === ch) n++;
    }
    return n;
  }

  function updateFilterEmpty() {
    if (!state.filter) { els.filterEmpty.hidden = true; return; }
    var n = countChapterBookmarks(state.chapter);
    if (n === 0) {
      els.filterEmptyText.textContent = '이 장에는 책갈피한 절이 없습니다.';
    } else {
      els.filterEmptyText.textContent = '★ 책갈피한 절만 보는 중 — 이 장 ' + n + '절';
    }
    els.filterEmpty.hidden = false;
  }

  function updateBookmarkList() {
    var arr = getBm().slice().sort(compareRef);
    els.bmCount.textContent = String(arr.length);
    els.bmFilterLabel.textContent = '책갈피만' + (arr.length ? ' ' + arr.length : '');
    els.bmListEmpty.hidden = arr.length > 0;
    els.bookmarkList.textContent = '';

    var frag = document.createDocumentFragment();
    for (var i = 0; i < arr.length; i++) {
      var parts = arr[i].split(':');
      var ch = Number(parts[0]), v = Number(parts[1]);
      var vr = state.verseMap[ch + ':' + v];
      var preview = vr ? (vr.ko_omitted ? '개역한글(1961) 미수록 절' : vr.ko) : '';
      var refText = ch + '장 ' + v + '절';

      var li = document.createElement('li');
      li.className = 'bm-item';

      var jump = document.createElement('button');
      jump.type = 'button';
      jump.className = 'bm-jump';
      jump.setAttribute('data-bm-jump', arr[i]);
      jump.setAttribute('aria-label', '마태복음 ' + refText + '로 이동');

      var refEl = document.createElement('span');
      refEl.className = 'bm-jump-ref';
      refEl.textContent = refText;

      var txtEl = document.createElement('span');
      txtEl.className = 'bm-jump-text';
      txtEl.textContent = preview;

      jump.appendChild(refEl);
      jump.appendChild(txtEl);

      var del = document.createElement('button');
      del.type = 'button';
      del.className = 'bm-del';
      del.setAttribute('data-bm-del', arr[i]);
      del.setAttribute('aria-label', refText + ' 책갈피 삭제');
      del.textContent = '✕';

      li.appendChild(jump);
      li.appendChild(del);
      frag.appendChild(li);
    }
    els.bookmarkList.appendChild(frag);
  }

  /* ── 장 렌더링 ── */
  function renderChapter(opts) {
    opts = opts || {};
    if (!state.book) return;
    var book = state.book;
    var total = book.book.chapters;
    var ch = book.chapters[state.chapter - 1];
    if (!ch) return;

    els.bookChLabel.textContent = state.chapter + '장';
    els.chapterTitle.textContent = book.book.name + ' ' + state.chapter + '장';

    var meta = ch.verse_count + '절';
    if (ch.omitted_ko_verses && ch.omitted_ko_verses.length) {
      meta += ' · 개역한글 ' + ch.ko_count + '절 / 히브리어 ' + ch.he_count + '절 (개역한글 미수록 ' + ch.omitted_ko_verses.join(', ') + '절)';
    }
    els.chapterMeta.textContent = meta;
    els.verseCount.textContent = ch.verse_count + '절';

    var hasPrev = state.chapter > 1;
    var hasNext = state.chapter < total;
    els.prevChapter.disabled = !hasPrev;
    els.nextChapter.disabled = !hasNext;
    els.prevChapterFoot.disabled = !hasPrev;
    els.nextChapterFoot.disabled = !hasNext;
    els.prevChapLabel.textContent = hasPrev ? (state.chapter - 1) + '장' : '이전';
    els.nextChapLabel.textContent = hasNext ? (state.chapter + 1) + '장' : '다음';
    els.prevChapLabelFoot.textContent = hasPrev ? book.book.name + ' ' + (state.chapter - 1) + '장' : '이전 장';
    els.nextChapLabelFoot.textContent = hasNext ? book.book.name + ' ' + (state.chapter + 1) + '장' : '다음 장';

    var frag = document.createDocumentFragment();
    for (var i = 0; i < ch.verses.length; i++) frag.appendChild(buildVerseEl(ch.verses[i]));
    els.verseList.textContent = '';
    els.verseList.appendChild(frag);
    els.verseList.classList.toggle('filter-only', state.filter);

    syncChapterGrid();
    updateBookmarkList();
    updateFilterEmpty();
    applySettings();
    updateStickyHeights();

    if (opts.announce) {
      showToast(book.book.name + ' ' + state.chapter + '장');
      announce(book.book.name + ' ' + state.chapter + '장');
    }
  }

  function scrollToTop() {
    var rootEl = document.documentElement;
    var prev = rootEl.style.scrollBehavior;
    rootEl.style.scrollBehavior = 'auto';
    window.scrollTo(0, 0);
    rootEl.style.scrollBehavior = prev;
  }

  function setChapter(n, opts) {
    opts = opts || {};
    if (!state.book) return;
    var total = state.book.book.chapters;
    n = Math.max(1, Math.min(total, Number(n) || 1));
    var changed = n !== state.chapter;
    state.chapter = n;
    if (changed || opts.force) renderChapter({ announce: opts.announce !== false });
    if (opts.scrollTop !== false) scrollToTop();
    if (opts.focusHeading) {
      try { els.chapterTitle.focus({ preventScroll: true }); } catch (e) { els.chapterTitle.focus(); }
    }
  }

  function jumpToVerse(ch, v) {
    if (!state.book) return;
    var total = state.book.book.chapters;
    if (ch < 1 || ch > total) return;
    if (state.chapter !== ch) {
      state.chapter = ch;
      renderChapter({ announce: false });
    }
    closeSide();
    window.requestAnimationFrame(function () {
      var el = document.getElementById('v-' + v);
      if (el) {
        try { el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
        catch (e) { el.scrollIntoView(); }
        el.classList.remove('flash');
        void el.offsetWidth;
        el.classList.add('flash');
        window.setTimeout(function () { el.classList.remove('flash'); }, 1400);
      }
      showToast('마태복음 ' + ch + '장 ' + v + '절');
      announce('마태복음 ' + ch + '장 ' + v + '절로 이동');
    });
  }

  /* ── 설정 변경 ── */
  function setLang(lang) {
    if (LANGS.indexOf(lang) < 0) return;
    state.lang = lang;
    saveSettings();
    applySettings();
    updateStickyHeights();
    var name = lang === 'both' ? '한글+히브리어' : (lang === 'ko' ? '한글만' : '히브리어만');
    showToast(name);
  }

  function setNiqqud(on) {
    state.niqqud = !!on;
    saveSettings();
    if (state.book) renderChapter({ announce: false });
    else applySettings();
  }

  function changeFont(delta) {
    var next = Math.max(FONT_MIN, Math.min(FONT_MAX, state.fontStep + delta));
    if (next === state.fontStep) {
      showToast(delta > 0 ? '최대 글자 크기입니다' : '최소 글자 크기입니다');
      return;
    }
    state.fontStep = next;
    saveSettings();
    applySettings();
    showToast('글자 크기 ' + (next > 0 ? '+' + next : String(next)));
  }

  /* ── 사이드 패널 (모바일 드로어 / PC 상시) ── */
  var sideOpen = false;
  function isDesktop() {
    try { return window.matchMedia('(min-width: 1024px) and (min-height: 541px)').matches; } catch (e) { return false; }
  }
  function updateSideInert() {
    var hide = !isDesktop() && !sideOpen;
    if ('inert' in els.side) els.side.inert = hide;
    else if (hide) els.side.setAttribute('inert', '');
    else els.side.removeAttribute('inert');
  }
  function openSide() {
    if (isDesktop()) return;
    sideOpen = true;
    els.side.classList.add('open');
    els.sideBackdrop.classList.add('show');
    els.sideToggle.setAttribute('aria-expanded', 'true');
    document.body.classList.add('no-scroll');
    updateSideInert();
    try { els.sideClose.focus(); } catch (e) {}
  }
  function closeSide() {
    if (!sideOpen) return;
    sideOpen = false;
    els.side.classList.remove('open');
    els.sideBackdrop.classList.remove('show');
    els.sideToggle.setAttribute('aria-expanded', 'false');
    document.body.classList.remove('no-scroll');
    updateSideInert();
  }

  /* ── 정보 모달 ── */
  var lastFocus = null;
  function openInfo() {
    closeSide();
    lastFocus = document.activeElement;
    if (lastFocus && els.side.contains(lastFocus)) lastFocus = els.sideToggle;
    els.infoModal.hidden = false;
    document.body.classList.add('no-scroll');
    try { els.infoClose.focus(); } catch (e) {}
  }
  function closeInfo() {
    if (els.infoModal.hidden) return;
    els.infoModal.hidden = true;
    document.body.classList.remove('no-scroll');
    if (lastFocus && typeof lastFocus.focus === 'function') {
      try { lastFocus.focus(); } catch (e) {}
    }
  }

  /* ── 데이터 로드 ── */
  function validateBook(book) {
    if (!book || typeof book !== 'object') throw new Error('본문 JSON 형식이 올바르지 않습니다');
    if (!book.book || typeof book.book.name !== 'string' || !book.book.chapters) throw new Error('책 정보가 없습니다');
    if (!Array.isArray(book.chapters) || book.chapters.length !== book.book.chapters) throw new Error('장 수가 일치하지 않습니다');
    for (var i = 0; i < book.chapters.length; i++) {
      var ch = book.chapters[i];
      if (!ch || ch.chapter !== i + 1 || !Array.isArray(ch.verses) || !ch.verses.length) throw new Error((i + 1) + '장 데이터가 올바르지 않습니다');
      for (var j = 0; j < ch.verses.length; j++) {
        var v = ch.verses[j];
        if (!v || typeof v.v !== 'number' || typeof v.he !== 'string' || !v.he) throw new Error((i + 1) + ':' + (j + 1) + ' 히브리어 본문이 없습니다');
        if (v.ko !== null && typeof v.ko !== 'string') throw new Error((i + 1) + ':' + (j + 1) + ' 한글 본문 형식이 올바르지 않습니다');
        if (v.ko === null && v.ko_omitted !== true) throw new Error((i + 1) + ':' + (j + 1) + ' 빠진 절 표시가 없습니다');
      }
    }
  }

  function showError(err) {
    els.loadingBox.hidden = true;
    els.reader.hidden = true;
    els.errorBox.hidden = false;
    var detail = err && err.message ? ' (' + err.message + ')' : '';
    els.errorMsg.textContent = '본문 데이터를 불러오지 못했습니다.' + detail + ' 로컬 서버나 GitHub Pages 주소로 열었는지 확인해 주세요.';
  }

  function loadData() {
    els.loadingBox.hidden = false;
    els.errorBox.hidden = true;
    els.reader.hidden = true;

    fetch('./data/index.json', { cache: 'no-store' })
      .then(function (r) {
        if (!r.ok) throw new Error('index.json HTTP ' + r.status);
        return r.json();
      })
      .then(function (index) {
        if (!index || !Array.isArray(index.books) || !index.books.length) throw new Error('index.json에 책 목록이 없습니다');
        state.index = index;
        var entry = index.books[0];
        if (!entry || typeof entry.path !== 'string') throw new Error('index.json 책 경로가 없습니다');
        return fetch('./' + entry.path, { cache: 'no-store' }).then(function (r) {
          if (!r.ok) throw new Error(entry.path + ' HTTP ' + r.status);
          return r.json();
        });
      })
      .then(function (book) {
        validateBook(book);
        state.book = book;
        state.verseMap = {};
        for (var i = 0; i < book.chapters.length; i++) {
          var ch = book.chapters[i];
          for (var j = 0; j < ch.verses.length; j++) {
            state.verseMap[ch.chapter + ':' + ch.verses[j].v] = ch.verses[j];
          }
        }
        buildChapterGrid();
        applySettings();
        els.loadingBox.hidden = true;
        els.reader.hidden = false;
        renderChapter({ announce: false });
        updateStickyHeights();
        updateSideInert();
      })
      .catch(function (err) {
        showError(err);
      });
  }

  /* ── 이벤트 연결 ── */
  function bind() {
    // 상단 도구
    var langBtns = document.querySelectorAll('.lang-btn');
    for (var i = 0; i < langBtns.length; i++) {
      (function (btn) {
        btn.addEventListener('click', function () { setLang(btn.getAttribute('data-lang')); });
      })(langBtns[i]);
    }
    els.niqToggle.addEventListener('click', function () {
      setNiqqud(!state.niqqud);
      showToast('니쿠드 ' + (state.niqqud ? '표시' : '숨김'));
    });
    els.fontDown.addEventListener('click', function () { changeFont(-1); });
    els.fontUp.addEventListener('click', function () { changeFont(1); });
    els.bmFilter.addEventListener('click', function () {
      if (!state.book) return;
      state.filter = !state.filter;
      applySettings();
      updateFilterEmpty();
      if (state.filter && countChapterBookmarks(state.chapter) === 0) showToast('이 장에는 책갈피한 절이 없습니다');
      else showToast(state.filter ? '책갈피한 절만 보기' : '전체 절 보기');
    });
    els.filterClear.addEventListener('click', function () {
      state.filter = false;
      applySettings();
      updateFilterEmpty();
      showToast('전체 절 보기');
    });

    // 장 이동
    els.prevChapter.addEventListener('click', function () { setChapter(state.chapter - 1, { scrollTop: true, announce: true }); });
    els.nextChapter.addEventListener('click', function () { setChapter(state.chapter + 1, { scrollTop: true, announce: true }); });
    els.prevChapterFoot.addEventListener('click', function () { setChapter(state.chapter - 1, { scrollTop: true, announce: true }); });
    els.nextChapterFoot.addEventListener('click', function () { setChapter(state.chapter + 1, { scrollTop: true, announce: true }); });

    // 장 그리드
    els.chapterGrid.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('button[data-chapter]') : null;
      if (!b) return;
      setChapter(Number(b.getAttribute('data-chapter')), { scrollTop: true, announce: true });
      closeSide();
    });

    // 책갈피 목록
    els.bookmarkList.addEventListener('click', function (e) {
      var jump = e.target.closest ? e.target.closest('[data-bm-jump]') : null;
      if (jump) {
        var p = jump.getAttribute('data-bm-jump').split(':');
        jumpToVerse(Number(p[0]), Number(p[1]));
        return;
      }
      var del = e.target.closest ? e.target.closest('[data-bm-del]') : null;
      if (del) {
        var q = del.getAttribute('data-bm-del').split(':');
        var ch = Number(q[0]), v = Number(q[1]);
        if (isBookmarked(ch, v)) {
          toggleBookmark(ch, v);
          renderChapter({ announce: false });
          showToast(ch + '장 ' + v + '절 책갈피 삭제');
        }
      }
    });

    // 절 책갈피 버튼 (이벤트 위임)
    els.verseList.addEventListener('click', function (e) {
      var btn = e.target.closest ? e.target.closest('button[data-bm]') : null;
      if (!btn) return;
      var v = Number(btn.getAttribute('data-bm'));
      var on = toggleBookmark(state.chapter, v);
      var row = document.getElementById('v-' + v);
      if (row) row.classList.toggle('is-bookmarked', on);
      btn.textContent = on ? '★' : '☆';
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      updateBookmarkList();
      updateFilterEmpty();
      syncChapterGrid();
      showToast(on ? v + '절 책갈피 저장' : v + '절 책갈피 해제');
    });

    // 사이드 패널
    els.sideToggle.addEventListener('click', openSide);
    els.sideClose.addEventListener('click', function () { closeSide(); try { els.sideToggle.focus(); } catch (e) {} });
    els.sideBackdrop.addEventListener('click', closeSide);
    els.bookBtn.addEventListener('click', function () {
      if (isDesktop()) {
        var cur = els.chapterGrid.querySelector('.chapter-btn.is-current');
        if (cur) { try { cur.focus(); } catch (e) {} }
      } else {
        openSide();
      }
    });

    // 정보 모달
    els.infoOpen.addEventListener('click', openInfo);
    els.infoOpenSide.addEventListener('click', openInfo);
    els.infoClose.addEventListener('click', closeInfo);
    els.infoModal.addEventListener('click', function (e) { if (e.target === els.infoModal) closeInfo(); });

    // PPT 모드 열기
    els.pptOpen.addEventListener('click', function () {
      if (window.HHBPpt && typeof window.HHBPpt.open === 'function') window.HHBPpt.open();
    });

    // 다시 시도
    els.retryBtn.addEventListener('click', loadData);

    // 키보드: PC 좌우 방향키로 장 이동 / Esc 닫기 / 모달 포커스 가둠
    document.addEventListener('keydown', function (e) {
      // PPT 모드가 열려 있으면 PPT가 자기 키를 처리
      if (window.HHBPpt && typeof window.HHBPpt.isOpen === 'function' && window.HHBPpt.isOpen()) return;

      // 정보 모달
      if (!els.infoModal.hidden) {
        if (e.key === 'Escape') { e.preventDefault(); closeInfo(); return; }
        if (e.key === 'Tab') {
          var focusables = els.infoModal.querySelectorAll('button, a[href]');
          if (!focusables.length) return;
          var first = focusables[0], last = focusables[focusables.length - 1];
          if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
          else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
        }
        return;
      }

      // 모바일 드로어 열림
      if (sideOpen) {
        if (e.key === 'Escape') { e.preventDefault(); closeSide(); try { els.sideToggle.focus(); } catch (err) {} }
        return;
      }

      if (e.altKey || e.ctrlKey || e.metaKey) return;
      if (e.repeat) return;

      var t = e.target;
      if (t) {
        var tag = t.tagName || '';
        if (t.isContentEditable || tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
        if (t.closest && t.closest('#side')) return;
      }

      if (e.key === 'ArrowLeft') {
        e.preventDefault();
        setChapter(state.chapter - 1, { scrollTop: true, announce: true });
      } else if (e.key === 'ArrowRight') {
        e.preventDefault();
        setChapter(state.chapter + 1, { scrollTop: true, announce: true });
      }
    });

    // 창 크기 · 폰트 로드 후 높이 갱신
    var resizeTimer = null;
    window.addEventListener('resize', function () {
      if (resizeTimer) window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(function () {
        if (isDesktop()) closeSide();
        updateSideInert();
        updateStickyHeights();
      }, 80);
    });

    try {
      var mq = window.matchMedia('(min-width: 1024px) and (min-height: 541px)');
      if (mq.addEventListener) {
        mq.addEventListener('change', function () {
          if (isDesktop()) closeSide();
          updateSideInert();
          updateStickyHeights();
        });
      }
    } catch (e) {}

    window.addEventListener('orientationchange', function () {
      window.setTimeout(function () {
        if (isDesktop()) closeSide();
        updateSideInert();
        updateStickyHeights();
      }, 120);
    });

    if (document.fonts && document.fonts.ready && document.fonts.ready.then) {
      document.fonts.ready.then(function () { updateStickyHeights(); });
    }
  }

  /* ── PPT 모듈과 공유하는 공개 API ── */
  window.HHB = {
    getState: function () { return state; },
    getBook: function () { return state.book; },
    getChapterData: function (ch) { return state.book ? state.book.chapters[ch - 1] : null; },
    getChapterCount: function () { return state.book ? state.book.book.chapters : 0; },
    bookName: function () { return state.book ? state.book.book.name : '마태복음'; },
    isBookReady: function () { return !!state.book; },
    stripNiqqud: stripNiqqud,
    setLang: setLang,
    setNiqqud: setNiqqud,
    setChapterFromExternal: function (n) {
      if (!state.book) return;
      setChapter(n, { scrollTop: true, announce: false });
    },
    showToast: showToast,
    announce: announce
  };

  /* ── 시작 ── */
  loadSettings();
  loadBookmarks();
  applySettings();
  bind();
  updateSideInert();
  updateStickyHeights();
  loadData();
})();
