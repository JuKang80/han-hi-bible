/* 한·히 대조 성경 — 교회 TV/프로젝터용 PPT 모드 (ppt.js)
   core.js · app.js(window.HHB) 뒤에 불러옵니다.
   구조: 1) DOM 참조·상태  2) 슬라이드 계산  3) 렌더링·자동 맞춤
        4) 모드 동작  5) 이벤트 연결  6) 공개 API
   동적 텍스트는 textContent로만 기록합니다. */
(function () {
  'use strict';

  var C = window.HHBCore;
  var HHB = window.HHB;
  if (!C || !HHB) return;

  /* ── 1. DOM 참조 · 상태 ── */
  var $ = C.byId;
  var els = {
    overlay: $('pptOverlay'),
    stage: $('pptStage'),
    holder: $('pptHolder'),
    slide: $('pptSlide'),
    ref: $('pptRef'),
    page: $('pptPage'),
    ctrl: $('pptCtrl'),
    blackout: $('pptBlackout'),
    toast: $('pptToast'),
    zonePrev: $('pptZonePrev'),
    zoneNext: $('pptZoneNext'),
    niqBtn: $('pptNiq'),
    darkBtn: $('pptDark')
  };

  var PPT_CTRL_MS = 2500;
  var PER_CHOICES = [1, 2, 3, 4];

  var state = {
    open: false,
    per: 2,
    lang: 'both',
    niqqud: true,
    blackout: false,
    chapter: 1,
    idx: 0
  };
  var ctrlTimer = null;
  var lastTrigger = null;

  var pptToast = C.createToast(els.toast, 1300);

  /* ── 2. 슬라이드 계산 ── */
  function slidesFor(chapterNum, perCount) {
    var cd = HHB.getChapterData(chapterNum);
    return cd ? C.chunk(cd.verses, perCount === undefined ? state.per : perCount) : [];
  }

  function topVisibleVerse() {
    try {
      var rows = document.querySelectorAll('#verseList .verse');
      if (!rows.length) return { ch: HHB.getState().chapter || 1, v: 1 };
      var hdr = $('topbar');
      var cols = $('colheads');
      var hdrBottom = hdr ? Math.max(0, hdr.getBoundingClientRect().bottom) : 0;
      var colH = (cols && C.isDisplayed(cols) && window.getComputedStyle(cols).position === 'sticky') ? cols.offsetHeight : 0;
      var line = hdrBottom + colH + 8;
      for (var i = 0; i < rows.length; i++) {
        if (rows[i].getBoundingClientRect().bottom > line) {
          return {
            ch: Number(rows[i].getAttribute('data-ch')) || HHB.getState().chapter || 1,
            v: Number(rows[i].getAttribute('data-v')) || 1
          };
        }
      }
      var last = rows[rows.length - 1];
      return {
        ch: Number(last.getAttribute('data-ch')) || HHB.getState().chapter || 1,
        v: Number(last.getAttribute('data-v')) || 1
      };
    } catch (e) { return { ch: HHB.getState().chapter || 1, v: 1 }; }
  }

  /* ── 3. 렌더링 · 자동 맞춤 ── */
  function showCtrl() {
    if (!state.open) return;
    els.ctrl.classList.add('show');
    els.overlay.classList.add('ctrl-on');
    if (ctrlTimer) window.clearTimeout(ctrlTimer);
    ctrlTimer = window.setTimeout(hideCtrl, PPT_CTRL_MS);
  }
  function hideCtrl() {
    if (ctrlTimer) { window.clearTimeout(ctrlTimer); ctrlTimer = null; }
    els.ctrl.classList.remove('show');
    els.overlay.classList.remove('ctrl-on');
  }

  function setToggle(node, on) {
    node.classList.toggle('on', on);
    node.setAttribute('aria-pressed', on ? 'true' : 'false');
  }

  function syncCtrl() {
    var i, arr;
    arr = els.ctrl.querySelectorAll('button[data-ppt="per"]');
    for (i = 0; i < arr.length; i++) setToggle(arr[i], Number(arr[i].getAttribute('data-val')) === state.per);
    arr = els.ctrl.querySelectorAll('button[data-ppt="lang"]');
    for (i = 0; i < arr.length; i++) setToggle(arr[i], arr[i].getAttribute('data-val') === state.lang);
    if (els.niqBtn) {
      els.niqBtn.textContent = '니쿠드 ' + (state.niqqud ? 'ON' : 'OFF');
      setToggle(els.niqBtn, state.niqqud);
    }
    if (els.darkBtn) setToggle(els.darkBtn, state.blackout);
  }

  /* 화면을 가장 크게 채우면서 절대 넘치지 않는 글자 크기를 이진 탐색으로 찾는다. */
  function fitSlide() {
    if (!state.open) return;
    var W = els.holder.clientWidth;
    var H = els.holder.clientHeight;
    if (W < 24 || H < 24) return;
    var lo = 4, hi = 300, best = lo, i;
    for (i = 0; i < 24; i++) {
      var mid = (lo + hi) / 2;
      els.slide.style.fontSize = mid.toFixed(2) + 'px';
      var rh = els.slide.getBoundingClientRect().height;
      if (rh <= H + 0.25 && els.slide.scrollWidth <= els.slide.clientWidth + 1) { best = mid; lo = mid; }
      else hi = mid;
    }
    best = Math.max(4, Math.floor(best * 2) / 2);
    els.slide.style.fontSize = best.toFixed(1) + 'px';
    for (i = 0; i < 40; i++) {
      if (els.slide.getBoundingClientRect().height <= H + 0.25 && els.slide.scrollWidth <= els.slide.clientWidth + 1) break;
      best -= 0.5;
      if (best < 4) best = 4;
      els.slide.style.fontSize = best.toFixed(1) + 'px';
    }
  }

  function render() {
    var list = slidesFor(state.chapter);
    if (!list.length) return;
    if (state.idx < 0) state.idx = 0;
    if (state.idx > list.length - 1) state.idx = list.length - 1;
    var vs = list[state.idx];
    if (!vs) return;

    var frag = document.createDocumentFragment();
    for (var i = 0; i < vs.length; i++) {
      var vr = vs[i];
      var lines = C.verseLines(vr, { koClass: 'ppt-ko', heClass: 'ppt-he', niqqud: state.niqqud });
      frag.appendChild(C.el('div', { className: 'ppt-verse', 'data-v': String(vr.v) }, [
        C.el('span', { className: 'ppt-vnum', 'aria-hidden': 'true', text: String(vr.v) }),
        lines.ko,
        lines.he
      ]));
    }

    els.slide.textContent = '';
    els.slide.appendChild(frag);
    els.slide.setAttribute('data-lang', state.lang);
    els.overlay.setAttribute('data-lang', state.lang);

    var first = vs[0].v, last = vs[vs.length - 1].v;
    els.ref.textContent = HHB.bookName() + ' ' + state.chapter + ':' + first + (last !== first ? '–' + last : '');
    els.page.textContent = (state.idx + 1) + '/' + list.length;
    fitSlide();
  }

  /* ── 4. 모드 동작 ── */
  function open() {
    if (!HHB.isBookReady()) return;
    var st = HHB.getState();
    state.lang = st.lang;
    state.niqqud = st.niqqud;
    var pos = topVisibleVerse();
    state.chapter = pos.ch || st.chapter;
    state.blackout = false;
    state.idx = Math.floor((pos.v - 1) / state.per);
    state.open = true;
    lastTrigger = document.activeElement;

    els.overlay.classList.add('open');
    els.overlay.setAttribute('aria-hidden', 'false');
    els.overlay.setAttribute('data-lang', state.lang);
    document.body.classList.add('ppt-on');
    els.blackout.classList.remove('show');

    syncCtrl();
    render();
    try { els.overlay.focus({ preventScroll: true }); } catch (e) { els.overlay.focus(); }
    showCtrl();
  }

  function close() {
    if (!state.open) return;
    state.open = false;
    els.overlay.classList.remove('open');
    els.overlay.setAttribute('aria-hidden', 'true');
    els.overlay.classList.remove('ctrl-on');
    document.body.classList.remove('ppt-on');
    hideCtrl();
    if (HHB.isBookReady() && HHB.getState().chapter !== state.chapter) {
      HHB.setChapterFromExternal(state.chapter);
    }
    if (lastTrigger && typeof lastTrigger.focus === 'function') {
      try { lastTrigger.focus({ preventScroll: true }); } catch (e) {}
    }
  }

  function setBlackout(on) {
    state.blackout = !!on;
    els.blackout.classList.toggle('show', state.blackout);
    syncCtrl();
    pptToast(state.blackout ? '암전 (B로 다시 켜기)' : '화면 표시');
  }

  function setPer(n) {
    if (PER_CHOICES.indexOf(n) < 0) return;
    var current = slidesFor(state.chapter);
    if (!current.length) return;
    var vs = current[state.idx] || current[0];
    var firstV = vs && vs.length ? vs[0].v : 1;
    state.per = n;
    var next = slidesFor(state.chapter);
    state.idx = Math.max(0, Math.min(next.length - 1, Math.floor((firstV - 1) / state.per)));
    syncCtrl();
    render();
    pptToast('한 화면 ' + n + '절');
  }

  function setLang(l) {
    if (C.LANGS.indexOf(l) < 0) return;
    state.lang = l;
    HHB.setLang(l);
    els.overlay.setAttribute('data-lang', state.lang);
    syncCtrl();
    render();
    pptToast(C.langLabel(l));
  }

  function toggleNiq() {
    state.niqqud = !state.niqqud;
    HHB.setNiqqud(state.niqqud);
    syncCtrl();
    render();
    pptToast('니쿠드 ' + (state.niqqud ? '표시' : '숨김'));
  }

  function go(delta) {
    var list = slidesFor(state.chapter);
    if (!list.length) return;
    var n = state.idx + delta;
    if (n < 0) {
      if (state.chapter > 1) {
        state.chapter -= 1;
        state.idx = slidesFor(state.chapter).length - 1;
        render();
        pptToast('마태복음 ' + state.chapter + '장');
      }
      return;
    }
    if (n > list.length - 1) {
      if (state.chapter < HHB.getChapterCount()) {
        state.chapter += 1;
        state.idx = 0;
        render();
        pptToast('마태복음 ' + state.chapter + '장');
      }
      return;
    }
    state.idx = n;
    render();
  }

  function goChapter(delta) {
    var total = HHB.getChapterCount();
    var next = Math.max(1, Math.min(total, state.chapter + delta));
    if (next === state.chapter) {
      pptToast(delta > 0 ? '마지막 장입니다' : '첫 장입니다');
      return;
    }
    state.chapter = next;
    state.idx = 0;
    render();
    pptToast('마태복음 ' + state.chapter + '장');
  }

  /* ── 5. 이벤트 연결 ── */
  function bindEvents() {
    els.overlay.addEventListener('pointermove', showCtrl);
    els.overlay.addEventListener('pointerdown', showCtrl);

    els.zonePrev.addEventListener('click', function () { go(-1); showCtrl(); });
    els.zoneNext.addEventListener('click', function () { go(1); showCtrl(); });

    els.blackout.addEventListener('click', function () { setBlackout(false); });

    // 마우스 휠 · 트랙패드 스크롤로 이전/다음 슬라이드 이동
    var lastWheelAt = 0;
    els.overlay.addEventListener('wheel', function (e) {
      if (!state.open || state.blackout) return;
      if (e.target && e.target.closest && e.target.closest('#pptCtrl')) return;
      var absY = Math.abs(e.deltaY);
      var absX = Math.abs(e.deltaX);
      var primary = absY >= absX ? e.deltaY : e.deltaX;
      if (Math.abs(primary) < 16) return;
      e.preventDefault();
      var now = Date.now();
      if (now - lastWheelAt < 220) return;
      lastWheelAt = now;
      go(primary > 0 ? 1 : -1);
      showCtrl();
    }, { passive: false });

    // 모바일 터치 스와이프(상하/좌우)로 이전/다음 슬라이드 이동
    var touchStart = null;
    els.overlay.addEventListener('touchstart', function (e) {
      if (!state.open || state.blackout || e.touches.length !== 1) return;
      if (e.target && e.target.closest && e.target.closest('#pptCtrl')) { touchStart = null; return; }
      touchStart = { x: e.touches[0].clientX, y: e.touches[0].clientY, t: Date.now() };
    }, { passive: true });
    els.overlay.addEventListener('touchend', function (e) {
      if (!touchStart || !state.open || state.blackout || !e.changedTouches.length) { touchStart = null; return; }
      var dx = e.changedTouches[0].clientX - touchStart.x;
      var dy = e.changedTouches[0].clientY - touchStart.y;
      var dt = Date.now() - touchStart.t;
      touchStart = null;
      if (dt > 800) return;
      var absX = Math.abs(dx), absY = Math.abs(dy);
      if (Math.max(absX, absY) < 36) return;
      if (absY >= absX) go(dy < 0 ? 1 : -1);
      else go(dx < 0 ? 1 : -1);
      showCtrl();
    }, { passive: true });

    els.ctrl.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('button[data-ppt]') : null;
      if (!b) return;
      var act = b.getAttribute('data-ppt');
      showCtrl();
      if (act === 'prev') go(-1);
      else if (act === 'next') go(1);
      else if (act === 'prevChapter') goChapter(-1);
      else if (act === 'nextChapter') goChapter(1);
      else if (act === 'per') setPer(Number(b.getAttribute('data-val')));
      else if (act === 'lang') setLang(b.getAttribute('data-val'));
      else if (act === 'niq') toggleNiq();
      else if (act === 'blackout') setBlackout(!state.blackout);
      else if (act === 'exit') close();
    });

    document.addEventListener('keydown', function (e) {
      if (!state.open) return;
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      var k = e.key;

      if (k === 'Escape') { e.preventDefault(); close(); return; }
      if (k === 'b' || k === 'B') { e.preventDefault(); setBlackout(!state.blackout); showCtrl(); return; }
      if (k === 'ArrowRight' || k === ' ' || k === 'Spacebar' || k === 'PageDown' || k === 'ArrowDown') {
        e.preventDefault(); go(1); showCtrl(); return;
      }
      if (k === 'ArrowLeft' || k === 'PageUp' || k === 'ArrowUp') {
        e.preventDefault(); go(-1); showCtrl(); return;
      }
      if (k === 'Home') { e.preventDefault(); state.idx = 0; render(); showCtrl(); return; }
      if (k === 'End') {
        e.preventDefault();
        var list = slidesFor(state.chapter);
        if (list.length) { state.idx = list.length - 1; render(); }
        showCtrl();
        return;
      }
      if (k === '1' || k === '2' || k === '3' || k === '4') {
        e.preventDefault(); setPer(Number(k)); showCtrl(); return;
      }
      if (k === '[') { e.preventDefault(); goChapter(-1); showCtrl(); return; }
      if (k === ']') { e.preventDefault(); goChapter(1); showCtrl(); return; }
    });

    window.addEventListener('resize', function () { if (state.open) fitSlide(); });
    window.addEventListener('orientationchange', function () { if (state.open) window.setTimeout(fitSlide, 140); });
    document.addEventListener('fullscreenchange', function () { if (state.open) window.setTimeout(fitSlide, 60); });
    document.addEventListener('webkitfullscreenchange', function () { if (state.open) window.setTimeout(fitSlide, 60); });
    if (document.fonts && document.fonts.ready && document.fonts.ready.then) {
      document.fonts.ready.then(function () { if (state.open) fitSlide(); });
    }
  }

  /* ── 6. 공개 API ── */
  window.HHBPpt = {
    open: open,
    close: close,
    isOpen: function () { return state.open; }
  };

  bindEvents();
})();
