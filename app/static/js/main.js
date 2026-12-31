(() => {
  const header = document.querySelector('[data-header]');
  const toggle = document.querySelector('[data-menu-toggle]');
  const nav = document.querySelector('[data-nav]');

  const closeMenu = () => {
    if (!toggle || !nav) return;
    nav.classList.remove('is-open');
    toggle.setAttribute('aria-expanded', 'false');
  };

  if (header) {
    const syncHeader = () => header.classList.toggle('is-scrolled', window.scrollY > 8);
    syncHeader();
    window.addEventListener('scroll', syncHeader, { passive: true });
  }

  if (toggle && nav) {
    toggle.addEventListener('click', () => {
      const open = nav.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', String(open));
    });

    nav.querySelectorAll('a').forEach((link) => link.addEventListener('click', closeMenu));

    document.addEventListener('click', (event) => {
      if (!nav.classList.contains('is-open')) return;
      if (nav.contains(event.target) || toggle.contains(event.target)) return;
      closeMenu();
    });

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && nav.classList.contains('is-open')) {
        closeMenu();
        toggle.focus();
      }
    });

    window.addEventListener('resize', () => {
      if (window.innerWidth > 860) closeMenu();
    });
  }

  document.querySelectorAll('[data-readiness]').forEach((readiness) => {
    const metrics = readiness.querySelectorAll('[data-readiness-metric]');
    const title = readiness.querySelector('[data-recommendation-title]');
    const description = readiness.querySelector('[data-recommendation-description]');
    const action = readiness.querySelector('[data-recommendation-action]');

    metrics.forEach((metric) => {
      metric.addEventListener('click', () => {
        metrics.forEach((item) => {
          const active = item === metric;
          item.classList.toggle('is-active', active);
          item.setAttribute('aria-pressed', String(active));
        });

        if (title) title.textContent = metric.dataset.title || '';
        if (description) description.textContent = metric.dataset.description || '';
        if (action) action.textContent = metric.dataset.action || 'Discuss this area';
      });
    });
  });
})();
