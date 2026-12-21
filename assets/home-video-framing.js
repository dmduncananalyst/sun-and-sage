((bindFraming) => {
  // Set the approved initial crop as soon as the parser inserts the video.
  // Waiting for deferred scripts can expose a top-aligned poster for one paint.
  const observer = new MutationObserver(() => {
    const video = document.getElementById('home-introduction-video');
    if (!video) return;
    observer.disconnect();
    bindFraming(video);
  });
  observer.observe(document, { childList: true, subtree: true });
})(function bindFraming(video) {
  const tabletAndLaptop = matchMedia('(768px <= width <= 1280px)');
  const mobile = matchMedia('(max-width: 760px), (max-width: 1023px) and (orientation: landscape) and (pointer: coarse)');
  let frame;

  function positionVideo(time) {
    // Keep the entry centered, then favor the floor and furnishings as the view opens.
    const progress = Math.min(1, Math.max(0, (time - 1.25) / 2.5));
    const eased = progress * progress * (3 - 2 * progress);
    const interior = Math.min(1, Math.max(0, (time - 4) / 2.5));
    const headroom = 0.11 + 0.14 * interior * interior * (3 - 2 * interior);
    // Cap the top crop in source-frame coordinates, even on short viewports.
    // The poster and both video sources are 16:9, even before metadata arrives.
    const aspect = video.videoHeight ? video.videoWidth / video.videoHeight : 16 / 9;
    const croppedHeight = 1 - video.clientHeight * aspect / video.clientWidth;
    const vertical = croppedHeight > 0 ? Math.min(50 + 50 * eased, 100 * headroom / croppedHeight) : 50;
    video.style.setProperty('object-position', `${50 + 5 * eased}% ${vertical}%`, 'important');
  }

  function update() {
    positionVideo(video.currentTime);
    if (!video.paused) frame = requestAnimationFrame(update);
  }

  function sync() {
    cancelAnimationFrame(frame);
    if (mobile.matches) {
      // One fixed crop for the full walk. Only viewport changes can alter the fit.
      video.style.setProperty('object-position', '40% 50%', 'important');
      video.style.setProperty('object-fit', video.clientWidth * 9 > video.clientHeight * 16 ? 'contain' : 'cover', 'important');
      return;
    }
    video.style.removeProperty('object-fit');
    if (tabletAndLaptop.matches) update();
    else video.style.removeProperty('object-position');
  }

  window.addEventListener('resize', () => { if (mobile.matches) sync(); });
  mobile.addEventListener('change', sync);
  tabletAndLaptop.addEventListener('change', sync);
  for (const event of ['playing', 'pause', 'seeked']) video.addEventListener(event, sync);
  sync();
});
