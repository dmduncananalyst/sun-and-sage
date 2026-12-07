(() => {
  const mobilePages = document.querySelector('.blog-category-mobile-pages');
  if (!mobilePages) return;

  const main = mobilePages.parentElement;
  const cards = [...main.querySelectorAll('.loanHubGrid > article.loanHubItem')];
  const desktopPager = main.querySelector('.blog-category-pagination');
  const templates = [...mobilePages.querySelectorAll('template[data-page]')];
  const pageSize = Number(mobilePages.dataset.pageSize);
  const requestedPage = new URLSearchParams(location.search).get('blog-page');
  const selectedPage = Math.max(0, templates.findIndex(template => template.dataset.page === requestedPage));
  const mobilePager = templates[selectedPage].content.firstElementChild?.cloneNode(true);
  if (mobilePager) mobilePages.before(mobilePager);

  const phone = window.matchMedia('(width < 600px)');
  function updatePagination() {
    const start = selectedPage * pageSize;
    cards.forEach((card, index) => {
      card.hidden = phone.matches && (index < start || index >= start + pageSize);
    });
    if (desktopPager) desktopPager.hidden = phone.matches;
    if (mobilePager) mobilePager.hidden = !phone.matches;
  }
  updatePagination();
  phone.addEventListener('change', updatePagination);
})();
