(() => {
  const links = document.querySelectorAll('main :is(.ss22-chapter-links, .ss43-chapter-links) a[href]');
  const sections = new Map();
  const inset = 10;

  function align(section) {
    const bounds = section.getBoundingClientRect();
    const contentTops = Array.from(section.children, child => child.getBoundingClientRect())
      .filter(rect => rect.width > 0 && rect.height > 0)
      .map(rect => rect.top);
    const start = contentTops.length ? Math.max(bounds.top, Math.min(...contentTops)) : bounds.top;
    window.scrollTo({top: window.scrollY + start - inset, behavior: 'instant'});
  }

  for (const link of links) {
    const {hash, pathname, origin} = new URL(link.href);
    if (!hash || origin !== location.origin || pathname !== location.pathname) continue;
    const section = document.getElementById(hash.slice(1));
    if (!section || section.tagName !== 'SECTION') continue;
    sections.set(hash, section);

    link.addEventListener('click', event => {
      if (event.defaultPrevented || event.button !== 0 || event.metaKey ||
          event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      if (location.hash !== hash) {
        const url = new URL(location.href);
        url.hash = hash;
        history.pushState(null, '', url);
      }
      if (!section.hasAttribute('tabindex')) section.tabIndex = -1;
      section.focus({preventScroll: true});
      align(section);
    });
  }

  function alignFragment() {
    const section = sections.get(location.hash);
    if (section) requestAnimationFrame(() => align(section));
  }

  window.addEventListener('hashchange', alignFragment);
  if (location.hash) window.addEventListener('load', alignFragment, {once: true});
})();
