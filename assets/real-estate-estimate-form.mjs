import { calculateEstimate } from './real-estate-estimates.mjs';

for (const form of document.querySelectorAll('form[data-real-estate-calculator]')) {
  const numericFields = [...form.querySelectorAll('input[type="number"][data-field]')];
  const choices = [...form.querySelectorAll('[data-choice]')];
  const results = form.querySelector('[data-estimate-results]');
  const outputs = [...results.querySelectorAll('output')];
  const error = form.querySelector('[data-estimate-error]');
  const calculate = form.querySelector('button[data-calculate]');
  const locale = document.documentElement.lang || 'en';
  const money = new Intl.NumberFormat(locale, { style: 'currency', currency: 'USD' });
  const ratio = new Intl.NumberFormat(locale, { style: 'percent', maximumFractionDigits: 2 });
  const integer = new Intl.NumberFormat(locale, { maximumFractionDigits: 0 });

  function clear() {
    results.hidden = true;
    error.hidden = true;
    error.textContent = '';
    for (const output of outputs) output.textContent = '';
    for (const field of [...numericFields, ...choices]) field.removeAttribute('aria-invalid');
  }

  calculate.addEventListener('click', () => {
    clear();
    if (!form.checkValidity()) {
      const field = form.querySelector('input:invalid, select:invalid');
      error.textContent = field?.matches('select') ? field.options[0].textContent :
        form.querySelector('[data-estimate-message="invalidNumber"]').textContent;
      error.hidden = false;
      field?.setAttribute('aria-invalid', 'true');
      field?.focus();
      return;
    }
    const inputs = Object.fromEntries(numericFields.map(field => [
      field.dataset.field,
      field.value === '' && !field.required ? 0 : field.valueAsNumber,
    ]));
    const selected = Object.fromEntries(choices.map(field => [field.dataset.choice, field.value]));
    try {
      if (numericFields.every(field => field.value === '')) throw new RangeError('invalidNumber');
      const values = calculateEstimate(form.dataset.realEstateCalculator, inputs, selected);
      values.forEach((value, index) => {
        const output = outputs[index];
        const unit = output.dataset.unit;
        output.textContent = unit === 'percent' ? ratio.format(value / 100) :
          unit === 'months' ? integer.format(value) : money.format(value);
      });
      results.hidden = false;
    } catch (failure) {
      error.textContent = form.querySelector(`[data-estimate-message="${CSS.escape(failure.message)}"]`)?.textContent ??
        form.querySelector('[data-estimate-message="invalidNumber"]').textContent;
      error.hidden = false;
    }
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    calculate.click();
  });
  form.addEventListener('reset', clear);
}
