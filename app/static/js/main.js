(() => {
  const reveals = document.querySelectorAll('.reveal, .reveal-hero');
  const live = document.querySelectorAll('[data-live]');

  if (!('IntersectionObserver' in window)) {
    reveals.forEach((node) => node.classList.add('is-visible'));
    live.forEach((node) => node.classList.add('is-live'));
    return;
  }

  const revealer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      const seen = entry.intersectionRect.height;
      if (entry.isIntersecting && (entry.intersectionRatio >= 0.12 || seen >= innerHeight * 0.3)) {
        entry.target.classList.add('is-visible');
        revealer.unobserve(entry.target);
      }
    });
  }, { threshold: [0, 0.06, 0.12, 0.25] });
  reveals.forEach((node) => revealer.observe(node));

  const pacer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => entry.target.classList.toggle('is-live', entry.isIntersecting));
  }, { rootMargin: '80px 0px' });
  live.forEach((node) => pacer.observe(node));

  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const astro = document.querySelector('.astro');
  const verdict = document.querySelector('.verdict');
  if (astro && verdict) {
    const IDLE_MS = 15000;
    const EVERY_MS = 4000;
    const chips = [...document.querySelectorAll('.chip')];
    const wedges = [...astro.querySelectorAll('.astro-wedge')];
    let turn = 0;
    let current = Number(chips.find((node) => node.getAttribute('aria-pressed') === 'true')?.dataset.index ?? 0);
    let touched = false;
    let idle = 0;
    let cycle = 0;

    const show = (index) => {
      const chip = chips.find((node) => Number(node.dataset.index) === index);
      if (!chip) return;
      current = index;
      const delta = ((-index * 30 - turn) % 360 + 540) % 360 - 180;
      turn += delta;
      astro.style.setProperty('--turn', `${turn}deg`);
      chips.forEach((node) => node.setAttribute('aria-pressed', String(node === chip)));
      const row = chip.parentElement;
      if (row.scrollWidth > row.clientWidth) {
        const box = chip.getBoundingClientRect();
        const left = row.scrollLeft + box.left - row.getBoundingClientRect().left - (row.clientWidth - box.width) / 2;
        row.scrollTo({ left, behavior: calm ? 'auto' : 'smooth' });
      }
      wedges.forEach((node) => node.classList.toggle('is-picked', Number(node.dataset.index) === index));
      const { slug, status, name, dates, title, line } = chip.dataset;
      verdict.classList.remove('is-own', 'is-out', 'is-swap');
      if (status) verdict.classList.add(`is-${status}`);
      verdict.querySelector('use').setAttribute('href', `#z-${slug}`);
      verdict.querySelector('.verdict-name b').textContent = name;
      verdict.querySelector('.verdict-name span').textContent = dates;
      verdict.querySelector('.verdict-title').textContent = title;
      verdict.querySelector('.verdict-line').textContent = line;
      void verdict.offsetWidth;
      verdict.classList.add('is-swap');
    };

    const rest = (state) => {
      clearTimeout(idle);
      clearInterval(cycle);
      idle = 0;
      cycle = 0;
      astro.dataset.auto = state;
    };
    const wander = () => {
      if (document.hidden) return;
      let next = current;
      while (next === current) next = Math.floor(Math.random() * chips.length);
      show(next);
    };
    const arm = () => {
      if (touched || calm || idle || cycle) return;
      astro.dataset.auto = 'armed';
      idle = setTimeout(() => {
        idle = 0;
        astro.dataset.auto = 'on';
        verdict.setAttribute('aria-live', 'off');
        wander();
        cycle = setInterval(wander, EVERY_MS);
      }, IDLE_MS);
    };
    const pick = (index) => {
      touched = true;
      rest('off');
      verdict.setAttribute('aria-live', 'polite');
      show(index);
    };

    chips.forEach((node) => node.addEventListener('click', () => pick(Number(node.dataset.index))));
    wedges.forEach((node) => node.addEventListener('click', () => pick(Number(node.dataset.index))));
    new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) arm();
      else if (!touched) rest('idle');
    }, { threshold: 0.5 }).observe(astro);
  }

  const hero = document.querySelector('.hero');
  const dock = document.querySelector('.dock');
  if (!hero) return;

  if (dock) {
    new IntersectionObserver(([entry]) => {
      dock.classList.toggle('is-on', !entry.isIntersecting);
    }, { rootMargin: '-72px 0px 0px 0px' }).observe(hero);
  }

  if (calm || !matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  let frame = 0;
  hero.addEventListener('pointermove', (event) => {
    if (frame) return;
    frame = requestAnimationFrame(() => {
      const box = hero.getBoundingClientRect();
      hero.style.setProperty('--px', ((event.clientX - box.left) / box.width - 0.5).toFixed(3));
      hero.style.setProperty('--py', ((event.clientY - box.top) / box.height - 0.5).toFixed(3));
      frame = 0;
    });
  }, { passive: true });
})();
