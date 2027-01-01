/* 한·히 대조 성경 — 웹뷰 리더 (app.js)
   core.js(window.HHBCore) 다음에, ppt.js보다 먼저 불러옵니다.
   구조: 1) 상수·상태  2) 저장소  3) 책갈피  4) DOM 참조  5) 알림·설정 반영
        6) 렌더링 7) 장 이동·설정 변경  8) 사이드 패널·정보 모달
        9) 데이터 로드  10) 이벤트 연결  11) 공개 API·시작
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
  var posTimer = null;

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

  /* ── 6. 렌더링 (연속 스크롤 지원) ── */
  function formatChapterMeta(ch) {
    var meta = ch.verse_count + '절';
    if (ch.omitted_ko_verses && ch.omitted_ko_verses.length) {
      meta += ' · 개역한글 ' + ch.ko_count + '절 / 히브리어 ' + ch.he_count + '절 (개역한글 미수록 ' + ch.omitted_ko_verses.join(', ') + '절)';
    }
    if (ch.omitted_he_verses && ch.omitted_he_verses.length) {
      meta += ' · 개역한글 ' + ch.ko_count + '절 / 히브리어 ' + ch.he_count + '절 (히브리어 WLC 미수록 ' + ch.omitted_he_verses.join(', ') + '절)';
    }
    var refDiff = 0;
    if (ch.verses) {
      for (var i = 0; i < ch.verses.length; i++) {
        if (ch.verses[i].he_ref) refDiff++;
      }
    }
    if (refDiff) meta += ' · 히브리어 WLC 절 번호 차이 ' + refDiff + '절';
    return meta;
  }

  function buildVerseEl(chNum, vr) {
    var marked = isBookmarked(chNum, vr.v);
    var lines = C.verseLines(vr, { koClass: 'ko', heClass: 'he', niqqud: state.niqqud });
    var art = C.el('article', {
      className: 'verse' + (vr.ko_omitted ? ' is-omitted' : '') + (vr.he_omitted ? ' is-he-omitted' : '') + (marked ? ' is-bookmarked' : ''),
      id: 'v-' + chNum + '-' + vr.v,
      'data-ch': String(chNum),
      'data-v': String(vr.v),
      'data-he-ref': vr.he_ref || null,
      'aria-label': bookName() + ' ' + chNum + '장 ' + vr.v + '절',
      title: vr.he_note ? vr.he_note : null
    });
    art.appendChild(C.el('span', { className: 'vnum', 'aria-hidden': 'true', text: String(vr.v) }));
    art.appendChild(lines.ko);
    art.appendChild(lines.he);
    if (vr.he_ref) {
      art.appendChild(C.el('p', {
        className: 'he-ref-note',
        lang: 'ko',
        text: '절 번호 차이: 개역한글 ' + chNum + ':' + vr.v + ' = 히브리어 WLC ' + vr.he_ref
      }));
    }
    art.appendChild(C.el('button', {
      type: 'button',
      className: 'bm',
      'data-bm': refKey(chNum, vr.v),
      'aria-label': chNum + '장 ' + vr.v + '절 책갈피',
      'aria-pressed': marked ? 'true' : 'false',
      text: marked ? '★' : '☆'
    }));
    return art;
  }

  function buildChapterBlock(chNum, includeDivider) {
    var book = state.book;
    var ch = book.chapters[chNum - 1];
    if (!ch) return null;
    var sec = C.el('section', {
      className: 'chapter-block',
      id: 'ch-' + chNum,
      'data-chapter': String(chNum),
      'aria-label': book.book.name + ' ' + chNum + '장'
    });
    if (includeDivider) {
      sec.appendChild(C.el('header', { className: 'chapter-divider' }, [
        C.el('h2', { className: 'chapter-divider-title', text: book.book.name + ' ' + chNum + '장' }),
        C.el('span', { className: 'chapter-divider-meta', text: formatChapterMeta(ch) })
      ]));
    }
    for (var i = 0; i < ch.verses.length; i++) sec.appendChild(buildVerseEl(chNum, ch.verses[i]));
    return sec;
  }

  function syncActiveChapterUI(chNum) {
    if (!state.book) return;
    var book = state.book;
    var total = book.book.chapters;
    var ch = book.chapters[chNum - 1];
    if (!ch) return;
    state.chapter = chNum;
    els.bookChLabel.textContent = chNum + '장';
    els.verseCount.textContent = ch.verse_count + '절';
    els.bookBtn.setAttribute('aria-label', '장 선택 (현재 ' + book.book.name + ' ' + chNum + '장)');
    var hasPrev = chNum > 1;
    var hasNext = chNum < total;
    els.prevChapter.disabled = !hasPrev;
    els.nextChapter.disabled = !hasNext;
    els.prevChapLabel.textContent = hasPrev ? (chNum - 1) + '장' : '이전';
    els.nextChapLabel.textContent = hasNext ? (chNum + 1) + '장' : '다음';
    syncChapterGrid();
  }

  function bookEndText() {
    if (!state.book) return '';
    var meta = state.book.book;
    var total = meta.chapters;
    var totalAll = meta.total_chapters || total;
    var partial = meta.is_partial === true || totalAll > total;
    return partial
      ? meta.name + ' 수록분 마지막 장(' + total + '장 / 전 ' + totalAll + '장)입니다.'
      : meta.name + ' 마지막 장(' + total + '장)입니다.';
  }

  function updateEndNote() {
    if (!state.book || !els.bookEndNote) return;
    els.bookEndNote.textContent = bookEndText();
    els.bookEndNote.hidden = state.filter || state.loadedEnd < state.book.book.chapters;
  }

  function appendNextChapter() {
    if (!state.book || state.filter) return false;
    var total = state.book.book.chapters;
    if (state.loadedEnd >= total) {
      updateEndNote();
      return false;
    }
    var nextCh = state.loadedEnd + 1;
    var block = buildChapterBlock(nextCh, true);
    if (!block) return false;
    els.verseList.appendChild(block);
    state.loadedEnd = nextCh;
    updateEndNote();
    return true;
  }

  function maybeLoadMore() {
    if (!state.book || state.filter || !els.scrollSentinel) return;
    var rect = els.scrollSentinel.getBoundingClientRect();
    if (rect.top <= window.innerHeight + 650) {
      appendNextChapter();
    }
  }

  function updateVisibleChapterOnScroll() {
    if (!state.book) return;
    var blocks = els.verseList.children;
    if (!blocks.length) return;
    var hdr = els.topbar ? els.topbar.offsetHeight : 0;
    var threshold = hdr + 72;
    var active = state.loadedStart;
    for (var i = 0; i < blocks.length; i++) {
      var r = blocks[i].getBoundingClientRect();
      if (r.top <= threshold) {
        active = Number(blocks[i].getAttribute('data-chapter')) || active;
      } else {
        break;
      }
    }
    if (active !== state.chapter) syncActiveChapterUI(active);
  }

  function buildChapterGrid() {
    var book = state.book.book;
    var frag = document.createDocumentFragment();
    for (var i = 1; i <= book.chapters; i++) {
      frag.appendChild(C.el('button', {
        type: 'button',
        className: 'chapter-btn',
        'data-chapter': String(i),
        'aria-label': book.name + ' ' + i + '장',
        text: String(i)
      }));
    }
    els.chapterGrid.textContent = '';
    els.chapterGrid.appendChild(frag);
  }

  function syncChapterGrid() {
    var bmChapters = bookmarkedChapters();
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

  function updateFilterEmpty() {
    if (!state.filter) { els.filterEmpty.hidden = true; return; }
    var visibleCount = els.verseList.querySelectorAll('.verse.is-bookmarked').length;
    if (visibleCount === 0) {
      els.filterEmptyText.textContent = '불러온 장에는 책갈피한 절이 없습니다.';
    } else {
      els.filterEmptyText.textContent = '★ 책갈피한 절만 보는 중 — ' + visibleCount + '절';
    }
    els.filterEmpty.hidden = false;
  }

  function updateBookmarkList() {
    var refs = bookmarkList().slice().sort(compareRef);
    els.bmCount.textContent = String(refs.length);
    els.bmFilterLabel.textContent = '책갈피만' + (refs.length ? ' ' + refs.length : '');
    els.bmListEmpty.hidden = refs.length > 0;
    els.bookmarkList.textContent = '';

    var frag = document.createDocumentFragment();
    for (var i = 0; i < refs.length; i++) {
      var ref = refs[i];
      var p = parseRef(ref);
      var vr = state.verseMap[refKey(p.ch, p.v)];
      var preview = vr ? (vr.ko_omitted ? '개역한글(1961) 미수록 절' : vr.ko) : '';
      var refText = p.ch + '장 ' + p.v + '절';

      frag.appendChild(C.el('li', { className: 'bm-item' }, [
        C.el('button', {
          type: 'button',
          className: 'bm-jump',
          'data-bm-jump': ref,
          'aria-label': bookName() + ' ' + refText + '로 이동'
        }, [
          C.el('span', { className: 'bm-jump-ref', text: refText }),
          C.el('span', { className: 'bm-jump-text', text: preview })
        ]),
        C.el('button', {
          type: 'button',
          className: 'bm-del',
          'data-bm-del': ref,
          'aria-label': refText + ' 책갈피 삭제',
          text: '✕'
        })
      ]));
    }
    els.bookmarkList.appendChild(frag);
  }

  function renderChapter(opts) {
    opts = opts || {};
    if (!state.book) return;
    var book = state.book;
    var startCh = state.chapter;
    var ch = book.chapters[startCh - 1];
    if (!ch) return;

    var endCh = opts.preserveRange ? Math.max(startCh, Math.min(book.book.chapters, state.loadedEnd)) : startCh;
    state.loadedStart = startCh;
    state.loadedEnd = endCh;

    els.chapterTitle.textContent = book.book.name + ' ' + startCh + '장';
    els.chapterMeta.textContent = formatChapterMeta(ch);

    var frag = document.createDocumentFragment();
    for (var c = startCh; c <= endCh; c++) {
      var block = buildChapterBlock(c, c > startCh);
      if (block) frag.appendChild(block);
    }
    els.verseList.textContent = '';
    els.verseList.appendChild(frag);
    els.verseList.classList.toggle('filter-only', state.filter);

    syncActiveChapterUI(startCh);
    updateBookmarkList();
    updateFilterEmpty();
    applySettings();
    updateStickyHeights();
    updateEndNote();

    if (opts.announce) {
      showToast(book.book.name + ' ' + startCh + '장');
      announce(book.book.name + ' ' + startCh + '장');
    }
  }

  /* ── 7. 장 이동 · 설정 변경 ── */
  function scrollToTop() {
    var rootEl = document.documentElement;
    var prev = rootEl.style.scrollBehavior;
    rootEl.style.scrollBehavior = 'auto';
    window.scrollTo(0, 0);
    rootEl.style.scrollBehavior = prev;
  }

  /* 화면 맨 위(고정 상단 바·열 머리글 아래)에 온전히 들어온 첫 절 */
  function topVisibleVerse() {
    try {
      var rows = els.verseList.querySelectorAll('.verse');
      if (!rows.length) return { ch: state.chapter, v: 1 };
      var hdrBottom = els.topbar ? Math.max(0, els.topbar.getBoundingClientRect().bottom) : 0;
      var cols = els.colheads;
      var colH = (cols && C.isDisplayed(cols) && window.getComputedStyle(cols).position === 'sticky') ? cols.offsetHeight : 0;
      var line = hdrBottom + colH + 8;
      for (var i = 0; i < rows.length; i++) {
        if (rows[i].getBoundingClientRect().top >= line) {
          return {
            ch: Number(rows[i].getAttribute('data-ch')) || state.chapter,
            v: Number(rows[i].getAttribute('data-v')) || 1
          };
        }
      }
      var last = rows[rows.length - 1];
      return {
        ch: Number(last.getAttribute('data-ch')) || state.chapter,
        v: Number(last.getAttribute('data-v')) || 1
      };
    } catch (e) {
      return { ch: state.chapter, v: 1 };
    }
  }

  /* 부드러운 스크롤 없이 지정한 절을 고정 헤더 바로 아래로 이동 */
  function scrollToVerseInstant(ch, v) {
    var target = document.getElementById('v-' + ch + '-' + v);
    if (!target) {
      var rows = els.verseList.querySelectorAll('.verse[data-ch="' + ch + '"]');
      for (var i = 0; i < rows.length; i++) {
        if ((Number(rows[i].getAttribute('data-v')) || 0) <= v) target = rows[i];
      }
    }
    if (!target) return false;
    var rootEl = document.documentElement;
    var prev = rootEl.style.scrollBehavior;
    rootEl.style.scrollBehavior = 'auto';
    try {
      target.scrollIntoView({ block: 'start' });
    } catch (e) {
      try { target.scrollIntoView(); } catch (e2) {}
    }
    rootEl.style.scrollBehavior = prev;
    return true;
  }

  function updateReaderAnchor() {
    if (!state.book) return false;
    var a = topVisibleVerse();
    if (a.ch === position.ch && a.v === position.v) return false;
    position.ch = a.ch;
    position.v = a.v;
    return true;
  }

  /* 스크롤 중에는 250ms 정도 묶어서 저장 */
  function queuePositionSave() {
    if (posTimer) return;
    posTimer = window.setTimeout(function () {
      posTimer = null;
      if (!state.book || position.pptOn) return;
      if (updateReaderAnchor()) persistPosition();
    }, 260);
  }

  /* 탭 숨김·종료 직전에 바로 저장 */
  function flushPosition() {
    if (!state.book) return;
    if (!position.pptOn) updateReaderAnchor();
    persistPosition();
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
    if (!position.pptOn) {
      position.ch = n;
      position.v = 1;
      persistPosition();
    }
    if (opts.focusHeading) {
      try { els.chapterTitle.focus({ preventScroll: true }); } catch (e) { els.chapterTitle.focus(); }
    }
  }

  function goToChapter(delta) {
    setChapter(state.chapter + delta, { scrollTop: true, announce: true });
  }

  function jumpToVerse(ch, v) {
    if (!state.book) return;
    var total = state.book.book.chapters;
    if (ch < 1 || ch > total) return;
    if (ch < state.loadedStart || ch > state.loadedEnd) {
      state.chapter = ch;
      renderChapter({ announce: false });
    }
    closeSide();
    window.requestAnimationFrame(function () {
      var el = document.getElementById('v-' + ch + '-' + v);
      if (el) {
        try { el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
        catch (e) { el.scrollIntoView(); }
        el.classList.remove('flash');
        void el.offsetWidth;
        el.classList.add('flash');
        window.setTimeout(function () { el.classList.remove('flash'); }, 1400);
      }
      if (!position.pptOn) {
        position.ch = ch;
        position.v = v;
        persistPosition();
      }
      showToast(bookName() + ' ' + ch + '장 ' + v + '절');
      announce(bookName() + ' ' + ch + '장 ' + v + '절로 이동');
    });
  }

  function setLang(lang) {
    if (C.LANGS.indexOf(lang) < 0) return;
    state.lang = lang;
    saveSettings();
    applySettings();
    updateStickyHeights();
    showToast(C.langLabel(lang));
  }

  function setNiqqud(on) {
    state.niqqud = !!on;
    saveSettings();
    if (state.book) {
      var prevY = window.scrollY;
      state.chapter = state.loadedStart;
      renderChapter({ announce: false, preserveRange: true });
      window.scrollTo(0, prevY);
      updateVisibleChapterOnScroll();
    } else {
      applySettings();
    }
  }

  function changeFont(delta) {
    var next = clampFontStep(state.fontStep + delta);
    if (next === state.fontStep) {
      showToast(delta > 0 ? '최대 글자 크기입니다' : '최소 글자 크기입니다');
      return;
    }
    state.fontStep = next;
    saveSettings();
    applySettings();
    showToast('글자 크기 ' + (next > 0 ? '+' + next : String(next)));
  }

  function toggleFilter() {
    if (!state.book) return;
    state.filter = !state.filter;
    applySettings();
    updateFilterEmpty();
    if (state.filter && countChapterBookmarks(state.chapter) === 0) showToast('이 장에는 책갈피한 절이 없습니다');
    else showToast(state.filter ? '책갈피한 절만 보기' : '전체 절 보기');
  }

  function clearFilter() {
    state.filter = false;
    applySettings();
    updateFilterEmpty();
    showToast('전체 절 보기');
  }

  function toggleVerseBookmark(ref, btn) {
    var p = parseRef(ref);
    var on = toggleBookmark(p.ch, p.v);
    var row = document.getElementById('v-' + p.ch + '-' + p.v);
    if (row) row.classList.toggle('is-bookmarked', on);
    btn.textContent = on ? '★' : '☆';
    setPressed(btn, on);
    updateBookmarkList();
    updateFilterEmpty();
    syncChapterGrid();
    showToast(on ? p.ch + '장 ' + p.v + '절 책갈피 저장' : p.ch + '장 ' + p.v + '절 책갈피 해제');
  }

  function deleteBookmarkFromList(ref) {
    var p = parseRef(ref);
    if (!isBookmarked(p.ch, p.v)) return;
    toggleBookmark(p.ch, p.v);
    var row = document.getElementById('v-' + p.ch + '-' + p.v);
    if (row) {
      row.classList.remove('is-bookmarked');
      var btn = row.querySelector('button[data-bm]');
      if (btn) { btn.textContent = '☆'; setPressed(btn, false); }
    }
    updateBookmarkList();
    updateFilterEmpty();
    syncChapterGrid();
    showToast(p.ch + '장 ' + p.v + '절 책갈피 삭제');
  }

  /* ── 8. 사이드 패널 (모바일 드로어 / PC 상시) · 정보 모달 ── */
  var sideOpen = false;

  function isDesktop() {
    try { return window.matchMedia(DESKTOP_MQ).matches; } catch (e) { return false; }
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
  function closeSideAndRestoreFocus() {
    closeSide();
    try { els.sideToggle.focus(); } catch (e) {}
  }
  function refreshLayout() {
    if (isDesktop()) closeSide();
    updateSideInert();
    updateStickyHeights();
  }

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

  /* ── 9. 데이터 로드 ── */
  function validateBook(book) {
    if (!book || typeof book !== 'object') throw new Error('본문 JSON 형식이 올바르지 않습니다');
    if (!book.book || typeof book.book.name !== 'string' || !book.book.chapters) throw new Error('책 정보가 없습니다');
    if (!Array.isArray(book.chapters) || book.chapters.length !== book.book.chapters) throw new Error('장 수가 일치하지 않습니다');
    if (book.book.total_chapters != null && book.book.chapters > book.book.total_chapters) throw new Error('수록 장 수가 전체 장 수를 넘습니다');
    for (var i = 0; i < book.chapters.length; i++) {
      var ch = book.chapters[i];
      if (!ch || ch.chapter !== i + 1 || !Array.isArray(ch.verses) || !ch.verses.length) throw new Error((i + 1) + '장 데이터가 올바르지 않습니다');
      for (var j = 0; j < ch.verses.length; j++) {
        var v = ch.verses[j];
        if (!v || typeof v.v !== 'number' || (v.he !== null && (typeof v.he !== 'string' || !v.he))) throw new Error((i + 1) + ':' + (j + 1) + ' 히브리어 본문이 없습니다');
        if (v.he === null && v.he_omitted !== true) throw new Error((i + 1) + ':' + (j + 1) + ' 히브리어 빠진 절 표시가 없습니다');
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

  function fetchJSON(url, label) {
    return fetch(url, { cache: 'no-store' }).then(function (r) {
      if (!r.ok) throw new Error(label + ' HTTP ' + r.status);
      return r.json();
    });
  }

  function indexVerseMap(book) {
    var map = {};
    for (var i = 0; i < book.chapters.length; i++) {
      var ch = book.chapters[i];
      for (var j = 0; j < ch.verses.length; j++) {
        map[refKey(ch.chapter, ch.verses[j].v)] = ch.verses[j];
      }
    }
    return map;
  }

  /* 새로고침 복원: 저장된 장을 열고, 독서 모드면 해당 절로, PPT 모드였으면 PPT로 복원 */
  function applyRestoredPosition(saved) {
    position.pptOn = !!saved.pptOn;
    position.ch = saved.ch;
    position.v = saved.v;
    if (saved.pptOn) {
      position.pptCh = saved.pptCh;
      position.pptV = saved.pptV;
      position.pptFontStep = saved.pptFontStep;
      window.requestAnimationFrame(function () {
        if (window.HHBPpt && typeof window.HHBPpt.openAt === 'function') window.HHBPpt.openAt(saved.pptCh, saved.pptV, saved.pptFontStep);
        else if (window.HHBPpt && typeof window.HHBPpt.open === 'function') window.HHBPpt.open();
      });
      return;
    }
    window.requestAnimationFrame(function () {
      scrollToVerseInstant(saved.ch, saved.v);
      window.requestAnimationFrame(function () {
        if (position.pptOn) return;
        updateReaderAnchor();
        persistPosition();
      });
    });
  }

  /* PPT 모드에서 돌아올 때: 그 장을 열고 그 절 위치로 이동 */
  function applyExternalPosition(ch, v) {
    if (!state.book) return;
    var total = state.book.book.chapters;
    ch = Math.max(1, Math.min(total, Number(ch) || 1));
    v = Math.max(1, Math.round(Number(v) || 1));
    if (ch !== state.chapter) {
      state.chapter = ch;
      renderChapter({ announce: false });
    }
    scrollToVerseInstant(ch, v);
    position.pptOn = false;
    position.ch = ch;
    position.v = v;
    persistPosition();
  }

  function findEntryBySlug(slug) {
    if (!state.index || !Array.isArray(state.index.books)) return null;
    for (var i = 0; i < state.index.books.length; i++) {
      if (state.index.books[i].slug === slug) return state.index.books[i];
    }
    return null;
  }

  function fetchBook(entry) {
    if (!entry || typeof entry.path !== 'string') return Promise.reject(new Error('index.json 책 경로가 없습니다'));
    var slug = entry.slug || entry.code || entry.path;
    if (state.books[slug]) return Promise.resolve(state.books[slug]);
    return fetchJSON('./' + entry.path, entry.path).then(function (book) {
      validateBook(book);
      state.books[slug] = book;
      return book;
    });
  }

  /* 책 이름·수록 장 범위·수록 절 수·히브리어 판본 표시(구약 WLC 원문 ↔ 신약 Delitzsch 번역본)를 화면 곳곳에 반영 */
  function applyBookChrome() {
    if (!state.book) return;
    var meta = state.book.book;
    var total = meta.chapters;
    var totalAll = meta.total_chapters || total;
    var partial = meta.is_partial === true || totalAll > total;
    var name = meta.name;
    var isOt = meta.testament === 'OT';
    var heName = isOt ? 'WLC' : 'Delitzsch';
    var heBadge = isOt ? '원문' : '번역본';
    var heDetail = isOt ? 'WLC (레닌그라드 사본)' : 'Delitzsch 1877/1892';
    var heBadgeTitle = isOt
      ? '히브리어 본문은 레닌그라드 사본 기반 Westminster Leningrad Codex(WLC) 원문입니다. 번역본이 아닙니다.'
      : '히브리어 본문은 헬라어 원전을 히브리어로 옮긴 Franz Delitzsch 번역본(1877/1892, Public Domain)입니다. 원어 원전이 아닙니다.';
    document.title = name + ' 한·히 대조 성경 — 개역한글(1961) × ' + (isOt ? 'WLC(원문)' : 'Delitzsch(번역본)');
    if (els.bookNameTop) els.bookNameTop.textContent = name;
    if (els.sideBookName) els.sideBookName.textContent = name;
    if (els.sideSubRange) els.sideSubRange.textContent = (total === 1 ? '1장' : '1~' + total + '장') + (partial ? ' (전 ' + totalAll + '장 중)' : '');
    if (els.sideSubHe) els.sideSubHe.textContent = heName;
    if (els.bookPickCurrent) els.bookPickCurrent.textContent = name;
    if (els.colHeBadge) { els.colHeBadge.textContent = heBadge; els.colHeBadge.title = heBadgeTitle; }
    if (els.colHeLabel) els.colHeLabel.textContent = heDetail;
    if (els.pptTrBadge) { els.pptTrBadge.textContent = heBadge; els.pptTrBadge.title = heBadgeTitle; }
    if (els.pptTrLabel) els.pptTrLabel.textContent = heDetail;
    if (els.infoWlcSec) els.infoWlcSec.hidden = !isOt;
    if (els.infoDelitzschSec) els.infoDelitzschSec.hidden = isOt;
    if (els.infoHeName) els.infoHeName.textContent = heName;
    if (els.chapterGrid) els.chapterGrid.setAttribute('aria-label', name + ' 장 선택 (' + (partial ? '1~' + total + '장 / 전 ' + totalAll + '장' : '1~' + total + '장') + ')');
    if (els.verseList) els.verseList.setAttribute('aria-label', name + ' 본문');
    if (els.loadingMsg) els.loadingMsg.textContent = name + ' 본문을 불러오는 중…';
    if (els.bookEndNote) els.bookEndNote.textContent = bookEndText();
    var c = state.book.counts || {};
    if (els.infoCountSlot && c.verse_slots != null) els.infoCountSlot.textContent = Number(c.verse_slots).toLocaleString('ko-KR');
    if (els.infoCountKo && c.ko_verses != null) els.infoCountKo.textContent = Number(c.ko_verses).toLocaleString('ko-KR');
    if (els.infoCountHe && c.he_verses != null) els.infoCountHe.textContent = Number(c.he_verses).toLocaleString('ko-KR');
  }

  function entryTestament(entry) {
    return (entry && entry.testament === 'OT') ? 'OT' : 'NT';
  }

  /* 현재 책이 속한 권역(구약/신약) */
  function bookTestament(book) {
    var meta = book && book.book;
    if (meta && (meta.testament === 'OT' || meta.testament === 'NT')) return meta.testament;
    if (state.index && Array.isArray(state.index.books)) {
      var slug = meta && meta.slug;
      for (var i = 0; i < state.index.books.length; i++) {
        if (state.index.books[i].slug === slug) return entryTestament(state.index.books[i]);
      }
    }
    return 'NT';
  }

  function buildBookSwitch() {
    if (!els.bookSwitch || !state.index) return;
    var frag = document.createDocumentFragment();
    state.index.books.forEach(function (entry) {
      var totalAll = entry.total_chapters || entry.chapters;
      var partial = entry.is_partial === true || totalAll > entry.chapters;
      var rangeText = partial ? entry.chapters + '/' + totalAll + '장' : entry.chapters + '장';
      frag.appendChild(C.el('button', {
        type: 'button',
        className: 'book-switch-btn',
        'data-book-slug': entry.slug,
        'data-testament': entryTestament(entry),
        'aria-pressed': 'false',
        'aria-label': entry.name + ' (' + (partial ? entry.chapters + '장 수록 / 전 ' + totalAll + '장' : entry.chapters + '장 수록') + ')'
      }, [
        C.el('span', { text: entry.name }),
        C.el('span', { className: 'book-switch-meta', text: rangeText })
      ]));
    });
    els.bookSwitch.textContent = '';
    els.bookSwitch.appendChild(frag);
    updateTestamentCounts();
    syncTestamentTabs();
  }

  function updateTestamentCounts() {
    if (!els.testamentTabs || !state.index) return;
    var counts = { OT: 0, NT: 0 };
    state.index.books.forEach(function (entry) { counts[entryTestament(entry)]++; });
    var tabs = els.testamentTabs.querySelectorAll('.testament-tab');
    for (var i = 0; i < tabs.length; i++) {
      var key = tabs[i].getAttribute('data-testament') === 'OT' ? 'OT' : 'NT';
      var countNode = tabs[i].querySelector('.testament-count');
      if (countNode) countNode.textContent = String(counts[key] || 0);
    }
  }

  /* 구약/신약 탭 상태와 권역별 책 목록 표시를 맞춘다 */
  function syncTestamentTabs() {
    if (els.testamentTabs) {
      var tabs = els.testamentTabs.querySelectorAll('.testament-tab');
      for (var i = 0; i < tabs.length; i++) {
        setPressed(tabs[i], tabs[i].getAttribute('data-testament') === state.testament);
      }
    }
    if (els.bookSwitch) {
      var btns = els.bookSwitch.querySelectorAll('button[data-book-slug]');
      for (var j = 0; j < btns.length; j++) {
        btns[j].hidden = btns[j].getAttribute('data-testament') !== state.testament;
      }
      els.bookSwitch.setAttribute('aria-label', (state.testament === 'OT' ? '구약' : '신약') + ' 책 선택');
    }
  }

  function setTestament(testament) {
    if (testament !== 'OT' && testament !== 'NT') return;
    if (state.testament === testament) return;
    state.testament = testament;
    syncTestamentTabs();
  }

  function syncBookSwitch() {
    if (!els.bookSwitch) return;
    var btns = els.bookSwitch.querySelectorAll('button[data-book-slug]');
    var slug = currentSlug();
    for (var i = 0; i < btns.length; i++) {
      setPressed(btns[i], btns[i].getAttribute('data-book-slug') === slug);
    }
  }

  function setBookPickOpen(open) {
    if (!els.bookPickPanel || !els.bookPickToggle) return;
    els.bookPickPanel.hidden = !open;
    els.bookPickToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
  }

  /* 가로 스크롤 보조 바(.bar-tools)의 잘린 쪽을 페이드로 표시 */
  function updateBarOverflow() {
    var bar = document.querySelector('.bar-tools');
    if (!bar) return;
    var max = bar.scrollWidth - bar.clientWidth;
    var overflowing = max > 1;
    var left = overflowing && bar.scrollLeft > 1;
    var right = overflowing && bar.scrollLeft < max - 1;
    bar.classList.toggle('fade-left', left);
    bar.classList.toggle('fade-right', right);
  }

  /* 불러온 책을 화면에 적용한다. initial=true이면 새로고침 복원(PPT 포함)까지 한다. */
  function activateBook(book, opts) {
    opts = opts || {};
    state.book = book;
    state.verseMap = indexVerseMap(book);
    state.testament = bookTestament(book);
    applyBookChrome();
    buildChapterGrid();
    syncBookSwitch();
    syncTestamentTabs();
    var saved = applyStoredPosition(book.book.slug);
    state.chapter = saved ? Math.max(1, Math.min(book.book.chapters, saved.ch)) : 1;
    applySettings();
    els.loadingBox.hidden = true;
    els.reader.hidden = false;
    renderChapter({ announce: false });
    updateStickyHeights();
    updateSideInert();
    if (opts.initial && saved) {
      applyRestoredPosition(saved);
    } else if (saved && !opts.initial) {
      /* 다른 책으로 옮길 때는 저장된 장·절로만 이동한다(PPT 모드는 자동으로 열지 않음) */
      position.pptOn = false;
      window.requestAnimationFrame(function () {
        scrollToVerseInstant(saved.ch, saved.v);
        updateReaderAnchor();
        persistPosition();
      });
    } else {
      scrollToTop();
    }
  }

  var bookSwitching = false;
  function switchBook(slug) {
    if (bookSwitching || !state.index) return;
    if (currentSlug() === slug && state.book) { closeSide(); return; }
    var entry = findEntryBySlug(slug);
    if (!entry) return;
    if (!position.pptOn) { updateReaderAnchor(); persistPosition(); }
    bookSwitching = true;
    fetchBook(entry).then(function (book) {
      bookSwitching = false;
      activateBook(book, { initial: false });
      persistPosition();
      closeSide();
      showToast(book.book.name);
      announce(book.book.name + '으로 이동');
    }).catch(function () {
      bookSwitching = false;
      showToast('책을 불러오지 못했습니다');
    });
  }

  function loadData() {
    els.loadingBox.hidden = false;
    els.errorBox.hidden = true;
    els.reader.hidden = true;

    fetchJSON('./data/index.json', 'index.json')
      .then(function (index) {
        if (!index || !Array.isArray(index.books) || !index.books.length) throw new Error('index.json에 책 목록이 없습니다');
        state.index = index;
        buildBookSwitch();
        var entry = findEntryBySlug(positionStore.book) || index.books[0];
        return fetchBook(entry);
      })
      .then(function (book) {
        activateBook(book, { initial: true });
      })
      .catch(function (err) {
        showError(err);
      });
  }

  /* ── 10. 이벤트 연결 ── */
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
    els.bmFilter.addEventListener('click', toggleFilter);
    els.filterClear.addEventListener('click', clearFilter);

    // 장 이동 (상단 보조 버튼)
    els.prevChapter.addEventListener('click', function () { goToChapter(-1); });
    els.nextChapter.addEventListener('click', function () { goToChapter(1); });

    // 연속 스크롤 (다음 장 자동 이어붙이기 + 현재 장 동기화)
    var scrollRaf = 0;
    window.addEventListener('scroll', function () {
      if (scrollRaf) return;
      scrollRaf = window.requestAnimationFrame(function () {
        scrollRaf = 0;
        maybeLoadMore();
        updateVisibleChapterOnScroll();
        queuePositionSave();
      });
    }, { passive: true });

    // 탭을 닫거나 숨길 때 읽던 위치를 바로 저장
    window.addEventListener('pagehide', flushPosition);
    document.addEventListener('visibilitychange', function () {
      if (document.visibilityState === 'hidden') flushPosition();
    });

    if (typeof window.IntersectionObserver === 'function' && els.scrollSentinel) {
      var io = new window.IntersectionObserver(function (entries) {
        for (var k = 0; k < entries.length; k++) {
          if (entries[k].isIntersecting) maybeLoadMore();
        }
      }, { rootMargin: '650px 0px' });
      io.observe(els.scrollSentinel);
    }

    // 책 선택 접기/펼치기 · 구약/신약 탭 · 책 버튼
    if (els.bookPickToggle) {
      els.bookPickToggle.addEventListener('click', function () {
        setBookPickOpen(els.bookPickPanel.hidden);
      });
    }
    if (els.testamentTabs) {
      els.testamentTabs.addEventListener('click', function (e) {
        var tab = e.target.closest ? e.target.closest('.testament-tab') : null;
        if (!tab) return;
        setTestament(tab.getAttribute('data-testament'));
      });
    }
    if (els.bookSwitch) {
      els.bookSwitch.addEventListener('click', function (e) {
        var b = e.target.closest ? e.target.closest('button[data-book-slug]') : null;
        if (!b) return;
        switchBook(b.getAttribute('data-book-slug'));
      });
    }

    // 보조 도구 바 가로 스크롤 페이드 힌트
    var barTools = document.querySelector('.bar-tools');
    if (barTools) {
      barTools.addEventListener('scroll', updateBarOverflow, { passive: true });
    }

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
        var p = parseRef(jump.getAttribute('data-bm-jump'));
        jumpToVerse(p.ch, p.v);
        return;
      }
      var del = e.target.closest ? e.target.closest('[data-bm-del]') : null;
      if (del) deleteBookmarkFromList(del.getAttribute('data-bm-del'));
    });

    // 절 책갈피 버튼 (이벤트 위임)
    els.verseList.addEventListener('click', function (e) {
      var btn = e.target.closest ? e.target.closest('button[data-bm]') : null;
      if (!btn) return;
      toggleVerseBookmark(btn.getAttribute('data-bm'), btn);
    });

    // 사이드 패널
    els.sideToggle.addEventListener('click', openSide);
    els.sideClose.addEventListener('click', closeSideAndRestoreFocus);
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
        if (e.key === 'Escape') { e.preventDefault(); closeSideAndRestoreFocus(); }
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
        goToChapter(-1);
      } else if (e.key === 'ArrowRight') {
        e.preventDefault();
        goToChapter(1);
      }
    });

    // 창 크기 · 폰트 로드 후 높이 갱신
    var resizeTimer = null;
    window.addEventListener('resize', function () {
      if (resizeTimer) window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(function () { refreshLayout(); updateBarOverflow(); }, 80);
    });

    try {
      var mq = window.matchMedia(DESKTOP_MQ);
      if (mq.addEventListener) mq.addEventListener('change', refreshLayout);
    } catch (e) {}

    window.addEventListener('orientationchange', function () {
      window.setTimeout(function () {
        if (isDesktop()) closeSide();
        updateSideInert();
        updateStickyHeights();
        updateBarOverflow();
      }, 120);
    });

    if (document.fonts && document.fonts.ready && document.fonts.ready.then) {
      document.fonts.ready.then(function () { updateStickyHeights(); updateBarOverflow(); });
    }
  }

  /* ── 11. PPT 모듈과 공유하는 공개 API · 시작 ── */
  window.HHB = {
    getState: function () { return state; },
    getBook: function () { return state.book; },
    getChapterData: function (ch) { return state.book ? state.book.chapters[ch - 1] : null; },
    getChapterCount: function () { return state.book ? state.book.book.chapters : 0; },
    bookName: function () { return state.book ? state.book.book.name : '마태복음'; },
    isBookReady: function () { return !!state.book; },
    stripNiqqud: C.stripNiqqud,
    setLang: setLang,
    setNiqqud: setNiqqud,
    setChapterFromExternal: function (n) {
      if (!state.book) return;
      setChapter(n, { scrollTop: true, announce: false });
    },
    applyExternalPosition: applyExternalPosition,
    refreshSticky: function () { updateStickyHeights(); },
    savePosition: function (patch) {
      if (!state.book) return;
      if (patch && typeof patch === 'object') {
        if (patch.ch !== undefined) position.ch = clampChapter(patch.ch);
        if (patch.v !== undefined) position.v = Math.max(1, Math.round(Number(patch.v) || 1));
        if (patch.pptOn !== undefined) position.pptOn = !!patch.pptOn;
        if (patch.pptCh !== undefined) position.pptCh = clampChapter(patch.pptCh);
        if (patch.pptV !== undefined) position.pptV = Math.max(1, Math.round(Number(patch.pptV) || 1));
        if (patch.pptFontStep !== undefined) position.pptFontStep = Math.round(Number(patch.pptFontStep) || 0);
      }
      persistPosition();
    },
    getSavedPosition: function () {
      return {
        ch: position.ch, v: position.v, pptOn: position.pptOn,
        pptCh: position.pptCh, pptV: position.pptV, pptFontStep: position.pptFontStep
      };
    },
    showToast: showToast,
    announce: announce
  };

  loadSettings();
  loadBookmarks();
  loadPositionStore();
  applySettings();
  bind();
  updateSideInert();
  updateStickyHeights();
  updateBarOverflow();
  loadData();
})();
