(() => {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];

  const nav = $('.nav');
  const onScroll = () => nav.classList.toggle('scrolled', scrollY > 8);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // #top 挂在吸顶导航上，浏览器会认为它一直可见，点左上角不会滚回页面顶部
  $$('a[href="#top"]').forEach((a) => a.addEventListener('click', (e) => {
    e.preventDefault();
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
    if (location.hash !== '#top') history.pushState(null, '', '#top');
  }));

  // 同一时间只放一个视频
  document.addEventListener('play', (e) => $$('video').forEach((v) => { if (v !== e.target) v.pause(); }), true);

  /* ---------- 弹层：大图与竖屏视频共用 ---------- */
  const lb = $('#lb'), stage = $('#lb-stage'), cap = $('#lb-cap');
  let list = [], idx = 0, lastFocus = null, currentEls = null, heroImgs = [];
  function show() {
    const it = list[idx];
    stage.replaceChildren();
    let caption = it.caption || '';
    if (currentEls) {
      const el = currentEls[idx];
      const img = $('img', el);
      caption = el.dataset.cap || (img && img.alt) || caption;
    } else if (heroImgs.length) {
      caption = heroImgs[idx].alt || caption;
    }
    const prefix = list.length > 1 ? `${idx + 1} / ${list.length}` : '';
    cap.textContent = prefix && caption ? `${prefix} · ${caption}` : (caption || prefix);
    $('#lb-prev').hidden = $('#lb-next').hidden = list.length < 2;
    if (it.video) {
      stage.append(mountPlayer(it.low, it.video, it.poster || ''));
    } else {
      const im = new Image();
      im.src = it.src; im.alt = caption;
      stage.append(im);
    }
  }
  function openLB(items, i = 0) {
    list = items; idx = i; lastFocus = document.activeElement;
    lb.hidden = false; document.body.style.overflow = 'hidden';
    show(); $('#lb-x').focus();
  }
  function closeLB() {
    lb.hidden = true; stage.replaceChildren(); document.body.style.overflow = '';
    if (lastFocus) lastFocus.focus();
  }
  const step = (d) => { idx = (idx + d + list.length) % list.length; show(); };
  $('#lb-x').addEventListener('click', closeLB);
  $('#lb-prev').addEventListener('click', () => step(-1));
  $('#lb-next').addEventListener('click', () => step(1));
  lb.addEventListener('click', (e) => { if (e.target === lb || e.target === stage) closeLB(); });
  let tx = null;
  lb.addEventListener('touchstart', (e) => { if (e.touches.length === 1) tx = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener('touchend', (e) => {
    if (tx == null || list.length < 2) return;
    const dx = e.changedTouches[0].clientX - tx; tx = null;
    if (Math.abs(dx) > 40) step(dx < 0 ? 1 : -1);
  }, { passive: true });
  document.addEventListener('keydown', (e) => {
    if (lb.hidden) return;
    if (e.key === 'Escape') closeLB();
    if (e.key === 'ArrowLeft') step(-1);
    if (e.key === 'ArrowRight') step(1);
  });

  // 同一个 data-lb 分组里的图片 / 视频卡片，点开后可以左右翻
  const groups = {};
  $$('[data-lb]').forEach((el) => {
    const g = el.dataset.lb;
    (groups[g] = groups[g] || []).push(el);
  });
  function liveItems(els) {
    return els.map((el) => {
      const img = $('img', el);
      const caption = el.dataset.cap || (img && img.alt) || '';
      return el.dataset.video
        ? { video: el.dataset.video, low: el.dataset.low || '', poster: img && img.currentSrc, caption }
        : { src: el.dataset.full || (img && img.src), caption };
    });
  }
  Object.values(groups).forEach((els) => {
    els.forEach((el, i) => {
      el.tabIndex = 0; el.setAttribute('role', 'button');
      const open = () => { currentEls = els; openLB(liveItems(els), i); };
      el.addEventListener('click', open);
      el.addEventListener('keydown', (e) => { if (e.key === 'Enter') open(); });
    });
  });

  /* ---------- 案例里的视频：点了才加载 ---------- */
  $$('.video[data-video]').forEach((box) => $('.play', box).addEventListener('click', () => {
    const img = $('img', box);
    const poster = img ? (img.currentSrc || img.src) : '';
    box.replaceChildren(mountPlayer(box.dataset.low || '', box.dataset.video, poster));
  }));

  // 高于 720P 的片子默认播 720P，右上角可切回原画。切换时停在原来的进度。
  function qText(q) {
    const en = document.documentElement.lang === 'en';
    if (q === 'hd') return { label: en ? 'Original' : '原画', aria: en ? 'Original quality' : '原画质' };
    return { label: '720P', aria: en ? '720p' : '720P' };
  }
  function mountPlayer(low, hd, poster) {
    const wrap = document.createElement('div');
    wrap.className = 'player';
    const v = document.createElement('video');
    const useLow = !!low;
    v.poster = poster || '';
    v.preload = 'auto';
    v.controls = true;
    v.autoplay = true;
    v.playsInline = true;
    v.src = useLow ? low : hd;
    wrap.append(v);
    if (!useLow) return wrap;
    const sel = document.createElement('div');
    sel.className = 'qsel';
    sel.addEventListener('click', (e) => e.stopPropagation());
    ['sd', 'hd'].forEach((q) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.dataset.q = q;
      const text = qText(q);
      b.textContent = text.label;
      b.setAttribute('aria-label', text.aria);
      if (q === 'sd') b.className = 'on';
      b.addEventListener('click', () => {
        if (b.classList.contains('on')) return;
        const t = v.currentTime || 0;
        const paused = v.paused;
        const resume = () => {
          v.removeEventListener('loadeddata', resume);
          const dur = v.duration;
          if (Number.isFinite(dur)) v.currentTime = Math.min(t, Math.max(0, dur - 0.05));
          if (!paused) v.play().catch(() => {});
        };
        v.addEventListener('loadeddata', resume);
        v.src = q === 'sd' ? low : hd;
        sel.querySelectorAll('button').forEach((x) => x.classList.toggle('on', x === b));
      });
      sel.append(b);
    });
    wrap.append(sel);
    return wrap;
  }

  /* ---------- 首屏竖屏轮播：后层虚化反向慢移，前层叠牌随鼠标放大，拖动可拨，点开播放 ---------- */
  let syncHeroCap = () => {};
  const reel = $('.reel');
  if (reel) {
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const front = $('.reel-row', reel);
    const cards = $$('.rcard', front);
    cards.forEach((el) => {
      const copy = el.cloneNode(true);
      copy.setAttribute('aria-hidden', 'true');
      copy.tabIndex = -1;
      front.append(copy);
    });
    const back = $('.reel-back', reel);
    const backRow = document.createElement('div');
    backRow.className = 'reel-row';
    const paintBack = () => cards.forEach((el) => {
      const ghost = document.createElement('div');
      ghost.className = 'rcard';
      const im = document.createElement('img');
      const src = $('img', el);
      im.src = src ? src.getAttribute('src') : '';
      im.alt = '';
      im.decoding = 'async';
      ghost.append(im);
      backRow.append(ghost);
    });
    paintBack();
    paintBack();
    back.append(backRow);

    const reelItems = () => cards.map((el) => {
      const img = $('img', el);
      return {
        video: el.dataset.video,
        low: el.dataset.low || '',
        poster: img ? (img.currentSrc || img.src) : '',
        caption: el.dataset.cap || el.getAttribute('aria-label') || '',
      };
    });
    const openCard = (card) => {
      const i = cards.findIndex((el) => el.dataset.video === card.dataset.video);
      currentEls = cards;
      heroImgs = [];
      openLB(reelItems(), i < 0 ? 0 : i);
    };

    // 前排卡片互相叠压，离焦点（鼠标或画面中线）越近越大越靠前，两侧向内微转，像一副摊开的牌。
    const all = $$('.rcard', front);
    const ghosts = $$('.rcard', backRow);
    const cursor = $('.reel-cursor', reel);
    const n = cards.length;
    let geo = [];
    let period = 0;
    let periodB = 0;
    const measure = () => {
      geo = all.map((el) => ({ el, left: el.offsetLeft, w: el.offsetWidth }));
      period = all.length > n ? all[n].offsetLeft - all[0].offsetLeft : 0;
      periodB = ghosts.length > n ? ghosts[n].offsetLeft - ghosts[0].offsetLeft : 0;
    };
    measure();
    addEventListener('resize', measure);
    addEventListener('load', measure);

    let x = 0;
    let bx = 0;
    let vel = 0;
    let fx = reel.clientWidth / 2;
    let px = null;
    let keyCard = null;
    let dragging = false;
    let moved = 0;
    let lastX = 0;
    let last = performance.now();
    const cruise = 34;
    const wrap = (value, span) => {
      if (!span) return value;
      let v = value;
      while (v <= -span) v += span;
      while (v > 0) v -= span;
      return v;
    };
    const frame = (now) => {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      const W = reel.clientWidth;
      const target = reduce || dragging ? 0 : (px == null && !keyCard ? cruise : cruise * 0.28);
      vel += (target - vel) * Math.min(1, dt * 3);
      x -= vel * dt;
      bx += vel * 0.55 * dt;
      x = wrap(x, period);
      bx = wrap(bx, periodB);
      front.style.transform = 'translate3d(' + x.toFixed(2) + 'px,0,0)';
      backRow.style.transform = 'translate3d(' + bx.toFixed(2) + 'px,0,0)';

      let goal = W / 2;
      if (keyCard) {
        const g = geo.find((it) => it.el === keyCard);
        if (g) goal = g.left + g.w / 2 + x;
      } else if (px != null) goal = px;
      fx += (goal - fx) * Math.min(1, dt * (reduce ? 60 : 9));

      for (let i = 0; i < geo.length; i++) {
        const g = geo[i];
        const c = g.left + g.w / 2 + x;
        if (c < -g.w * 2 || c > W + g.w * 2) continue;
        const d = (c - fx) / g.w;
        const a = Math.abs(d);
        const t = Math.max(0, 1 - a / 2.6);
        const s = 0.8 + 0.38 * t * t;
        const rot = Math.max(-24, Math.min(24, -d * 10));
        const lift = -12 * t * t;
        g.el.style.transform = 'translate3d(0,' + lift.toFixed(1) + 'px,0) rotateY(' + rot.toFixed(2) + 'deg) scale(' + s.toFixed(3) + ')';
        g.el.style.zIndex = String(1000 - Math.round(a * 10));
        g.el.style.setProperty('--dim', Math.min(0.5, a * 0.11).toFixed(3));
      }
      requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);

    const moveCursor = (e, over) => {
      const r = reel.getBoundingClientRect();
      const s = dragging ? 0.5 : (over ? 1 : 0.55);
      cursor.style.transform = 'translate3d(' + (e.clientX - r.left) + 'px,' + (e.clientY - r.top) + 'px,0) scale(' + s + ')';
    };
    reel.addEventListener('pointermove', (e) => {
      if (e.pointerType !== 'mouse') return;
      const r = reel.getBoundingClientRect();
      px = e.clientX - r.left;
      keyCard = null;
      reel.classList.add('hover');
      moveCursor(e, !!e.target.closest('.rcard'));
    });
    reel.addEventListener('pointerleave', () => { px = null; dragging = false; reel.classList.remove('hover'); });
    reel.addEventListener('wheel', (e) => {
      if (Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return;
      e.preventDefault();
      x -= e.deltaX;
      bx += e.deltaX * 0.4;
    }, { passive: false });
    front.addEventListener('pointerdown', (e) => {
      if (e.button !== 0) return;
      dragging = true;
      moved = 0;
      lastX = e.clientX;
      front.setPointerCapture(e.pointerId);
    });
    front.addEventListener('pointermove', (e) => {
      if (!dragging) return;
      const dx = e.clientX - lastX;
      lastX = e.clientX;
      moved += Math.abs(dx);
      x += dx;
      bx -= dx * 0.4;
    });
    front.addEventListener('pointerup', () => { dragging = false; });
    front.addEventListener('pointercancel', () => { dragging = false; });
    cards.forEach((card) => {
      card.addEventListener('focus', () => {
        keyCard = card;
        reel.scrollLeft = 0;
        front.parentElement.scrollLeft = 0;
        const g = geo.find((it) => it.el === card);
        if (g) x = wrap(reel.clientWidth / 2 - g.left - g.w / 2, period);
      });
      card.addEventListener('blur', () => { if (keyCard === card) keyCard = null; });
    });
    front.addEventListener('click', (e) => {
      const card = e.target.closest('.rcard');
      if (!card) return;
      if (moved > 8) { moved = 0; return; }
      openCard(card);
    });
    cards.forEach((card) => card.addEventListener('keydown', (e) => {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      e.preventDefault();
      openCard(card);
    }));
  }

  /* ---------- 复制联系方式 ---------- */
  $$('.copy').forEach((b) => b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = '已复制'; }
    catch {
      const r = document.createRange(); r.selectNodeContents(b.previousElementSibling);
      getSelection().removeAllRanges(); getSelection().addRange(r); b.textContent = '已选中，按 Ctrl+C';
    }
    setTimeout(() => { b.textContent = '复制'; }, 1800);
  }));

  /* ---------- 滚动渐显 ---------- */
  const revEls = $$('.case-head, .case-body, .strip li, .vcard, .acc, .svc, .steps li, .timeline > li');
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const io = new IntersectionObserver((ents) => ents.forEach((en) => {
      if (!en.isIntersecting) return;
      en.target.classList.add('in'); io.unobserve(en.target);
    }), { threshold: 0.06, rootMargin: '0px 0px -24px 0px' });
    revEls.forEach((el) => {
      if (el.getBoundingClientRect().top < innerHeight * 0.96) return;
      el.classList.add('rev'); io.observe(el);
    });
  }

  /* ---------- 中英切换 ---------- */
  const dict = window.I18N || {};
  const textOrig = new WeakMap();
  const attrOrig = new WeakMap();
  const titleZh = document.title;
  const swap = (src, en) => {
    const key = (src || '').trim();
    if (!key) return src;
    const value = en && dict[key] ? dict[key] : key;
    return src.replace(key, value);
  };
  function applyLang(lang) {
    const en = lang === 'en';
    document.documentElement.lang = en ? 'en' : 'zh-CN';
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (!n.nodeValue || !n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        const p = n.parentElement;
        if (!p || p.closest('#lang, .logo, .qsel, script, style')) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      },
    });
    let node;
    while ((node = walker.nextNode())) {
      if (!textOrig.has(node)) textOrig.set(node, node.nodeValue);
      node.nodeValue = swap(textOrig.get(node), en);
    }
    $$('[alt], [aria-label], [data-cap]').forEach((el) => {
      if (el.id === 'lang' || el.closest('.qsel')) return;
      ['alt', 'aria-label', 'data-cap'].forEach((name) => {
        if (!el.hasAttribute(name)) return;
        let bag = attrOrig.get(el);
        if (!bag) { bag = {}; attrOrig.set(el, bag); }
        if (!(name in bag)) bag[name] = el.getAttribute(name);
        el.setAttribute(name, swap(bag[name], en));
      });
    });
    $$('meta[name="description"], meta[property="og:title"], meta[property="og:description"]').forEach((el) => {
      let bag = attrOrig.get(el);
      if (!bag) { bag = {}; attrOrig.set(el, bag); }
      if (!('content' in bag)) bag.content = el.getAttribute('content');
      el.setAttribute('content', swap(bag.content, en));
    });
    document.title = swap(titleZh, en);
    const btn = $('#lang');
    btn.textContent = en ? '中文' : 'EN';
    btn.setAttribute('aria-label', en ? '切换到中文' : 'Switch to English');
    try { localStorage.setItem('lx-lang', en ? 'en' : 'zh'); } catch (err) { /* private mode */ }
    $$('.qsel button').forEach((b) => {
      const text = qText(b.dataset.q);
      b.textContent = text.label;
      b.setAttribute('aria-label', text.aria);
    });
    syncHeroCap();
    if (!lb.hidden) {
      const it = list[idx];
      let caption = (it && it.caption) || '';
      if (currentEls) {
        const el = currentEls[idx];
        const img = $('img', el);
        caption = el.dataset.cap || (img && img.alt) || caption;
      } else if (heroImgs.length) caption = heroImgs[idx].alt || caption;
      const prefix = list.length > 1 ? `${idx + 1} / ${list.length}` : '';
      cap.textContent = prefix && caption ? `${prefix} · ${caption}` : (caption || prefix);
    }
  }
  const queryLang = new URLSearchParams(location.search).get('lang');
  let saved = null;
  try { saved = localStorage.getItem('lx-lang'); } catch (err) { /* private mode */ }
  const startLang = queryLang === 'en' || queryLang === 'zh' ? queryLang : (saved === 'en' ? 'en' : 'zh');
  if (startLang === 'en') applyLang('en');
  $('#lang').addEventListener('click', () => applyLang(document.documentElement.lang === 'en' ? 'zh' : 'en'));
})();
