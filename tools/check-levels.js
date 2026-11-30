// node tools/check-levels.js : every seeded level is solvable, no two levels repeat (even with colours swapped), and a twist summary
const SJ = require('../src/core.js'), seeds = require('./seeds.json');
const seen = new Map(), tw = {}; let dup = 0, bad = 0, plain = 0;
for (let n = 1; n <= seeds.length; n++) {
  const st = SJ.level(n, seeds[n - 1]), p = SJ.params(n);
  if (!st || !SJ.solve(st, 150000)) { bad++; console.log('UNSOLVED', n); continue; }
  const m = {}; let k = 0; const c = x => (x < 0 ? x : (m[x] ??= k++));
  const lab = st.jars.map(j => j.map(c).join('')).join('|') + JSON.stringify([st.caps, st.funnel, st.lock && st.lock.map(c), st.crust, st.glass, st.bowl, st.hidden, st.wet && st.wet.map(c)]);
  if (seen.has(lab)) { dup++; console.log('REPEAT', n, 'same as', seen.get(lab)); } else seen.set(lab, n);
  const t = ['hidden', 'funnels', 'wet', 'locks', 'crusts', 'glasses', 'sizes', 'mix', 'grand'].filter(x => p[x]);
  if (n > 10 && !t.length) plain++; t.forEach(x => tw[x] = (tw[x] || 0) + 1);
}
console.log(`${seeds.length} levels, unsolved ${bad}, repeats ${dup}, plain levels after 10: ${plain}`); console.log(JSON.stringify(tw));
process.exit(bad || dup ? 1 : 0);
