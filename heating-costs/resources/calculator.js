// The bill calculator's page: keeps what is typed in, shows what bill.js works out from it, and remembers it in this
// browser (localStorage) for the next visit. Nothing is ever sent anywhere, and the page says so: keep it that way.
(function () {
  const TEXT = window.CALC_TEXT, KEY = 'bill-calculator';
  const locale = document.documentElement.lang === 'de' ? 'de-DE' : 'en-GB';
  const UNITS = { m2: 'm²', m3: 'm³', kwh: 'kWh', alarms: TEXT.unit_alarms, flats: TEXT.unit_flats };
  const show = (value, min, max) => value.toLocaleString(locale, { minimumFractionDigits: min, maximumFractionDigits: max });

  const blank = () => ({
    door: '', wing: '', year: null, area: '', heatingArea: '',
    mode: 'readings',
    meters: { heat: [{ from: '', to: '' }], hot: [{ from: '', to: '' }], cold: [{ from: '', to: '' }] },
    used: { heat: '', hot: '', cold: '' },
    tax: '', alarms: '2', cooling: false,
    per: 'month', paid: { running: '', heating: '' }
  });
  function remembered() {
    const start = blank();
    try {
      const old = JSON.parse(localStorage.getItem(KEY));
      if (!old) return start;
      Object.keys(start).forEach((key) => { if (typeof old[key] === typeof start[key] || key === 'year' || key === 'wing') start[key] = old[key]; });
      const fine = ['heat', 'hot', 'cold'].every((w) => Array.isArray(start.meters[w]) && start.meters[w].length && w in start.used);
      return fine && start.paid && 'heating' in start.paid ? start : blank();
    } catch (e) {
      return blank();
    }
  }

  new Vue({
    el: '#app',
    data: { input: remembered(), tip: null },
    computed: {
      out: function () { return bill.work(this.input); },
      years: function () { return bill.years(this.input.wing); },
      doorError: function () { return !!this.input.door.trim() && !bill.wingOfDoor(this.input.door); },
      filled: function () { return JSON.stringify({ ...this.input, year: null }) !== JSON.stringify(blank()); },
      // The large line of the result, and the one under it
      headline: function () {
        const o = this.out;
        if (!o.complete) return o.total ? { label: TEXT.so_far, value: this.euros(o.total) } : null;
        if (o.balance === null) return { label: o.hasRunning ? TEXT.costs_all : TEXT.costs_heating, value: this.euros(o.total) };
        if (Math.abs(o.balance) < 1) return { label: TEXT.even, value: this.euros(0) };
        return { label: o.balance > 0 ? TEXT.back : TEXT.owe, value: this.euros(Math.abs(o.balance)) };
      },
      subline: function () {
        const o = this.out;
        if (!o.complete) return `${TEXT.missing}: ${o.missing.map((m) => TEXT.missing_names[m]).join(', ')}`;
        if (o.balance === null) return `${this.fill(TEXT.monthly, { x: this.euros(o.total / 12) })} ${o.halfPaid ? TEXT.half_paid : TEXT.add_paid}`;
        return this.fill(o.hasRunning ? TEXT.balance_all : TEXT.balance_heating, { costs: this.euros(o.total), paid: this.euros(o.paid) });
      },
      notes: function () {
        const o = this.out, notes = [];
        if (o.guessed.prices) notes.push(TEXT.note_estimated);
        if (o.year && !ALL_WATER_YEARS.includes(o.year)) notes.push(this.fill(TEXT.note_old_water, { year: o.year }));
        if (o.guessed.heatingArea && o.heating.length) notes.push(TEXT.note_heating_area);
        if (o.guessed.tax) notes.push(TEXT.note_tax);
        if (o.hasRunning) notes.push(TEXT.note_fans);
        return notes;
      }
    },
    watch: {
      input: {
        deep: true,
        handler: function (input) {
          try {
            if (this.filled) localStorage.setItem(KEY, JSON.stringify(input)); else localStorage.removeItem(KEY);
          } catch (e) { /* private browsing: works, only forgets */ }
        }
      },
      'input.door': function (door) {
        const wing = bill.wingOfDoor(door);
        if (wing && wing !== this.input.wing) { this.input.wing = wing; this.newest(); }
      }
    },
    created: function () {
      if (!this.years.includes(this.input.year)) this.newest();
      document.addEventListener('keydown', (e) => { if (e.key === 'Escape') this.tip = null; });
    },
    methods: {
      // The explanations behind the question marks, one open at a time
      ask: function (tip) { this.tip = this.tip === tip ? null : tip; },
      newest: function () { this.input.year = this.years[0]; },
      pickWing: function () {
        if (bill.wingOfDoor(this.input.door) !== this.input.wing) this.input.door = '';
        this.newest();
      },
      addMeter: function (what) { this.input.meters[what].push({ from: '', to: '' }); },
      removeMeter: function (what, i) { this.input.meters[what].splice(i, 1); },
      forget: function () {
        if (!window.confirm(TEXT.delete_sure)) return;
        this.input = blank();
        this.newest();
      },
      fill: function (text, values) { return text.replace(/\{(\w+)\}/g, (all, key) => values[key]); },
      money: function (x) { return `${show(x, 2, 2)}\u00a0€`; },
      euros: function (x) { return `${show(Math.round(x), 0, 0)}\u00a0€`; },
      usedText: function (what) {
        const u = this.out.used[what];
        return u.value === null ? '' : `= ${show(u.value, 0, 3)}\u00a0${UNITS[what === 'heat' ? 'kwh' : 'm3']}`;
      },
      name: function (line) { return TEXT.lines[line.id] + (line.wing && !TEXT.statement ? ` FL ${line.wing}` : ''); },
      statementName: function (line) { return TEXT.statement ? TEXT.statement[line.id] + (line.wing ? ` FL ${line.wing}` : '') : ''; },
      how: function (line) {
        if (line.guess) return TEXT.guess;
        if (line.price) return `${show(line.amount, 0, 3)}\u00a0${UNITS[line.unit]} × ${show(line.price, 3, 3)}\u00a0€`;
        if (line.total) return `${this.money(line.total)} × ${show(line.share, 0, 2)} / ${show(line.of, 0, 2)}\u00a0${UNITS[line.unit]}`;
        return TEXT.own;
      }
    }
  });
})();
