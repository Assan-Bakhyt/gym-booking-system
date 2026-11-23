/* QUAT gym · app behaviour · Radmir (week 13)
   1. service worker (PWA)          2. Liquid Glass tab bar: tap, or hold and drag the lens to another tab
   3. dropdown menus (language, account)   4. feels like an app: no pinch zoom, no double tap zoom,
   no keyboard popping up by itself (autofocus only with a mouse, e.g. the barcode field at the desk) */
(function () {
  'use strict';

  if ('serviceWorker' in navigator) {
    addEventListener('load', function () { navigator.serviceWorker.register('/sw.js').catch(function () {}); });
  }

  /* ---------- 2. tab bar with a draggable glass lens ---------- */
  var bar = document.querySelector('.tabbar');
  if (bar) {
    var lens = bar.querySelector('.lens');
    var tabs = Array.prototype.slice.call(bar.querySelectorAll('a'));
    var current = bar.querySelector('a.on');
    var drag = null;

    function place(el, x) {                       // x = finger position, or the center of a tab
      var b = bar.getBoundingClientRect();
      var w = tabs.length ? b.width / tabs.length : 0;
      var left;
      if (typeof x === 'number') {
        left = Math.min(Math.max(x - b.left - w / 2, 6), b.width - w - 6);
      } else if (el) {
        var r = el.getBoundingClientRect();
        left = r.left - b.left + (r.width - w) / 2;
      } else { lens.style.opacity = 0; return; }
      lens.style.opacity = 1;
      lens.style.width = w + 'px';
      lens.style.transform = 'translateX(' + left + 'px)';
    }
    function tabAt(x) {
      for (var i = 0; i < tabs.length; i++) {
        var r = tabs[i].getBoundingClientRect();
        if (x >= r.left && x <= r.right) return tabs[i];
      }
      return null;
    }
    function hover(t) { tabs.forEach(function (a) { a.classList.toggle('hover', a === t); }); }

    bar.classList.add('no-anim');
    place(current);
    requestAnimationFrame(function () { bar.classList.remove('no-anim'); });
    addEventListener('resize', function () { place(current); });

    bar.addEventListener('dragstart', function (e) { e.preventDefault(); });   // a link must not be dragged away
    bar.addEventListener('pointerdown', function (e) {
      if (e.button !== 0) return;
      drag = { x0: e.clientX, moved: false, id: e.pointerId };
      bar.setPointerCapture(e.pointerId);
      bar.classList.add('pressing');
      place(null, e.clientX);
      hover(tabAt(e.clientX));
    });
    bar.addEventListener('pointermove', function (e) {
      if (!drag) return;
      if (Math.abs(e.clientX - drag.x0) > 6) drag.moved = true;
      place(null, e.clientX);
      hover(tabAt(e.clientX));
    });
    function end(e, cancel) {
      if (!drag) return;
      var t = cancel ? null : tabAt(e.clientX);
      bar.classList.remove('pressing');
      hover(null);
      drag = null;
      if (t && t !== current) {
        place(t);
        tabs.forEach(function (a) { a.classList.toggle('on', a === t); });
        current = t;
        setTimeout(function () { location.href = t.href; }, 140);   // let the lens arrive first
      } else {
        place(current);
      }
    }
    bar.addEventListener('pointerup', function (e) { end(e, false); });
    bar.addEventListener('pointercancel', function (e) { end(e, true); });
    // pointer events already navigate; the normal click stays for the keyboard (Enter on a focused tab)
    bar.addEventListener('click', function (e) { if (e.detail > 0) e.preventDefault(); });
  }

  /* ---------- 3. dropdown menus ---------- */
  var menus = Array.prototype.slice.call(document.querySelectorAll('details.menu'));
  menus.forEach(function (m) {
    m.addEventListener('toggle', function () {
      if (m.open) menus.forEach(function (o) { if (o !== m) o.open = false; });
    });
  });
  document.addEventListener('click', function (e) {
    menus.forEach(function (m) { if (m.open && !m.contains(e.target)) m.open = false; });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') menus.forEach(function (m) { m.open = false; });
  });

  /* ---------- 4. app feeling ---------- */
  ['gesturestart', 'gesturechange'].forEach(function (ev) {          // iOS pinch zoom
    document.addEventListener(ev, function (e) { e.preventDefault(); }, { passive: false });
  });
  document.addEventListener('touchmove', function (e) {               // pinch with two fingers
    if (e.touches && e.touches.length > 1) e.preventDefault();
  }, { passive: false });
  var lastTouch = 0;                                                  // double tap zoom
  document.addEventListener('touchend', function (e) {
    var now = Date.now();
    if (now - lastTouch < 300 && !e.target.closest('input,textarea,select')) e.preventDefault();
    lastTouch = now;
  }, { passive: false });

  if (matchMedia('(pointer: fine)').matches) {                       // keyboard opens only on a computer
    var f = document.querySelector('[data-autofocus-desktop]');
    if (f) f.focus();
  }
})();
