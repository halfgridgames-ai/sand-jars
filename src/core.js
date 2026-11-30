/* Sand Jars core: level rules, generator, solver. Shared by the game and the node build/test tools.
   A jar is an array of colour ids, bottom first, at most CAP long. Jars flagged as funnels pour one scoop at a time. */
const SJ = (() => {
  const CAP = 4;
  function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  // what each level number asks for (n is 1-based). See the design doc: a new twist is taught every 10 levels,
  // Hard levels end in 5 (and 8 from 51), the level after a Hard one is a breather.
  const TEACH = { 10: 'hidden', 20: 'funnel', 30: 'wet', 40: 'lock', 50: 'size', 60: 'crust', 70: 'mix', 80: 'glass', 100: 'grand' };
  const PAIRS = [['hidden', 'wet'], ['lock', 'funnel'], ['crust', 'hidden'], ['glass', 'wet'], ['lock', 'crust'], ['funnel', 'glass'], ['wet', 'lock'], ['hidden', 'glass'], ['size', 'mix'], ['mix', 'crust'], ['size', 'glass'], ['mix', 'hidden'], ['size', 'lock']];
  function params(n) {
    const teach = n > 100 && n % 100 === 0 ? 'grand' : TEACH[n] || null;
    const hard = !teach && n >= 15 && (n % 10 === 5 || (n > 50 && n % 10 === 8));
    let colors = n === 2 ? 2 : n <= 3 ? 3 : n <= 5 ? 4 : n <= 15 ? 5 : n <= 25 ? 6 : n <= 35 ? 7 : n <= 55 ? 8 : n <= 75 ? 9 : n <= 95 ? 10 : n <= 100 ? 11 : 10 + (Math.floor(n / 10) % 3);
    if (teach) colors -= 1; else if (hard) colors = Math.min(12, colors + 1); else if (n > 15 && n % 10 === 6) colors -= 1;
    // which twists could show up on this level
    const on = {
      hidden: n === 10 || (n > 10 && (n % 5 === 2 || n % 5 === 4)),
      funnel: n === 20 || (n > 20 && (n % 4 === 1 || (n >= 60 && n % 4 === 3))),
      wet: n === 30 || (n > 30 && n % 3 === 0),
      lock: n === 40 || (n > 40 && n % 4 === 2),
      crust: n === 60 || (n > 60 && n % 5 === 3),
      glass: n === 80 || (n > 80 && n % 4 === 3),
      size: n === 50 || (n > 50 && n % 3 === 1),
      mix: n === 70 || (n > 70 && n % 6 === 5),
    };
    const unlock = { hidden: 10, funnel: 20, wet: 30, lock: 40, size: 50, crust: 60, mix: 70, glass: 80 };
    let keep;
    if (teach) keep = [teach];
    else if (n > 100) { const pr = PAIRS[Math.floor(n / 10) % PAIRS.length]; keep = n % 10 === 6 ? [] : n % 3 === 0 ? pr : [pr[n % 3 - 1]]; }   // each decade mixes a pair of twists; breathers stay plain
    else keep = Object.keys(on).filter(k => on[k] && n > unlock[k]).sort((a, b) => unlock[b] - unlock[a]).slice(0, n < 90 ? 2 : 3);
    const has = k => keep.includes(k);
    return {
      colors, empties: 2, hard, teach,
      hidden: has('hidden'),
      funnels: has('funnel') ? (n >= 60 && n % 4 === 1 ? 2 : 1) : 0,
      wet: has('wet') ? (n >= 90 ? 2 : 1) : 0,
      locks: has('lock') ? 1 : 0,
      crusts: has('crust') ? 1 : 0,
      crustN: n < 80 ? 3 : 4,
      glasses: has('glass') ? 1 : 0,
      sizes: has('size') ? (n >= 90 && n % 2 ? 2 : 1) : 0,
      mix: has('mix'),
      grand: teach === 'grand',
    };
  }

  function topRun(j) { if (!j.length) return 0; const c = j[j.length - 1]; let k = 1; while (k < j.length && j[j.length - 1 - k] === c) k++; return k; }
  function done(j) { return j.length === 0 || (j.length === CAP && topRun(j) === CAP); }
  // big jars hold 5, small jars 3, the mixing bowl 2 and the Grand Jar 6; a colour is still 4 scoops
  const capOf = (st, i) => st.caps ? st.caps[i] : CAP;
  // finished: empty, or 4 of one colour. The bowl must end empty; the Grand Jar's colour only counts inside it
  function isDone(st, i) {
    const j = st.jars[i]; if (!j.length) return true;
    if (st.bowl === i) return false;
    const gr = st.grand; if (gr) { if (gr[0] === i) return j.length === gr[2] && topRun(j) === j.length; if (j.includes(gr[1])) return false; }
    return j.length === CAP && topRun(j) === CAP;
  }
  function solved(st) { return st.jars.every((j, i) => isDone(st, i)); }
  // the bowl swirls one scoop of a and one of b into two scoops of m
  function mixOf(st, x, y) { const m = st.mix; return m && ((x === m[0] && y === m[1]) || (x === m[1] && y === m[0])) ? m[2] : -1; }
  // the Grand Jar opens once every other colour is finished
  function grandOpen(st) { const gr = st.grand; return st.jars.every((j, k) => k === gr[0] || isDone(st, k) || j.every(c => c === gr[1])); }
  // how many scoops a pour from a to b moves (0 = not allowed)
  // a corked jar opens once a jar of its ribbon colour is finished; a crusted jar is stuck until its crust cracks
  function locked(st, i) { if (st.grand && st.grand[0] === i) return !grandOpen(st); const c = st.lock ? st.lock[i] : -1; return c >= 0 && !st.jars.some(j => j.length === CAP && j[0] === c && topRun(j) === CAP); }
  function blocked(st, i) { return (st.crust && st.crust[i] > 0) || locked(st, i); }
  function amount(st, a, b) {
    if (a === b) return 0; const A = st.jars[a], B = st.jars[b];
    if (blocked(st, a) || blocked(st, b)) return 0;
    if (!A.length || B.length >= capOf(st, b)) return 0;
    const top = A[A.length - 1];
    if (st.bowl === b) {   // the bowl takes one scoop at a time: the same colour, or the partner it mixes with
      if (st.wet && st.wet.includes(top) && topRun(A) > 1) return 0;
      return !B.length || B[0] === top || mixOf(st, B[0], top) >= 0 ? 1 : 0;
    }
    if (B.length && B[B.length - 1] !== top) return 0;
    const room = capOf(st, b) - B.length;
    if (st.wet && st.wet.length && st.wet.includes(A[A.length - 1])) { const run = topRun(A); return run <= room ? run : 0; }
    const run = st.funnel[a] ? 1 : topRun(A);
    return Math.min(run, room);
  }
  function apply(st, a, b) {
    const n = amount(st, a, b); if (!n) return 0;
    const c = st.jars[a][st.jars[a].length - 1];
    for (let i = 0; i < n; i++) { st.jars[a].pop(); st.jars[b].push(c); }
    const B = st.jars[b]; if (st.bowl === b && B.length === 2 && B[0] !== B[1]) { const m = mixOf(st, B[0], B[1]); B[0] = B[1] = m; }
    tick(st);
    return n;
  }
  // after every pour: crusts crack a little, and hourglass jars flip every `glass` pours
  function tick(st) {
    st.mv = (st.mv || 0) + 1;
    if (st.crust) for (let i = 0; i < st.crust.length; i++) if (st.crust[i] > 0) st.crust[i]--;
    if (st.glass) for (let i = 0; i < st.glass.length; i++) if (st.glass[i] && st.mv % st.glass[i] === 0) st.jars[i].reverse();
  }
  function clone(st) { return { jars: st.jars.map(j => j.slice()), funnel: st.funnel.slice(), caps: st.caps ? st.caps.slice() : null, wet: st.wet || [], lock: st.lock ? st.lock.slice() : null, crust: st.crust ? st.crust.slice() : null, glass: st.glass ? st.glass.slice() : null, mv: st.mv || 0, bowl: st.bowl === undefined ? -1 : st.bowl, mix: st.mix || null, grand: st.grand || null }; }
  function key(st) {
    const gl = st.glass && st.glass.some(Boolean);
    return st.jars.map((j, i) => (st.funnel[i] ? 'f' : '') + (capOf(st, i) !== CAP ? 'k' + capOf(st, i) : '') + (st.bowl === i ? 'B' : '') + (locked(st, i) ? 'L' + st.lock[i] : '') + (st.crust && st.crust[i] ? 'C' + st.crust[i] : '') + (gl && st.glass[i] ? 'G' : '') + j.join(',')).sort().join('|') + (gl ? '#' + (st.mv % 4) : '');
  }
  function moves(st, pruneUseless = true) {
    const out = [];
    for (let a = 0; a < st.jars.length; a++) {
      const A = st.jars[a]; if (!A.length || isDone(st, a)) continue;
      for (let b = 0; b < st.jars.length; b++) {
        const n = amount(st, a, b); if (!n) continue;
        // pouring a whole single-colour jar into an empty one changes nothing
        if (pruneUseless && !st.jars[b].length && topRun(A) === A.length && !st.funnel[a] && capOf(st, a) === capOf(st, b) && st.bowl !== b && st.bowl !== a) continue;
        out.push([a, b, n]);
      }
    }
    return out;
  }
  function score(st, m) {
    const [a, b, n] = m, B = st.jars[b], A = st.jars[a];
    let s = 0;
    if (B.length && B.length + n === CAP && topRun(B) === B.length) s += 100;  // finishes a jar
    if (st.bowl === b) s += B.length && B[0] !== A[A.length - 1] ? 60 : -15;
    else if (B.length) s += 20 + topRun(B) * 3; else s -= 10;
    if (n === topRun(A) && A.length - n > 0) s += 5;                            // uncovers something
    return s;
  }
  // depth-first search with a visited set; returns a list of [from, to] or null
  function solve(start, limit = 200000) {
    const seen = new Set(); let nodes = 0; const path = [];
    function dfs(st) {
      if (solved(st)) return true;
      if (++nodes > limit) return false;
      const k = key(st); if (seen.has(k)) return false; seen.add(k);
      const ms = moves(st).sort((x, y) => score(st, y) - score(st, x));
      for (const m of ms) {
        const nx = clone(st); apply(nx, m[0], m[1]);
        path.push([m[0], m[1]]);
        if (dfs(nx)) return true;
        path.pop();
        if (nodes > limit) return false;
      }
      return false;
    }
    const ok = dfs(clone(start));
    return ok ? { moves: path.slice(), nodes } : null;
  }
  // a rough difficulty: share of semi-random players (who like matching colours) that finish
  function ease(start, tries = 60, seed = 1) {
    const r = rng(seed); let wins = 0;
    for (let t = 0; t < tries; t++) {
      const st = clone(start); const seen = new Set();
      for (let step = 0; step < 300; step++) {
        if (solved(st)) { wins++; break; }
        const ms = moves(st).filter(m => { const s = clone(st); apply(s, m[0], m[1]); return !seen.has(key(s)); });
        if (!ms.length) break;
        const good = ms.filter(m => st.jars[m[1]].length);
        const pick = good.length && r() < 0.75 ? good[Math.floor(r() * good.length)] : ms[Math.floor(r() * ms.length)];
        apply(st, pick[0], pick[1]); seen.add(key(st));
      }
    }
    return wins / tries;
  }
  function make(n, seed) {
    const p = params(n), r = rng(seed * 7919 + n * 104729);
    for (let attempt = 0; attempt < 400; attempt++) {
      // how many scoops of each colour: a mix level has one extra of each mix colour and only 2 of the result; the Grand colour has 6
      const count = Array(p.colors).fill(CAP); let mix = null, grandC = -1;
      if (p.mix) { const pk = []; while (pk.length < 3) { const c = Math.floor(r() * p.colors); if (!pk.includes(c)) pk.push(c); } mix = pk; count[pk[0]]++; count[pk[1]]++; count[pk[2]] -= 2; }
      if (p.grand) { grandC = Math.floor(r() * p.colors); count[grandC] += 2; }
      const units = []; count.forEach((k, c) => { for (let q = 0; q < k; q++) units.push(c); });
      for (let i = units.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [units[i], units[j]] = [units[j], units[i]]; }
      // jar sizes: each big jar (5) is balanced by a small one (3)
      const sizes = []; for (let k = 0; k < p.sizes; k++) sizes.push(5, 3);
      const jars = [], caps = []; let at = 0;
      while (at < units.length) { const cap = sizes.length ? sizes.shift() : CAP; jars.push(units.slice(at, at + cap)); caps.push(cap); at += cap; }
      // no jar should start finished or nearly sorted
      if (jars.some(j => topRun(j) >= 3 || (j.length >= 3 && j[0] === j[1] && j[1] === j[2]))) continue;
      let pairs = 0; for (const j of jars) for (let k = 1; k < CAP; k++) if (j[k] === j[k - 1]) pairs++;
      if (pairs > Math.max(1, p.colors / 3)) continue;
      for (let e = 0; e < p.empties; e++) { jars.push([]); caps.push(CAP); }
      let bowl = -1, grand = null;
      if (mix) { bowl = jars.length; jars.push([]); caps.push(2); }
      if (p.grand) { grand = [jars.length, grandC, CAP + 2]; jars.push([]); caps.push(CAP + 2); }
      const funnel = jars.map(() => false);
      const fill = jars.map((j, i) => i).filter(i => jars[i].length);
      for (let f = 0; f < p.funnels; f++) funnel[fill[Math.floor(r() * fill.length)]] = true;
      const wet = []; while (wet.length < p.wet) { const c = Math.floor(r() * p.colors); if (!wet.includes(c)) wet.push(c); }
      // corks, crusts and hourglasses go on different filled jars that are not narrow-necked
      const free = fill.filter(i => !funnel[i] && caps[i] === CAP); for (let i = free.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [free[i], free[j]] = [free[j], free[i]]; }
      const lock = jars.map(() => -1), crust = jars.map(() => 0), glass = jars.map(() => 0);
      for (let k = 0; k < p.locks && free.length; k++) { const i = free.pop(); const opts = []; for (let c = 0; c < p.colors; c++) if (!jars[i].includes(c)) opts.push(c); lock[i] = opts[Math.floor(r() * opts.length)]; }
      for (let k = 0; k < p.crusts && free.length; k++) crust[free.pop()] = p.crustN;
      for (let k = 0; k < p.glasses && free.length; k++) glass[free.pop()] = 4;
      const special = caps.some(c => c !== CAP);
      const st = { jars, funnel, caps: special ? caps : null, bowl, mix, grand, hidden: p.hidden, hard: p.hard, teach: p.teach, n, wet, lock, crust, glass, mv: 0 };
      return st;
    }
    return null;
  }
  // hand-made first level: two pours win it
  const FIRST = { jars: [[0, 0, 1, 1], [1, 1], [0, 0]], funnel: [false, false, false], caps: null, wet: [], hidden: false, hard: false, n: 1 };
  function level(n, seed) {
    if (n === 1) return clone2(FIRST);
    return make(n, seed);
  }
  function clone2(st) { return Object.assign({}, st, clone(st)); }
  return { CAP, rng, params, topRun, done, isDone, capOf, mixOf, grandOpen, solved, amount, apply, tick, locked, blocked, clone, key, moves, solve, ease, make, level };
})();
if (typeof module !== 'undefined') module.exports = SJ;
