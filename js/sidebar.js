/* 한·히 대조 성경 — 사이드 패널·정보 모달·책 선택 (sidebar.js)
   store.js 다음에, reader.js · app.js보다 먼저 불러오며 window.HHBSidebar로 노출합니다.
   동적 텍스트는 textContent와 텍스트 노드로만 기록합니다. */
(function () {
  'use strict';

  var C = window.HHBCore;
  var Store = window.HHBStore;
  var state = Store.state;
  var els = Store.els;
  var DESKTOP_MQ = Store.DESKTOP_MQ;
  var setPressed = Store.setPressed;
  var updateStickyHeights = Store.updateStickyHeights;
  var currentSlug = Store.currentSlug;

  /* ── 1. 사이드 패널 (모바일 드로어 / PC 상시) · 정보 모달 ── */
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

  /* ── 2. 책 선택 (구약·신약 탭 · 책 전환) ── */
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

  window.HHBSidebar = {
    isOpen: function () { return sideOpen; },
    isDesktop: isDesktop,
    updateSideInert: updateSideInert,
    openSide: openSide,
    closeSide: closeSide,
    closeSideAndRestoreFocus: closeSideAndRestoreFocus,
    refreshLayout: refreshLayout,
    openInfo: openInfo,
    closeInfo: closeInfo,
    bookTestament: bookTestament,
    buildBookSwitch: buildBookSwitch,
    syncTestamentTabs: syncTestamentTabs,
    setTestament: setTestament,
    syncBookSwitch: syncBookSwitch,
    setBookPickOpen: setBookPickOpen,
    updateBarOverflow: updateBarOverflow
  };
})();
