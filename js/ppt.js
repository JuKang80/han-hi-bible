/* 한·히 대조 성경 — 교회 TV/프로젝터용 PPT 모드 (연속 스크롤 단일 방식, ppt.js)
   core.js · app.js(window.HHB) 뒤에 불러옵니다.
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
    slide: $('pptSlide'),
    sentinel: $('pptSentinel'),
    ref: $('pptRef'),
    ctrl: $('pptCtrl'),
    blackout: $('pptBlackout'),
    toast: $('pptToast'),
    niqBtn: $('pptNiq'),
    darkBtn: $('pptDark')
  };

  var PPT_CTRL_MS = 2800;
  var FONT_MIN = -4;
  var FONT_MAX = 8;

  var state = {
    open: false,
    lang: 'both',
    niqqud: true,
    blackout: false,
    fontStep: 0,
    chapter: 1,
    loadedStart: 1,
    loadedEnd: 1
  };
  var ctrlTimer = null;
  var lastTrigger = null;

  var pptToast = C.createToast(els.toast, 1300);

  /* ── 2. 본문 위치 계산 ── */
  function topVisibleReaderVerse() {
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

  /* ── 3. 컨트롤 표시 · 렌더링 ── */
  function showCtrl() {
    if (!state.open) return;
    els.ctrl.classList.add('show');
    if (ctrlTimer) window.clearTimeout(ctrlTimer);
    ctrlTimer = window.setTimeout(hideCtrl, PPT_CTRL_MS);
  }
  function hideCtrl() {
    if (ctrlTimer) { window.clearTimeout(ctrlTimer); ctrlTimer = null; }
    els.ctrl.classList.remove('show');
  }

  function setToggle(node, on) {
    node.classList.toggle('on', on);
    node.setAttribute('aria-pressed', on ? 'true' : 'false');
  }

  function syncCtrl() {
    var arr = els.ctrl.querySelectorAll('button[data-ppt="lang"]');
    for (var i = 0; i < arr.length; i++) setToggle(arr[i], arr[i].getAttribute('data-val') === state.lang);
    if (els.niqBtn) {
      els.niqBtn.textContent = '니쿠드 ' + (state.niqqud ? 'ON' : 'OFF');
      setToggle(els.niqBtn, state.niqqud);
    }
    if (els.darkBtn) setToggle(els.darkBtn, state.blackout);
    els.overlay.style.setProperty('--ppt-fstep', String(state.fontStep));
  }

  function buildPptChapter(chNum) {
    var cd = HHB.getChapterData(chNum);
    if (!cd) return null;
    var sec = C.el('section', {
      className: 'ppt-chapter',
      id: 'ppt-ch-' + chNum,
      'data-chapter': String(chNum)
    });
    sec.appendChild(C.el('h2', {
      className: 'ppt-ch-head',
      text: HHB.bookName() + ' ' + chNum + '장'
    }));
    for (var i = 0; i < cd.verses.length; i++) {
      var vr = cd.verses[i];
      var lines = C.verseLines(vr, { koClass: 'ppt-ko', heClass: 'ppt-he', niqqud: state.niqqud });
      sec.appendChild(C.el('div', {
        className: 'ppt-verse',
        id: 'ppt-v-' + chNum + '-' + vr.v,
        'data-ch': String(chNum),
        'data-v': String(vr.v)
      }, [
        C.el('span', { className: 'ppt-vnum', 'aria-hidden': 'true', text: String(vr.v) }),
        lines.ko,
        lines.he
      ]));
    }
    return sec;
  }

  function renderChapters(startCh, endCh) {
    var total = HHB.getChapterCount();
    startCh = Math.max(1, Math.min(total, startCh));
    endCh = Math.max(startCh, Math.min(total, endCh));
    state.loadedStart = startCh;
    state.loadedEnd = endCh;
    state.chapter = startCh;

    var frag = document.createDocumentFragment();
    for (var c = startCh; c <= endCh; c++) {
      var sec = buildPptChapter(c);
      if (sec) frag.appendChild(sec);
    }
    els.slide.textContent = '';
    els.slide.appendChild(frag);
    els.slide.setAttribute('data-lang', state.lang);
    els.overlay.setAttribute('data-lang', state.lang);
    els.ref.textContent = HHB.bookName() + ' ' + startCh + ':1';
  }

  function appendNextChapter() {
    var total = HHB.getChapterCount();
    if (state.loadedEnd >= total) return false;
    var nextCh = state.loadedEnd + 1;
    var sec = buildPptChapter(nextCh);
    if (!sec) return false;
    els.slide.appendChild(sec);
    state.loadedEnd = nextCh;
    return true;
  }

  function maybeLoadMore() {
    if (!state.open || !els.stage) return;
    var remaining = els.stage.scrollHeight - (els.stage.scrollTop + els.stage.clientHeight);
    if (remaining < 700) appendNextChapter();
  }

  function syncVisibleRef() {
    if (!state.open) return;
    var rows = els.slide.querySelectorAll('.ppt-verse');
    if (!rows.length) return;
    var stageTop = els.stage.getBoundingClientRect().top + 48;
    for (var i = 0; i < rows.length; i++) {
      if (rows[i].getBoundingClientRect().bottom > stageTop) {
        var ch = Number(rows[i].getAttribute('data-ch')) || state.chapter;
        var v = Number(rows[i].getAttribute('data-v')) || 1;
        state.chapter = ch;
        els.ref.textContent = HHB.bookName() + ' ' + ch + ':' + v;
        return;
      }
    }
  }

  /* ── 4. 모드 동작 ── */
  function open() {
    if (!HHB.isBookReady()) return;
    var st = HHB.getState();
    state.lang = st.lang;
    state.niqqud = st.niqqud;
    state.blackout = false;
    var pos = topVisibleReaderVerse();
    state.open = true;
    lastTrigger = document.activeElement;

    els.overlay.classList.add('open');
    els.overlay.setAttribute('aria-hidden', 'false');
    els.overlay.setAttribute('data-lang', state.lang);
    document.body.classList.add('ppt-on');
    els.blackout.classList.remove('show');

    syncCtrl();
    renderChapters(pos.ch, pos.ch);
    els.stage.scrollTop = 0;

    window.requestAnimationFrame(function () {
      var target = document.getElementById('ppt-v-' + pos.ch + '-' + pos.v);
      if (target && pos.v > 1) {
        els.stage.scrollTop = Math.max(0, target.offsetTop - 44);
      }
      maybeLoadMore();
      syncVisibleRef();
    });

    try { els.overlay.focus({ preventScroll: true }); } catch (e) { els.overlay.focus(); }
    showCtrl();
  }

  function close() {
    if (!state.open) return;
    state.open = false;
    els.overlay.classList.remove('open');
    els.overlay.setAttribute('aria-hidden', 'true');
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

  function changeFont(delta) {
    var next = Math.max(FONT_MIN, Math.min(FONT_MAX, state.fontStep + delta));
    if (next === state.fontStep) {
      pptToast(delta > 0 ? '최대 글자 크기입니다' : '최소 글자 크기입니다');
      return;
    }
    state.fontStep = next;
    syncCtrl();
    pptToast('글자 크기 ' + (100 + next * 10) + '%');
  }

  function setLang(l) {
    if (C.LANGS.indexOf(l) < 0) return;
    state.lang = l;
    HHB.setLang(l);
    els.slide.setAttribute('data-lang', state.lang);
    els.overlay.setAttribute('data-lang', state.lang);
    syncCtrl();
    pptToast(C.langLabel(l));
  }

  function toggleNiq() {
    state.niqqud = !state.niqqud;
    HHB.setNiqqud(state.niqqud);
    var prevTop = els.stage.scrollTop;
    syncCtrl();
    renderChapters(state.loadedStart, state.loadedEnd);
    els.stage.scrollTop = prevTop;
    syncVisibleRef();
    pptToast('니쿠드 ' + (state.niqqud ? '표시' : '숨김'));
  }

  function goChapter(delta) {
    var total = HHB.getChapterCount();
    var next = Math.max(1, Math.min(total, state.chapter + delta));
    if (next === state.chapter) {
      pptToast(delta > 0 ? '마지막 장입니다' : '첫 장입니다');
      return;
    }
    renderChapters(next, next);
    els.stage.scrollTop = 0;
    maybeLoadMore();
    pptToast(HHB.bookName() + ' ' + next + '장');
  }

  /* ── 5. 이벤트 연결 (네이티브 연속 스크롤 단일 방식) ── */
  function bindEvents() {
    els.overlay.addEventListener('pointermove', showCtrl);
    els.overlay.addEventListener('click', function (e) {
      if (e.target && e.target.closest && e.target.closest('#pptCtrl')) return;
      showCtrl();
    });

    els.blackout.addEventListener('click', function () { setBlackout(false); });

    var scrollRaf = 0;
    els.stage.addEventListener('scroll', function () {
      if (scrollRaf) return;
      scrollRaf = window.requestAnimationFrame(function () {
        scrollRaf = 0;
        maybeLoadMore();
        syncVisibleRef();
      });
    }, { passive: true });

    els.ctrl.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('button[data-ppt]') : null;
      if (!b) return;
      var act = b.getAttribute('data-ppt');
      showCtrl();
      if (act === 'prevChapter') goChapter(-1);
      else if (act === 'nextChapter') goChapter(1);
      else if (act === 'fontDown') changeFont(-1);
      else if (act === 'fontUp') changeFont(1);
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
      if (k === ' ' || k === 'Spacebar' || k === 'PageDown' || k === 'ArrowDown') {
        e.preventDefault();
        els.stage.scrollBy({ top: Math.round(els.stage.clientHeight * 0.72), behavior: 'smooth' });
        return;
      }
      if (k === 'PageUp' || k === 'ArrowUp') {
        e.preventDefault();
        els.stage.scrollBy({ top: -Math.round(els.stage.clientHeight * 0.72), behavior: 'smooth' });
        return;
      }
      if (k === '[' || k === 'ArrowLeft') { e.preventDefault(); goChapter(-1); showCtrl(); return; }
      if (k === ']' || k === 'ArrowRight') { e.preventDefault(); goChapter(1); showCtrl(); return; }
      if (k === '+' || k === '=') { e.preventDefault(); changeFont(1); showCtrl(); return; }
      if (k === '-' || k === '_') { e.preventDefault(); changeFont(-1); showCtrl(); return; }
    });
  }

  /* ── 6. 공개 API ── */
  window.HHBPpt = {
    open: open,
    close: close,
    isOpen: function () { return state.open; }
  };

  bindEvents();
})();
