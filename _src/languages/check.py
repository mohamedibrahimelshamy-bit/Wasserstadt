#!/usr/bin/env python3
"""Compares every language with English: the same words, the same blanks to fill in, the same questions, links and pictures.
    pip install pyyaml && python3 _src/languages/check.py [language]
"""
import os, re, sys, glob, yaml
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); os.chdir(ROOT)
PAGES = ['contacts/contacts.md', 'faq/faq.md', 'heating-costs/heating-costs.md', 'locations/locations.md', 'manuals/manuals.md', 'maps/maps.md', 'smart_home/smart_home_ideas.md']
MAX = {'title': 27, 'line': 34}  # letters on the signs of the house front
bad = 0
def say(*a):
    global bad; bad += 1; print(' ', *a)
def flat(d, pre=''):
    if isinstance(d, dict): return {k: v for key, x in d.items() for k, v in flat(x, f'{pre}{key}.').items()}
    if isinstance(d, list): return {k: v for n, x in enumerate(d) for k, v in flat(x, f'{pre}{n}.').items()}
    return {pre[:-1]: d}
def load(p): return flat(yaml.safe_load(open(p, encoding='utf-8')))
def slug(h): return re.sub(r'[^\w\- ]', '', re.sub(r'<[^>]*>', '', h).strip().lower()).replace(' ', '-')
def ids(s, english): return re.findall(r'\{#([^}]+)\}', s) if not english else [(re.findall(r'\{#([^}]+)\}', h) or [slug(h)])[0] for h in re.findall(r'(?m)^###? (.*)$', s)]
def links(s):
    out = []
    for u in re.findall(r'\]\(([^)\s]+)\)|(?:src|href)="([^"]+)"', s): u = u[0] or u[1]; out.append(re.sub(r'^(\.\./)*(\./)?', '', u).split('/')[-1])
    return sorted(out)
def words(s): return re.sub(r'[*_`|>#]', '', re.sub(r'<[^>]+>|\]\([^)]*\)|\{[^}]*\}', ' ', s))
langs = sys.argv[1:] or sorted(os.path.basename(p)[:-4] for p in glob.glob('_data/i18n/*.yml') if not p.endswith('/en.yml'))
for l in langs:
    print(l)
    for part in ('i18n', 'calculator'):
        en, me = load(f'_data/{part}/en.yml'), load(f'_data/{part}/{l}.yml')
        for k in en:
            if k not in me: say(f'{part}: "{k}" is missing'); continue
            a, b = str(en[k] or ''), str(me[k] or '')
            if not b and (a or k == 'translation_note' and l != 'de'): say(f'{part}: "{k}" is empty')
            if sorted(re.findall(r'\{\w+\}', a)) != sorted(re.findall(r'\{\w+\}', b)): say(f'{part}: "{k}" needs the blanks {re.findall(r"{.*?}", a)}')
            if isinstance(en[k], str) and me[k] is not None and not isinstance(me[k], str): say(f'{part}: "{k}" needs quotes')
            if part == 'i18n' and k.startswith('windows.') and len(b) > MAX[k.split('.')[-1]]: say(f'{part}: "{k}" is too long for the sign ({len(b)} letters, {MAX[k.split(".")[-1]]} fit): {b}')
        for k in me:
            if k not in en: say(f'{part}: "{k}" is not in English')
    signs = yaml.safe_load(open(f'_data/i18n/{l}.yml', encoding='utf-8'))['windows']
    for p in PAGES:
        if not os.path.exists(f'{l}/{p}'): say(p, 'is missing'); continue
        a, b = open(p, encoding='utf-8').read().replace('\r', ''), open(f'{l}/{p}', encoding='utf-8').read().replace('\r', '')
        want, have = ids(a, True), ids(b, False)
        for x in want:
            if x not in have and x not in a.split('{: #')[-1:]: say(p, f'the heading for #{x} is missing (or has no {{#{x}}})')
        for x in sorted(set(links(a)) - set(links(b))): say(p, 'missing link or picture:', x)
        for x in sorted(set(links(b)) - set(links(a))): say(p, 'not in the English page:', x)
        for phone in set(re.findall(r'tel:[+\d]+', a)) - set(re.findall(r'tel:[+\d]+', b)): say(p, 'missing', phone)
        n = lambda s: sorted(re.sub(r'\D', '', x) for x in re.findall(r'\d[\d.,\u00a0\u202f ]*\d|\d', words(s)))
        lost = [x for x in set(n(a)) if n(a).count(x) > n(b).count(x)]
        if lost: say(p, 'numbers to check:', ', '.join(sorted(lost)))
        if len(re.findall(r'(?m)^\|', a)) != len(re.findall(r'(?m)^\|', b)): say(p, 'the tables have a different number of rows')
print('Nothing to fix.' if not bad else f'{bad} things to look at.')
sys.exit(1 if bad else 0)
