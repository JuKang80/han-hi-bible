/* 한·히 대조 성경 — 데이터 로드·이벤트 연결·공개 API (app.js)
   core.js · store.js · sidebar.js · reader.js 다음에, ppt.js보다 먼저 불러옵니다.
   구조: 1) 데이터 로드  2) 이벤트 연결  3) 공개 API(window.HHB)·시작
   동적 텍스트는 textContent와 텍스트 노드로만 기록합니다. */
(function () {
  'use strict';

  var C = window.HHBCore;
  var Store = window.HHBStore;
  var Sidebar = window.HHBSidebar;
  var Reader = window.HHBReader;
  var state = Store.state;
  var els = Store.els;
  var position = Store.position;
  var positionStore = Store.positionStore;
  var DESKTOP_MQ = Store.DESKTOP_MQ;
  var clampChapter = Store.clampChapter;
  var applyStoredPosition = Store.applyStoredPosition;
  var persistPosition = Store.persistPosition;
  var loadSettings = Store.loadSettings;
  var loadBookmarks = Store.loadBookmarks;
  var loadPositionStore = Store.loadPositionStore;
  var applySettings = Store.applySettings;
  var updateStickyHeights = Store.updateStickyHeights;
  var refKey = Store.refKey;
  var parseRef = Store.parseRef;
  var currentSlug = Store.currentSlug;
  var showToast = Store.showToast;
  var announce = Store.announce;

  var isDesktop = Sidebar.isDesktop;
  var updateSideInert = Sidebar.updateSideInert;
  var openSide = Sidebar.openSide;
  var closeSide = Sidebar.closeSide;
  var closeSideAndRestoreFocus = Sidebar.closeSideAndRestoreFocus;
  var refreshLayout = Sidebar.refreshLayout;
  var openInfo = Sidebar.openInfo;
  var closeInfo = Sidebar.closeInfo;
  var bookTestament = Sidebar.bookTestament;
  var buildBookSwitch = Sidebar.buildBookSwitch;
  var syncTestamentTabs = Sidebar.syncTestamentTabs;
  var setTestament = Sidebar.setTestament;
  var syncBookSwitch = Sidebar.syncBookSwitch;
  var setBookPickOpen = Sidebar.setBookPickOpen;
  var updateBarOverflow = Sidebar.updateBarOverflow;

  var buildChapterGrid = Reader.buildChapterGrid;
  var bookEndText = Reader.bookEndText;
  var renderChapter = Reader.renderChapter;
  var scrollToTop = Reader.scrollToTop;
  var scrollToVerseInstant = Reader.scrollToVerseInstant;
  var updateReaderAnchor = Reader.updateReaderAnchor;
  var queuePositionSave = Reader.queuePositionSave;
  var flushPosition = Reader.flushPosition;
  var maybeLoadMore = Reader.maybeLoadMore;
  var updateVisibleChapterOnScroll = Reader.updateVisibleChapterOnScroll;
  var setChapter = Reader.setChapter;
  var goToChapter = Reader.goToChapter;
  var jumpToVerse = Reader.jumpToVerse;
  var setLang = Reader.setLang;
  var setNiqqud = Reader.setNiqqud;
  var changeFont = Reader.changeFont;
  var toggleFilter = Reader.toggleFilter;
  var clearFilter = Reader.clearFilter;
  var toggleVerseBookmark = Reader.toggleVerseBookmark;
  var deleteBookmarkFromList = Reader.deleteBookmarkFromList;

  /* ── 1. 데이터 로드 ── */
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
      announce(C.withRo(book.book.name) + ' 이동');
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

  /* ── 2. 이벤트 연결 ── */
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
      if (Sidebar.isOpen()) {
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

  /* ── 3. PPT 모듈과 공유하는 공개 API · 시작 ── */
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

  function registerServiceWorker() {
    if (!('serviceWorker' in navigator)) return;
    var proto = window.location && window.location.protocol;
    if (proto !== 'https:' && proto !== 'http:') return;
    var doRegister = function () {
      try {
        navigator.serviceWorker.register('./sw.js', { scope: './' }).catch(function () {});
      } catch (e) {}
    };
    if (document.readyState === 'complete') doRegister();
    else window.addEventListener('load', doRegister, { once: true });
  }

  loadSettings();
  loadBookmarks();
  loadPositionStore();
  applySettings();
  bind();
  updateSideInert();
  updateStickyHeights();
  updateBarOverflow();
  loadData();
  registerServiceWorker();
})();
