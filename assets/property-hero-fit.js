(() => {
  const header = document.getElementById('dd-header');
  const hero = document.querySelector('.propertyCollageHero');
  if (!header || !hero) return;

  const viewport = window.visualViewport;
  let frame;
  function fit() {
    frame = undefined;
    hero.style.removeProperty('scale');
    hero.style.removeProperty('margin-bottom');

    // Measure the original composition at the current breakpoint.
    const bounds = hero.getBoundingClientRect();
    const height = Math.min(window.innerHeight, viewport?.height ?? Infinity);
    const width = Math.min(document.documentElement.clientWidth, viewport?.width ?? Infinity);
    const available = height - (bounds.top + window.scrollY);
    if (available <= 0 || !bounds.height || !bounds.width) return;

    const scale = Math.min(1, available / bounds.height, width / bounds.width);
    if (scale === 1) return;

    const margin = parseFloat(getComputedStyle(hero).marginBottom);
    hero.style.transformOrigin = 'center top';
    hero.style.scale = scale;
    // Remove the unused layout height so the next section follows the scaled hero.
    hero.style.setProperty('margin-bottom', `${margin - bounds.height * (1 - scale)}px`, 'important');
  }

  function scheduleFit() {
    if (frame === undefined) frame = requestAnimationFrame(fit);
  }

  fit();
  const observer = new ResizeObserver(scheduleFit);
  observer.observe(header);
  observer.observe(hero);
  window.addEventListener('resize', scheduleFit);
  viewport?.addEventListener('resize', scheduleFit);
})();
