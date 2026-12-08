/* Links Template Lab controller — 3 content variants (Video, Bonuses, Instructions),
   Dot Grid backdrop + 4 redesigned floating icon styles (keys 1-4). */
(function () {
  'use strict';

  var VARIANTS = [
    { id: 'video', name: 'Video Showcase' },
    { id: 'bonuses', name: 'Links for Bonuses' },
    { id: 'instructions', name: 'Instructions List' },
  ];

  var FLOATS = [
    { id: 'glass', label: '1 · Glass Tiles', desc: 'Frosted dark-glass squircles with cinema & 3D icons — tint & morph on hover.' },
    { id: 'tags', label: '2 · Video Tags', desc: 'Tactile micro-capsules (4K, REC, 60FPS, 3D, LUT, SFX) drifting over Dot Grid.' },
    { id: 'keys', label: '3 · Keyframes', desc: 'Motion-design keyframe diamonds, glowing rings & play prisms.' },
    { id: 'frames', label: '4 · Mini Frames', desc: 'Drifting miniature video stills with glowing edges — draggable with physics.' },
    { id: 'caps', label: '5 · Keycaps', desc: 'Tactile 3D editor keycaps (J/K/L, cut, play, cmd) with backlit legends.' },
  ];

  var THEMES = [
    { id: 'cyan', label: 'Cyan', dot: '#19D3FB' },
    { id: 'mint', label: 'Mint', dot: '#57E89A' },
    { id: 'ember', label: 'Ember', dot: '#FF8A3D' },
  ];

  var VIEWS = [
    { id: 'both', label: 'Both' },
    { id: 'phone', label: 'Phone' },
    { id: 'desk', label: 'Desktop' },
  ];

  var DESK = { w: 1280, h: 860 };
  var PHONE = { w: 390, h: 844 };

  var $ = function (s) { return document.querySelector(s); };
  var round = 0;

  function readState() {
    var q = new URLSearchParams(location.hash.slice(1));
    var v = q.get('v');
    if (!VARIANTS.some(function (x) { return x.id === v; })) v = 'video';
    var fl = q.get('float');
    if (!FLOATS.some(function (x) { return x.id === fl; })) fl = 'glass';
    var t = q.get('theme');
    if (!THEMES.some(function (x) { return x.id === t; })) t = 'cyan';
    var view = q.get('view');
    if (!VIEWS.some(function (x) { return x.id === view; })) view = 'both';
    return { v: v, float: fl, theme: t, view: view };
  }

  var st = readState();

  function writeHash() {
    var q = new URLSearchParams({ v: st.v, float: st.float, theme: st.theme });
    if (st.view !== 'both') q.set('view', st.view);
    var next = q.toString();
    if (location.hash.slice(1) !== next) location.hash = next;
  }

  function renderControls() {
    var curF = FLOATS.filter(function (x) { return x.id === st.float; })[0];

    var tabs = $('#tabs');
    tabs.innerHTML = '';
    VARIANTS.forEach(function (v) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'lt-tab';
      b.setAttribute('role', 'tab');
      b.setAttribute('aria-selected', String(v.id === st.v));
      b.dataset.variant = v.id;
      b.textContent = v.name;
      b.addEventListener('click', function () {
        if (st.v !== v.id) { st.v = v.id; go(); }
      });
      tabs.appendChild(b);
    });

    var fSeg = $('#float-seg');
    fSeg.innerHTML = '';
    FLOATS.forEach(function (fl) {
      var b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('aria-pressed', String(fl.id === st.float));
      b.dataset.float = fl.id;
      b.textContent = fl.label;
      b.addEventListener('click', function () {
        if (st.float !== fl.id) { st.float = fl.id; go(); }
      });
      fSeg.appendChild(b);
    });

    $('#desc').textContent = curF.desc;
    $('#open-full').href = 'page.html?v=' + encodeURIComponent(st.v) +
      '&float=' + encodeURIComponent(st.float) +
      '&theme=' + encodeURIComponent(st.theme);

    var themesEl = $('#themes');
    themesEl.innerHTML = '';
    THEMES.forEach(function (t) {
      var b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('aria-pressed', String(t.id === st.theme));
      b.dataset.theme = t.id;
      b.innerHTML = '<span class="lt-dot" style="background:' + t.dot + '"></span>' + t.label;
      b.addEventListener('click', function () {
        if (st.theme !== t.id) { st.theme = t.id; go(); }
      });
      themesEl.appendChild(b);
    });

    var viewsEl = $('#views');
    viewsEl.innerHTML = '';
    VIEWS.forEach(function (vw) {
      var b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('aria-pressed', String(vw.id === st.view));
      b.dataset.view = vw.id;
      b.textContent = vw.label;
      b.addEventListener('click', function () {
        if (st.view !== vw.id) {
          st.view = vw.id;
          writeHash();
          renderControls();
          applyView();
        }
      });
      viewsEl.appendChild(b);
    });
  }

  function applyView() {
    $('#dev-desk').hidden = st.view === 'phone';
    $('#dev-phone').hidden = st.view === 'desk';
    fit();
  }

  function frameUrl(device) {
    return 'page.html?v=' + encodeURIComponent(st.v) +
      '&float=' + encodeURIComponent(st.float) +
      '&theme=' + encodeURIComponent(st.theme) +
      '&d=' + device +
      '&r=' + round;
  }

  function sizeFrame(fig, dim, scale) {
    var box = fig.querySelector('.lt-dev-box');
    var ifr = fig.querySelector('iframe');
    box.style.width = Math.round(dim.w * scale) + 'px';
    box.style.height = Math.round(dim.h * scale) + 'px';
    ifr.style.width = dim.w + 'px';
    ifr.style.height = dim.h + 'px';
    ifr.style.transform = 'scale(' + scale + ')';
  }

  function fit() {
    var stage = $('#stage');
    var cs = getComputedStyle(stage);
    var W = Math.max(320, stage.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight));
    var H = Math.max(380, stage.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom) - 26);

    if (st.view === 'phone') {
      var sp = Math.min(1, H / PHONE.h, W / PHONE.w);
      sizeFrame($('#dev-phone'), PHONE, sp);
    } else if (st.view === 'desk') {
      var sd = Math.min(1, H / DESK.h, W / DESK.w);
      sizeFrame($('#dev-desk'), DESK, sd);
    } else {
      var gap = 26;
      var aspectSum = (DESK.w / DESK.h) + (PHONE.w / PHONE.h);
      var targetH = Math.min(H, (W - gap) / aspectSum);
      targetH = Math.max(380, targetH);
      sizeFrame($('#dev-desk'), DESK, targetH / DESK.h);
      sizeFrame($('#dev-phone'), PHONE, targetH / PHONE.h);
    }
  }

  function go() {
    round++;
    writeHash();
    renderControls();
    applyView();
    $('#f-desk').src = frameUrl('desk');
    $('#f-phone').src = frameUrl('phone');
  }

  document.addEventListener('keydown', function (e) {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    var idx = parseInt(e.key, 10) - 1;
    if (idx >= 0 && idx < FLOATS.length) {
      if (st.float !== FLOATS[idx].id) { st.float = FLOATS[idx].id; go(); }
    }
  });

  window.addEventListener('resize', fit);
  window.addEventListener('hashchange', function () {
    st = readState();
    go();
  });

  go();
})();
