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
    layoutBtn: $('pptLayout'),
    darkBtn: $('pptDark'),
    wakeBtn: $('pptWake'),
    fullBtn: $('pptFull')
  };

  var PPT_CTRL_MS = 2800;
  var FONT_MIN = -4;
  var FONT_MAX = 8;
  var STORE_LAYOUT = 'hhb.ppt.layout.v1';
  var LANDSCAPE_MQ = '(orientation: landscape) and (max-height: 600px), (orientation: landscape) and (pointer: coarse) and (max-width: 1024px)';

  var state = {
    open: false,
    lang: 'both',
    niqqud: true,
    blackout: false,
    fontStep: 0,
    chapter: 1,
    verse: 1,
    loadedStart: 1,
    loadedEnd: 1
  };
  var ctrlTimer = null;
  var lastTrigger = null;
  var saveTimer = null;

  var pptToast = C.createToast(els.toast, 1300);

  /* ── 1-a. 본문 배치(상하/좌우): 고른 값은 localStorage에 저장, 저장값이 없으면 모바일 가로모드만 좌우 ── */
  function readStoredLayout() {
    try {
      var v = window.localStorage.getItem(STORE_LAYOUT);
      return (v === 'h' || v === 'v') ? v : null;
    } catch (e) { return null; }
  }
  function writeStoredLayout(v) {
    try { window.localStorage.setItem(STORE_LAYOUT, v); } catch (e) {}
  }
  function isCompactLandscape() {
    try { return window.matchMedia(LANDSCAPE_MQ).matches; } catch (e) { return false; }
  }
  function effectiveLayout() {
    var stored = readStoredLayout();
    if (stored) return stored;
    return isCompactLandscape() ? 'h' : 'v';
  }
  function syncLayoutBtn(layout) {
    if (!els.layoutBtn) return;
    var h = (layout || effectiveLayout()) === 'h';
    els.layoutBtn.textContent = '좌우 배치 ' + (h ? 'ON' : 'OFF');
    setToggle(els.layoutBtn, h);
  }
  function applyLayout() {
    var layout = effectiveLayout();
    els.overlay.setAttribute('data-layout', layout);
    syncLayoutBtn(layout);
  }
  function toggleLayout() {
    var next = effectiveLayout() === 'h' ? 'v' : 'h';
    writeStoredLayout(next);
    var ch = state.chapter;
    var v = state.verse || 1;
    applyLayout();
    window.requestAnimationFrame(function () {
      if (state.open) scrollPptToVerse(ch, v);
    });
    pptToast(next === 'h' ? '좌우 배치 — 한글 옆에 히브리어' : '상하 배치 — 한글 아래에 히브리어');
  }

  /* ── 1-b. 화면 꺼짐 방지(Wake Lock) · 브라우저 전체화면(Fullscreen) ── */
  var wake = { enabled: true, sentinel: null, pending: false, failed: false };

  function wakeSupported() {
    try { return !!(navigator.wakeLock && typeof navigator.wakeLock.request === 'function'); } catch (e) { return false; }
  }
  function releaseWake() {
    var s = wake.sentinel;
    wake.sentinel = null;
    if (!s) return;
    try {
      var p = s.release();
      if (p && typeof p.catch === 'function') p.catch(function () {});
    } catch (e) {}
  }
  function requestWake() {
    if (!state.open || !wake.enabled) return;
    if (!wakeSupported()) return;
    if (wake.sentinel || wake.pending) return;
    if (document.visibilityState === 'hidden') return;
    wake.pending = true;
    wake.failed = false;
    try {
      var req = navigator.wakeLock.request('screen');
      if (req && typeof req.then === 'function') {
        req.then(function (sentinel) {
          wake.pending = false;
          wake.failed = false;
          if (!state.open || !wake.enabled) {
            try { sentinel.release(); } catch (e) {}
            syncCtrl();
            return;
          }
          wake.sentinel = sentinel;
          try {
            if (sentinel && typeof sentinel.addEventListener === 'function') {
              sentinel.addEventListener('release', function () {
                if (wake.sentinel === sentinel) wake.sentinel = null;
                syncCtrl();
              });
            }
          } catch (e) {}
          syncCtrl();
        }).catch(function () {
          wake.pending = false;
          wake.failed = true;
          syncCtrl();
          if (state.open && wake.enabled) pptToast('화면 꺼짐 방지를 켤 수 없습니다');
        });
      } else {
        wake.pending = false;
        syncCtrl();
      }
    } catch (e) {
      wake.pending = false;
      wake.failed = true;
      syncCtrl();
      if (state.open && wake.enabled) pptToast('화면 꺼짐 방지를 켤 수 없습니다');
    }
  }
  function toggleWake() {
    if (!wakeSupported()) {
      pptToast('이 브라우저는 화면 꺼짐 방지를 지원하지 않습니다');
      return;
    }
    wake.enabled = !wake.enabled;
    if (wake.enabled) {
      requestWake();
      syncCtrl();
      pptToast(wake.failed ? '화면 꺼짐 방지를 켤 수 없습니다' : '화면 꺼짐 방지 켜짐');
    } else {
      releaseWake();
      syncCtrl();
      pptToast('화면 꺼짐 방지 꺼짐');
    }
  }

  function fullscreenElement() {
    try { return document.fullscreenElement || document.webkitFullscreenElement || null; } catch (e) { return null; }
  }
  function fsRequestFn() {
    var el = document.documentElement;
    if (!el) return null;
    return el.requestFullscreen || el.webkitRequestFullscreen || null;
  }
  function fsExitFn() {
    return document.exitFullscreen || document.webkitExitFullscreen || null;
  }
  function requestFullscreen() {
    var fn = fsRequestFn();
    if (!fn) return false;
    try {
      var p = fn.call(document.documentElement);
      if (p && typeof p.then === 'function') {
        p.then(function () { syncFullBtn(); }).catch(function () { syncFullBtn(); });
      }
      return true;
    } catch (e) { return false; }
  }
  function exitFullscreen() {
    var fn = fsExitFn();
    if (!fn) return false;
    try {
      var p = fn.call(document);
      if (p && typeof p.then === 'function') {
        p.then(function () { syncFullBtn(); }).catch(function () { syncFullBtn(); });
      }
      return true;
    } catch (e) { return false; }
  }
  function toggleFullscreen() {
    if (!fsRequestFn()) {
      pptToast('홈 화면에 추가하거나 브라우저 전체화면으로 열어 주세요');
      return;
    }
    if (fullscreenElement()) exitFullscreen();
    else requestFullscreen();
    window.setTimeout(syncFullBtn, 60);
  }
  function syncFullBtn() {
    if (!els.fullBtn) return;
    var on = !!fullscreenElement();
    els.fullBtn.textContent = on ? '전체화면 종료' : '전체화면';
    setToggle(els.fullBtn, on);
  }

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
        if (rows[i].getBoundingClientRect().top >= line) {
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
    syncLayoutBtn();
    if (els.darkBtn) setToggle(els.darkBtn, state.blackout);
    if (els.wakeBtn) {
      var wOn = wake.enabled && wakeSupported() && !wake.failed;
      els.wakeBtn.textContent = '꺼짐 방지 ' + (wOn ? 'ON' : 'OFF');
      setToggle(els.wakeBtn, wOn);
      els.wakeBtn.setAttribute('title', wakeSupported() ? '화면이 자동으로 꺼지지 않도록 유지' : '이 브라우저는 화면 꺼짐 방지를 지원하지 않습니다');
    }
    syncFullBtn();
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
        'data-v': String(vr.v),
        'data-he-ref': vr.he_ref || null,
        title: vr.he_note || null
      }, [
        C.el('span', { className: 'ppt-vnum', 'aria-hidden': 'true', text: String(vr.v) }),
        lines.ko,
        lines.he,
        vr.he_ref ? C.el('p', {
          className: 'ppt-ref-note',
          lang: 'ko',
          text: '절 번호 차이: 개역한글 ' + chNum + ':' + vr.v + ' = 히브리어 WLC ' + vr.he_ref
        }) : null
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
    els.ref.textContent = HHB.bookName() + ' ' + startCh + ':' + (state.verse || 1);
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

  /* ── 3-b. 위치 저장 (새로고침 복원용) ── */
  function savePptPosition() {
    if (typeof HHB.savePosition !== 'function') return;
    HHB.savePosition({
      pptOn: state.open,
      pptCh: state.chapter,
      pptV: state.verse || 1,
      pptFontStep: state.fontStep
    });
  }
  function queuePptSave() {
    if (saveTimer) return;
    saveTimer = window.setTimeout(function () {
      saveTimer = null;
      savePptPosition();
    }, 220);
  }

  /* 장 제목(.ppt-ch-head)이 화면 상단 근처에 있을 때는 좌상단 참조 배지를 숨긴다 */
  function updateRefVisibility() {
    if (!els.ref) return;
    var quiet = false;
    var stageTop = els.stage.getBoundingClientRect().top;
    var heads = els.slide.querySelectorAll('.ppt-ch-head');
    for (var i = 0; i < heads.length; i++) {
      var r = heads[i].getBoundingClientRect();
      if (r.bottom > stageTop && r.top < stageTop + 110) { quiet = true; break; }
    }
    els.ref.classList.toggle('is-quiet', quiet);
  }

  function syncVisibleRef() {
    if (!state.open) return;
    updateRefVisibility();
    var rows = els.slide.querySelectorAll('.ppt-verse');
    if (!rows.length) return;
    var stageTop = els.stage.getBoundingClientRect().top + 48;
    for (var i = 0; i < rows.length; i++) {
      if (rows[i].getBoundingClientRect().bottom > stageTop) {
        var ch = Number(rows[i].getAttribute('data-ch')) || state.chapter;
        var v = Number(rows[i].getAttribute('data-v')) || 1;
        var changed = (ch !== state.chapter || v !== state.verse);
        state.chapter = ch;
        state.verse = v;
        els.ref.textContent = HHB.bookName() + ' ' + ch + ':' + v;
        if (changed) queuePptSave();
        return;
      }
    }
  }

  function scrollPptToVerse(ch, v) {
    var target = document.getElementById('ppt-v-' + ch + '-' + v);
    if (target && v > 1) {
      els.stage.scrollTop = Math.max(0, target.offsetTop - 44);
    } else {
      els.stage.scrollTop = 0;
    }
    maybeLoadMore();
    syncVisibleRef();
  }

  /* ── 4. 모드 동작 ── */
  function openAt(ch, v, fontStep) {
    if (!HHB.isBookReady()) return;
    var st = HHB.getState();
    state.lang = st.lang;
    state.niqqud = st.niqqud;
    state.blackout = false;
    if (typeof fontStep === 'number' && isFinite(fontStep)) {
      state.fontStep = Math.max(FONT_MIN, Math.min(FONT_MAX, Math.round(fontStep)));
    }
    var total = HHB.getChapterCount();
    ch = Math.max(1, Math.min(total, Number(ch) || st.chapter || 1));
    v = Math.max(1, Math.round(Number(v) || 1));
    state.chapter = ch;
    state.verse = v;
    state.open = true;
    lastTrigger = document.activeElement;

    els.overlay.classList.add('open');
    els.overlay.setAttribute('aria-hidden', 'false');
    els.overlay.setAttribute('data-lang', state.lang);
    document.body.classList.add('ppt-on');
    els.blackout.classList.remove('show');

    applyLayout();
    syncCtrl();
    renderChapters(ch, ch);
    els.stage.scrollTop = 0;

    window.requestAnimationFrame(function () {
      if (state.open) scrollPptToVerse(ch, v);
    });

    try { els.overlay.focus({ preventScroll: true }); } catch (e) { els.overlay.focus(); }
    showCtrl();
    if (wake.enabled) requestWake(); else syncCtrl();
    savePptPosition();
  }

  function open() {
    if (!HHB.isBookReady()) return;
    var pos = topVisibleReaderVerse();
    openAt(pos.ch, pos.v, state.fontStep);
    // 사용자가 PPT 버튼을 눌러 들어올 때는 브라우저 전체화면도 함께 요청해 탭·주소창을 바로 숨긴다.
    // 새로고침 복원은 openAt()을 직접 부르므로 여기(open)에만 둔다 — 사용자 제스처 없는 요청은 브라우저가 거부한다.
    if (!fullscreenElement() && fsRequestFn()) requestFullscreen();
  }

  function close() {
    if (!state.open) return;
    var endCh = state.chapter;
    var endV = state.verse || 1;
    state.open = false;
    els.overlay.classList.remove('open');
    els.overlay.setAttribute('aria-hidden', 'true');
    document.body.classList.remove('ppt-on');
    hideCtrl();
    releaseWake();
    if (fullscreenElement()) exitFullscreen();
    if (saveTimer) { window.clearTimeout(saveTimer); saveTimer = null; }
    if (HHB.isBookReady()) {
      if (typeof HHB.applyExternalPosition === 'function') {
        HHB.applyExternalPosition(endCh, endV);
      } else if (HHB.getState().chapter !== endCh) {
        HHB.setChapterFromExternal(endCh);
      }
    }
    if (typeof HHB.refreshSticky === 'function') HHB.refreshSticky();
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
    savePptPosition();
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
    var prevChapter = state.chapter;
    var prevVerse = state.verse;
    state.niqqud = !state.niqqud;
    HHB.setNiqqud(state.niqqud);
    var prevTop = els.stage.scrollTop;
    syncCtrl();
    renderChapters(state.loadedStart, state.loadedEnd);
    state.chapter = prevChapter;
    state.verse = prevVerse;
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
    state.verse = 1;
    renderChapters(next, next);
    els.stage.scrollTop = 0;
    maybeLoadMore();
    syncVisibleRef();
    savePptPosition();
    pptToast(HHB.bookName() + ' ' + next + '장');
  }

  /* ── 5. 이벤트 연결 (네이티브 연속 스크롤 단일 방식) ── */
  function bindEvents() {
    els.overlay.addEventListener('pointermove', showCtrl);
    els.overlay.addEventListener('pointerdown', function (e) {
      if (e.target && e.target.closest && e.target.closest('#pptCtrl')) return;
      showCtrl();
    }, { passive: true });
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
      else if (act === 'layout') toggleLayout();
      else if (act === 'wake') toggleWake();
      else if (act === 'fullscreen') toggleFullscreen();
      else if (act === 'blackout') setBlackout(!state.blackout);
      else if (act === 'exit') close();
    });

    document.addEventListener('keydown', function (e) {
      if (!state.open) return;
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      var k = e.key;
      showCtrl();

      if (k === 'Escape') { e.preventDefault(); close(); return; }
      if (k === 'b' || k === 'B') { e.preventDefault(); setBlackout(!state.blackout); return; }
      if (k === 'f' || k === 'F') { e.preventDefault(); toggleFullscreen(); return; }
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
      if (k === '[' || k === 'ArrowLeft') { e.preventDefault(); goChapter(-1); return; }
      if (k === ']' || k === 'ArrowRight') { e.preventDefault(); goChapter(1); return; }
      if (k === '+' || k === '=') { e.preventDefault(); changeFont(1); return; }
      if (k === '-' || k === '_') { e.preventDefault(); changeFont(-1); return; }
    });

    // 탭이 다시 보이면 PPT 모드·꺼짐 방지가 켜져 있을 때 Wake Lock을 다시 잡는다
    document.addEventListener('visibilitychange', function () {
      if (!state.open) return;
      if (document.visibilityState === 'hidden') {
        wake.sentinel = null;
      } else if (wake.enabled) {
        requestWake();
      }
    });

    document.addEventListener('fullscreenchange', syncFullBtn);
    document.addEventListener('webkitfullscreenchange', syncFullBtn);

    // 저장된 배치 선택이 없을 때만: 화면 회전·창 크기 변화에 따라 모바일 가로모드 좌우 배치를 자동 적용
    try {
      var lmq = window.matchMedia(LANDSCAPE_MQ);
      var onLandscapeChange = function () {
        if (readStoredLayout()) return;
        if (!state.open) return;
        var ch = state.chapter;
        var v = state.verse || 1;
        applyLayout();
        window.requestAnimationFrame(function () {
          if (state.open) scrollPptToVerse(ch, v);
        });
      };
      if (lmq.addEventListener) lmq.addEventListener('change', onLandscapeChange);
      else if (lmq.addListener) lmq.addListener(onLandscapeChange);
    } catch (e) {}
  }

  /* ── 6. 공개 API ── */
  window.HHBPpt = {
    open: open,
    openAt: openAt,
    close: close,
    isOpen: function () { return state.open; },
    requestWake: requestWake,
    toggleWake: toggleWake,
    toggleFullscreen: toggleFullscreen,
    isFullscreen: function () { return !!fullscreenElement(); },
    getState: function () {
      return {
        open: state.open,
        chapter: state.chapter,
        verse: state.verse,
        fontStep: state.fontStep,
        wakeEnabled: wake.enabled,
        wakeActive: !!wake.sentinel,
        wakePending: wake.pending,
        wakeFailed: wake.failed
      };
    }
  };

  bindEvents();
})();
