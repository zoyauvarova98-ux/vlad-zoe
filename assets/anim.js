// Анимации при прокрутке, одинаковые во всех браузерах (Safari, Chrome, Firefox, телефоны).
// Используем Web Animations: прогресс задаёт прокрутка, а не время.
(function () {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const vh = () => window.innerHeight;
  const clamp = x => Math.max(0, Math.min(1, x));
  const items = [];

  // прогресс элемента: 0 — только показался снизу, 1 — дошёл до точки end (доля высоты экрана)
  function progress(el, start, end) {
    const r = el.getBoundingClientRect();
    const a = vh() * start, b = vh() * end;
    return clamp((a - r.top) / (a - b));
  }

  // --- появление блоков ---
  function setupReveal() {
    document.querySelectorAll('.rv').forEach(el => {
      const an = el.animate([{ opacity: 0, transform: 'translateY(46px)' }, { opacity: 1, transform: 'none' }], { duration: 1000, fill: 'both', easing: 'cubic-bezier(.2,.6,.3,1)' });
      an.pause();
      items.push({ an, upd: () => setT(an, 1000 * progress(el, 1, .86)) });
    });
    document.querySelectorAll('.open-up').forEach(el => {
      const an = el.animate([{ clipPath: 'inset(0 6% 0 6% round 0 0 36px 36px)' }, { clipPath: 'inset(0 0 0 0 round 0)' }], { duration: 1000, fill: 'both' });
      an.pause();
      items.push({ an, upd: () => setT(an, 1000 * progress(el, 1, .35)) });
    });
    document.querySelectorAll('.dr').forEach(el => {
      const rev = getComputedStyle(el).animationDirection === 'reverse' || el.style.animationDirection === 'reverse';
      const k = [{ transform: 'translateX(-6%)' }, { transform: 'translateX(4%)' }];
      const an = el.animate(rev ? k.reverse() : k, { duration: 1000, fill: 'both' });
      an.pause();
      items.push({ an, upd: () => { const r = el.getBoundingClientRect(); setT(an, 1000 * clamp((vh() - r.top) / (vh() + r.height))); } });
    });
    document.querySelectorAll('[data-parallax]').forEach(el => {
      const amp = Number(el.dataset.parallax) || 50;
      items.push({ upd: () => { const r = el.parentElement.getBoundingClientRect(); const p = clamp((vh() - r.top) / (vh() + r.height)); el.style.setProperty('--py', ((p - .5) * 2 * amp).toFixed(1) + 'px'); } });
    });
  }

  // --- рисованные линии: путь пересчитывается в пиксели, толщина не искажается ---
  function fitPath(path) {
    const svg = path.ownerSVGElement;
    const vb = (svg.dataset.vb || svg.getAttribute('viewBox')).split(/[\s,]+/).map(Number);
    svg.dataset.vb = vb.join(' ');
    const cs = getComputedStyle(svg);
    const W = parseFloat(cs.width), H = parseFloat(cs.height);
    if (!W || !H) return 0;
    const sx = W / vb[2], sy = H / vb[3];
    let i = 0;
    const d = path.dataset.d.replace(/-?\d*\.?\d+(e-?\d+)?/gi, n => {
      const v = Number(n); const out = (i % 2 === 0 ? (v - vb[0]) * sx : (v - vb[1]) * sy); i++; return out.toFixed(2);
    });
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    svg.setAttribute('preserveAspectRatio', 'none');
    path.setAttribute('d', d);
    return path.getTotalLength();
  }

  const drawn = [];
  function setupDraw() {
    document.querySelectorAll('path[data-draw]').forEach(p => drawn.push({ p, kind: p.dataset.draw, an: null, len: 0, done: false }));
    layoutDraw();
    // линии на афише и в закулисье — по ходу прокрутки
    drawn.filter(o => o.kind === 'scroll').forEach(o => items.push({ upd: () => {
      // кончик линии идёт чуть ниже середины экрана: рисуется ровно там, куда смотрите
      if (!o.an) return;
      const r = o.p.ownerSVGElement.getBoundingClientRect();
      setT(o.an, 1000 * clamp((vh() * .62 - r.top) / Math.max(r.height, 1)));
    } }));
    // кружки вокруг дат — когда календарь на экране
    once(document.getElementById('daty'), () => drawn.filter(o => o.kind === 'cal').forEach(o => play(o, 1700, Number(o.p.dataset.delay || 0) * 1000)));
    // двери — одна за другой
    const doors = document.querySelector('[data-doors]');
    if (doors) {
      const room = f => { const b = f.closest('button'); return b && b.previousElementSibling; };
      document.querySelectorAll('[data-door-fill]').forEach(f => { f.style.opacity = 0; const r = room(f); if (r) r.style.visibility = 'hidden'; });
      once(doors, () => {
        drawn.filter(o => o.kind === 'door').forEach(o => {
          const k = Number(o.p.dataset.door), part = Number(o.p.dataset.part);
          play(o, part === 0 ? 1300 : 700, k * 900 + (part === 0 ? 0 : 900 + (part - 1) * 260));
        });
        document.querySelectorAll('[data-door-fill]').forEach(f => {
          const k = Number(f.dataset.doorFill);
          f.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 900, delay: k * 900 + 1100, fill: 'forwards', easing: 'ease' })
            .finished.then(() => { f.style.opacity = 1; const r = room(f); if (r) r.style.visibility = ''; });
        });
      });
    }
  }

  function layoutDraw() {
    // заливки без анимации, но в тех же пикселях, что и контуры
    document.querySelectorAll('path[data-fit]').forEach(p => { if (p.ownerSVGElement.querySelector('path[data-draw]')) fitPath(p); });
    drawn.forEach(o => {
      const t = o.an ? o.an.currentTime : 0;
      if (o.an) o.an.cancel();
      o.len = fitPath(o.p) || 1;
      o.p.style.strokeDasharray = o.len + ' ' + (o.len + 2);
      o.an = o.p.animate([{ strokeDashoffset: o.len }, { strokeDashoffset: 0 }], { duration: 1000, fill: 'both', easing: o.kind === 'scroll' ? 'linear' : 'cubic-bezier(.45,.05,.3,1)' });
      o.an.pause();
      o.an.currentTime = o.done ? 1000 : t;
    });
  }

  function play(o, dur, delay) {
    if (!o.an) return;
    const t0 = performance.now() + delay;
    const step = now => {
      const k = clamp((now - t0) / dur);
      const e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      o.an.currentTime = 1000 * e;
      if (k < 1) requestAnimationFrame(step); else o.done = true;
    };
    requestAnimationFrame(step);
  }

  function once(el, fn) {
    if (!el) return;
    if (!('IntersectionObserver' in window)) return fn();
    const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); fn(); } }, { threshold: .3 });
    io.observe(el);
  }

  let ticking = false;
  function update() { ticking = false; items.forEach(i => i.upd()); }
  // не трогаем анимацию, если её положение не изменилось: меньше работы браузеру при прокрутке
  const setT = (an, t) => { t = Math.round(t); if (an._t !== t) { an._t = t; an.currentTime = t; } };
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }

  function start() {
    if (reduce.matches) {
      document.querySelectorAll('path[data-draw]').forEach(p => { p.setAttribute('d', p.dataset.d); });
      return;
    }
    setupReveal();
    setupDraw();
    update();
    addEventListener('scroll', onScroll, { passive: true });
    let rz;
    addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { layoutDraw(); update(); }, 150); });
  }

  // ждём, пока страница соберётся (petite-vue) и загрузятся шрифты
  let tries = 0;
  const ready = () => document.querySelector('.rv') && document.querySelector('path[data-d]');
  const go = () => { if (ready() || tries++ > 40) requestAnimationFrame(() => requestAnimationFrame(start)); else setTimeout(go, 250); };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(go); else addEventListener('load', go);
})();
