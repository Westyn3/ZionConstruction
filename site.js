(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Header
  const top = $('.top'), burger = $('.burger');
  const menu = on => { top.classList.toggle('open', on); burger.setAttribute('aria-expanded', on); };
  burger.addEventListener('click', () => menu(!top.classList.contains('open')));
  const dds = $$('.dd'), drop = (d, on) => { d.classList.toggle('on', on); $('button', d).setAttribute('aria-expanded', on); };
  dds.forEach(d => $('button', d).addEventListener('click', () => { const on = !d.classList.contains('on'); dds.forEach(x => drop(x, x === d && on)); }));
  addEventListener('click', e => dds.forEach(d => { if (!d.contains(e.target)) drop(d, false); }));
  addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    const d = dds.find(x => x.classList.contains('on'));
    if (d) { drop(d, false); $('button', d).focus(); } else menu(false);
  });

  // Hero video: tall cut on phones, wide cut on everything else
  const hero = $('.hero video'), btn = $('.vid');
  if (hero) {
    const tall = matchMedia('(max-aspect-ratio: 4/5)').matches;
    if (tall) hero.poster = 'img/hero-tall-poster.jpg';
    hero.src = tall ? 'video/hero-tall.mp4' : 'video/hero.mp4';
    const icon = () => {
      btn.setAttribute('aria-label', hero.paused ? 'Play video' : 'Pause video');
      btn.innerHTML = hero.paused ? '<svg width="16" height="16" fill="currentColor"><path d="M3 1l12 7-12 7z"/></svg>' : '<svg width="16" height="16" fill="currentColor"><path d="M2 1h4v14H2zM10 1h4v14h-4z"/></svg>';
    };
    hero.addEventListener('play', icon); hero.addEventListener('pause', icon);
    btn.addEventListener('click', () => hero.paused ? hero.play() : hero.pause());
    icon();
    if (!still) hero.play().catch(() => {});
  }
  // Other clips play only while on screen
  const clips = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting && !still) e.target.play().catch(() => {}); else e.target.pause();
  }), { rootMargin: '100px' });
  $$('video[data-clip]').forEach(v => clips.observe(v));

  // Ground-up sequence
  const rise = $('.rise'), stages = rise ? $$('figure', rise) : [];
  const clamp = n => Math.min(1, Math.max(0, n));
  let queued = false;
  const frame = () => {
    queued = false;
    top.classList.toggle('solid', scrollY > 60);
    if (!rise) return;
    const all = clamp(-rise.getBoundingClientRect().top / (rise.offsetHeight - innerHeight)), n = stages.length;
    rise.style.setProperty('--all', all);
    stages.forEach((f, i) => {
      // each stage holds for a beat, then the next one rises over it
      const p = i ? clamp((all * n - i + .45) / .6) : 1;
      f.style.setProperty('--p', p);
      f.style.setProperty('--q', clamp((all * n - i + .45) / 1.6));
      f.setAttribute('aria-hidden', 'false');
    });
  };
  const ask = () => { if (!queued) { queued = true; requestAnimationFrame(frame); } };
  addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); frame();

  // Photos rise into place once
  if (!still && 'IntersectionObserver' in window) {
    const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.firstElementChild.classList.add('in'); seen.unobserve(e.target); } }), { threshold: .12 });
    $$('.shots>*').forEach(s => { s.firstElementChild.classList.add('up'); seen.observe(s); });
  }

  // Before and after slider
  $$('.ba input').forEach(r => r.addEventListener('input', () => r.parentElement.style.setProperty('--x', r.value + '%')));

  // Reasons: the photo follows whichever point is mid-screen
  const pts = $$('.pt'), shots = $$('.frame img');
  if (pts.length) {
    const mid = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      const n = pts.indexOf(e.target);
      pts.forEach((p, i) => p.classList.toggle('on', i === n));
      shots.forEach((s, i) => s.classList.toggle('on', i <= n));
    }), { rootMargin: '-50% 0px -50% 0px' });
    pts.forEach(p => mid.observe(p));
  }

  // Photo viewer
  const box = $('dialog'), pics = $$('button[data-full]');
  if (box) {
    let i = 0; const img = $('img', box);
    const show = n => { i = (n + pics.length) % pics.length; img.src = pics[i].dataset.full; img.alt = $('img', pics[i]).alt; };
    pics.forEach((b, n) => b.addEventListener('click', () => { show(n); box.showModal(); }));
    $('[data-prev]', box).addEventListener('click', () => show(i - 1));
    $('[data-next]', box).addEventListener('click', () => show(i + 1));
    $('[data-close]', box).addEventListener('click', () => box.close());
    box.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') show(i - 1); if (e.key === 'ArrowRight') show(i + 1); });
  }

  // Project form. Set data-endpoint on the <form> (Formspree or similar) to receive
  // entries by email. Until then it hands the visitor a ready-to-send text message.
  const form = $('form');
  if (form) {
    const say = $('#say'), out = $('#out'), fields = $$('input,select,textarea', form);
    try { const d = JSON.parse(sessionStorage.zionDraft || '{}'); fields.forEach(f => { if (d[f.id]) f.value = d[f.id]; }); } catch {}
    form.addEventListener('input', () => { try { sessionStorage.zionDraft = JSON.stringify(Object.fromEntries(fields.map(f => [f.id, f.value]))); } catch {} });
    const done = m => { say.textContent = m; };
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const url = form.dataset.endpoint;
      if (url) {
        try {
          const r = await fetch(url, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } });
          if (!r.ok) throw 0;
          form.reset(); try { delete sessionStorage.zionDraft; } catch {}
          return done('Sent. We will call you back at the number you gave.');
        } catch { return done('That did not go through. Please call 770-616-2503 instead.'); }
      }
      const text = fields.filter(f => f.value).map(f => `${f.labels[0].textContent}: ${f.value}`).join('\n');
      out.hidden = false; out.textContent = text;
      if (matchMedia('(pointer: coarse)').matches) { done('Your text message is ready. Press send in your messages app, or call 770-616-2503.'); location.href = 'sms:+17706162503?&body=' + encodeURIComponent(text); }
      else done('Text these details to 770-616-2503, or call and we will take them over the phone.');
    });
  }
})();
