// Door numbers are wing.floor.door, e.g. 1.2.3 = wing 1, 2nd floor, door 3.
// Phones with a German keyboard type commas, so any separator is accepted,
// and "9214" is read as 9.2.14 because wing and floor are always one digit.

import { say } from '../site/words.js';

// Arabic (٠-٩ and ۰-۹) and Hindi (०-९) digits, for keyboards that type those
const plain = (s) => s.replace(/[\u0660-\u0669\u06f0-\u06f9\u0966-\u096f]/g, (c) => c.charCodeAt(0) - (c < '\u06f0' ? 0x660 : c < '\u0966' ? 0x6f0 : 0x966));
// "Wing 1.2.3" is fine too, in the page's language as well as in English and German
const before = () => ['wing', 'flügel', 'fluegel', 'wg', 'door', 'tür', 'tuer', say('wing').toLowerCase(), say('door').toLowerCase()];

export function parseDoor(raw, maxFloor = 4) {
  let s = plain(String(raw || '')).trim().toLowerCase();
  const word = before().find((w) => w && s.startsWith(w));
  if (word) s = s.slice(word.length).replace(/^[.\s]+/, '');
  if (!s) return { error: say('door_empty') };
  if (/[^0-9.,;:\s/\-–—_\u060c\u066b]/.test(s)) return { error: say('door_digits') };
  let parts = s.split(/[^0-9]+/).filter(Boolean);
  if (parts.length === 1 && parts[0].length >= 2) {
    const d = parts[0];
    parts = d.length === 2 ? [d[0], d[1]] : [d[0], d[1], d.slice(2)];
  }
  if (!parts.length || parts.length > 3) return { error: say('door_shape') };
  const wing = Number(parts[0]);
  if (!(wing >= 1 && wing <= 9)) return { error: say('door_wing') };
  if (parts.length === 1) return { wing, floor: null, door: null };
  const floor = Number(parts[1]);
  const door = parts.length === 3 ? Number(parts[2]) : null;
  if (floor > maxFloor) return { wing, floor: maxFloor, door, floorNote: say('door_top', { max: maxFloor, floor }) };
  return { wing, floor, door };
}

export function doorHash(r) {
  return r.floor != null ? `${r.wing}.${r.floor}${r.door != null ? `.${r.door}` : ''}` : `wing-${r.wing}`;
}
