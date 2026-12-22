// The words the scripts add to a page, in the page's language. They come from _data/i18n/, through _includes/words.html.
const words = JSON.parse(document.getElementById('words').textContent);

// say('door_top', { max: 4, floor: 7 }): the words by that name, with the blanks filled in
export const say = (name, values = {}) => (words[name] ?? '').replace(/\{(\w+)\}/g, (all, key) => values[key] ?? all);
export const floorName = (n) => words.floors[n];
export const wingWords = (n) => words.wings[n - 1]; // { dye, where }
export const placeName = (name) => words.places[name];
// between the parts of a list: Arabic has its own comma
export const comma = document.documentElement.lang === 'ar' ? '، ' : ', ';
