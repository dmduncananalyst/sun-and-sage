/* v52: steady mobile framing. Keep Dominique fully visible without per-frame panning/jumps. */
(() => {
  'use strict';
  const video = document.getElementById('home-introduction-video');
  if (!video) return;
  const mobile = window.matchMedia('(max-width:760px), (max-width:1023px) and (orientation:landscape) and (pointer:coarse)');
  const poster = video.parentElement.querySelector('.dd-home-poster');
  function releasePoster() {
    if (!poster?.isConnected || video.paused || video.readyState < 2) return;
    poster.remove();
  }
  function waitForFrame() {
    if (!poster?.isConnected) return;
    if (video.requestVideoFrameCallback) {
      video.requestVideoFrameCallback(releasePoster);
    } else {
      requestAnimationFrame(() => requestAnimationFrame(releasePoster));
    }
  }
  if (poster) {
    video.addEventListener('playing', waitForFrame);
    // Some mobile engines deliver playing before the first compositor callback.
    video.addEventListener('timeupdate', () => {
      if (video.currentTime > 0 && poster.isConnected) requestAnimationFrame(releasePoster);
    });
    if (!video.paused && video.readyState >= 2) waitForFrame();
  }
  function apply() {
    if (mobile.matches) video.style.setProperty('--ss36-video-focus', '34%');
    else video.style.removeProperty('--ss36-video-focus');
    if (mobile.matches && poster?.isConnected) {
      poster.style.setProperty('--poster-focus', getComputedStyle(video).objectPosition);
    }
  }
  window.addEventListener('resize', apply, {passive:true});
  if (mobile.addEventListener) mobile.addEventListener('change', apply); else mobile.addListener(apply);
  apply();
})();
