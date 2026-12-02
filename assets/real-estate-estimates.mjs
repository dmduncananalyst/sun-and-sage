const sum = (...amounts) => amounts.reduce((total, amount) => total + amount, 0);
const percent = (amount, rate) => amount * (rate / 100);
const remaining = (amount, ...adjustments) => Math.max(0, amount - sum(...adjustments));

function months(years) {
  const term = years * 12;
  if (term < 1 || term > 1200 || Math.abs(term - Math.round(term)) > 1e-8) {
    throw new RangeError('invalidTerm');
  }
  return Math.round(term);
}

function paymentFactor(rate, term) {
  const monthlyRate = rate / 1200;
  return monthlyRate === 0 ? 1 / term : monthlyRate / -Math.expm1(-term * Math.log1p(monthlyRate));
}

function repayment(balance, annualRate, term, extra) {
  const scheduledPayment = balance * paymentFactor(annualRate, term);
  const monthlyRate = annualRate / 1200;
  if (!extra) return { months: term, interest: Math.max(0, scheduledPayment * term - balance) };

  let interest = 0;
  for (let month = 1; month <= term; month++) {
    const charge = balance * monthlyRate;
    interest += charge;
    const principal = Math.min(balance, scheduledPayment + extra - charge);
    balance -= principal;
    if (balance <= 1e-8 || month === term) return { months: month, interest };
  }
}

function purchaseWithFee(price, down, fee, financed, closing, credits, deposit) {
  if (down >= price) throw new RangeError('downPaymentBelowPrice');
  const cashCosts = closing + (financed ? 0 : fee);
  return [price - down, fee, price - down + (financed ? fee : 0),
    remaining(down + cashCosts, Math.min(credits, cashCosts), deposit)];
}

const calculators = {
  mortgagePayment: {
    fields: ['+principal', 'rate', '+years'],
    calculate: (principal, rate, years) => [principal * paymentFactor(rate, months(years))],
  },
  mortgagePayoff: {
    fields: ['+balance', 'rate', '+years', 'additionalPrincipal'],
    calculate(balance, rate, years, extra) {
      const term = months(years);
      const original = repayment(balance, rate, term, 0);
      const faster = repayment(balance, rate, term, extra);
      return [term, faster.months, term - faster.months, original.interest,
        Math.max(0, original.interest - faster.interest)];
    },
  },
  affordability: {
    fields: ['+monthlyIncome', 'monthlyDebt', 'downPayment', 'rate', '+years', 'monthlyPropertyTax',
      'monthlyInsurance', 'monthlyAssociationFees', 'monthlyMortgageInsurance', '%housingRatio', '%debtRatio'],
    calculate(income, debts, down, rate, years, tax, insurance, hoa, mi, housingRatio, debtRatio) {
      const housing = Math.max(0, Math.min(percent(income, housingRatio), percent(income, debtRatio) - debts));
      const mortgage = remaining(housing, tax, insurance, hoa, mi) / paymentFactor(rate, months(years));
      return [housing, mortgage, mortgage + down];
    },
  },
  homeEquityLoan: {
    fields: ['+principal', 'rate', '+years'],
    calculate(principal, rate, years) {
      const term = months(years);
      const payment = principal * paymentFactor(rate, term);
      return [payment, Math.max(0, payment * term - principal), payment * term];
    },
  },
  heloc: {
    fields: ['+balance', 'rate', '+drawYears', '+repaymentYears'],
    calculate(balance, rate, draw, repaymentYears) {
      months(draw);
      return [balance * (rate / 1200), balance * paymentFactor(rate, months(repaymentYears))];
    },
  },
  homeEquity: {
    fields: ['+propertyValue', 'firstMortgage', 'homeEquityLoan', 'heloc', 'otherSecuredDebt'],
    calculate(value, ...debts) {
      const equity = value - sum(...debts);
      return [equity, equity / value * 100];
    },
  },
  closingCost: {
    fields: ['+propertyPrice', 'transactionExpenses'],
    calculate: (price, expenses) => [expenses, expenses / price * 100],
  },
  buyerClosingCost: {
    fields: ['lenderFees', 'title', 'escrow', 'appraisal', 'recording', 'prepaidInterest',
      'insurance', 'taxDeposits', 'otherExpenses', 'credits'],
    calculate(...amounts) {
      const credits = amounts.pop();
      const expenses = sum(...amounts);
      return [expenses, remaining(expenses, credits)];
    },
  },
  sellerClosingCost: {
    fields: ['+salePrice', 'brokerageCompensation', 'title', 'escrow', 'transferTax', 'repairCredits', 'otherExpenses'],
    calculate(price, ...amounts) {
      const expenses = sum(...amounts);
      return [expenses, expenses / price * 100];
    },
  },
  downPaymentAndClosingCosts: {
    fields: ['+purchasePrice', '%downPaymentRate', 'closingCosts', 'downPaymentAssistance',
      'closingCostAssistance', 'credits', 'deposit'],
    calculate(price, downRate, costs, downAssistance, costAssistance, credits, deposit) {
      const down = percent(price, downRate);
      return [down, down + costs, remaining(remaining(down, downAssistance) +
        remaining(costs, costAssistance, credits), deposit)];
    },
  },
  sellerNetProceeds: {
    fields: ['+salePrice', 'firstMortgagePayoff', 'homeEquityPayoff', 'helocPayoff', 'otherLiens',
      'brokerageCompensation', 'otherClosingCosts', 'sellerConcessions', 'withholding'],
    calculate(price, ...amounts) {
      const deductions = sum(...amounts);
      return [deductions, price - deductions];
    },
  },
  fhaClosingCosts: {
    fields: ['+purchasePrice', 'downPayment', 'upfrontPremium', 'otherClosingCosts', 'credits', 'deposit'],
    choices: { premiumUnit: ['dollars', 'percent'], feeTreatment: ['finance', 'cash'] },
    calculate(price, down, value, closing, credits, deposit, choices) {
      if (choices.premiumUnit === 'percent' && value > 100) throw new RangeError('invalidPercentage');
      const fee = choices.premiumUnit === 'percent' ? percent(price - down, value) : value;
      return purchaseWithFee(price, down, fee, choices.feeTreatment === 'finance', closing, credits, deposit);
    },
  },
  vaClosingCosts: {
    fields: ['+purchasePrice', 'downPayment', '%fundingFeeRate', 'otherClosingCosts', 'credits', 'deposit'],
    choices: { feeTreatment: ['finance', 'cash', 'exempt'] },
    calculate(price, down, rate, closing, credits, deposit, choices) {
      const fee = choices.feeTreatment === 'exempt' ? 0 : percent(price - down, rate);
      return purchaseWithFee(price, down, fee, choices.feeTreatment === 'finance', closing, credits, deposit);
    },
  },
  cashClosingCosts: {
    fields: ['+purchasePrice', 'title', 'escrow', 'inspection', 'recording', 'taxes', 'otherExpenses', 'credits', 'deposit'],
    calculate(price, ...amounts) {
      const deposit = amounts.pop();
      const credits = amounts.pop();
      const expenses = sum(...amounts);
      const total = price + remaining(expenses, credits);
      return [expenses, total, remaining(total, deposit)];
    },
  },
};

export function calculateEstimate(type, inputs, choices = {}) {
  if (!Object.hasOwn(calculators, type)) throw new RangeError('unknownCalculator');
  const calculator = calculators[type];
  for (const [key, allowed] of Object.entries(calculator.choices ?? {})) {
    if (!allowed.includes(choices[key])) throw new RangeError('missingChoice');
  }
  const values = calculator.fields.map(field => {
    const constraint = field[0];
    const name = /^[+%]/.test(field) ? field.slice(1) : field;
    const value = inputs[name];
    if (name === 'fundingFeeRate' && choices.feeTreatment === 'exempt') return 0;
    if (!Number.isFinite(value) || value < 0 || value > Number.MAX_SAFE_INTEGER ||
        (constraint === '+' && value === 0) || (constraint === '%' && value > 100)) {
      throw new RangeError('invalidNumber');
    }
    return value;
  });
  const results = calculator.choices ? calculator.calculate(...values, choices) : calculator.calculate(...values);
  if (results.some(value => !Number.isFinite(value))) throw new RangeError('nonFiniteResult');
  return results;
}
