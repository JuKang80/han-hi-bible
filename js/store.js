/* 한·히 대조 성경 — 상태·저장소·책갈피·설정 (store.js)
   core.js 다음에, sidebar.js · reader.js · app.js보다 먼저 불러오며 window.HHBStore로 노출합니다.
   동적 텍스트는 textContent와 텍스트 노드로만 기록합니다. */
(function () {
  'use strict';

  var C = window.HHBCore;

  /* ── 1. 상수 · 상태 ── */
  var STORE_SETTINGS = 'hhb.settings.v1';
  var STORE_BOOKMARKS = 'hhb.bookmarks.v1';
  var STORE_POSITION = 'hhb.position.v2';
  var STORE_POSITION_LEGACY = 'hhb.position.v1';
  var FONT_MIN = -4;
  var FONT_MAX = 8;
  var REF_RE = /^\d+:\d+$/;
  var DESKTOP_MQ = '(min-width: 1024px) and (min-height: 541px)';

  var state = {
    index: null,
    book: null,
    books: {},
    verseMap: {},
    chapter: 1,
    loadedStart: 1,
    loadedEnd: 1,
    lang: 'both',
    niqqud: true,
    fontStep: 0,
    filter: false,
    testament: 'NT',
    bookmarks: {}
  };

  /* ── 2. 저장소 (private 모드·WebView에서도 안전하게 try/catch) ── */
  var storage = {
    read: function (key) {
      try { return window.localStorage.getItem(key); } catch (e) { return null; }
    },
    write: function (key, value) {
      try { window.localStorage.setItem(key, String(value)); return true; } catch (e) { return false; }
    },
    readJSON: function (key, fallback) {
      var raw = storage.read(key);
      if (raw === null || raw === '') return fallback;
      try { return JSON.parse(raw); } catch (e) { return fallback; }
    },
    writeJSON: function (key, value) {
      return storage.write(key, JSON.stringify(value));
    }
  };

  function clampFontStep(step) {
    return Math.max(FONT_MIN, Math.min(FONT_MAX, step));
  }

  function loadSettings() {
    var o = storage.readJSON(STORE_SETTINGS, null);
    if (!o || typeof o !== 'object') return;
    if (C.LANGS.indexOf(o.lang) >= 0) state.lang = o.lang;
    if (typeof o.niqqud === 'boolean') state.niqqud = o.niqqud;
    if (typeof o.fontStep === 'number' && isFinite(o.fontStep)) {
      state.fontStep = clampFontStep(Math.round(o.fontStep));
    }
  }
  function saveSettings() {
    storage.writeJSON(STORE_SETTINGS, { lang: state.lang, niqqud: state.niqqud, fontStep: state.fontStep });
  }

  /* ── 2-b. 읽던 위치 저장 (책별: 장·절·PPT 모드·PPT 글자 크기) ── */
  var position = {
    ch: 1,
    v: 1,
    pptOn: false,
    pptCh: 1,
    pptV: 1,
    pptFontStep: 0
  };
  var positionStore = { book: null, books: {} };

  function clampChapter(n) {
    var total = state.book ? state.book.book.chapters : 28;
    n = Math.round(Number(n) || 1);
    return Math.max(1, Math.min(total, n));
  }
  function normalizePos(o) {
    if (!o || typeof o !== 'object' || Array.isArray(o)) return null;
    return {
      ch: Math.max(1, Math.round(Number(o.ch) || 1)),
      v: Math.max(1, Math.round(Number(o.v) || 1)),
      pptOn: o.pptOn === true,
      pptCh: Math.max(1, Math.round(Number(o.pptCh) || 1)),
      pptV: Math.max(1, Math.round(Number(o.pptV) || 1)),
      pptFontStep: (typeof o.pptFontStep === 'number' && isFinite(o.pptFontStep)) ? Math.round(o.pptFontStep) : 0
    };
  }
  function loadPositionStore() {
    var o = storage.readJSON(STORE_POSITION, null);
    if (o && typeof o === 'object' && !Array.isArray(o) && o.books && typeof o.books === 'object') {
      Object.keys(o.books).forEach(function (slug) {
        var p = normalizePos(o.books[slug]);
        if (p) positionStore.books[slug] = p;
      });
      if (typeof o.book === 'string') positionStore.book = o.book;
      return;
    }
    var legacy = normalizePos(storage.readJSON(STORE_POSITION_LEGACY, null));
    if (legacy) positionStore.books.mat = legacy;
    positionStore.book = 'mat';
  }
  function savePositionStore() {
    storage.writeJSON(STORE_POSITION, { book: positionStore.book, books: positionStore.books });
  }
  /* 저장된 책 위치를 현재 position에 반영하고, 저장값이 없으면 맨 처음으로 둔다 */
  function applyStoredPosition(slug) {
    var saved = positionStore.books[slug] ? normalizePos(positionStore.books[slug]) : null;
    if (!saved) {
      position.ch = 1; position.v = 1; position.pptOn = false;
      position.pptCh = 1; position.pptV = 1; position.pptFontStep = 0;
      return null;
    }
    position.ch = clampChapter(saved.ch);
    position.v = saved.v;
    position.pptOn = saved.pptOn;
    position.pptCh = clampChapter(saved.pptCh);
    position.pptV = saved.pptV;
    position.pptFontStep = saved.pptFontStep;
    return saved;
  }
  function persistPosition() {
    if (!state.book) return;
    var slug = currentSlug();
    positionStore.books[slug] = {
      ch: position.ch,
      v: position.v,
      pptOn: !!position.pptOn,
      pptCh: position.pptCh,
      pptV: position.pptV,
      pptFontStep: position.pptFontStep
    };
    positionStore.book = slug;
    savePositionStore();
  }

  function loadBookmarks() {
    var o = storage.readJSON(STORE_BOOKMARKS, null);
    if (!o || typeof o !== 'object' || Array.isArray(o)) return;
    Object.keys(o).forEach(function (slug) {
      if (!Array.isArray(o[slug])) return;
      var clean = [];
      o[slug].forEach(function (ref) {
        if (typeof ref === 'string' && REF_RE.test(ref) && clean.indexOf(ref) < 0) clean.push(ref);
      });
      state.bookmarks[slug] = clean;
    });
  }
  function saveBookmarks() {
    storage.writeJSON(STORE_BOOKMARKS, state.bookmarks);
  }

  /* ── 3. 책갈피 ("장:절" 문자열 목록) ── */
  function refKey(ch, v) { return ch + ':' + v; }
  function parseRef(ref) {
    var parts = ref.split(':');
    return { ch: Number(parts[0]), v: Number(parts[1]) };
  }
  function compareRef(a, b) {
    var pa = parseRef(a), pb = parseRef(b);
    return (pa.ch - pb.ch) || (pa.v - pb.v);
  }
  function currentSlug() {
    return (state.book && state.book.book && state.book.book.slug) ? state.book.book.slug : 'mat';
  }
  function bookName() {
    return (state.book && state.book.book && state.book.book.name) ? state.book.book.name : '마태복음';
  }
  function bookmarkList() {
    var s = currentSlug();
    if (!Array.isArray(state.bookmarks[s])) state.bookmarks[s] = [];
    return state.bookmarks[s];
  }
  function isBookmarked(ch, v) {
    return bookmarkList().indexOf(refKey(ch, v)) >= 0;
  }
  function toggleBookmark(ch, v) {
    var list = bookmarkList();
    var key = refKey(ch, v);
    var i = list.indexOf(key);
    var on;
    if (i >= 0) { list.splice(i, 1); on = false; } else { list.push(key); list.sort(compareRef); on = true; }
    saveBookmarks();
    return on;
  }
  function countChapterBookmarks(ch) {
    return bookmarkList().filter(function (ref) { return parseRef(ref).ch === ch; }).length;
  }
  function bookmarkedChapters() {
    var map = {};
    bookmarkList().forEach(function (ref) { map[parseRef(ref).ch] = true; });
    return map;
  }

  /* ── 4. DOM 참조 ── */
  var $ = C.byId;
  var els = {
    side: $('side'), sideBackdrop: $('sideBackdrop'), sideToggle: $('sideToggle'), sideClose: $('sideClose'),
    sideBookName: $('sideBookName'), sideSubRange: $('sideSubRange'), sideSubHe: $('sideSubHe'),
    bookPickToggle: $('bookPickToggle'), bookPickPanel: $('bookPickPanel'), bookPickCurrent: $('bookPickCurrent'),
    testamentTabs: $('testamentTabs'), bookSwitch: $('bookSwitch'),
    chapterGrid: $('chapterGrid'), bookmarkList: $('bookmarkList'), bmListEmpty: $('bmListEmpty'), bmCount: $('bmCount'),
    infoOpenSide: $('infoOpenSide'),
    topbar: $('topbar'), bookBtn: $('bookBtn'), bookNameTop: $('bookNameTop'), bookChLabel: $('bookChLabel'), verseCount: $('verseCount'),
    pptOpen: $('pptOpen'),
    colHeBadge: $('colHeBadge'), colHeLabel: $('colHeLabel'), pptTrBadge: $('pptTrBadge'), pptTrLabel: $('pptTrLabel'),
    infoWlcSec: $('infoWlcSec'), infoDelitzschSec: $('infoDelitzschSec'), infoHeName: $('infoHeName'),
    niqToggle: $('niqToggle'), fontDown: $('fontDown'), fontUp: $('fontUp'), fontLevel: $('fontLevel'), bmFilter: $('bmFilter'), bmFilterLabel: $('bmFilterLabel'),
    loadingBox: $('loadingBox'), loadingMsg: $('loadingMsg'), errorBox: $('errorBox'), errorMsg: $('errorMsg'), retryBtn: $('retryBtn'),
    reader: $('reader'), chapterTitle: $('chapterTitle'), chapterMeta: $('chapterMeta'),
    prevChapter: $('prevChapter'), nextChapter: $('nextChapter'),
    prevChapLabel: $('prevChapLabel'), nextChapLabel: $('nextChapLabel'),
    scrollSentinel: $('scrollSentinel'), bookEndNote: $('bookEndNote'),
    colheads: $('colheads'), verseList: $('verseList'), filterEmpty: $('filterEmpty'), filterEmptyText: $('filterEmptyText'), filterClear: $('filterClear'),
    infoOpen: $('infoOpen'), infoModal: $('infoModal'), infoClose: $('infoClose'),
    infoCountSlot: $('infoCountSlot'), infoCountKo: $('infoCountKo'), infoCountHe: $('infoCountHe'),
    toast: $('toast'), srStatus: $('srStatus')
  };

  /* ── 5. 알림 · 설정 반영 ── */
  var showToast = C.createToast(els.toast, 1600);

  function announce(msg) {
    els.srStatus.textContent = '';
    window.setTimeout(function () { els.srStatus.textContent = msg; }, 30);
  }

  function setPressed(node, on) {
    node.setAttribute('aria-pressed', on ? 'true' : 'false');
  }

  function applySettings() {
    var root = document.documentElement;
    root.setAttribute('data-lang', state.lang);
    root.style.setProperty('--fstep', String(state.fontStep));

    var langBtns = document.querySelectorAll('.lang-btn');
    for (var i = 0; i < langBtns.length; i++) {
      setPressed(langBtns[i], langBtns[i].getAttribute('data-lang') === state.lang);
    }
    els.niqToggle.textContent = '니쿠드 ' + (state.niqqud ? 'ON' : 'OFF');
    setPressed(els.niqToggle, state.niqqud);
    els.fontDown.disabled = state.fontStep <= FONT_MIN;
    els.fontUp.disabled = state.fontStep >= FONT_MAX;
    if (els.fontLevel) {
      els.fontLevel.textContent = (100 + state.fontStep * 10) + '%';
    }
    setPressed(els.bmFilter, state.filter);
    els.verseList.classList.toggle('filter-only', state.filter);
    els.bookBtn.setAttribute('aria-label', '장 선택 (현재 ' + bookName() + ' ' + state.chapter + '장)');
  }

  /* 상단 높이 측정 (sticky 보정) */
  function updateStickyHeights() {
    var root = document.documentElement;
    root.style.setProperty('--hdr-h', (els.topbar ? els.topbar.offsetHeight : 0) + 'px');
    var sub = C.isDisplayed(els.colheads) ? els.colheads.offsetHeight : 0;
    root.style.setProperty('--sub-h', sub + 'px');
  }

  window.HHBStore = {
    state: state,
    position: position,
    positionStore: positionStore,
    els: els,
    DESKTOP_MQ: DESKTOP_MQ,
    clampFontStep: clampFontStep,
    clampChapter: clampChapter,
    loadSettings: loadSettings,
    saveSettings: saveSettings,
    loadBookmarks: loadBookmarks,
    loadPositionStore: loadPositionStore,
    applyStoredPosition: applyStoredPosition,
    persistPosition: persistPosition,
    refKey: refKey,
    parseRef: parseRef,
    compareRef: compareRef,
    currentSlug: currentSlug,
    bookName: bookName,
    bookmarkList: bookmarkList,
    isBookmarked: isBookmarked,
    toggleBookmark: toggleBookmark,
    countChapterBookmarks: countChapterBookmarks,
    bookmarkedChapters: bookmarkedChapters,
    showToast: showToast,
    announce: announce,
    setPressed: setPressed,
    applySettings: applySettings,
    updateStickyHeights: updateStickyHeights
  };
})();
