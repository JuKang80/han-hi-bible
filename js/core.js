/* 한·히 대조 성경 — 공용 상수와 DOM 도우미 (core.js)
   app.js · ppt.js보다 먼저 불러오며 window.HHBCore로 노출합니다.
   동적 텍스트는 textContent와 텍스트 노드로만 기록합니다. */
(function () {
  'use strict';

  /* 니쿠드(히브리어 조합 부호)만 제거하고 마카프(U+05BE)·소프 파수크(U+05C3)는 남긴다. */
  var HE_MARKS_RE = /[\u0591-\u05BD\u05BF\u05C1\u05C2\u05C4\u05C5\u05C7]/g;
  var LANGS = ['both', 'ko', 'he'];
  var LANG_LABELS = { both: '한글+히브리어', ko: '한글만', he: '히브리어만' };
  var OMITTED_KO_NOTE = '개역한글(1961)에 수록되지 않은 절입니다.';
  var OMITTED_HE_NOTE = '히브리어 WLC(4.20)에 수록되지 않은 절입니다.';

  function byId(id) {
    return document.getElementById(id);
  }

  function stripNiqqud(text) {
    return String(text).replace(HE_MARKS_RE, '');
  }

  function langLabel(lang) {
    return LANG_LABELS[lang] || LANG_LABELS.both;
  }

  /* 한국어 조사 '로/으로' 선택: 마지막 글자에 받침이 없거나 ㄹ 받침이면 '로', 그 밖의 받침이면 '으로' */
  function withRo(word) {
    var s = String(word);
    var ch = s.charAt(s.length - 1);
    var code = ch.charCodeAt(0);
    if (code >= 0xAC00 && code <= 0xD7A3) {
      var jong = (code - 0xAC00) % 28;
      return s + (jong === 0 || jong === 8 ? '로' : '으로');
    }
    return s + '로';
  }

  function chunk(list, size) {
    var out = [];
    for (var i = 0; i < list.length; i += size) out.push(list.slice(i, i + size));
    return out;
  }

  function appendChildren(node, children) {
    if (!children) return node;
    var list = Array.isArray(children) ? children : [children];
    for (var i = 0; i < list.length; i++) {
      var child = list[i];
      if (child === null || child === undefined || child === false) continue;
      node.appendChild(typeof child === 'string' ? document.createTextNode(child) : child);
    }
    return node;
  }

  /* 엘리먼트 생성: { className, text, ...속성 } + 자식 노드/문자열 */
  function el(tag, attrs, children) {
    var node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (key) {
        var value = attrs[key];
        if (value === null || value === undefined || value === false) return;
        if (key === 'className') node.className = value;
        else if (key === 'text') node.textContent = value;
        else node.setAttribute(key, value === true ? '' : String(value));
      });
    }
    return appendChildren(node, children);
  }

  /* 리더(.ko/.he)와 PPT(.ppt-ko/.ppt-he)가 함께 쓰는 절 본문 문단 */
  function verseLines(verse, options) {
    var ko = document.createElement('p');
    ko.className = options.koClass;
    ko.setAttribute('lang', 'ko');
    if (verse.ko_omitted || typeof verse.ko !== 'string') {
      ko.classList.add('omitted-note');
      ko.textContent = verse.ko_note || OMITTED_KO_NOTE;
    } else {
      ko.textContent = verse.ko;
    }

    var he = document.createElement('p');
    he.className = options.heClass;
    if (verse.he_omitted || typeof verse.he !== 'string') {
      he.classList.add('omitted-note');
      he.setAttribute('lang', 'ko');
      he.textContent = verse.he_note || OMITTED_HE_NOTE;
    } else {
      he.setAttribute('lang', 'he');
      he.setAttribute('dir', 'rtl');
      he.textContent = options.niqqud ? verse.he : stripNiqqud(verse.he);
    }

    return { ko: ko, he: he };
  }

  /* 토스트 알림: node에 메시지를 띄우고 duration(ms) 뒤 숨긴다. */
  function createToast(node, duration) {
    var timer = null;
    return function (message) {
      if (!node) return;
      node.textContent = message;
      node.classList.add('show');
      if (timer) window.clearTimeout(timer);
      timer = window.setTimeout(function () { node.classList.remove('show'); }, duration);
    };
  }

  function isDisplayed(node) {
    try { return !!node && window.getComputedStyle(node).display !== 'none'; } catch (e) { return false; }
  }

  window.HHBCore = {
    LANGS: LANGS,
    OMITTED_KO_NOTE: OMITTED_KO_NOTE,
    OMITTED_HE_NOTE: OMITTED_HE_NOTE,
    byId: byId,
    stripNiqqud: stripNiqqud,
    langLabel: langLabel,
    withRo: withRo,
    chunk: chunk,
    el: el,
    verseLines: verseLines,
    createToast: createToast,
    isDisplayed: isDisplayed
  };
})();
