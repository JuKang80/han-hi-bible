/* 한·히 대조 성경 — 교회 TV/프로젝터용 PPT 모드 (ppt.js)
   Requires window.HHB from app.js (loaded first, both deferred).
   All dynamic text is written with textContent; no HTML-string injection for data. */
(function () {
  'use strict';

  var HHB = window.HHB;
  if (!HHB) return;

  function $(id) { return document.getElementById(id); }

  var overlay = $('pptOverlay');
  var stage = $('pptStage');
  var holder = $('pptHolder');
  var slide = $('pptSlide');
  var refEl = $('pptRef');
  var pageEl = $('pptPage');
  var ctrl = $('pptCtrl');
  var blackout = $('pptBlackout');
  var toastEl = $('pptToast');
  var zonePrev = $('pptZonePrev');
  var zoneNext = $('pptZoneNext');

  var PPT_CTRL_MS = 2500;
  var isOpenState = false;
  var per = 2;
  var lang = 'both';
  var niqqud = true;
  var blackoutOn = false;
  var chapter = 1;
  var idx = 0;
  var ctrlTimer = null;
  var toastTimer = null;
  var lastTrigger = null;

  function chunk(verses, n) {
    var out = [];
    for (var i = 0; i < verses.length; i += n) out.push(verses.slice(i, i + n));
    return out;
  }

  function langName(l) {
    return l === 'ko' ? '한글만' : (l === 'he' ? '히브리어만' : '한글+히브리어');
  }

  function showCtrl() {
    if (!isOpenState) return;
    ctrl.classList.add('show');
    overlay.classList.add('ctrl-on');
    if (ctrlTimer) window.clearTimeout(ctrlTimer);
    ctrlTimer = window.setTimeout(hideCtrl, PPT_CTRL_MS);
  }
  function hideCtrl() {
    if (ctrlTimer) { window.clearTimeout(ctrlTimer); ctrlTimer = null; }
    ctrl.classList.remove('show');
    overlay.classList.remove('ctrl-on');
  }
  function pptToast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    if (toastTimer) window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () { toastEl.classList.remove('show'); }, 1300);
  }

  function syncCtrl() {
    var i, arr;
    arr = ctrl.querySelectorAll('button[data-ppt="per"]');
    for (i = 0; i < arr.length; i++) {
      var pon = Number(arr[i].getAttribute('data-val')) === per;
      arr[i].classList.toggle('on', pon);
      arr[i].setAttribute('aria-pressed', pon ? 'true' : 'false');
    }
    arr = ctrl.querySelectorAll('button[data-ppt="lang"]');
    for (i = 0; i < arr.length; i++) {
      var lon = arr[i].getAttribute('data-val') === lang;
      arr[i].classList.toggle('on', lon);
      arr[i].setAttribute('aria-pressed', lon ? 'true' : 'false');
    }
    var nq = $('pptNiq');
    if (nq) {
      nq.textContent = '니쿠드 ' + (niqqud ? 'ON' : 'OFF');
      nq.classList.toggle('on', niqqud);
      nq.setAttribute('aria-pressed', niqqud ? 'true' : 'false');
    }
    var dk = $('pptDark');
    if (dk) {
      dk.classList.toggle('on', blackoutOn);
      dk.setAttribute('aria-pressed', blackoutOn ? 'true' : 'false');
    }
  }

  /* 화면을 가장 크게 채우면서 절대 넘치지 않는 글자 크기를 이진 탐색으로 찾는다. */
  function fitSlide() {
    if (!isOpenState) return;
    var W = holder.clientWidth;
    var H = holder.clientHeight;
    if (W < 24 || H < 24) return;
    var lo = 4, hi = 300, best = lo, i;
    for (i = 0; i < 24; i++) {
      var mid = (lo + hi) / 2;
      slide.style.fontSize = mid.toFixed(2) + 'px';
      var rh = slide.getBoundingClientRect().height;
      if (rh <= H + 0.25 && slide.scrollWidth <= slide.clientWidth + 1) { best = mid; lo = mid; }
      else hi = mid;
    }
    best = Math.max(4, Math.floor(best * 2) / 2);
    slide.style.fontSize = best.toFixed(1) + 'px';
    for (i = 0; i < 40; i++) {
      if (slide.getBoundingClientRect().height <= H + 0.25 && slide.scrollWidth <= slide.clientWidth + 1) break;
      best -= 0.5;
      if (best < 4) best = 4;
      slide.style.fontSize = best.toFixed(1) + 'px';
    }
  }

  function render() {
    var cd = HHB.getChapterData(chapter);
    if (!cd) return;
    var slides = chunk(cd.verses, per);
    if (idx < 0) idx = 0;
    if (idx > slides.length - 1) idx = slides.length - 1;
    var vs = slides[idx];
    if (!vs) return;

    var frag = document.createDocumentFragment();
    for (var i = 0; i < vs.length; i++) {
      var vr = vs[i];
      var row = document.createElement('div');
      row.className = 'ppt-verse';
      row.setAttribute('data-v', String(vr.v));

      var num = document.createElement('span');
      num.className = 'ppt-vnum';
      num.setAttribute('aria-hidden', 'true');
      num.textContent = String(vr.v);

      var ko = document.createElement('p');
      ko.className = 'ppt-ko';
      ko.setAttribute('lang', 'ko');
      if (vr.ko_omitted || typeof vr.ko !== 'string') {
        ko.classList.add('omitted-note');
        ko.textContent = vr.ko_note || '개역한글(1961)에 수록되지 않은 절입니다.';
      } else {
        ko.textContent = vr.ko;
      }

      var he = document.createElement('p');
      he.className = 'ppt-he';
      he.setAttribute('lang', 'he');
      he.setAttribute('dir', 'rtl');
      he.textContent = niqqud ? vr.he : HHB.stripNiqqud(vr.he);

      row.appendChild(num);
      row.appendChild(ko);
      row.appendChild(he);
      frag.appendChild(row);
    }

    slide.textContent = '';
    slide.appendChild(frag);
    slide.setAttribute('data-lang', lang);
    overlay.setAttribute('data-lang', lang);

    var first = vs[0].v, last = vs[vs.length - 1].v;
    refEl.textContent = HHB.bookName() + ' ' + chapter + ':' + first + (last !== first ? '–' + last : '');
    pageEl.textContent = (idx + 1) + '/' + slides.length;
    fitSlide();
  }

  function topVisibleVerse() {
    try {
      var rows = document.querySelectorAll('#verseList .verse');
      if (!rows.length) return 1;
      var hdr = document.getElementById('topbar');
      var cols = document.getElementById('colheads');
      var line = (hdr ? hdr.getBoundingClientRect().bottom : 0) + (cols && window.getComputedStyle(cols).display !== 'none' ? cols.offsetHeight : 0) + 8;
      for (var i = 0; i < rows.length; i++) {
        if (rows[i].getBoundingClientRect().bottom > line) {
          return Number(rows[i].getAttribute('data-v')) || 1;
        }
      }
      return Number(rows[rows.length - 1].getAttribute('data-v')) || 1;
    } catch (e) { return 1; }
  }

  function open() {
    if (!HHB.isBookReady()) return;
    var st = HHB.getState();
    lang = st.lang;
    niqqud = st.niqqud;
    chapter = st.chapter;
    blackoutOn = false;
    var startV = topVisibleVerse();
    per = (startV >= 1) ? per : per;
    idx = Math.floor((startV - 1) / per);
    isOpenState = true;
    lastTrigger = document.activeElement;

    overlay.classList.add('open');
    overlay.setAttribute('aria-hidden', 'false');
    overlay.setAttribute('data-lang', lang);
    document.body.classList.add('ppt-on');
    blackout.classList.remove('show');

    syncCtrl();
    render();
    try { overlay.focus({ preventScroll: true }); } catch (e) { overlay.focus(); }
    showCtrl();
  }

  function close() {
    if (!isOpenState) return;
    isOpenState = false;
    overlay.classList.remove('open');
    overlay.setAttribute('aria-hidden', 'true');
    overlay.classList.remove('ctrl-on');
    document.body.classList.remove('ppt-on');
    hideCtrl();
    if (HHB.isBookReady() && HHB.getState().chapter !== chapter) {
      HHB.setChapterFromExternal(chapter);
    }
    if (lastTrigger && typeof lastTrigger.focus === 'function') {
      try { lastTrigger.focus({ preventScroll: true }); } catch (e) {}
    }
  }

  function setBlackout(on) {
    blackoutOn = !!on;
    blackout.classList.toggle('show', blackoutOn);
    syncCtrl();
    pptToast(blackoutOn ? '암전 (B로 다시 켜기)' : '화면 표시');
  }

  function setPer(n) {
    if ([1, 2, 3, 4].indexOf(n) < 0) return;
    var cd = HHB.getChapterData(chapter);
    if (!cd) return;
    var slides = chunk(cd.verses, per);
    var vs = slides[idx] || slides[0];
    var firstV = vs && vs.length ? vs[0].v : 1;
    per = n;
    var curSlides = chunk(cd.verses, per);
    idx = Math.max(0, Math.min(curSlides.length - 1, Math.floor((firstV - 1) / per)));
    syncCtrl();
    render();
    pptToast('한 화면 ' + n + '절');
  }

  function setLang(l) {
    if (['both', 'ko', 'he'].indexOf(l) < 0) return;
    lang = l;
    HHB.setLang(l);
    overlay.setAttribute('data-lang', lang);
    syncCtrl();
    render();
    pptToast(langName(l));
  }

  function toggleNiq() {
    niqqud = !niqqud;
    HHB.setNiqqud(niqqud);
    syncCtrl();
    render();
    pptToast('니쿠드 ' + (niqqud ? '표시' : '숨김'));
  }

  function go(delta) {
    var cd = HHB.getChapterData(chapter);
    if (!cd) return;
    var slides = chunk(cd.verses, per);
    var n = idx + delta;
    if (n < 0) {
      if (chapter > 1) {
        chapter -= 1;
        var prevSlides = chunk(HHB.getChapterData(chapter).verses, per);
        idx = prevSlides.length - 1;
        render();
        pptToast('마태복음 ' + chapter + '장');
      }
      return;
    }
    if (n > slides.length - 1) {
      if (chapter < HHB.getChapterCount()) {
        chapter += 1;
        idx = 0;
        render();
        pptToast('마태복음 ' + chapter + '장');
      }
      return;
    }
    idx = n;
    render();
  }

  function goChapter(delta) {
    var total = HHB.getChapterCount();
    var next = Math.max(1, Math.min(total, chapter + delta));
    if (next === chapter) {
      pptToast(delta > 0 ? '마지막 장입니다' : '첫 장입니다');
      return;
    }
    chapter = next;
    idx = 0;
    render();
    pptToast('마태복음 ' + chapter + '장');
  }

  /* ── 이벤트 ── */
  overlay.addEventListener('pointermove', showCtrl);
  overlay.addEventListener('pointerdown', showCtrl);

  zonePrev.addEventListener('click', function () { go(-1); showCtrl(); });
  zoneNext.addEventListener('click', function () { go(1); showCtrl(); });

  blackout.addEventListener('click', function () { setBlackout(false); });

  ctrl.addEventListener('click', function (e) {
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
    else if (act === 'blackout') setBlackout(!blackoutOn);
    else if (act === 'exit') close();
  });

  document.addEventListener('keydown', function (e) {
    if (!isOpenState) return;
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    var k = e.key;

    if (k === 'Escape') { e.preventDefault(); close(); return; }
    if (k === 'b' || k === 'B') { e.preventDefault(); setBlackout(!blackoutOn); showCtrl(); return; }
    if (k === 'ArrowRight' || k === ' ' || k === 'Spacebar' || k === 'PageDown' || k === 'ArrowDown') {
      e.preventDefault(); go(1); showCtrl(); return;
    }
    if (k === 'ArrowLeft' || k === 'PageUp' || k === 'ArrowUp') {
      e.preventDefault(); go(-1); showCtrl(); return;
    }
    if (k === 'Home') { e.preventDefault(); idx = 0; render(); showCtrl(); return; }
    if (k === 'End') {
      e.preventDefault();
      var cd = HHB.getChapterData(chapter);
      if (cd) { idx = chunk(cd.verses, per).length - 1; render(); }
      showCtrl();
      return;
    }
    if (k === '1' || k === '2' || k === '3' || k === '4') {
      e.preventDefault(); setPer(Number(k)); showCtrl(); return;
    }
    if (k === '[') { e.preventDefault(); goChapter(-1); showCtrl(); return; }
    if (k === ']') { e.preventDefault(); goChapter(1); showCtrl(); return; }
  });

  window.addEventListener('resize', function () { if (isOpenState) fitSlide(); });
  document.addEventListener('fullscreenchange', function () { if (isOpenState) window.setTimeout(fitSlide, 60); });
  document.addEventListener('webkitfullscreenchange', function () { if (isOpenState) window.setTimeout(fitSlide, 60); });
  if (document.fonts && document.fonts.ready && document.fonts.ready.then) {
    document.fonts.ready.then(function () { if (isOpenState) fitSlide(); });
  }

  window.HHBPpt = {
    open: open,
    close: close,
    isOpen: function () { return isOpenState; }
  };
})();
