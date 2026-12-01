// Without IntersectionObserver the content must still show, so reveal all.
(() => {
  const nodes = document.querySelectorAll('.reveal, .reveal-hero');
  if (!('IntersectionObserver' in window)) {
    nodes.forEach((n) => n.classList.add('is-visible'));
    return;
  }
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (e.isIntersecting) {
        e.target.classList.add('is-visible');
        io.unobserve(e.target);
      }
    });
  }, { threshold: 0.15 });
  nodes.forEach((n) => io.observe(n));
})();
