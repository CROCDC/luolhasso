(() => {
  const reveals = document.querySelectorAll('.reveal, .reveal-hero');
  const live = document.querySelectorAll('[data-live]');

  // Without IntersectionObserver the content must still show and move.
  if (!('IntersectionObserver' in window)) {
    reveals.forEach((node) => node.classList.add('is-visible'));
    live.forEach((node) => node.classList.add('is-live'));
    return;
  }

  // A tall block (the rulebook on a phone) never has 12% of itself on screen
  // at once on a short viewport, so the bar is whichever is easier to meet.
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

  // Looping animations only run while their section is on screen: a swell
  // drifting under the fold costs frames nobody sees.
  const pacer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => entry.target.classList.toggle('is-live', entry.isIntersecting));
  }, { rootMargin: '80px 0px' });
  live.forEach((node) => pacer.observe(node));

  const hero = document.querySelector('.hero');
  const dock = document.querySelector('.dock');
  if (!hero) return;

  if (dock) {
    new IntersectionObserver(([entry]) => {
      dock.classList.toggle('is-on', !entry.isIntersecting);
    }, { rootMargin: '-72px 0px 0px 0px' }).observe(hero);
  }

  // The compass and the chart drift apart with the pointer. Mouse only: on
  // touch there is no hover position, and scrolling would fire it constantly.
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
