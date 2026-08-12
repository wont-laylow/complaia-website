(() => {
  const header = document.querySelector('[data-header]');
  const toggle = document.querySelector('[data-menu-toggle]');
  const nav = document.querySelector('[data-nav]');

  const syncHeader = () => {
    if (header) header.classList.toggle('is-scrolled', window.scrollY > 8);
  };

  const closeMenu = () => {
    if (!toggle || !nav) return;
    nav.classList.remove('is-open');
    toggle.setAttribute('aria-expanded', 'false');
  };

  syncHeader();
  window.addEventListener('scroll', syncHeader, { passive: true });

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
      if (event.key === 'Escape') {
        closeMenu();
        toggle.focus();
      }
    });

    window.addEventListener('resize', () => {
      if (window.innerWidth > 860) closeMenu();
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    const readiness = document.querySelector("[data-readiness]");

    if (!readiness) return;


    const scoreNumber = readiness.querySelector("[data-score-number]");
    const scoreRing = readiness.querySelector("[data-score-ring]");
    const progressBars = readiness.querySelectorAll(".metric-fill");

    const targetScore = 72;
    let hasAnimated = false;


    function animateScore() {
        const duration = 1200;
        const start = performance.now();

        function update(time) {
            const elapsed = time - start;
            const progress = Math.min(elapsed / duration, 1);

            // smoother animation
            const eased =
                1 - Math.pow(1 - progress, 3);

            const currentScore =
                Math.round(targetScore * eased);

            scoreNumber.textContent = currentScore;

            const degrees =
                (currentScore / 100) * 360;

            scoreRing.style.setProperty(
                "--score-progress",
                `${degrees}deg`
            );

            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }

        requestAnimationFrame(update);
    }


    function animateBars() {
        progressBars.forEach((bar, index) => {
            const value = bar.dataset.progress;

            setTimeout(() => {
                bar.style.width = `${value}%`;
            }, 180 + index * 110);
        });
    }


    function startReadinessAnimation() {
        if (hasAnimated) return;

        hasAnimated = true;

        readiness.classList.add("is-visible");

        animateScore();
        animateBars();
    }


    const observer = new IntersectionObserver(
        entries => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    startReadinessAnimation();
                    observer.disconnect();
                }
            });
        },
        {
            threshold: 0.28
        }
    );

    observer.observe(readiness);


    /*
     * Interactive metrics
     */

    const metrics =
        readiness.querySelectorAll("[data-readiness-metric]");

    const title =
        readiness.querySelector("[data-recommendation-title]");

    const description =
        readiness.querySelector(
            "[data-recommendation-description]"
        );

    const action =
        readiness.querySelector(
            "[data-recommendation-action]"
        );


    metrics.forEach(metric => {

        metric.addEventListener("click", () => {

            metrics.forEach(item => {
                item.classList.remove("is-active");
            });

            metric.classList.add("is-active");


            /*
             * Small transition when recommendation changes
             */

            const recommendation =
                readiness.querySelector(
                    ".readiness-recommendation"
                );

            recommendation.classList.add(
                "is-changing"
            );


            setTimeout(() => {

                title.textContent =
                    metric.dataset.title;

                description.textContent =
                    metric.dataset.description;

                action.textContent =
                    metric.dataset.action;

                recommendation.classList.remove(
                    "is-changing"
                );

            }, 150);

        });

    });


    /*
     * Accessibility:
     * skip animation for reduced-motion users
     */

    if (
        window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches
    ) {
        readiness.classList.add("is-visible");

        scoreNumber.textContent = targetScore;

        scoreRing.style.setProperty(
            "--score-progress",
            `${targetScore * 3.6}deg`
        );

        progressBars.forEach(bar => {
            bar.style.width =
                `${bar.dataset.progress}%`;
        });

        hasAnimated = true;

        observer.disconnect();
    }
  });

  document.querySelectorAll('a[href^="#"]').forEach((link) => {
    link.addEventListener('click', (event) => {
      const id = link.getAttribute('href');
      if (!id || id === '#') return;
      const target = document.querySelector(id);
      if (!target) return;
      event.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });
})();
