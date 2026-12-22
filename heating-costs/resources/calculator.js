// The bill calculator's page: asks one question at a time, shows what bill.js works out from the answers, and remembers
// them in this browser (localStorage) for the next visit. Nothing is ever sent anywhere, and the page says so: keep it
// that way.
(function () {
  const TEXT = window.CALC_TEXT, STATEMENT = window.CALC_STATEMENT, KEY = 'bill-calculator';
  const locale = window.CALC_NUMBERS; // how this language writes numbers
  const UNITS = { m2: 'm²', m3: 'm³', kwh: 'kWh', alarms: TEXT.unit_alarms, flats: TEXT.unit_flats };
  const USES = ['heat', 'hot', 'cold'];
  const show = (value, min, max) => value.toLocaleString(locale, { minimumFractionDigits: min, maximumFractionDigits: max });

  const blank = () => ({
    door: '', wing: '', year: null, area: '', heatingArea: '',
    mode: '', // where the numbers come from: used (the statement), readings (the meters) or typical (neither)
    used: { heat: [''], hot: ['', ''], cold: ['', ''] }, // most flats have two water meters
    meters: { heat: [{ from: '', to: '' }], hot: [{ from: '', to: '' }], cold: [{ from: '', to: '' }] },
    typical: { heat: false, hot: false, cold: false },
    tax: '', alarms: '2', cooling: false,
    per: 'month', paid: { running: '', heating: '' }, sure: false // sure: they looked at an unlikely prepayment and it is right
  });
  function remembered() {
    const start = blank();
    try {
      const old = JSON.parse(localStorage.getItem(KEY));
      if (!old) return start;
      Object.keys(start).forEach((key) => { if (typeof old[key] === typeof start[key] || key === 'year' || key === 'wing') start[key] = old[key]; });
      if (start.wing === 'worst') start.wing = ''; // no longer offered
      USES.forEach((w) => { start.used[w] = [].concat(start.used[w], '').slice(0, w === 'heat' ? 1 : 2); }); // was a single number until December 2026
      const fine = USES.every((w) => Array.isArray(start.meters[w]) && start.meters[w].length && start.used[w].length && w in start.typical);
      return fine && start.paid && 'heating' in start.paid ? start : blank();
    } catch (e) {
      return blank();
    }
  }

  new Vue({
    el: '#app',
    data: { input: remembered(), step: 'door', editing: false, depth: 0, wings: false, oops: '', asking: false },
    computed: {
      out: function () { return bill.work(this.input); },
      years: function () { return bill.years(this.input.wing); },
      doorWing: function () { return bill.wingOfDoor(this.input.door); },
      filled: function () { return JSON.stringify({ ...this.input, year: null }) !== JSON.stringify(blank()); },
      steps: function () {
        return ['door', 'area', 'how', ...(this.input.mode === 'typical' ? [] : USES), ...(this.out.hasRunning || !this.input.wing ? ['cooling'] : []), 'paid'];
      },
      place: function () { return this.steps.indexOf(this.step); },
      progress: function () { return this.fill(TEXT.progress, { n: this.place + 1, all: this.steps.length }); },
      nextWord: function () { return this.editing ? TEXT.done : this.step === 'paid' ? TEXT.finish : TEXT.next; },

      // A whole year typed in as a month, or the other way round: gives 12 times too much or too little. Compared with
      // what the flat costs that is easy to see, so the page asks before it promises anybody a fortune.
      doubt: function () {
        const { paid, total } = this.out, monthly = this.input.per === 'month';
        if (paid === null || !total || this.input.sure) return null;
        const other = monthly ? paid / 12 : paid * 12, likely = (x) => x > total / 3 && x < total * 3;
        if (likely(paid) || !likely(other)) return null;
        const values = { typed: this.euros(monthly ? paid / 12 : paid), year: this.euros(paid) };
        return { other: monthly ? 'year' : 'month', title: monthly ? TEXT.doubt_year : TEXT.doubt_month, say: this.fill(monthly ? TEXT.doubt_year_say : TEXT.doubt_month_say, values), yes: monthly ? TEXT.doubt_year_yes : TEXT.doubt_month_yes, no: monthly ? TEXT.doubt_year_no : TEXT.doubt_month_no };
      },

      // The big answer, and the sentence under it
      answer: function () {
        const o = this.out;
        if (o.balance === null) return { label: o.hasRunning ? TEXT.costs_all : TEXT.costs_heating, value: this.euros(o.total), why: this.fill(TEXT.monthly, { x: this.euros(o.total / 12) }) };
        const sums = { costs: this.euros(o.total), paid: this.euros(o.paid) };
        if (Math.abs(o.balance) < 1) return { label: TEXT.even, value: this.euros(0), why: this.fill(TEXT.why_even, sums) };
        return { label: o.balance > 0 ? TEXT.back : TEXT.owe, value: this.euros(Math.abs(o.balance)), why: this.fill(o.balance > 0 ? TEXT.why_back : TEXT.why_owe, sums) };
      },
      bars: function () {
        const o = this.out, most = Math.max(o.paid, o.total);
        return o.balance === null ? [] : [['paid', TEXT.bar_paid, o.paid], ['costs', TEXT.bar_costs, o.total]].map(([id, name, x]) => ({ id, name, value: this.euros(x), width: `${x / most * 100}%` }));
      },
      oldPrices: function () { return this.out.year < Math.max(...Object.keys(TARIFFS)) && this.out.year === this.years[0]; },
      // What somebody should know about the answer
      hints: function () {
        const o = this.out, guessed = USES.filter((w) => o.used[w].guess), hints = [];
        if (o.paid !== null && (o.paid > o.total * 3 || o.paid < o.total / 3)) hints.push(TEXT.hint_check);
        if (guessed.length === 3) hints.push(TEXT.hint_typical);
        else if (guessed.length) hints.push(this.fill(TEXT.hint_some, { x: guessed.map((w) => TEXT.uses[w]).join(TEXT.and) }));
        if (this.input.mode === 'readings') hints.push(TEXT.hint_year);
        if (o.guessed.prices) hints.push(TEXT.hint_estimated);
        if (this.oldPrices) hints.push(this.fill(TEXT.hint_old, { year: o.year }));
        if (!o.hasRunning) hints.push(TEXT.hint_no_running);
        return hints;
      },
      // The small print under the lines
      notes: function () {
        const o = this.out, notes = [];
        if (!ALL_WATER_YEARS.includes(o.year)) notes.push(this.fill(TEXT.note_old_water, { year: o.year }));
        if (o.guessed.heatingArea) notes.push(TEXT.note_heating_area);
        if (o.guessed.tax) notes.push(TEXT.note_tax);
        if (o.hasRunning) notes.push(TEXT.note_fans);
        return notes;
      },
      answers: function () {
        const i = this.input, o = this.out, unit = { heat: UNITS.kwh, hot: UNITS.m3, cold: UNITS.m3 };
        const wing = i.wing === 'average' ? TEXT.average : `${TEXT.wing} ${i.wing}`;
        const list = [{ step: 'door', name: TEXT.your_flat, value: this.doorWing ? `${bill.plain(i.door).replace(/^\D+|\D+$/g, '').replace(/\D+/g, '.')} (${wing})` : wing }, { step: 'area', name: TEXT.size, value: `${show(bill.number(i.area, 'm2') || 0, 0, 2)}\u00a0m²` }];
        if (i.mode === 'typical') list.push({ step: 'how', name: TEXT.use, value: TEXT.typical });
        else USES.forEach((w) => list.push({ step: w, name: TEXT.names[w], value: `${show(o.used[w].value || 0, 0, 3)}\u00a0${unit[w]}${o.used[w].guess ? ` (${TEXT.typical})` : ''}` }));
        if (o.hasRunning) list.push({ step: 'cooling', name: TEXT.cooling, value: i.cooling ? TEXT.say_yes : TEXT.say_no });
        list.push({ step: 'paid', name: TEXT.bar_paid, value: o.paid === null ? TEXT.unknown : this.fill(TEXT.a_year, { x: this.euros(o.paid) }) });
        return list;
      }
    },
    watch: {
      input: {
        deep: true,
        handler: function (input) {
          this.oops = '';
          try {
            if (this.filled) localStorage.setItem(KEY, JSON.stringify(input)); else localStorage.removeItem(KEY);
          } catch (e) { /* private browsing: works, only forgets */ }
        }
      },
      'input.paid': { deep: true, handler: function () { this.input.sure = false; } },
      doorWing: function (wing) { if (wing && wing !== this.input.wing) this.input.wing = wing; },
      'input.wing': function () { this.input.year = this.years[0]; }
    },
    created: function () {
      if (!this.years.includes(this.input.year)) this.input.year = this.years[0];
      // Somebody who was here before goes on where they left off
      const missing = this.out.missing;
      this.step = !missing.length ? 'result' : missing[0] === 'wing' ? 'door' : missing.length === 3 ? 'how' : missing[0];
      if (this.step === 'result' && this.doubt) Object.assign(this, { step: 'paid', editing: true, asking: true });
      this.wings = !!this.input.wing && !this.doorWing;
      // The back button of the browser goes back one question
      history.replaceState({ calc: this.step, editing: this.editing, depth: 0 }, '');
      addEventListener('popstate', (e) => {
        if (!e.state || !e.state.calc) return;
        const step = e.state.calc === 'result' && this.out.missing.length ? 'door' : e.state.calc;
        Object.assign(this, { step, editing: e.state.editing, depth: e.state.depth });
        this.arrive();
      });
    },
    methods: {
      go: function (step, editing) {
        Object.assign(this, { step, editing: !!editing, depth: this.depth + 1 });
        history.pushState({ calc: step, editing: this.editing, depth: this.depth }, '');
        this.arrive();
      },
      // Puts the new question at the top of the screen. Computers get the cursor in the field right away; phones
      // don't, because the keyboard would cover the picture.
      arrive: function () {
        this.oops = '';
        this.asking = false;
        this.$nextTick(() => {
          const card = this.$el.querySelector('.calc-card'), box = card.getBoundingClientRect();
          if (box.top < 84 || box.bottom > innerHeight) card.scrollIntoView({ block: 'start' });
          const field = matchMedia('(pointer: fine)').matches && card.querySelector('input[type="text"]');
          (this.step !== 'result' && field || card.querySelector('h2')).focus({ preventScroll: true });
        });
      },
      onward: function () {
        if (this.editing && this.step !== 'how' && !this.out.missing.length) this.go('result');
        else this.go(this.steps[this.place + 1] || 'result', this.editing);
      },
      back: function () {
        if (this.depth) history.back();
        else this.go(this.steps[this.place - 1]);
      },
      change: function (step) { this.go(step, true); },
      next: function () {
        this.oops = this.problem();
        if (this.oops) this.$nextTick(() => { const field = this.$el.querySelector('.calc-card input[type="text"]'); if (field) field.focus(); });
        else if (this.step === 'paid' && this.doubt) {
          this.asking = true;
          this.$nextTick(() => { this.$refs.doubt.focus({ preventScroll: true }); this.$refs.doubt.parentNode.scrollIntoView({ block: 'center' }); });
        } else this.onward();
      },
      pickPer: function (per) {
        if (per === this.input.per) this.input.sure = true; else this.input.per = per;
        this.$nextTick(this.onward);
      },
      // What is still wrong with this answer, if anything
      problem: function () {
        const i = this.input, o = this.out;
        if (this.step === 'door') return i.door.trim() && !this.doorWing ? TEXT.door_oops : i.wing ? '' : TEXT.door_empty;
        if (this.step === 'area') return bill.number(i.area, 'm2') ? '' : TEXT.area_oops;
        if (USES.includes(this.step)) return o.used[this.step].backwards ? TEXT.backwards : o.used[this.step].value === null ? TEXT.use_oops : '';
        if (this.step === 'paid') return o.paid !== null ? '' : o.hasRunning ? TEXT.paid_oops : TEXT.use_oops;
        return '';
      },
      pickWing: function (wing) { this.input.door = ''; this.input.wing = wing; this.$nextTick(this.onward); },
      pickHow: function (mode) {
        const i = this.input;
        i.mode = mode;
        USES.forEach((w) => { i.typical[w] = false; });
        // the statement has the sums for the whole year, the contract the amount for a month
        if (!i.paid.running && !i.paid.heating) i.per = mode === 'used' ? 'year' : 'month';
        this.$nextTick(this.onward);
      },
      pickCooling: function (yes) { this.input.cooling = yes; this.$nextTick(this.onward); },
      typed: function (what) { this.input.typical[what] = false; },
      unknown: function () {
        if (this.step === 'paid') this.input.paid = { running: '', heating: '' };
        else this.input.typical[this.step] = true;
        this.$nextTick(this.onward);
      },
      addMeter: function (what) { this.input.meters[what].push({ from: '', to: '' }); },
      removeMeter: function (what) { this.input.meters[what].splice(1); },
      forget: function () {
        if (!window.confirm(TEXT.delete_sure)) return;
        this.input = blank();
        this.input.year = this.years[0];
        this.wings = false;
        this.go('door');
      },
      fill: function (text, values) { return text.replace(/\{(\w+)\}/g, (all, key) => values[key]); },
      money: function (x) { return `${show(x, 2, 2)}\u00a0€`; },
      euros: function (x) { return `${show(Math.round(x), 0, 0)}\u00a0€`; },
      made: function (what) {
        const u = this.out.used[what];
        return u.value === null || u.guess ? '' : this.fill(TEXT.made, { x: `${show(u.value, 0, 3)}\u00a0${UNITS[what === 'heat' ? 'kwh' : 'm3']}` });
      },
      huge: function () { return bill.number(this.input.area, 'm2') > 250; },
      name: function (line) { return TEXT.lines[line.id] + (line.wing && !STATEMENT ? ` FL ${line.wing}` : ''); },
      statementName: function (line) { return STATEMENT ? STATEMENT[line.id] + (line.wing ? ` FL ${line.wing}` : '') : ''; },
      how: function (line) {
        if (line.guess) return TEXT.guess;
        if (line.price) return `${show(line.amount, 0, 3)}\u00a0${UNITS[line.unit]} × ${show(line.price, 3, 3)}\u00a0€`;
        if (line.total) return `${this.money(line.total)} × ${show(line.share, 0, 2)} / ${show(line.of, 0, 2)}\u00a0${UNITS[line.unit]}`;
        return TEXT.own;
      }
    }
  });
})();
