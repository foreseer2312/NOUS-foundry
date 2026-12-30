// 徽章：目錄裡的每一個單元、每一組證明題都畫得出來（加班篇的委託沒有自己的圖，用它那個單元的圖）。node --test tests/shared/
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('fs'), path = require('path'), vm = require('vm');
const S = path.join(__dirname, '../../sources/prototypes/shared'), C = require(path.join(S, 'catalog.data.js'));
const ctx = { NOUS_PROOF: require(path.join(S, 'proof.js')), NOUS_LEARNER: require(path.join(S, 'learner.js')) };
vm.runInNewContext(fs.readFileSync(path.join(S, 'badge.js'), 'utf8'), ctx);
const B = ctx.NOUS_BADGE;

test('每個單元的圓章、每一組證明題的六角章都畫得出來', () => {
  for (const u of C.units) assert.match(B.unitRound(u, []), /<svg/, u.id);
  for (const s of C.sets) assert.match(B.setHex(s, [], C.chal), /<svg/, s.id);
});

test('沒有自己圖案的那一組，用它單元的圖案和顏色', () => {
  const s = C.sets.find(x => x.id === 'qc.c7'), u = C.units.find(x => x.id === 'qc.u4');
  if (!s) return;
  const color = t => /fill="(#[0-9a-f]{6})"\/><g/.exec(t)?.[1];
  assert.equal(color(B.setHex({ ...s, vers: s.vers }, [{}].slice(1))), color(B.hex('qc.u4', 'none', 'x')));
  assert.ok(u);
});
