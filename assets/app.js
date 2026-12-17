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
    $$('video', stage).forEach((v) => { v.pause(); v.removeAttribute('src'); v.load(); });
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

  // 默认播 480P，右下角可切回原画。切换时停在原来的进度。
  function qText(q) {
    const en = document.documentElement.lang === 'en';
    if (q === 'hd') return { label: en ? 'Original' : '原画', aria: en ? 'Original quality' : '原画质' };
    return { label: '480P', aria: en ? '480p' : '480P' };
  }
  function mountPlayer(low, hd, poster) {
    const wrap = document.createElement('div');
    wrap.className = 'player';
    const v = document.createElement('video');
    const useLow = !!low;
    v.poster = poster || '';
    v.preload = 'metadata';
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

  /* ---------- 首屏左右轮播 + 第二屏轨道 ---------- */
  let syncHeroCap = () => {};
  const hs = $('.hero-slider');
  if (hs) {
    const imgs = $$('.hs-img', hs), dots = $$('.hs-dots button', hs), capEl = $('.hs-cap', hs);
    heroImgs = imgs;
    let hi = 0, timer = null, capTimer = null;
    const go = (n) => {
      const ni = (n + imgs.length) % imgs.length;
      if (ni === hi) return;
      imgs[hi].classList.remove('active'); dots[hi].classList.remove('active');
      hi = ni;
      imgs[hi].classList.add('active'); dots[hi].classList.add('active');
      clearTimeout(capTimer); capEl.classList.add('fading');
      capTimer = setTimeout(() => { capEl.textContent = imgs[hi].alt; capEl.classList.remove('fading'); }, 220);
    };
    syncHeroCap = () => { capEl.textContent = imgs[hi].alt; capEl.classList.remove('fading'); };
    const start = () => { clearInterval(timer); timer = setInterval(() => go(hi + 1), 4500); };
    const stop = () => clearInterval(timer);
    $('.hs-prev', hs).addEventListener('click', (e) => { e.stopPropagation(); go(hi - 1); start(); });
    $('.hs-next', hs).addEventListener('click', (e) => { e.stopPropagation(); go(hi + 1); start(); });
    dots.forEach((d, i) => d.addEventListener('click', () => { go(i); start(); }));
    hs.addEventListener('mouseenter', stop); hs.addEventListener('mouseleave', start);
    const st = $('.hero-stage', hs);
    let sx = null, swiped = false;
    st.addEventListener('touchstart', (e) => { if (e.touches.length === 1) { sx = e.touches[0].clientX; swiped = false; stop(); } }, { passive: true });
    st.addEventListener('touchend', (e) => {
      if (sx == null) return;
      const dx = e.changedTouches[0].clientX - sx; sx = null;
      if (Math.abs(dx) > 36) { swiped = true; go(hi + (dx < 0 ? 1 : -1)); }
      start();
    }, { passive: true });
    st.addEventListener('click', () => {
      if (swiped) { swiped = false; return; }
      currentEls = null;
      heroImgs = imgs;
      openLB(imgs.map((im) => ({ src: im.src, caption: im.alt })), hi);
    });
    start();
  }

  const stageEl = $('.showcase-stage');
  const deck = stageEl ? $('.fan-deck', stageEl) : null;
  if (stageEl && deck) {
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const coarse = matchMedia('(pointer: coarse)').matches;
    const cards = $$('.fan-card', deck);
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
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
      const i = cards.indexOf(card);
      currentEls = cards;
      heroImgs = [];
      openLB(reelItems(), i < 0 ? 0 : i);
    };

    if (!coarse && !reduce) {
      cards.forEach((card) => {
        const inner = $('.fan-card-inner', card);
        if (!inner) return;
        card.addEventListener('pointermove', (event) => {
          const rect = card.getBoundingClientRect();
          const x = (event.clientX - rect.left) / rect.width;
          const y = (event.clientY - rect.top) / rect.height;
          inner.style.setProperty('--fan-rx', ((0.5 - y) * 5).toFixed(2) + 'deg');
          inner.style.setProperty('--fan-ry', ((x - 0.5) * 6).toFixed(2) + 'deg');
          inner.style.setProperty('--fan-mx', (x * 100).toFixed(1) + '%');
          inner.style.setProperty('--fan-my', (y * 100).toFixed(1) + '%');
        }, { passive: true });
        card.addEventListener('pointerleave', () => {
          inner.style.setProperty('--fan-rx', '0deg');
          inner.style.setProperty('--fan-ry', '0deg');
        });
      });
    }

    const options = { tilt: (10 * Math.PI) / 180, roll: 0, distance: 3.2, speed: 1.2, haze: 0.34, aperture: 0.75, introDuration: 1600 };
    const offsets = cards.map((_, index) => (index / cards.length) * Math.PI * 2);
    const depthAtCos = (cos) => (options.distance - 1) / (options.distance - cos);
    const farDepth = depthAtCos(-Math.abs(Math.min(...offsets.map((offset) => Math.cos(offset)))));
    stageEl.classList.add('is-orbit');
    const state = { rotation: 0, fling: 0, speedFactor: 1, intro: reduce ? 1 : 0, introStart: 0, raf: 0, last: 0, hovering: false, hovered: null, drag: null, suppressClick: false };
    const layout = { offsetX: 0, offsetY: 0, radius: 0, cardWidth: 0 };

    const measure = () => {
      const stageRect = stageEl.getBoundingClientRect();
      const deckRect = deck.getBoundingClientRect();
      const width = stageRect.width;
      const height = Math.max(deckRect.height, 320);
      const sinTilt = Math.sin(options.tilt);
      let cardWidth = clamp(width * 0.26, 120, 320);
      let radius = width * 0.58;
      let cardHeight = cardWidth / 0.71;
      let reachX = 0, lowY = 0, highY = 0;
      const samples = 96;
      for (let s = 0; s < samples; s += 1) {
        const spin = (s / samples) * Math.PI * 2;
        offsets.forEach((offset) => {
          const angle = spin + offset;
          const cos = Math.cos(angle);
          const depth = depthAtCos(cos);
          const x = Math.sin(angle) * radius * depth;
          const y = cos * radius * sinTilt * depth;
          reachX = Math.max(reachX, Math.abs(x) + (cardWidth / 2) * depth);
          lowY = Math.min(lowY, y - (cardHeight / 2) * depth);
          highY = Math.max(highY, y + (cardHeight / 2) * depth);
        });
      }
      const fit = Math.min(1, (width * 0.96) / (2 * reachX), (height * 0.94) / (highY - lowY));
      radius *= fit; cardWidth *= fit; cardHeight *= fit;
      layout.radius = radius;
      layout.cardWidth = cardWidth;
      layout.offsetX = stageRect.left - deckRect.left + width / 2 - deckRect.width / 2;
      layout.offsetY = stageRect.top - deckRect.top + height / 2 - deckRect.height / 2 - ((lowY + highY) / 2) * fit;
      cards.forEach((card) => { card.style.width = cardWidth.toFixed(1) + 'px'; });
    };

    const render = () => {
      const opened = 1 - Math.pow(1 - state.intro, 3);
      const spread = 0.18 + 0.82 * opened;
      const radius = layout.radius * spread;
      const sinTilt = Math.sin(options.tilt);
      const cosRoll = Math.cos(options.roll);
      const sinRoll = Math.sin(options.roll);
      cards.forEach((card, index) => {
        const angle = state.rotation + offsets[index] * spread;
        const cos = Math.cos(angle);
        const sin = Math.sin(angle);
        const depth = Math.max((options.distance - 1) / (options.distance - cos * spread), 0.2);
        const depthT = clamp((depth - farDepth) / (1 - farDepth), 0, 1);
        const hovered = card === state.hovered;
        const x = sin * radius * depth;
        const y = cos * radius * sinTilt * depth;
        const screenX = x * cosRoll - y * sinRoll;
        const screenY = x * sinRoll + y * cosRoll;
        const blur = options.aperture * 8 * Math.pow(1 - depthT, 1.7);
        const opacity = hovered ? 1 : 1 - options.haze * (1 - depthT);
        card.style.transform = 'translate(calc(-50% + ' + (screenX + layout.offsetX).toFixed(2) + 'px), calc(-50% + ' + (screenY + layout.offsetY).toFixed(2) + 'px)) scale(' + (depth * (hovered ? 1.05 : 1)).toFixed(4) + ')';
        card.style.zIndex = String(Math.round(depth * 100) + (hovered ? 200 : 0));
        card.style.opacity = opacity.toFixed(3);
        card.style.filter = blur > 0.2 && !hovered ? 'blur(' + blur.toFixed(2) + 'px)' : 'none';
      });
    };

    const startLoop = () => {
      if (state.raf || reduce) return;
      state.last = 0;
      state.raf = requestAnimationFrame(tick);
    };
    const stopLoop = () => { cancelAnimationFrame(state.raf); state.raf = 0; };
    function tick(now) {
      if (!state.last) state.last = now;
      const dt = Math.min((now - state.last) / 1000, 0.05);
      state.last = now;
      if (state.intro < 1 && state.introStart) state.intro = clamp((now - state.introStart) / options.introDuration, 0, 1);
      const speedTarget = state.hovering || state.drag ? 0 : 1;
      state.speedFactor += (speedTarget - state.speedFactor) * Math.min(1, dt * 6);
      state.rotation += ((options.speed / 60) * Math.PI * 2 * state.speedFactor + state.fling) * dt;
      state.fling *= Math.pow(0.92, dt * 60);
      render();
      state.raf = requestAnimationFrame(tick);
    }

    cards.forEach((card) => {
      card.addEventListener('pointerenter', () => { state.hovered = card; });
      card.addEventListener('pointerleave', () => { if (state.hovered === card) state.hovered = null; });
    });
    deck.addEventListener('pointerenter', () => { state.hovering = true; });
    deck.addEventListener('pointerleave', () => { state.hovering = false; });
    deck.addEventListener('pointerdown', (event) => {
      if (event.pointerType === 'mouse' && event.button !== 0) return;
      state.suppressClick = false;
      state.drag = { startX: event.clientX, lastX: event.clientX, lastMove: performance.now(), moved: false, velocity: 0 };
    });
    addEventListener('pointermove', (event) => {
      if (!state.drag) return;
      const dx = event.clientX - state.drag.lastX;
      state.drag.lastX = event.clientX;
      if (Math.abs(event.clientX - state.drag.startX) > 6) state.drag.moved = true;
      if (!state.drag.moved) return;
      const arm = Math.max(layout.radius, 120);
      state.rotation += dx / arm;
      const now = performance.now();
      const dt = Math.max(now - state.drag.lastMove, 8) / 1000;
      state.drag.velocity = dx / arm / dt;
      state.drag.lastMove = now;
    }, { passive: true });
    const endDrag = () => {
      if (!state.drag) return;
      if (state.drag.moved) { state.fling = clamp(state.drag.velocity, -5, 5); state.suppressClick = true; }
      state.drag = null;
    };
    addEventListener('pointerup', endDrag);
    addEventListener('pointercancel', endDrag);
    deck.addEventListener('click', (event) => {
      if (state.suppressClick) { state.suppressClick = false; event.preventDefault(); event.stopPropagation(); return; }
      const card = event.target.closest('.fan-card');
      if (card) openCard(card);
    }, true);
    let resizeFrame = 0;
    addEventListener('resize', () => {
      cancelAnimationFrame(resizeFrame);
      resizeFrame = requestAnimationFrame(() => { measure(); render(); });
    });
    measure();
    render();
    requestAnimationFrame(() => { measure(); render(); });
    if (!reduce && 'IntersectionObserver' in window) {
      const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) { if (!state.introStart) state.introStart = performance.now(); startLoop(); }
          else stopLoop();
        });
      }, { threshold: 0.15 });
      observer.observe(stageEl);
    } else if (!reduce) {
      state.introStart = performance.now();
      startLoop();
    }
  }

  const cursor = $('.cursor');
  if (cursor && matchMedia('(pointer: fine)').matches && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const label = $('span', cursor);
    let currentX = innerWidth / 2, currentY = innerHeight / 2, targetX = currentX, targetY = currentY;
    addEventListener('pointermove', (event) => { targetX = event.clientX; targetY = event.clientY; }, { passive: true });
    const move = () => {
      currentX += (targetX - currentX) * 0.17;
      currentY += (targetY - currentY) * 0.17;
      cursor.style.left = currentX + 'px';
      cursor.style.top = currentY + 'px';
      requestAnimationFrame(move);
    };
    move();
    document.addEventListener('pointerover', (event) => {
      const target = event.target.closest && event.target.closest('[data-cursor]');
      if (!target) return;
      label.textContent = target.dataset.cursor || 'PLAY';
      cursor.classList.add('is-active');
    });
    document.addEventListener('pointerout', (event) => {
      const target = event.target.closest && event.target.closest('[data-cursor]');
      if (!target || target.contains(event.relatedTarget)) return;
      cursor.classList.remove('is-active');
    });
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
        if (!p || p.closest('#lang, .logo, .qsel, .beian, script, style')) return NodeFilter.FILTER_REJECT;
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
