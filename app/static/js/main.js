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

  const astro = document.querySelector('.astro');
  const verdict = document.querySelector('.verdict');
  if (astro && verdict) {
    const chips = [...document.querySelectorAll('.chip')];
    const wedges = [...astro.querySelectorAll('.astro-wedge')];
    let turn = 0;
    const pick = (index) => {
      const chip = chips.find((node) => Number(node.dataset.index) === index);
      if (!chip) return;
      const delta = ((-index * 30 - turn) % 360 + 540) % 360 - 180;
      turn += delta;
      astro.style.setProperty('--turn', `${turn}deg`);
      chips.forEach((node) => node.setAttribute('aria-pressed', String(node === chip)));
      chip.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' });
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
    chips.forEach((node) => node.addEventListener('click', () => pick(Number(node.dataset.index))));
    wedges.forEach((node) => node.addEventListener('click', () => pick(Number(node.dataset.index))));
  }

  const hero = document.querySelector('.hero');
  const dock = document.querySelector('.dock');
  if (!hero) return;

  if (dock) {
    new IntersectionObserver(([entry]) => {
      dock.classList.toggle('is-on', !entry.isIntersecting);
    }, { rootMargin: '-72px 0px 0px 0px' }).observe(hero);
  }

  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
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
