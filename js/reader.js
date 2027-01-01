/* 한·히 대조 성경 — 본문 렌더·연속 스크롤·장 이동·보기 설정 (reader.js)
   store.js · sidebar.js 다음에, app.js보다 먼저 불러오며 window.HHBReader로 노출합니다.
   동적 텍스트는 textContent와 텍스트 노드로만 기록합니다. */
(function () {
  'use strict';

  var C = window.HHBCore;
  var Store = window.HHBStore;
  var Sidebar = window.HHBSidebar;
  var state = Store.state;
  var els = Store.els;
  var position = Store.position;
  var posTimer = null;
  var clampFontStep = Store.clampFontStep;
  var saveSettings = Store.saveSettings;
  var applySettings = Store.applySettings;
  var updateStickyHeights = Store.updateStickyHeights;
  var persistPosition = Store.persistPosition;
  var refKey = Store.refKey;
  var parseRef = Store.parseRef;
  var compareRef = Store.compareRef;
  var bookName = Store.bookName;
  var bookmarkList = Store.bookmarkList;
  var isBookmarked = Store.isBookmarked;
  var toggleBookmark = Store.toggleBookmark;
  var countChapterBookmarks = Store.countChapterBookmarks;
  var bookmarkedChapters = Store.bookmarkedChapters;
  var showToast = Store.showToast;
  var announce = Store.announce;
  var setPressed = Store.setPressed;

  /* ── 1. 렌더링 (연속 스크롤 지원) ── */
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

  /* ── 2. 장 이동 · 설정 변경 ── */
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
    Sidebar.closeSide();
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

  window.HHBReader = {
    buildChapterGrid: buildChapterGrid,
    bookEndText: bookEndText,
    renderChapter: renderChapter,
    scrollToTop: scrollToTop,
    scrollToVerseInstant: scrollToVerseInstant,
    updateReaderAnchor: updateReaderAnchor,
    queuePositionSave: queuePositionSave,
    flushPosition: flushPosition,
    maybeLoadMore: maybeLoadMore,
    updateVisibleChapterOnScroll: updateVisibleChapterOnScroll,
    setChapter: setChapter,
    goToChapter: goToChapter,
    jumpToVerse: jumpToVerse,
    setLang: setLang,
    setNiqqud: setNiqqud,
    changeFont: changeFont,
    toggleFilter: toggleFilter,
    clearFilter: clearFilter,
    toggleVerseBookmark: toggleVerseBookmark,
    deleteBookmarkFromList: deleteBookmarkFromList
  };
})();
