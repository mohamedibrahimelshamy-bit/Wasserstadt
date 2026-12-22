// Works out a year's bill from what somebody typed in. Only calculates: the page is calculator.js, the prices are
// in tariffs.js. Nothing in here or there sends anything anywhere.
const bill = {
  // Rounds to cents
  cents: function (value) {
    return Math.round((value + Number.EPSILON) * 100) / 100;
  },

  // Arabic and Hindi digits, for keyboards that type those
  plain: function (raw) {
    return String(raw == null ? '' : raw).replace(/[\u0660-\u0669\u06f0-\u06f9\u0966-\u096f]/g, (c) => c.charCodeAt(0) - (c < '\u06f0' ? 0x660 : c < '\u0966' ? 0x6f0 : 0x966)).replace(/\u066b/g, ',').replace(/\u066c/g, '.');
  },

  // Reads a number the way people copy it from a statement, a contract or a meter, German or English:
  // "2.923,000", "2,923.5", "119,800", "62.5", "1.665,00 €". Returns null when there is no number.
  number: function (raw, unit) {
    const s = bill.plain(raw).replace(/[^0-9.,-]/g, '');
    if (!/[0-9]/.test(s) || /-/.test(s)) return null;
    const last = Math.max(s.lastIndexOf('.'), s.lastIndexOf(','));
    if (last < 0) return Number(s);
    const digits = (t) => t.replace(/[.,]/g, '');
    const head = digits(s.slice(0, last)), tail = digits(s.slice(last + 1));
    const both = s.includes('.') && s.includes(','), many = !both && s.split(s[last]).length > 2;
    const whole = Number(head + tail), split = Number(`${head || 0}.${tail || 0}`);
    if (both) return split;
    if (many) return whole;
    // One separator and three digits after it: thousands for euros and heat ("1.500 kWh"), except the ",000" that
    // statements put behind whole kilowatt hours ("561,000"). Water and areas are never that large: decimals.
    if (tail.length === 3 && head.length <= 3 && Number(head) > 0) {
      if (unit === 'eur') return whole;
      if (unit === 'kwh') return tail === '000' && Number(head) >= 20 ? Number(head) : whole;
    }
    return split;
  },

  // "4.1.2", "4,1,2", "412" or "wing 4": the wing is the first digit
  wingOfDoor: function (raw) {
    const s = bill.plain(raw).trim().toLowerCase().replace(/^(wing|flügel|fluegel|fl\.?|door|tür|tuer)\s*|^[\p{L}\p{M}]+[.:\s]+/u, '');
    return /^[1-9]([^0-9\p{L}]|[0-9]|$)/u.test(s) && !/\p{L}/u.test(s) ? Number(s[0]) : null;
  },

  // The years there are prices for, newest first
  years: function (wing) {
    const years = Object.keys(TARIFFS).map(Number).sort((a, b) => b - a);
    if (!wing) return years;
    if (WING_TARIFF[wing]) return years.filter((y) => TARIFFS[y][WING_TARIFF[wing]]);
    return years.filter((y) => Object.keys(TARIFFS[y]).length > 2); // an average needs more than a few wings
  },

  prices: function (wing, year) {
    if (WING_TARIFF[wing]) return TARIFFS[year][WING_TARIFF[wing]];
    const all = Object.values(TARIFFS[year]), result = {};
    Object.keys(all[0]).forEach((key) => {
      const values = all.map((t) => t[key]);
      result[key] = values.reduce((a, b) => a + b, 0) / values.length;
    });
    return result;
  },

  // What a flat of this size uses in a normal year, for everybody who does not know their own numbers. The building
  // shares out 30% of the heating and hot water costs by area and 70% by use, so the two prices together tell how
  // much is used for each m².
  typical: function (what, prices, area, heated) {
    if (!prices || !area) return null;
    if (what === 'heat') return Math.round(heated * prices.heatingBase / prices.heatingConsumption * 7 / 3);
    const perM2 = what === 'hot' ? prices.warmWaterBase / prices.warmWaterConsumption * 7 / 3 : COLD_WATER_PER_M2;
    return Math.round(area * perM2 * 10) / 10;
  },

  // What was used: copied from the statement (one number for each meter), from two readings of each meter, or typical
  used: function (input, what, typical) {
    const unit = what === 'heat' ? 'kwh' : 'm3';
    if (input.mode === 'typical' || (input.typical && input.typical[what])) return { value: typical, guess: true };
    let sum = null;
    const add = (x) => { sum = (sum || 0) + x; };
    if (input.mode === 'used') {
      [].concat(input.used[what]).map((raw) => bill.number(raw, unit)).forEach((x) => { if (x !== null) add(x); });
    } else {
      for (const meter of input.meters[what]) {
        const from = bill.number(meter.from, unit), to = bill.number(meter.to, unit);
        if (from === null && to === null) continue;
        if (from === null || to === null) return { value: null };
        if (to < from) return { value: null, backwards: true };
        add(to - from);
      }
    }
    return { value: sum === null ? null : Math.round(sum * 1000) / 1000 };
  },

  // Everything the page shows. Lines appear as soon as what they need is there; missing says what is not.
  work: function (input) {
    const wing = input.wing, area = bill.number(input.area, 'm2') || null;
    const out = { running: [], heating: [], missing: [], guessed: {}, used: {}, year: null, hasRunning: false };
    // The heated part of a flat is 93% of its living area on average (wings 3 and 4 in 2025)
    out.guess = { heatingArea: area ? Math.round(area * 0.93 * 10) / 10 : null, tax: null };
    let heated = bill.number(input.heatingArea, 'm2');
    if (heated === null && area) { heated = out.guess.heatingArea; out.guessed.heatingArea = true; }

    const years = bill.years(wing), year = years.includes(input.year) ? input.year : years[0];
    const p = wing ? bill.prices(wing, year) : null;
    ['heat', 'hot', 'cold'].forEach((what) => {
      const u = bill.used(input, what, bill.typical(what, p, area, heated));
      u.odd = !u.guess && u.value !== null && u.value > (what === 'heat' ? 30000 : 400);
      out.used[what] = u;
    });
    if (!wing) out.missing.push('wing');
    if (!area) out.missing.push('area');
    ['heat', 'hot', 'cold'].forEach((what) => { if (out.used[what].value === null) out.missing.push(what); });

    if (wing) {
      const heat = out.used.heat.value, hot = out.used.hot.value, cold = out.used.cold.value;
      out.year = year;
      out.guessed.prices = !!p.estimated;
      const add = (id, price, amount, unit) => {
        if (price && amount !== null) out.heating.push({ id, price, amount, unit, exact: price * amount, cost: bill.cents(price * amount) });
      };
      const water = ALL_WATER_YEARS.includes(year) ? (cold === null || hot === null ? null : cold + hot) : cold;
      add('heating_base', p.heatingBase, heated, 'm2');
      add('heating_used', p.heatingConsumption, heat, 'kwh');
      add('heating_facade', p.additionalHeating, heated, 'm2');
      add('hot_base', p.warmWaterBase, area, 'm2');
      add('hot_used', p.warmWaterConsumption, hot, 'm3');
      add('water', p.coldWater, water, 'm3');
      add('sewage', p.sewage, water, 'm3');
      add('meter_rent', p.deviceRent, cold, 'm3');
      add('meter_reading', p.coldWaterLogging, cold, 'm3');

      const o = OPERATING_COSTS[year];
      out.hasRunning = !!(o && o.wings[wing]);
      if (out.hasRunning && area) {
        out.guess.tax = bill.cents(o.lines[0].total / o.area * area);
        o.lines.forEach((line) => {
          const push = (total, share, of, unit) => out.running.push({ id: line.id, total, share, of, unit, wing: line.by === 'wing' ? wing : null, cost: bill.cents(total * share / of) });
          if (line.by === 'area') push(line.total, area, o.area, 'm2');
          if (line.by === 'wing' && line.total[wing]) push(line.total[wing], area, o.wings[wing], 'm2');
          if (line.by === 'alarm') { const n = bill.number(input.alarms, 'count'); if (n) push(line.total, n, o.alarms, 'alarms'); }
          if (line.by === 'cooling' && input.cooling) push(line.total, 1, o.cooling, 'flats');
          if (line.by === 'tax') {
            const own = bill.number(input.tax, 'eur');
            out.guessed.tax = own === null;
            out.running.push({ id: line.id, guess: own === null, cost: own === null ? out.guess.tax : bill.cents(own) });
          }
        });
      }
    }

    // The statement adds up the rounded operational costs, but the exact ones for heating and water
    const sum = (lines, key) => bill.cents(lines.reduce((all, line) => all + line[key], 0));
    out.sums = { running: sum(out.running, 'cost'), heating: sum(out.heating, 'exact') };
    out.total = bill.cents(out.sums.running + out.sums.heating);
    out.complete = !out.missing.length;

    // Prepayments: for the year, or twelve months
    const times = input.per === 'month' ? 12 : 1;
    const paid = { running: bill.number(input.paid.running, 'eur'), heating: bill.number(input.paid.heating, 'eur') };
    const known = paid.heating !== null && (!out.hasRunning || paid.running !== null);
    out.paid = known ? bill.cents(times * (paid.heating + (out.hasRunning ? paid.running : 0))) : null;
    out.halfPaid = !known && (paid.heating !== null || (out.hasRunning && paid.running !== null));
    out.balance = out.complete && known ? bill.cents(out.paid - out.total) : null;
    return out;
  }
};
