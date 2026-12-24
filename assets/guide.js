(() => {
  'use strict';
  for (const prefix of ['', 'zillow-', 'property-taxes-', 'closing-dates-', 'adu-law-2027-', 'million-home-']) {
    const dialog = document.getElementById(prefix + 'guide-request');
    const openButton = document.getElementById(prefix + 'guide-open');
    if (!dialog || !openButton) continue;
    const form = dialog.querySelector('.hs-form-frame');
    const formViewport = form.closest('.guide-form-viewport');
    const confirmation = document.getElementById(prefix + 'guide-confirmation');

    openButton.addEventListener('click', () => dialog.showModal());
    dialog.querySelector('.guide-close').addEventListener('click', () => dialog.close());
    dialog.addEventListener('close', () => openButton.focus());

    window.addEventListener('hs-form-event:on-submission:success', event => {
      if (event.detail?.formId !== form.dataset.formId) return;
      formViewport.hidden = true;
      confirmation.hidden = false;
    });
  }
})();
