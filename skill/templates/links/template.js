/* Links Template Runtime — Original creators.build/links design across 3 variants
   (video, bonuses, instructions) with 5 clean background effects replacing flying icons:
   aura | grid | type | bokeh | clean. Opens directly from file://. */
(function () {
  'use strict';

  var DATA = window.LINKS_TEMPLATE_DATA;
  if (!DATA) return;

  var params = new URLSearchParams(location.search);
  var cfgDefaults = DATA.config || {};
  var rawVariant = params.get('v') || cfgDefaults.variant || document.body.dataset.variant || 'video';
  var rawTheme = params.get('theme') || cfgDefaults.theme || document.body.dataset.theme || 'cyan';
  var rawFloat = params.get('float') || cfgDefaults.float || document.body.dataset.float || 'glass';
  var VARIANT = ['video', 'bonuses', 'instructions'].indexOf(rawVariant) >= 0 ? rawVariant : 'video';
  var THEME = (DATA.themes && DATA.themes[rawTheme]) || ['cyan', 'mint', 'ember'].indexOf(rawTheme) >= 0 ? rawTheme : 'cyan';
  var FLOAT = ['glass', 'tags', 'keys', 'frames', 'caps'].indexOf(rawFloat) >= 0 ? rawFloat : 'glass';

  document.body.dataset.variant = VARIANT;
  document.body.dataset.theme = THEME;
  document.body.dataset.float = FLOAT;

  if (DATA.customTheme) {
    var ct = DATA.customTheme;
    var themeStyle = document.body.style;
    if (ct.accent) themeStyle.setProperty('--accent', ct.accent);
    if (ct.brand) themeStyle.setProperty('--brand', ct.brand);
    if (ct.skyMid) themeStyle.setProperty('--sky-mid', ct.skyMid);
    if (ct.glow) themeStyle.setProperty('--glow', ct.glow);
  }
  if (DATA.brand) {
    var autoTitle = ((DATA.brand.topLine || '') + ' ' + (DATA.brand.bottomLine || '')).trim();
    if (DATA.brand.pageTitle) document.title = DATA.brand.pageTitle;
    else if (autoTitle) document.title = autoTitle + ' · Links';
  }

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  /* ── Crisp inline SVG icons ─────────────────────────────────────────────────────────────────────── */
  var ICONS = {
    play: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5.14v13.72a1 1 0 0 0 1.52.85l11.14-6.86a1 1 0 0 0 0-1.7L9.52 4.29A1 1 0 0 0 8 5.14Z"/></svg>',
    youtube: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.5 12 3.5 12 3.5s-7.5 0-9.4.6A3 3 0 0 0 .5 6.2 31.4 31.4 0 0 0 0 12a31.4 31.4 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.6 9.4.6 9.4.6s7.5 0 9.4-.6a3 3 0 0 0 2.1-2.1A31.4 31.4 0 0 0 24 12a31.4 31.4 0 0 0-.5-5.8ZM9.6 15.6V8.4l6.3 3.6-6.3 3.6Z"/></svg>',
    instagram: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.5" cy="6.5" r="1.1" fill="currentColor" stroke="none"/></svg>',
    x: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231 5.45-6.231Zm-1.161 17.52h1.833L7.084 4.126H5.117L17.083 19.77Z"/></svg>',
    tiktok: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M19.59 6.69a4.83 4.83 0 0 1-3.77-4.25V2h-3.45v13.67a2.89 2.89 0 0 1-2.88 2.5 2.89 2.89 0 0 1-2.89-2.89 2.89 2.89 0 0 1 2.89-2.89c.28 0 .54.04.79.1v-3.5a6.37 6.37 0 0 0-.79-.05A6.34 6.34 0 0 0 3.15 15a6.34 6.34 0 0 0 6.34 6.34 6.34 6.34 0 0 0 6.34-6.34V8.86a8.26 8.26 0 0 0 4.76 1.5v-3.4a4.85 4.85 0 0 1-1-.27Z"/></svg>',
    mail: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="4.5" width="19" height="15" rx="3"/><path d="m4 7 8 6 8-6"/></svg>',
    gift: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13"/><path d="M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7"/><path d="M7.5 8a2.5 2.5 0 0 1 0-5C10 3 12 8 12 8s2-5 4.5-5a2.5 2.5 0 0 1 0 5"/></svg>',
    tag: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42l-8.704-8.704Z"/><circle cx="7.5" cy="7.5" r="1.4" fill="currentColor" stroke="none"/></svg>',
    sparkles: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M11.5 2.5 13.7 8.8l6.3 2.2-6.3 2.2-2.2 6.3-2.2-6.3L3 11l6.3-2.2 2.2-6.3ZM19 15.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9.9-2.6Z"/></svg>',
    music: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>',
    bolt: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M13.5 2 4 13.5h6.6L9.8 22 20 10.5h-6.6L13.5 2Z"/></svg>',
    rocket: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09Z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2Z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/></svg>',
    copy: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2.5"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>',
    film: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="4.5" width="19" height="15" rx="2.5"/><path d="M7 4.5v15M17 4.5v15M2.5 12h19"/></svg>',
    clapper: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 11v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8H4Z"/><path d="m4 11-.8-3.4A2 2 0 0 1 4.7 5.2L17.9 2.2a2 2 0 0 1 2.4 1.5l.7 3.1-17 4.2Z"/><path d="m8.5 4.3 2.5 3.4M14 3.1l2.5 3.4"/></svg>',
    cube: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2.5 20.5 7v10L12 21.5 3.5 17V7L12 2.5Z"/><path d="M12 21.5V12M20.5 7 12 12 3.5 7"/></svg>',
    aperture: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"/><path d="m14.3 8 5.7 9.9M9.7 8h11.4M7.4 12 13.1 2.1M9.7 16 4 6.1M14.3 16H2.9M16.6 12l-5.7 9.9"/></svg>',
    wave: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round"><path d="M3 12h2M7 8v8M11 5v14M15 8v8M19 10v4"/></svg>',
    layers: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3 9 4.5-9 4.5-9-4.5L12 3Z"/><path d="m3 12 9 4.5 9-4.5"/><path d="m3 16.5 9 4.5 9-4.5"/></svg>',
    keyDiamond: '<svg viewBox="0 0 36 36" fill="none"><rect x="7" y="7" width="22" height="22" rx="4.5" transform="rotate(45 18 18)" fill="currentColor" fill-opacity="0.16" stroke="currentColor" stroke-width="1.8"/><rect x="13" y="13" width="10" height="10" rx="2" transform="rotate(45 18 18)" fill="currentColor"/></svg>',
    keyRing: '<svg viewBox="0 0 36 36" fill="none"><circle cx="18" cy="18" r="12.5" stroke="currentColor" stroke-width="1.8" stroke-opacity="0.85"/><circle cx="18" cy="18" r="5" fill="currentColor" fill-opacity="0.28" stroke="currentColor" stroke-width="1.5"/></svg>',
    keyTri: '<svg viewBox="0 0 36 36" fill="none"><path d="M11 8.6c0-1.6 1.7-2.6 3.1-1.8l14.6 8.4c1.4.8 1.4 2.8 0 3.6l-14.6 8.4c-1.4.8-3.1-.2-3.1-1.8V8.6Z" fill="currentColor" fill-opacity="0.18" stroke="currentColor" stroke-width="1.8"/></svg>',
    keyStar: '<svg viewBox="0 0 36 36" fill="none"><path d="M18 4 21.4 14.6 32 18 21.4 21.4 18 32 14.6 21.4 4 18 14.6 14.6 18 4Z" fill="currentColor" fill-opacity="0.2" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>',
    linkedin: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M19 3a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h14Zm-.5 15.5v-5.3a3.26 3.26 0 0 0-3.26-3.26c-.85 0-1.84.52-2.28 1.3v-1.11h-2.79v8.37h2.79v-4.93c0-.77.62-1.4 1.39-1.4a1.4 1.4 0 0 1 1.4 1.4v4.93h2.75ZM6.88 8.56a1.68 1.68 0 0 0 1.68-1.68c0-.93-.75-1.69-1.68-1.69a1.69 1.69 0 0 0-1.69 1.69c0 .93.76 1.68 1.69 1.68Zm1.39 9.94v-8.37H5.5v8.37h2.77Z"/></svg>',
    threads: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12a7 7 0 1 0-2.5 5.4"/><path d="M16.2 12c0-2.4-1.5-4-4-4-2.1 0-3.7 1.3-3.7 3.2 0 1.7 1.3 2.9 3.2 2.9 2.2 0 3.7-1.4 3.7-3.6 0-3.3 2.5-2.6 2.8.8.2 2-.6 3.7-2.2 4.5"/></svg>',
    github: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C6.48 2 2 6.58 2 12.26c0 4.54 2.86 8.39 6.84 9.75.5.1.68-.22.68-.49 0-.24-.01-1.05-.01-1.91-2.78.62-3.37-1.21-3.37-1.21-.46-1.18-1.11-1.49-1.11-1.49-.91-.64.07-.62.07-.62 1 .07 1.53 1.05 1.53 1.05.9 1.57 2.35 1.12 2.92.85.09-.66.35-1.12.63-1.37-2.22-.26-4.55-1.14-4.55-5.06 0-1.12.39-2.03 1.03-2.75-.1-.26-.45-1.3.1-2.71 0 0 .84-.28 2.75 1.05a9.3 9.3 0 0 1 5 0c1.91-1.33 2.75-1.05 2.75-1.05.55 1.41.2 2.45.1 2.71.64.72 1.03 1.63 1.03 2.75 0 3.93-2.34 4.8-4.57 5.05.36.32.68.94.68 1.9 0 1.37-.01 2.48-.01 2.82 0 .27.18.6.69.49A10.27 10.27 0 0 0 22 12.26C22 6.58 17.52 2 12 2Z"/></svg>',
    globe: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19M12 2.5a14.5 14.5 0 0 1 0 19M12 2.5a14.5 14.5 0 0 0 0 19"/></svg>',
    link: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>',
    book: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2Z"/></svg>',
    discord: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M20.32 4.37a19.8 19.8 0 0 0-4.89-1.52.07.07 0 0 0-.08.04c-.21.38-.44.87-.61 1.26a18.27 18.27 0 0 0-5.48 0 12.6 12.6 0 0 0-.62-1.26.08.08 0 0 0-.08-.04A19.74 19.74 0 0 0 3.68 4.37a.07.07 0 0 0-.03.03C.53 9.05-.32 13.58.1 18.06a.08.08 0 0 0 .03.05 19.9 19.9 0 0 0 5.99 3.03.08.08 0 0 0 .09-.03c.46-.63.87-1.3 1.22-2a.08.08 0 0 0-.04-.11 13.1 13.1 0 0 1-1.87-.9.08.08 0 0 1-.01-.13c.13-.09.25-.19.37-.29a.07.07 0 0 1 .08-.01c3.93 1.79 8.18 1.79 12.06 0a.07.07 0 0 1 .08.01c.12.1.24.2.37.29a.08.08 0 0 1-.01.13 12.3 12.3 0 0 1-1.87.9.08.08 0 0 0-.04.11c.36.7.77 1.37 1.22 2a.08.08 0 0 0 .09.03 19.83 19.83 0 0 0 6-3.03.08.08 0 0 0 .03-.05c.5-5.18-.84-9.68-3.55-13.66a.06.06 0 0 0-.03-.03ZM8.02 15.33c-1.18 0-2.16-1.08-2.16-2.42 0-1.33.96-2.42 2.16-2.42 1.21 0 2.18 1.1 2.16 2.42 0 1.34-.96 2.42-2.16 2.42Zm7.97 0c-1.18 0-2.15-1.08-2.15-2.42 0-1.33.95-2.42 2.15-2.42 1.21 0 2.18 1.1 2.16 2.42 0 1.34-.95 2.42-2.16 2.42Z"/></svg>',
    telegram: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M21.9 4.6a1.1 1.1 0 0 0-1.2-.2L2.8 11.6a1 1 0 0 0 .1 1.9l4.5 1.5 1.7 5.2a1 1 0 0 0 1.7.4l2.5-2.6 4.7 3.5a1.1 1.1 0 0 0 1.7-.7l2.9-15a1.1 1.1 0 0 0-.7-1.2ZM9.4 14.3l8.8-6.4-6.9 7.6-.3 3.3-1.4-4.2-.2-.3Z"/></svg>',
  };

  function iconSvg(name) { return ICONS[name] || ICONS.play; }
  function esc(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function safeHref(u) {
    var s = String(u == null ? '' : u).trim();
    if (!s) return '#';
    if (/^(javascript|vbscript|data):/i.test(s)) return '#';
    if (/^(https?:|mailto:|#)/i.test(s) || s.charAt(0) === '/' || s.indexOf(':') < 0) return s;
    return '#';
  }
  function platformLabel(u) {
    var s = String(u || '').toLowerCase();
    if (s.indexOf('youtube.com') >= 0 || s.indexOf('youtu.be') >= 0) return 'Watch on YouTube ↗';
    if (s.indexOf('vimeo.com') >= 0) return 'Watch on Vimeo ↗';
    if (s.indexOf('tiktok.com') >= 0) return 'Watch on TikTok ↗';
    if (s.indexOf('instagram.com') >= 0) return 'Watch on Instagram ↗';
    if (s.indexOf('x.com') >= 0 || s.indexOf('twitter.com') >= 0) return 'Watch on X ↗';
    if (s.indexOf('threads.net') >= 0 || s.indexOf('threads.com') >= 0) return 'Watch on Threads ↗';
    if (s.indexOf('linkedin.com') >= 0) return 'Watch on LinkedIn ↗';
    return 'Open video ↗';
  }
  function resolveMedia(item, seekSec) {
    if (!item) return { kind: 'none', extUrl: '#', label: 'Open video ↗' };
    var v = String(item.video || '').trim();
    var u = String(item.url || '').trim();
    var e = String(item.embedUrl || '').trim();
    var extUrl = safeHref(u || (/^https?:/i.test(v) ? v : ''));
    if (v && (/\.(mp4|webm|mov|m4v)(\?|#|$)/i.test(v) || /^(data:video\/|blob:)/i.test(v))) {
      return { kind: 'video', src: v, extUrl: extUrl, label: platformLabel(extUrl) };
    }
    var candidates = [e, v, u];
    for (var i = 0; i < candidates.length; i++) {
      var cand = candidates[i];
      if (!cand) continue;
      var ym = cand.match(/(?:youtube\.com\/watch\?[^\s#]*[?&]v=|youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/shorts\/|youtube\.com\/embed\/|youtube\.com\/live\/)([A-Za-z0-9_-]{11})/i);
      if (ym) {
        var start = (typeof seekSec === 'number' && seekSec > 0) ? '&start=' + Math.floor(seekSec) : '';
        return {
          kind: 'youtube',
          embedUrl: 'https://www.youtube-nocookie.com/embed/' + ym[1] + '?autoplay=1&rel=0' + start,
          extUrl: extUrl !== '#' ? extUrl : ('https://www.youtube.com/watch?v=' + ym[1]),
          label: 'Watch on YouTube ↗',
        };
      }
      var vm = cand.match(/vimeo\.com\/(?:video\/)?(\d{5,12})/i);
      if (vm) {
        var frag = (typeof seekSec === 'number' && seekSec > 0) ? '#t=' + Math.floor(seekSec) + 's' : '';
        return {
          kind: 'vimeo',
          embedUrl: 'https://player.vimeo.com/video/' + vm[1] + '?autoplay=1' + frag,
          extUrl: extUrl !== '#' ? extUrl : ('https://vimeo.com/' + vm[1]),
          label: 'Watch on Vimeo ↗',
        };
      }
    }
    if (extUrl && /^https?:/i.test(extUrl)) {
      return { kind: 'external', extUrl: extUrl, label: platformLabel(extUrl) };
    }
    if (item.poster) {
      return { kind: 'poster', extUrl: extUrl, label: 'Open link ↗' };
    }
    return { kind: 'none', extUrl: '#', label: 'Open video ↗' };
  }

  /* ── Toast & Clipboard ──────────────────────────────────────────────────────────────────────────── */
  var toastTimer = null;
  function showToast(msg) {
    var el = $('#toast');
    if (!el) return;
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.classList.remove('show'); }, 2200);
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).catch(function () { fallbackCopy(text); });
    } else {
      fallbackCopy(text);
    }
  }
  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.style.cssText = 'position:fixed;opacity:0;pointer-events:none';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
  }

  /* ── Reactive Dot Grid + 4 Redesigned Floating Icon Physics Sets ────────────────────────────────── */
  var bgFx = $('#bg-fx');
  var pitEl = $('#pit');
  var floaters = [];
  var activeFloat = FLOAT;

  function initBgFx() {
    document.addEventListener('pointermove', function (e) {
      bgFx.style.setProperty('--px', e.clientX + 'px');
      bgFx.style.setProperty('--py', e.clientY + 'px');
    });

    var themeObj = (DATA.themes && DATA.themes[THEME]) || { chipPalette: ['#2563EB', '#3B82F6', '#19D3FB', '#FAFAF8'] };
    var palette = (DATA.customTheme && DATA.customTheme.chipPalette && DATA.customTheme.chipPalette.length)
      ? DATA.customTheme.chipPalette
      : (DATA.customTheme && (DATA.customTheme.accent || DATA.customTheme.brand))
        ? [DATA.customTheme.brand || themeObj.chipPalette[0], DATA.customTheme.accent || themeObj.chipPalette[2], '#FAFAF8']
        : themeObj.chipPalette;
    var w = window.innerWidth;
    var h = window.innerHeight;
    var isPhone = w < 560;
    var count = isPhone ? 6 : 10;

    var glassIcons = ['clapper', 'cube', 'aperture', 'wave', 'layers', 'film', 'sparkles', 'bolt', 'clapper', 'cube'];
    var tagItems = (DATA.floatTags && DATA.floatTags.length) ? DATA.floatTags : ['4K RAW', 'REC', '60 FPS', '3D RIG', 'LUT', 'SFX', 'HDR', '24 FPS', 'CUT', 'VFX'];
    var keyIcons = ['keyDiamond', 'keyRing', 'keyTri', 'keyStar', 'keyDiamond', 'keyRing', 'keyStar', 'keyTri', 'keyDiamond', 'keyRing'];
    var capItems = (DATA.floatCaps && DATA.floatCaps.length) ? DATA.floatCaps : ['▶', '⌘', 'K', 'J', 'L', '✂', 'FX', '4K', 'R', 'Z'];
    var frameItems = [];
    if (DATA.floatFrames && DATA.floatFrames.length) {
      frameItems = DATA.floatFrames;
    } else {
      var seenFrames = {};
      var addFrame = function (obj) {
        if (!obj || !obj.poster || seenFrames[obj.poster]) return;
        seenFrames[obj.poster] = true;
        frameItems.push({ img: obj.poster, tc: obj.duration || '' });
      };
      if (DATA.video) {
        addFrame(DATA.video.hero);
        (DATA.video.videos || []).forEach(addFrame);
      }
      if (DATA.bonuses) {
        addFrame(DATA.bonuses.hero);
        (DATA.bonuses.clips || []).forEach(addFrame);
      }
      if (DATA.instructions) {
        addFrame(DATA.instructions.hero);
        (DATA.instructions.items || []).forEach(addFrame);
      }
    }
    activeFloat = (FLOAT === 'frames' && !frameItems.length) ? 'glass' : FLOAT;

    pitEl.innerHTML = '';
    floaters = [];

    for (var i = 0; i < count; i++) {
      var col = palette[i % palette.length];
      var el = document.createElement('div');
      el.style.setProperty('--c-ink', col);
      el.style.setProperty('--party-hue', (i * 36) + 'deg');

      var fw = 46, fh = 46;
      if (activeFloat === 'tags') {
        el.className = 'fl-item fl-tag';
        var label = tagItems[i % tagItems.length];
        el.innerHTML = '<span class="fl-rest"><span class="fl-dot"></span>' + esc(label) + '</span><span class="fl-aim"></span>';
        fw = 68; fh = 30;
      } else if (activeFloat === 'keys') {
        el.className = 'fl-item fl-key';
        fw = isPhone ? 28 : (30 + (i % 3) * 6);
        fh = fw;
        el.style.setProperty('--w', fw + 'px');
        el.style.setProperty('--h', fh + 'px');
        el.innerHTML = '<span class="fl-rest">' + iconSvg(keyIcons[i % keyIcons.length]) + '</span><span class="fl-aim"></span>';
      } else if (activeFloat === 'frames') {
        el.className = 'fl-item fl-frame';
        fw = isPhone ? 52 : (64 + (i % 2) * 10);
        fh = Math.round(fw * 0.64);
        el.style.setProperty('--w', fw + 'px');
        el.style.setProperty('--h', fh + 'px');
        var fr = frameItems[i % frameItems.length];
        el.innerHTML = '<span class="fl-rest"><img src="' + esc(fr.img) + '" alt="">' + (fr.tc ? '<span class="fl-mini-tc">' + esc(fr.tc) + '</span>' : '') + '</span><span class="fl-aim"></span>';
      } else if (activeFloat === 'caps') {
        el.className = 'fl-item fl-cap';
        fw = isPhone ? 36 : (42 + (i % 2) * 4);
        fh = fw;
        el.style.setProperty('--w', fw + 'px');
        el.style.setProperty('--h', fh + 'px');
        el.innerHTML = '<span class="fl-rest fl-cap-top">' + esc(capItems[i % capItems.length]) + '</span><span class="fl-aim"></span>';
      } else {
        el.className = 'fl-item fl-glass';
        fw = isPhone ? 36 : (42 + (i % 3) * 4);
        fh = fw;
        el.style.setProperty('--w', fw + 'px');
        el.style.setProperty('--h', fh + 'px');
        el.innerHTML = '<span class="fl-rest">' + iconSvg(glassIcons[i % glassIcons.length]) + '</span><span class="fl-aim"></span>';
      }

      pitEl.appendChild(el);

      var side = i % 2 === 0 ? (0.04 + Math.random() * 0.2) : (0.76 + Math.random() * 0.2);
      if (isPhone) side = i % 2 === 0 ? (0.02 + Math.random() * 0.08) : (0.82 + Math.random() * 0.12);
      var x = Math.max(8, Math.min(w - fw - 8, side * (w - fw)));
      var y = (0.08 + (i / count) * 0.8) * Math.max(200, h - fh);

      var item = {
        el: el, w: fw, h: fh, x: x, y: y,
        vx: (Math.random() - 0.5) * 0.36,
        vy: (Math.random() - 0.5) * 0.36,
        rot: (Math.random() - 0.5) * 14,
        vrot: (Math.random() - 0.5) * 0.16,
        drag: false,
      };
      bindDrag(item);
      floaters.push(item);
    }

    var last = performance.now();
    function tick(now) {
      var dt = Math.min(32, now - last) / 16.67;
      last = now;
      var vw = window.innerWidth;
      var vh = window.innerHeight;
      var boost = document.body.classList.contains('party') ? 2.1 : 1;

      for (var i = 0; i < floaters.length; i++) {
        var c = floaters[i];
        if (!c.drag) {
          c.x += c.vx * dt * boost;
          c.y += c.vy * dt * boost;
          c.rot += c.vrot * dt * boost;
          if (Math.hypot(c.vx, c.vy) > 0.65) { c.vx *= 0.98; c.vy *= 0.98; }
          if (c.x < 8) { c.x = 8; c.vx = Math.abs(c.vx) * 0.9; }
          if (c.x > vw - c.w - 8) { c.x = vw - c.w - 8; c.vx = -Math.abs(c.vx) * 0.9; }
          if (c.y < 8) { c.y = 8; c.vy = Math.abs(c.vy) * 0.9; }
          if (c.y > vh - c.h - 8) { c.y = vh - c.h - 8; c.vy = -Math.abs(c.vy) * 0.9; }
        }
      }

      for (var a = 0; a < floaters.length; a++) {
        for (var b = a + 1; b < floaters.length; b++) {
          var ca = floaters[a], cb = floaters[b];
          var dx = (cb.x + cb.w / 2) - (ca.x + ca.w / 2);
          var dy = (cb.y + cb.h / 2) - (ca.y + ca.h / 2);
          var dist = Math.hypot(dx, dy) || 0.01;
          var minD = (Math.max(ca.w, ca.h) + Math.max(cb.w, cb.h)) * 0.65;
          if (dist < minD) {
            var nx = dx / dist, ny = dy / dist;
            var push = (minD - dist) * 0.06;
            if (!ca.drag) { ca.vx -= nx * push; ca.vy -= ny * push; }
            if (!cb.drag) { cb.vx += nx * push; cb.vy += ny * push; }
          }
        }
      }

      for (var j = 0; j < floaters.length; j++) {
        var k = floaters[j];
        k.el.style.transform = 'translate3d(' + k.x.toFixed(1) + 'px,' + k.y.toFixed(1) + 'px,0) rotate(' + k.rot.toFixed(1) + 'deg)';
      }
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }

  function bindDrag(item) {
    var lx = 0, ly = 0;
    item.el.addEventListener('pointerdown', function (e) {
      item.drag = true;
      lx = e.clientX; ly = e.clientY;
      item.el.setPointerCapture(e.pointerId);
    });
    item.el.addEventListener('pointermove', function (e) {
      if (!item.drag) return;
      var dx = e.clientX - lx, dy = e.clientY - ly;
      item.x += dx; item.y += dy;
      item.vx = dx * 0.5; item.vy = dy * 0.5;
      lx = e.clientX; ly = e.clientY;
    });
    var end = function () { item.drag = false; };
    item.el.addEventListener('pointerup', end);
    item.el.addEventListener('pointercancel', end);
  }

  function burstFloaters(cx, cy) {
    var ox = cx || window.innerWidth / 2;
    var oy = cy || window.innerHeight / 2;
    for (var i = 0; i < floaters.length; i++) {
      var c = floaters[i];
      var dx = (c.x + c.w / 2) - ox;
      var dy = (c.y + c.h / 2) - oy;
      var d = Math.hypot(dx, dy) || 1;
      c.vx += (dx / d) * 3.0 + (Math.random() - 0.5) * 1.2;
      c.vy += (dy / d) * 3.0 + (Math.random() - 0.5) * 1.2;
      c.vrot = (Math.random() - 0.5) * 2.5;
    }
  }

  function aimBg(color, iconName, ink, shortTag) {
    if (color) document.documentElement.style.setProperty('--aim-c', color);
    if (ink) document.documentElement.style.setProperty('--aim-ink', ink);
    var svg = iconSvg(iconName || 'play');
    for (var i = 0; i < floaters.length; i++) {
      var slot = floaters[i].el.querySelector('.fl-aim');
      if (slot) {
        slot.innerHTML = activeFloat === 'tags'
          ? svg + '<span>' + esc((shortTag || iconName || 'GO').toUpperCase().slice(0, 8)) + '</span>'
          : svg;
      }
    }
    document.body.classList.add('aim');
    pitEl.classList.add('aim');
  }

  function clearAimBg() {
    document.body.classList.remove('aim');
    pitEl.classList.remove('aim');
  }

  /* ── Vibe / Party Mode + Gentle Optional Synth Groove ───────────────────────────────────────────── */
  var audioCtx = null;
  var synthTimer = null;

  function startSynth() {
    try {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === 'suspended') audioCtx.resume();
      var notes = [220, 261.63, 329.63, 392.0, 329.63, 293.66, 261.63, 246.94];
      var step = 0;
      stopSynth();
      synthTimer = setInterval(function () {
        if (!audioCtx || audioCtx.state !== 'running') return;
        var t = audioCtx.currentTime;
        var osc = audioCtx.createOscillator();
        var gain = audioCtx.createGain();
        osc.type = 'triangle';
        osc.frequency.setValueAtTime(notes[step % notes.length], t);
        gain.gain.setValueAtTime(0.0001, t);
        gain.gain.exponentialRampToValueAtTime(0.032, t + 0.03);
        gain.gain.exponentialRampToValueAtTime(0.0001, t + 0.34);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(t);
        osc.stop(t + 0.36);
        step++;
      }, 280);
    } catch (e) {}
  }

  function stopSynth() { if (synthTimer) { clearInterval(synthTimer); synthTimer = null; } }

  function setParty(on) {
    document.body.classList.toggle('party', !!on);
    var sw = $('#party-sw');
    var np = $('#np');
    if (sw) sw.setAttribute('aria-checked', String(!!on));
    if (np) np.setAttribute('aria-hidden', String(!on));
    if (on) startSynth(); else stopSynth();
  }

  $('#np-stop').addEventListener('click', function () { setParty(false); });
  $('#np-track').textContent = (DATA.brand && DATA.brand.partyTrack) || 'Midnight Cut · Studio Synth';

  /* ── Cinema Video Lightbox Modal ────────────────────────────────────────────────────────────────── */
  var cinemaEl = $('#cinema');
  var cinemaVid = $('#cinema-video');
  var cinemaEmbed = $('#cinema-embed');

  function openCinema(videoObj, seekSec) {
    $('#cinema-badge').textContent = videoObj.badge || videoObj.tag || 'VIDEO';
    $('#cinema-dur').textContent = videoObj.duration || '';
    $('#cinema-title').textContent = videoObj.title || '';
    $('#cinema-desc').textContent = videoObj.description || videoObj.sub || '';

    var m = resolveMedia(videoObj, seekSec);
    var stage = cinemaEl.querySelector('.cinema-stage');
    if (stage) stage.classList.toggle('is-portrait', m.kind === 'video' && videoObj.format === 'portrait');
    try { cinemaVid.pause(); } catch (e) {}
    cinemaVid.removeAttribute('src');
    if (cinemaEmbed) cinemaEmbed.innerHTML = '';

    if (m.kind === 'video') {
      if (cinemaEmbed) cinemaEmbed.hidden = true;
      cinemaVid.hidden = false;
      cinemaVid.poster = videoObj.poster || '';
      cinemaVid.src = m.src;
      cinemaVid.loop = true;
      cinemaVid.addEventListener('loadedmetadata', function onMeta() {
        cinemaVid.removeEventListener('loadedmetadata', onMeta);
        if (typeof seekSec === 'number' && seekSec > 0 && cinemaVid.duration) {
          cinemaVid.currentTime = Math.min(seekSec, Math.max(0, cinemaVid.duration - 0.3));
        }
        var p = cinemaVid.play();
        if (p && p.catch) p.catch(function () {});
      });
      cinemaVid.load();
    } else if (m.kind === 'youtube' || m.kind === 'vimeo') {
      cinemaVid.hidden = true;
      if (cinemaEmbed) {
        cinemaEmbed.hidden = false;
        cinemaEmbed.innerHTML = '<iframe src="' + esc(m.embedUrl) + '" title="' + esc(videoObj.title || 'Video') + '" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>';
      }
    } else {
      cinemaVid.hidden = true;
      if (cinemaEmbed) {
        cinemaEmbed.hidden = false;
        var href = m.extUrl && m.extUrl !== '#' ? m.extUrl : '#';
        var posterHtml = videoObj.poster ? '<img src="' + esc(videoObj.poster) + '" alt="' + esc(videoObj.title || '') + '">' : '';
        cinemaEmbed.innerHTML = '<a class="cinema-poster-wrap" href="' + esc(href) + '"' + (href.indexOf('http') === 0 ? ' target="_blank" rel="noopener"' : '') + '>' + posterHtml + '<span class="cinema-poster-play"><span>' + esc(m.label || 'Open video ↗') + '</span></span></a>';
      }
    }

    var extWrap = $('#cinema-actions');
    var extBtn = $('#cinema-ext');
    if (extWrap && extBtn) {
      if (m.extUrl && /^https?:/i.test(m.extUrl)) {
        extBtn.href = m.extUrl;
        extBtn.textContent = m.label || 'Open video ↗';
        extWrap.hidden = false;
      } else {
        extWrap.hidden = true;
      }
    }

    cinemaEl.hidden = false;
  }

  function closeCinema() {
    cinemaEl.hidden = true;
    try { cinemaVid.pause(); } catch (e) {}
    cinemaVid.removeAttribute('src');
    if (cinemaEmbed) {
      cinemaEmbed.innerHTML = '';
      cinemaEmbed.hidden = true;
    }
  }

  $('#cinema-close').addEventListener('click', closeCinema);
  $('.cinema-backdrop', cinemaEl).addEventListener('click', closeCinema);

  /* ── Full Instruction Modal (Video + Full Guide Reader) ─────────────────────────────────────────── */
  var gmEl = $('#guide-modal');
  var gmVid = $('#gm-video');
  var gmEmbed = $('#gm-embed');
  var gmList = [];
  var gmIndex = 0;

  function openGuideModal(list, idx) {
    gmList = list || [];
    gmIndex = Math.max(0, Math.min(idx || 0, gmList.length - 1));
    var guide = gmList[gmIndex];
    if (!guide) return;

    var full = guide.full || {};
    $('#gm-badge').textContent = guide.badge || 'GUIDE';
    $('#gm-meta').textContent = (guide.readTime ? guide.readTime + ' · ' : '') + (guide.duration ? guide.duration + ' video' : 'Video guide');
    $('#gm-title').textContent = guide.title || '';
    $('#gm-intro').textContent = full.intro || guide.excerpt || '';

    $('#gm-points').innerHTML = (full.points || []).map(function (pt) {
      return '<section class="gm-point"><h4>' + esc(pt.heading) + '</h4><p>' + esc(pt.body) + '</p></section>';
    }).join('');

    var snipWrap = $('#gm-snippet-wrap');
    if (full.snippet && full.snippet.code) {
      snipWrap.hidden = false;
      $('#gm-snippet-lbl').textContent = full.snippet.label || 'Snippet';
      $('#gm-snippet-code').textContent = full.snippet.code;
      var cbtn = $('#gm-snippet-copy');
      cbtn.textContent = 'Copy';
      cbtn.classList.remove('copied');
      cbtn.dataset.snip = full.snippet.code;
    } else {
      snipWrap.hidden = true;
    }

    var tipEl = $('#gm-tip');
    if (full.tip) {
      tipEl.hidden = false;
      tipEl.innerHTML = '<b>Pro tip:</b> ' + esc(full.tip);
    } else {
      tipEl.hidden = true;
    }

    var ctaEl = $('#gm-cta');
    if (full.cta) {
      ctaEl.hidden = false;
      $('#gm-cta-lbl').textContent = full.cta.label;
      var ctaHref = safeHref(full.cta.href || '#');
      ctaEl.href = ctaHref;
      if (ctaHref.indexOf('http') === 0) ctaEl.target = '_blank';
      else ctaEl.removeAttribute('target');
    } else {
      ctaEl.hidden = true;
    }

    $('#gm-nav').hidden = gmList.length <= 1;
    $('#gm-prev').disabled = gmIndex <= 0;
    $('#gm-next').disabled = gmIndex >= gmList.length - 1;

    var m = resolveMedia(guide, 0);
    var gmStage = $('.gm-stage', gmEl);
    try { gmVid.pause(); } catch (e) {}
    gmVid.removeAttribute('src');
    if (gmEmbed) gmEmbed.innerHTML = '';

    if (m.kind === 'none' && !guide.poster) {
      if (gmStage) gmStage.hidden = true;
    } else if (m.kind === 'video') {
      if (gmStage) gmStage.hidden = false;
      if (gmEmbed) gmEmbed.hidden = true;
      gmVid.hidden = false;
      gmVid.poster = guide.poster || '';
      gmVid.src = m.src;
      gmVid.loop = true;
      gmVid.addEventListener('loadedmetadata', function onGmMeta() {
        gmVid.removeEventListener('loadedmetadata', onGmMeta);
        var p = gmVid.play();
        if (p && p.catch) p.catch(function () {});
      });
      gmVid.load();
    } else if (m.kind === 'youtube' || m.kind === 'vimeo') {
      if (gmStage) gmStage.hidden = false;
      gmVid.hidden = true;
      if (gmEmbed) {
        gmEmbed.hidden = false;
        gmEmbed.innerHTML = '<iframe src="' + esc(m.embedUrl) + '" title="' + esc(guide.title || 'Guide video') + '" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>';
      }
    } else {
      if (gmStage) gmStage.hidden = false;
      gmVid.hidden = true;
      if (gmEmbed) {
        gmEmbed.hidden = false;
        var gHref = m.extUrl && m.extUrl !== '#' ? m.extUrl : '#';
        var gPoster = guide.poster ? '<img src="' + esc(guide.poster) + '" alt="' + esc(guide.title || '') + '">' : '';
        gmEmbed.innerHTML = '<a class="cinema-poster-wrap" href="' + esc(gHref) + '"' + (gHref.indexOf('http') === 0 ? ' target="_blank" rel="noopener"' : '') + '>' + gPoster + '<span class="cinema-poster-play"><span>' + esc(m.label || 'Open video ↗') + '</span></span></a>';
      }
    }

    gmEl.hidden = false;
    $('#gm-scroll').scrollTop = 0;
  }

  function closeGuideModal() {
    gmEl.hidden = true;
    try { gmVid.pause(); } catch (e) {}
    gmVid.removeAttribute('src');
    if (gmEmbed) {
      gmEmbed.innerHTML = '';
      gmEmbed.hidden = true;
    }
  }

  $('#gm-close').addEventListener('click', closeGuideModal);
  $('[data-gm-close]', gmEl).addEventListener('click', closeGuideModal);
  $('#gm-prev').addEventListener('click', function () { if (gmIndex > 0) openGuideModal(gmList, gmIndex - 1); });
  $('#gm-next').addEventListener('click', function () { if (gmIndex < gmList.length - 1) openGuideModal(gmList, gmIndex + 1); });
  $('#gm-snippet-copy').addEventListener('click', function () {
    var btn = $('#gm-snippet-copy');
    copyText(btn.dataset.snip || '');
    btn.classList.add('copied');
    btn.textContent = 'Copied ✓';
    showToast('Snippet copied to clipboard');
    setTimeout(function () { btn.classList.remove('copied'); btn.textContent = 'Copy'; }, 1600);
  });
  $('#gm-cta').addEventListener('click', function (e) {
    if (($('#gm-cta').getAttribute('href') || '').charAt(0) === '#') {
      e.preventDefault();
      showToast('Opened "' + $('#gm-cta-lbl').textContent + '" ↗');
    }
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      if (!cinemaEl.hidden) closeCinema();
      if (!gmEl.hidden) closeGuideModal();
    }
  });

  /* ── Shared Render Building Blocks ──────────────────────────────────────────────────────────────── */
  function renderHeader() {
    var showVibe = !DATA.brand || DATA.brand.showVibe !== false;
    return (
      '<header class="head">' +
        '<h1 class="brand">' +
          '<span class="brand-top">' + esc(DATA.brand.topLine) + '</span>' +
          '<span class="brand-bottom">' + esc(DATA.brand.bottomLine) + '</span>' +
        '</h1>' +
        (DATA.brand.tagline ? '<p class="tag">' + esc(DATA.brand.tagline) + '</p>' : '') +
        (showVibe ? (
          '<button class="sw" id="party-sw" type="button" role="switch" aria-checked="false" aria-label="Toggle Vibe mode">' +
            '<span>Vibe</span>' +
            '<span class="sw-track" aria-hidden="true"><span class="sw-knob"></span></span>' +
          '</button>'
        ) : '') +
      '</header>'
    );
  }

  function renderHeroCard(hero) {
    if (!hero) return '';
    var media = resolveMedia(hero, 0);
    var isLocalVideo = media.kind === 'video';
    var leftChip = (hero.duration || hero.quality)
      ? '<span class="ep-chip"><span class="ep-dot"></span>' + esc([hero.duration, hero.quality].filter(Boolean).join(' · ')) + '</span>'
      : '<span></span>';
    var rightText = hero.hudRight || (isLocalVideo ? 'PREVIEW' : (media.kind === 'youtube' ? 'YOUTUBE' : media.kind === 'vimeo' ? 'VIMEO' : 'WATCH'));
    var imgTag = hero.poster ? '<img src="' + esc(hero.poster) + '" alt="' + esc(hero.title || '') + '">' : '';
    var vidTag = isLocalVideo
      ? '<video muted loop playsinline autoplay preload="auto"' + (hero.poster ? ' poster="' + esc(hero.poster) + '"' : '') + '>' +
          '<source src="' + esc(media.src) + '" type="video/mp4">' +
        '</video>'
      : '';
    return (
      '<div class="ep-wrap">' +
        '<article class="ep" id="hero-card" tabindex="0" role="button" aria-label="Play featured video: ' + esc(hero.title) + '">' +
          '<div class="ep-frame" id="hero-frame">' +
            imgTag +
            vidTag +
            '<div class="ep-hud">' +
              leftChip +
              '<span class="ep-chip">' + esc(rightText) + '</span>' +
            '</div>' +
            '<div class="ep-play" aria-hidden="true">' + iconSvg('play') + '</div>' +
          '</div>' +
          '<div class="ep-meta">' +
            '<div class="ep-kick">' +
              (hero.kicker ? '<span>' + esc(hero.kicker) + '</span>' : '') +
              (hero.badge ? '<span class="ep-badge">' + esc(hero.badge) + '</span>' : '') +
            '</div>' +
            '<h2 class="ep-title">' + esc(hero.title) + '</h2>' +
            '<div class="ep-row">' +
              '<span class="ep-sub">' + esc(hero.sub || '') + '</span>' +
              '<span class="ep-cta">' + esc(hero.cta || 'Watch now') + ' <i>↗</i></span>' +
            '</div>' +
          '</div>' +
        '</article>' +
      '</div>'
    );
  }

  function renderVideoStrip(heading, videos, filters) {
    if (!videos || !videos.length) return '';
    var filterHtml = '';
    if (filters && filters.length) {
      filterHtml =
        '<div class="vid-filters" role="group" aria-label="Filter videos">' +
          filters.map(function (f, idx) {
            return '<button class="vf-btn" type="button" data-filter="' + esc(f.id) + '" aria-pressed="' + (idx === 0 ? 'true' : 'false') + '">' + esc(f.label) + '</button>';
          }).join('') +
        '</div>';
    }
    return (
      '<section class="more">' +
        '<div class="more-head"><h2>' + esc(heading) + '</h2>' + filterHtml + '</div>' +
        '<div class="strip" id="video-strip">' + renderVideoCards(videos, 'all') + '</div>' +
      '</section>'
    );
  }

  function renderVideoCards(videos, filterMode) {
    var portraitMode = filterMode === 'shorts';
    return videos.map(function (v, idx) {
      var usePortrait = portraitMode && v.format === 'portrait';
      var cls = 'mini' + (usePortrait ? ' is-portrait' : '');
      var vertBadge = (!usePortrait && v.format === 'portrait') ? '<span class="mini-badge-vert">9:16</span>' : '';
      return (
        '<button class="' + cls + '" type="button" data-vid-id="' + esc(v.id) + '" style="--i:' + idx + ';--r:' + (v.tilt || -1.4) + 'deg">' +
          '<div class="mini-thumb">' +
            (v.poster ? '<img src="' + esc(v.poster) + '" alt="' + esc(v.title || '') + '">' : '') +
            vertBadge +
            (v.duration ? '<span class="mini-dur">' + esc(v.duration) + '</span>' : '') +
            '<span class="mini-play" aria-hidden="true">' + iconSvg('play') + '</span>' +
          '</div>' +
          '<div class="mini-meta">' +
            '<div class="mini-head">' +
              (v.tag ? '<span class="mini-tag">' + esc(v.tag) + '</span>' : '') +
              '<span class="mini-title">' + esc(v.title) + '</span>' +
            '</div>' +
            (v.sub ? '<p class="mini-sub">' + esc(v.sub) + '</p>' : '') +
          '</div>' +
        '</button>'
      );
    }).join('');
  }

  function renderCompactSocials() {
    if (!DATA.compactSocials || !DATA.compactSocials.length) return '';
    return (
      '<nav class="socials" aria-label="Social channels">' +
        DATA.compactSocials.map(function (s) {
          return (
            '<a class="soc-btn" href="' + esc(safeHref(s.href)) + '" target="_blank" rel="noopener" aria-label="' + esc(s.label) + '"' +
            ' style="--soc-bg:' + s.chipBg + ';--soc-ink:' + s.chipInk + '"' +
            ' data-aim-color="' + s.chipBg + '" data-aim-icon="' + s.icon + '" data-aim-ink="' + s.chipInk + '" data-aim-label="' + esc(s.label) + '">' +
              iconSvg(s.icon) +
            '</a>'
          );
        }).join('') +
      '</nav>'
    );
  }

  function renderFooter() {
    if (!DATA.brand || (!DATA.brand.footerLine && !DATA.brand.copyright)) return '';
    return (
      '<footer class="foot">' +
        (DATA.brand.footerLine ? '<p>' + esc(DATA.brand.footerLine) + '</p>' : '') +
        (DATA.brand.copyright ? '<small>' + esc(DATA.brand.copyright) + '</small>' : '') +
      '</footer>'
    );
  }

  /* ── Liquid Flood Hover + Reactive Background Color/Type Binding ────────────────────────────────── */
  function splitChars(text) {
    return text.split('').map(function (ch, idx) {
      return '<span style="--n:' + idx + '">' + (ch === ' ' ? '&nbsp;' : esc(ch)) + '</span>';
    }).join('');
  }

  function bindLiquidHover(el, aimColor, aimIcon, aimInk, aimTag) {
    function setCoords(e, keyX, keyY) {
      var rect = el.getBoundingClientRect();
      el.style.setProperty(keyX, ((e.clientX - rect.left) / rect.width * 100).toFixed(1) + '%');
      el.style.setProperty(keyY, ((e.clientY - rect.top) / rect.height * 100).toFixed(1) + '%');
    }
    el.addEventListener('pointerenter', function (e) {
      setCoords(e, '--fx', '--fy');
      setCoords(e, '--mx', '--my');
      el.classList.add('aimed');
      aimBg(aimColor, aimIcon, aimInk, aimTag);
    });
    el.addEventListener('pointermove', function (e) { setCoords(e, '--mx', '--my'); });
    el.addEventListener('pointerleave', function (e) {
      setCoords(e, '--fx', '--fy');
      el.classList.remove('aimed');
      clearAimBg();
    });
  }

  /* ── Variant 1: VIDEO ───────────────────────────────────────────────────────────────────────────── */
  function mountVideo(root) {
    var cfg = DATA.video || {};
    var pills = cfg.pills || [];
    var videos = cfg.videos || [];
    var pillsHtml = pills.length ? (
      '<ul class="pills">' +
        pills.map(function (p, idx) {
          return (
            '<li style="--i:' + idx + '">' +
              '<a class="pill' + (p.primary ? ' primary' : '') + '" href="' + esc(safeHref(p.href)) + '" target="_blank" rel="noopener"' +
                ' data-pill-idx="' + idx + '"' +
                ' style="--r:' + p.r + 'deg;--x:' + p.x + 'px;--flood:' + p.flood + ';--hover-ink:' + p.hoverInk + ';--pill-glow:' + p.glow + ';--icon-c:' + p.iconColor + '">' +
                '<span class="flood" aria-hidden="true"></span>' +
                '<span class="spec" aria-hidden="true"></span>' +
                '<span class="mark" aria-hidden="true">' + iconSvg(p.icon) + '</span>' +
                '<span class="lbl">' + splitChars(p.label) + '</span>' +
              '</a>' +
            '</li>'
          );
        }).join('') +
      '</ul>'
    ) : '';

    root.innerHTML =
      renderHeader() +
      renderHeroCard(cfg.hero) +
      renderVideoStrip(cfg.stripHeading || 'Featured videos', videos, cfg.filters) +
      pillsHtml +
      renderFooter();

    if (cfg.hero) bindHero(cfg.hero);

    var strip = $('#video-strip', root);
    function bindStripItems(list) {
      if (!strip) return;
      $$('.mini', strip).forEach(function (btn) {
        btn.addEventListener('click', function () {
          var v = list.filter(function (x) { return x.id === btn.dataset.vidId; })[0];
          if (v) openCinema(v);
        });
      });
    }
    bindStripItems(videos);

    $$('.vf-btn', root).forEach(function (btn) {
      btn.addEventListener('click', function () {
        var f = btn.dataset.filter;
        $$('.vf-btn', root).forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
        var filtered = f === 'all' ? videos : videos.filter(function (v) {
          return v.category === f || (Array.isArray(v.categories) && v.categories.indexOf(f) >= 0);
        });
        if (strip) {
          strip.innerHTML = renderVideoCards(filtered, f);
          strip.scrollTo({ left: 0, behavior: 'smooth' });
          bindStripItems(filtered);
        }
      });
    });

    $$('.pill', root).forEach(function (el) {
      var p = pills[parseInt(el.dataset.pillIdx, 10)];
      if (p) bindLiquidHover(el, p.chipBg, p.icon, p.chipInk, p.icon);
    });
  }

  /* ── Variant 2: LINKS FOR BONUSES ───────────────────────────────────────────────────────────────── */
  function mountBonuses(root) {
    var cfg = DATA.bonuses || {};
    var items = cfg.items || [];
    var clips = cfg.clips || [];
    var listHtml = items.length ? (
      '<ul class="bonus-list">' +
        items.map(function (b, idx) {
          var rightHtml = b.code
            ? '<button class="code-btn" type="button" data-copy-code="' + esc(b.code) + '" aria-label="Copy promo code ' + esc(b.code) + '">' +
                iconSvg('copy') + '<span>' + esc(b.code) + '</span>' +
              '</button>'
            : '<span class="bonus-go" aria-hidden="true">↗</span>';
          var tsHtml = (b.timestamp || typeof b.seekSec === 'number')
            ? '<button class="ts-chip" type="button" data-ts-seek="' + (b.seekSec || 0) + '" title="Jump to mention in video">▶ ' + esc(b.timestamp || '00:00') + '</button>'
            : '';

          return (
            '<li style="--i:' + idx + '">' +
              '<div class="bonus-card' + (b.primary ? ' primary' : '') + '" data-bonus-idx="' + idx + '" tabindex="0" role="link" aria-label="' + esc(b.title) + '"' +
                ' style="--r:' + b.r + 'deg;--x:' + b.x + 'px;--flood:' + b.flood + ';--hover-ink:' + b.hoverInk + ';--pill-glow:' + b.glow + ';--b-accent:' + b.accent + '">' +
                '<span class="flood" aria-hidden="true"></span>' +
                '<span class="spec" aria-hidden="true"></span>' +
                '<div class="bonus-ic" aria-hidden="true">' + iconSvg(b.icon) + '</div>' +
                '<div class="bonus-body">' +
                  '<div class="bonus-tags">' + (b.badge ? '<span class="bonus-badge">' + esc(b.badge) + '</span>' : '') + tsHtml + '</div>' +
                  '<div class="bonus-title">' + esc(b.title) + '</div>' +
                  (b.desc ? '<div class="bonus-desc">' + esc(b.desc) + '</div>' : '') +
                '</div>' +
                '<div class="bonus-act">' + rightHtml + '</div>' +
              '</div>' +
            '</li>'
          );
        }).join('') +
      '</ul>'
    ) : '';

    root.innerHTML =
      renderHeader() +
      renderHeroCard(cfg.hero) +
      listHtml +
      renderVideoStrip(cfg.clipsHeading || 'See the bonuses in action', clips) +
      renderCompactSocials() +
      renderFooter();

    if (cfg.hero) bindHero(cfg.hero);

    $$('.bonus-card', root).forEach(function (card) {
      var b = items[parseInt(card.dataset.bonusIdx, 10)];
      if (!b) return;
      bindLiquidHover(card, b.chipBg, b.icon, b.chipInk, b.code || (b.badge ? b.badge.split(' ')[0] : b.icon));
      var activateBonus = function () {
        var href = safeHref(b.href || '#');
        if (href !== '#' && (/^(https?:|mailto:)/i.test(href) || href.charAt(0) === '/')) {
          window.open(href, '_blank', 'noopener');
        } else {
          showToast('Opening "' + b.title + '" ↗');
        }
      };
      card.addEventListener('click', function (e) {
        if (e.target.closest('[data-copy-code]') || e.target.closest('[data-ts-seek]')) return;
        activateBonus();
      });
      card.addEventListener('keydown', function (e) {
        if (e.target.closest('[data-copy-code]') || e.target.closest('[data-ts-seek]')) return;
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          activateBonus();
        }
      });
    });

    $$('[data-copy-code]', root).forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        var code = btn.dataset.copyCode;
        copyText(code);
        var span = $('span', btn);
        var prev = span.textContent;
        btn.classList.add('copied');
        span.textContent = 'COPIED ✓';
        var r = btn.getBoundingClientRect();
        burstFloaters(r.left + r.width / 2, r.top + r.height / 2);
        showToast('Promo code ' + code + ' copied!');
        setTimeout(function () { btn.classList.remove('copied'); span.textContent = prev; }, 1800);
      });
    });

    $$('[data-ts-seek]', root).forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        if (cfg.hero) openCinema(cfg.hero, parseFloat(btn.dataset.tsSeek) || 0);
      });
    });

    $$('.mini', root).forEach(function (btn) {
      btn.addEventListener('click', function () {
        var v = clips.filter(function (x) { return x.id === btn.dataset.vidId; })[0];
        if (v) openCinema(v);
      });
    });

    bindCompactSocials(root);
  }

  /* ── Variant 3: SET OF DIFFERENT INSTRUCTIONS + FULL MODAL WITH VIDEO ──────────────────────────── */
  function mountInstructions(root) {
    var cfg = DATA.instructions || {};
    var items = cfg.items || [];
    var allGuides = (cfg.hero ? [cfg.hero] : []).concat(items);

    function renderGuideCards(list) {
      return list.map(function (g, idx) {
        var media = resolveMedia(g, 0);
        var hasVideo = media.kind !== 'none';
        return (
          '<li style="--i:' + idx + '">' +
            '<article class="guide-card' + (g.primary ? ' primary' : '') + '" data-guide-id="' + esc(g.id) + '" tabindex="0" role="button" aria-label="Read full instruction: ' + esc(g.title) + '"' +
              ' style="--r:' + (g.r || 0) + 'deg;--g-accent:' + (g.accent || 'var(--accent)') + '">' +
              '<div class="guide-thumb">' +
                (g.poster ? '<img src="' + esc(g.poster) + '" alt="' + esc(g.title || '') + '">' : '') +
                '<span class="guide-play-dot" aria-hidden="true">' + iconSvg('play') + '</span>' +
                (g.duration ? '<span class="guide-dur">' + esc(g.duration) + '</span>' : '') +
              '</div>' +
              '<div class="guide-body">' +
                '<div>' +
                  '<div class="guide-meta">' + (g.badge ? '<span class="guide-badge">' + esc(g.badge) + '</span>' : '') + (g.readTime ? '<span class="guide-read">' + esc(g.readTime) + '</span>' : '') + '</div>' +
                  '<h3 class="guide-title">' + esc(g.title) + '</h3>' +
                  (g.excerpt ? '<p class="guide-excerpt">' + esc(g.excerpt) + '</p>' : '') +
                '</div>' +
                '<div class="guide-foot-row">' +
                  '<button class="read-more-btn" type="button" data-read-guide="' + esc(g.id) + '">Read more <i>→</i></button>' +
                  '<span class="guide-vid-tag">' + (hasVideo ? '▶ Video inside' : 'Guide') + '</span>' +
                '</div>' +
              '</div>' +
            '</article>' +
          '</li>'
        );
      }).join('');
    }

    var filterHtml = (cfg.filters && cfg.filters.length) ? (
      '<div class="vid-filters" role="group" aria-label="Filter instructions">' +
        cfg.filters.map(function (f, idx) {
          return '<button class="vf-btn" type="button" data-gfilter="' + esc(f.id) + '" aria-pressed="' + (idx === 0 ? 'true' : 'false') + '">' + esc(f.label) + '</button>';
        }).join('') +
      '</div>'
    ) : '';

    var guidesSection = items.length ? (
      '<section class="guides-wrap">' +
        '<div class="guides-head"><h2>' + esc(cfg.heading || 'Instructions') + '</h2>' + filterHtml + '</div>' +
        '<ul class="guides-list" id="guides-list">' + renderGuideCards(items) + '</ul>' +
      '</section>'
    ) : '';

    root.innerHTML =
      renderHeader() +
      renderHeroCard(cfg.hero) +
      guidesSection +
      renderCompactSocials() +
      renderFooter();

    if (cfg.hero) bindHero(cfg.hero, function () { openGuideModal(allGuides, 0); });

    var listEl = $('#guides-list', root);
    function bindGuideItems(activeList) {
      if (!listEl) return;
      $$('.guide-card', listEl).forEach(function (card) {
        var gid = card.dataset.guideId;
        var g = activeList.filter(function (x) { return x.id === gid; })[0];
        if (!g) return;

        card.addEventListener('pointerenter', function () { aimBg(g.chipBg || g.accent, g.icon || 'play', g.chipInk || '#06090F', (g.badge || 'GUIDE').split(' ')[0]); });
        card.addEventListener('pointerleave', clearAimBg);

        var openIt = function () {
          var idx = allGuides.findIndex(function (x) { return x.id === gid; });
          openGuideModal(allGuides, idx >= 0 ? idx : 0);
        };
        card.addEventListener('click', openIt);
        card.addEventListener('keydown', function (e) {
          if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openIt(); }
        });
      });
    }
    bindGuideItems(items);

    $$('.vf-btn', root).forEach(function (btn) {
      btn.addEventListener('click', function () {
        var f = btn.dataset.gfilter;
        $$('.vf-btn', root).forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
        var filtered = f === 'all' ? items : items.filter(function (x) {
          return x.category === f || (Array.isArray(x.categories) && x.categories.indexOf(f) >= 0);
        });
        if (listEl) {
          listEl.innerHTML = renderGuideCards(filtered);
          bindGuideItems(filtered);
        }
      });
    });

    bindCompactSocials(root);
  }

  /* ── Shared Bindings ────────────────────────────────────────────────────────────────────────────── */
  function bindHero(hero, onOpen) {
    var card = $('#hero-card');
    var frame = $('#hero-frame');
    var vid = frame ? $('video', frame) : null;
    if (vid) {
      var reveal = function () { frame.classList.add('has-video'); };
      vid.addEventListener('playing', reveal);
      vid.addEventListener('canplay', function () {
        var p = vid.play();
        if (p && p.then) p.then(reveal).catch(function () {});
      });
    }
    var openHandler = onOpen || function () { openCinema(hero, 0); };
    if (card) {
      card.addEventListener('click', openHandler);
      card.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openHandler(); }
      });
    }
    var sw = $('#party-sw');
    if (sw) sw.addEventListener('click', function () { setParty(!document.body.classList.contains('party')); });
  }

  function bindCompactSocials(root) {
    $$('.soc-btn', root).forEach(function (a) {
      a.addEventListener('pointerenter', function () { aimBg(a.dataset.aimColor, a.dataset.aimIcon, a.dataset.aimInk, a.dataset.aimLabel); });
      a.addEventListener('pointerleave', clearAimBg);
    });
  }

  /* ── Boot ───────────────────────────────────────────────────────────────────────────────────────── */
  var app = $('#app');
  if (VARIANT === 'bonuses') mountBonuses(app);
  else if (VARIANT === 'instructions') mountInstructions(app);
  else mountVideo(app);

  initBgFx();
  document.body.setAttribute('data-ready', VARIANT + ':' + FLOAT);
})();
