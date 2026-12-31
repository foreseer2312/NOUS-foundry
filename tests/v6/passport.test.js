// 掌上晶圓廠的存一份、接回進度。
const test = require('node:test'), assert = require('node:assert/strict'), path = require('path');
const { open } = require(path.join(__dirname, '../../sources/prototypes/fab_v6/shared/passport.js')), K = 'nous.fab.v6.play';
const mem = (init = {}) => { const d = { ...init }; return { d, getItem: k => d[k] ?? null, setItem: (k, v) => { d[k] = String(v); } }; }, play = o => JSON.stringify({ v: 1, sc: { '1-1': 'a' }, ...o });

test('兩邊都有做到一半的晶片：整顆以這台為準，不能混成一顆', () => {
  const st = mem({ [K]: play({ chip: { u: 'fly', i: 0, did: [], miss: {} } }) }), b = open(st);
  b.load(open(mem({ [K]: play({ chip: { u: 'plant', i: 7, h: 0, die: 0, up: 1, did: ['room'], miss: {} } }) })).dump());
  assert.deepEqual(JSON.parse(st.getItem(K)).chip, { u: 'fly', i: 0, did: [], miss: {} });
});
test('只有另一台有做到一半的晶片，就接過來', () => {
  const st = mem({ [K]: play({ chip: null }) }), b = open(st); b.load(open(mem({ [K]: play({ chip: { u: 'plant', i: 7, h: 0 } }) })).dump());
  assert.deepEqual(JSON.parse(st.getItem(K)).chip, { u: 'plant', i: 7, h: 0 });
});
test('兩台都有設計到一半的晶片，留這台的整顆，不能一格一格混在一起', () => {
  const st = mem({ [K]: play({ dz: { u: 'fly', v: [], d: { V: 1 } } }) }), b = open(st); b.load(open(mem({ [K]: play({ dz: { u: 'moon', v: [{ V: .9 }], n: 7, bad: 3, d: { V: .8 } } }) })).dump());
  assert.deepEqual(JSON.parse(st.getItem(K)).dz, { u: 'fly', v: [], d: { V: 1 } });
});
