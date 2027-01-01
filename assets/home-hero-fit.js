// Run immediately after the header, before the poster or video enters layout.
(() => {
  const header = document.getElementById('dd-header');
  if (!header) return;
  const update = () => document.documentElement.style.setProperty(
    '--ss-header-height', header.getBoundingClientRect().height + 'px'
  );
  update();
  new ResizeObserver(update).observe(header);
})();