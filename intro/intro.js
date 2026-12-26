(() => {
/* 四个开场页共用：滚动进度、主循环、返回主页 */
const root = document.documentElement, $ = (q, e = document) => e.querySelector(q);
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, ramp = (x, a, b) => clamp((x - a) / (b - a)), soft = x => x * x * (3 - 2 * x), mix = (a, b, t) => a + (b - a) * t, follow = (dt, k) => 1 - Math.exp(-dt * k);
const on = (e, v) => { if (e.classList.contains('on') !== !!v) e.classList.toggle('on'); };
/* 从主页的卡片点进来的：画面已经在位，文字淡入就行；返回时退回去，卡片会缩回原处 */
const FROM = (() => { try { const u = new URL(document.referrer); return u.origin === location.origin && u.pathname === '/'; } catch { return false; } })();
$('.back').addEventListener('click', e => { if (FROM && history.length > 1) { e.preventDefault(); history.back(); } });
for (const t of ['pageswap', 'pagereveal']) addEventListener(t, e => { for (const k of ['ready', 'finished', 'updateCallbackDone']) e.viewTransition?.[k].catch(() => {}); }); // 另一头不支持过渡时，安静地直接换页
if (!root.classList.contains('js')) return;
$('.top').addEventListener('click', e => { e.preventDefault(); scrollTo({ top: 0, behavior: 'smooth' }); });
const pin = $('.pin'), act = $('.act'), bar = $('.bar'), skip = $('.skip'), hint = $('.hint'), fine = matchMedia('(pointer:fine)').matches;
let L = 1, W = 1, H = 1, y = scrollY, s = 0, still = 0, last = performance.now(), size = () => {}, draw = () => {};
function measure() { L = pin.offsetHeight; W = root.clientWidth; H = innerHeight; size(); }
function tick(now) {
  requestAnimationFrame(tick); const gap = now - last; last = now; const dt = clamp(gap / 1000, 0, .05), d = scrollY - y; if (Math.abs(d) < .4) { y = scrollY; still += dt; } else { y += d * follow(dt, fine ? 13 : 26); still = 0; }
  s = y / L; bar.classList.toggle('off', scrollY > act.offsetHeight - L + 12); draw(dt, gap, now); // s：已经往下滑了几屏
}
const start = () => { measure(); addEventListener('resize', measure); addEventListener('load', measure); y = scrollY; s = y / L; requestAnimationFrame(tick); };

/* ---------- 湖边山谷：沿着小路往前走，走过 12 处地方 ---------- */
const CAMS = /* 每张底片的拍摄位置 x 高 z 朝向 俯仰 */ {cherry:[[84.5,3.85,37,-56,3],[83.91,3.74,35.82,-52.21,3],[83.34,3.65,34.63,-48.2,3],[82.83,3.56,33.42,-43.49,3],[82.37,3.46,32.19,-38.29,3],[81.96,3.4,30.94,-33.15,3],[81.62,3.33,29.67,-28.07,3],[81.3,3.28,28.4,-23.0,3]],dock:[[62.4,2.29,13.95,263.1,1],[60.96,2.29,14.12,263.1,1],[59.52,2.29,14.3,263.1,1],[58.08,2.29,14.47,263.1,1],[56.64,2.29,14.65,263.1,1],[55.2,2.29,14.82,263.1,1]],willow:[[-158,3.85,65.4,42,4],[-156.92,3.77,64.2,41.6,4],[-155.84,3.8,63.0,41.2,4],[-154.76,3.65,61.8,40.8,4],[-153.68,3.44,60.6,40.4,4],[-152.6,3.37,59.4,40,4]],meadow:[[101.5,10.3,105.9,215,-4],[100.72,10.22,107.02,215,-4],[99.94,10.14,108.14,215,-4],[99.16,10.13,109.26,215,-4],[98.38,10.12,110.38,215,-4],[97.6,10.14,111.5,215,-4]],oak:[[56,14.58,158.1,120,7],[57.24,14.83,158.88,119.2,7.4],[58.48,15.12,159.66,118.4,7.8],[59.72,15.56,160.44,117.6,8.2],[60.96,16.05,161.22,116.8,8.6],[62.2,16.17,162,116,9]],fall:[[144.2,18.56,-172,50,9.5],[145.2,18.64,-172.84,50,9.6],[146.2,18.67,-173.68,50,9.7],[147.2,18.59,-174.52,50,9.8],[148.2,18.6,-175.36,50,9.9],[149.2,18.83,-176.2,50,10]],camp:[[-21.8,3.76,130.7,-40,-1],[-22.9,3.59,129.4,-40,-1.5],[-24.0,3.39,128.1,-40,-2.0],[-25.1,3.19,126.8,-40,-2.5],[-26.2,3.01,125.5,-40,-3]],bridge:[[46.4,11.07,-119,140,-2],[47.29,10.96,-117.89,140.14,-2.14],[48.17,10.84,-116.77,140.29,-2.29],[49.06,10.69,-115.66,140.43,-2.43],[49.94,10.5,-114.54,140.57,-2.57],[50.83,10.26,-113.43,140.71,-2.71],[51.71,10.03,-112.31,140.86,-2.86],[52.6,9.73,-111.2,141,-3]],birch:[[96.8,8.39,-74.6,18,4],[97.24,8.6,-75.96,18,4],[97.68,8.83,-77.32,18,4],[98.12,9.04,-78.68,18,4],[98.56,9.19,-80.04,18,4],[99,9.32,-81.4,18,4]],gazebo:[[-209.4,38.92,-53.1,58,4],[-208.0,39.02,-53.8,57.96,4.04],[-206.59,39.05,-54.51,57.89,4.07],[-205.19,39.05,-55.21,57.56,4.06],[-203.78,39.03,-55.9,56.55,3.95],[-202.35,39.02,-56.53,53.9,3.75],[-200.92,39.02,-57.16,50.89,3.45],[-199.55,39.02,-57.93,50.07,2.98],[-198.52,39.02,-59.08,55.29,2.04],[-197.8,39.29,-60.36,68.63,0.86],[-197.4,39.29,-61.3,98.0,0.0]],pine:[[-63.2,11.9,-123.7,85,4],[-61.72,11.82,-123.82,85,4],[-60.24,11.77,-123.94,85,4],[-58.76,11.73,-124.06,85,4],[-57.28,11.7,-124.18,85,4],[-55.8,11.67,-124.3,85,4]],cabin:[[78.8,4.39,-6.9,85,4],[80.16,4.8,-7.01,85.15,4],[81.53,5.26,-7.13,85.32,4],[82.89,5.69,-7.25,85.61,4],[84.26,6.07,-7.38,86.12,4],[85.62,6.37,-7.51,86.95,4],[86.98,6.54,-7.66,87.92,4],[88.34,6.58,-7.8,88.96,4],[89.7,6.64,-7.95,90.0,4]]};
/* 每处的效果 f：[水面, 风, 雾, 特别（1 瀑布 2 篝火 3 灯光）]；bits 是飘着的东西，速度单位米每秒 */
const PETAL = { kind: 0, size: .07, sway: .35, box: [13, 7, 13], v: [.55, -.55, .28] }, SC = [
  { id: 'cherry', f: [1, 1, 0, 0], bits: [{ ...PETAL, n: 340, c0: [1, .80, .86], c1: [.98, .62, .73] }] },
  { id: 'dock', f: [.8, .5, .55, 0], bits: [] },
  { id: 'willow', f: [.9, 1.3, 0, 0], bits: [{ kind: 2, n: 1900, size: .5, sway: 0, box: [11, 9, 11], v: [1.4, -13, .5], c0: [.72, .80, .90], a: .55, when: u => 1 - ramp(u, .9, 2.4) }], storm: u => 1 - ramp(u, .5, 1.7) },
  { id: 'meadow', f: [0, 1.4, 0, 0], bits: [{ kind: 1, n: 420, size: .035, sway: .5, box: [12, 5, 12], v: [.35, .03, .2], c0: [1, .98, .86], a: .8 }] },
  { id: 'oak', f: [0, 1, 0, 0], bits: [{ ...PETAL, n: 90, c0: [.45, .58, .20], c1: [.62, .66, .26] }] },
  { id: 'fall', f: [1, .7, 0, 1], bits: [{ kind: 1, n: 46, size: 1.5, sway: .7, box: [4.5, 4.2, 3], v: [0, .5, 0], at: [166.6, 16.6, -192], c0: [.86, .92, .94], a: .13 }] },
  { id: 'camp', f: [.6, .8, 0, 2], bits: [{ kind: 4, n: 46, size: .055, sway: .5, box: [.5, 3.2, .5], v: [0, 1.1, 0], at: [-30, 1.3, 121], c0: [1, .56, .16], c1: [1, .78, .34] }, { kind: 3, n: 34, size: .13, sway: .9, box: [16, 3, 16], v: [.1, .02, .06], c0: [.78, 1, .36], c1: [1, .94, .42], a: .9 }] },
  { id: 'bridge', f: [1, 1, 0, 0], bits: [{ ...PETAL, n: 240, c0: [.98, .78, .16], c1: [.93, .52, .12] }] },
  { id: 'birch', f: [0, 1, 0, 0], bits: [{ ...PETAL, n: 620, c0: [1, .82, .18], c1: [.95, .60, .12] }] },
  { id: 'gazebo', f: [0, 1.1, 0, 0], bits: [{ kind: 1, n: 360, size: .03, sway: .4, box: [10, 5, 10], v: [.3, .02, .1], c0: [1, .84, .52], a: .75 }] },
  { id: 'pine', f: [0, .35, 0, 0], bits: [{ kind: 1, n: 900, size: .042, sway: .3, box: [12, 7, 12], v: [.2, -.35, .12], c0: [1, 1, 1], a: .95 }] },
  { id: 'cabin', f: [0, .25, 0, 3], bits: [{ kind: 1, n: 2800, size: .055, sway: .4, box: [15, 9, 15], v: [.3, -1.05, .2], c0: [.93, .96, 1], a: .95 }] }];
const GAP = 1.4, STEP = .165; let END = 0; for (const c of SC) { c.n = CAMS[c.id].length; c.at = END; END += c.n - 1 - GAP; } END += GAP; root.style.setProperty('--len', Math.round((END * STEP + 1.5) * 100)); // GAP：相邻两处重叠几步，STEP：走一步滑几屏
const cv = $('.pin>canvas'), hi = $('.hi'), low = $('.low'), caps = document.querySelectorAll('.stops figure'), map = $('.map'), me = $('.me'), last_ = SC.length - 1;
let K = null, set = '', epoch = 0, jobs = [], busy = 0, pos = 0, T = 3, age = 0, A = 0, B = -1, m = 0, tx = 0, gx = 0, base = null, bolt = 2.2, flash = 0, q = 1, slow = 0, frames = 0, bob = 0, seen = -1;
const portrait = () => W <= H;

/* ---------- 取底片：只取眼前和前面两处的，走到哪取到哪 ---------- */
function use(k) { epoch++; set = k; for (const c of SC) { c.m && K.free(c.m); c.m = null; for (const p of c.p || []) p.c && K.free(p.c); c.p = CAMS[c.id].map((cam, i) => ({ id: c.id, i, cam, w: c.at + i, c: null })); } jobs = SC.flatMap(c => [{ c, url: `${c.id}-m`, w: c.at - .6, meta: 1 }, ...c.p.map((p, i) => ({ c, p, url: `${c.id}-${i}`, w: p.w }))]); pump(); }
function pump() {
  while (busy < 4) {
    let best = null, cost = 22; for (const j of jobs) if (!j.on) { const d = j.w - pos, c = (d < -1 ? 1 - d * 1.8 : Math.abs(d)) + (j.fail || 0) * 3; if (c < cost) { cost = c; best = j; } } if (!best) return;
    const j = best, e = epoch; j.on = 1; busy++; fetch(`intro/w/${set}/${j.url}.avif`).then(r => { if (!r.ok) throw r.status; return r.blob(); }).then(async b => { if (e !== epoch) return; if (j.meta) { const im = await createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); if (e === epoch) j.c.m = K.tex(im, 1); im.close(); for (const p of j.c.p) p.m = j.c.m; } else j.p.blob = b; }).catch(() => { if (e === epoch && (j.fail = (j.fail || 0) + 1) < 5) setTimeout(() => { j.on = 0; pump(); }, 400 * j.fail); }).finally(() => { busy--; pump(); });
  }
}
let opening = 0; const queue = [];
function develop() { // 离得近的先解开放进显存，走远了就放掉；一帧最多放一张，免得卡
  const want = []; for (const c of SC) for (const p of c.p) { const d = p.w - pos; if (p.c) { if (d < -8 || d > 10) { K.free(p.c); p.c = null; } } else if (p.blob && !p.busy && d > -4.5 && d < 6.5) want.push(p); }
  want.sort((a, b) => Math.abs(a.w - pos) - Math.abs(b.w - pos)); for (const p of want) { if (opening > 2) break; p.busy = 1; opening++; const e = epoch; createImageBitmap(p.blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }).then(b => { e === epoch ? queue.push([p, b]) : b.close(); }, () => { p.blob = p.busy = null; }).finally(() => { opening--; }); }
  const n = queue.shift(); if (n) { n[0].c = K.tex(n[1]); n[0].busy = 0; n[1].close(); }
}
const has = k => SC[k] && SC[k].m && SC[k].p.some(p => p.c);
function pair(c, u) { /* 正好停在一张上时，配它前面那一张：退后一步看，树后面的景露得更多，拿来补缝 */ const P = c.p, i = clamp(Math.ceil(u) - 1, 0, P.length - 2); let a = i, b = i + 1; while (a >= 0 && !P[a].c) a--; while (b < P.length && !P[b].c) b++; if (a < 0 && b >= P.length) return null; if (a < 0) return [P[b], P[b], 0]; if (b >= P.length) return [P[a], P[a], 0]; return [P[a], P[b], (u - a) / (b - a)]; }
function reach(c, u, dt) { // 眼前的底片还没到，就先停在有底片的地方等，不硬拉
  const P = c.p; let a = Math.floor(u), b = Math.ceil(u), k = 0, best = 99; while (a >= 0 && !P[a].c) a--; while (b < P.length && !P[b].c) b++;
  if (a < 0 || b >= P.length || b - a > 2) { P.forEach((p, i) => { if (p.c && Math.abs(i - u) < best) { best = Math.abs(i - u); k = i; } }); u = clamp(u, k - .45, k + .45); }
  return c.u = c.u == null || Math.abs(u - c.u) < .5 ? u : c.u + clamp(u - c.u, -dt * 8, dt * 8);
}
function view(c, u) { const P = CAMS[c.id], i = Math.min(P.length - 2, Math.floor(u)), f = u - i, v = P[i].map((x, k) => mix(x, P[i + 1][k], f)), x = gx * .11 + Math.sin(T * .43) * .03, y = v[3] * Math.PI / 180; v[0] += Math.cos(y) * x; v[2] += Math.sin(y) * x; v[1] += bob + Math.sin(T * .8) * .008; v[3] -= x / 9 * 57.3; return v; } // 手机一歪、鼠标一动，镜头跟着偏一点

/* 该看哪一处：i 是走到的，d 是换到下一处的进度。换得再快也留出一点时间化开，没取到的先等着 */
function stage(i, d, dt) {
  let a = i, b = i + 1; if (d <= 0) b = -1; else if (d >= 1) { a = i + 1; b = -1; }
  if (B < 0) { if (A === b && has(a)) { A = a; B = b; m = 1; } else if (A === a) { if (b >= 0 && has(b)) { B = b; m = 0; } } else if (has(a)) { B = a; m = 0; } }
  if (B >= 0) { const same = A === a && B === b, goal = same ? d : B === a || B === b ? 1 : A === a || A === b ? 0 : 1; m += clamp(goal - m, -dt * 1.7, dt * 1.7); if (!same && m >= 1) { A = B; B = -1; m = 0; } else if (!same && m <= 0) { B = -1; m = 0; } }
}
function rest(w) { // 停下来时走完这一步，正好停在一张底片上，画面最清楚。返回 [停在哪, 哪一处]
  let i = 0; while (i < last_ && w >= SC[i + 1].at + GAP * .55) i++; const c = SC[i]; return [c.at + clamp(Math.round(w - c.at), 0, c.n - 1), i];
}
addEventListener('pointermove', e => { if (e.pointerType === 'mouse') tx = clamp(e.clientX / W * 2 - 1, -1, 1); });
addEventListener('deviceorientation', e => { const v = portrait() ? e.gamma : e.beta; if (v == null || fine) return; base = base == null ? v : base + (v - base) * .012; tx = clamp((v - base) / 16, -1, 1); });

size = () => { if (!K) return; const k = Math.min(window.devicePixelRatio || 1, 2, Math.sqrt(1.7e6 / (W * pin.clientHeight))), w = Math.round(W * k), h = Math.round(pin.clientHeight * k); K.size(w, h, Math.min(1, Math.sqrt((portrait() ? 704 * 1344 : 1280 * 720) * 1.1 / (w * h))) * q); };
draw = (dt, gap, now) => {
  age += dt; T += dt; const w = clamp(s / STEP, 0, END), was = pos, idle = still > .25, [stop, home] = rest(w); pos += ((idle ? stop : w) - pos) * follow(dt, idle ? 2.6 : 18); if (Math.abs(w - pos) > 14) pos = w;
  const v = Math.abs(pos - was) / Math.max(dt, .004); bob += (Math.abs(Math.sin(pos * 5.4)) * clamp(v * .5) * .03 - bob) * follow(dt, 14); gx += (tx - gx) * follow(dt, 3.2);
  on(hi, pos < .9 && age > .15); on(hint, s < .05 && age > 1.4); on(skip, pos > 1.2 && pos < END - 2.4);
  let i = 0; while (i < last_ && pos >= SC[i + 1].at + GAP) i++; const next = SC[i + 1]; let d = next ? clamp((pos - next.at - .15) / (GAP - .2)) : 0; if (idle) d = i === home ? 0 : 1; const cap = pos < 1.6 || pos > END - 2.2 ? -1 : i + (d > .5); caps.forEach((e, k) => on(e, k === cap)); on(map, pos > 1.2 && pos < END - 2.2); on(low, pos > END - 1.5); pin.classList.toggle('end', pos > END - 2.2);
  if (!K?.ok) return; if (portrait() !== (set === 'p')) { use(portrait() ? 'p' : 'l'); K.set(set); size(); } if (++frames % 12 === 0) pump(); develop();
  stage(i, d, dt); if (!has(A)) return; SC.forEach((c, k) => { if (k !== A && k !== B) c.u = null; }); const ca = SC[A], ua = reach(ca, clamp(pos - ca.at, 0, ca.n - 1), dt), va = view(ca, ua), pa = pair(ca, ua); if (!pa) return;
  const fa = K.plate(0, pa[0], va), fb = pa[1] === pa[0] ? fa : K.plate(1, pa[1], va), s0 = { a: fa, b: fb, t: pa[2], f: ca.f }; let s1 = null, vb, cb, ub;
  if (B >= 0 && m > 0) { cb = SC[B]; ub = reach(cb, clamp(pos - cb.at, 0, cb.n - 1), dt); vb = view(cb, ub); const pb = pair(cb, ub); if (pb) { const a = K.plate(2, pb[0], vb); s1 = { a, b: pb[1] === pb[0] ? a : K.plate(3, pb[1], vb), t: pb[2], f: cb.f }; } }
  const storm = Math.max((ca.storm?.(ua) || 0) * (1 - m), s1 ? (cb.storm?.(ub) || 0) * m : 0); if (storm > .3) { bolt -= dt; if (bolt < 0) { flash = 1; bolt = Math.random() < .4 ? .13 : 2 + Math.random() * 4; } } flash *= Math.exp(-dt * 8);
  K.show(s0, s1, m, T, flash * storm); const bits = (c, st, u, cam, al) => { for (const b of c.bits) K.bits(b, cam, (st.t < .5 ? st.a : st.b).t[1], T, al * (b.when ? b.when(u) : 1)); }; bits(ca, s0, ua, va, s1 ? (1 - m) ** 2 : 1); if (s1) bits(cb, s1, ub, vb, m * m);
  const x = s1 ? mix(va[0], vb[0], soft(m)) : va[0], z = s1 ? mix(va[2], vb[2], soft(m)) : va[2], y = s1 ? va[3] + (((vb[3] - va[3]) % 360 + 540) % 360 - 180) * soft(m) : va[3]; me.setAttribute('transform', `translate(${((x + 320) / 6.4).toFixed(2)} ${((z + 320) / 6.4).toFixed(2)}) rotate(${y.toFixed(1)})`);
  if (seen < 0) { seen = 0; pin.classList.add('lit'); } // 第一帧画好了再盖住静止图
  if (gap < 200 && frames > 90) { slow += (gap - slow) * .04; if (slow > 27 && q > .5) { q *= .8; slow = 16; frames = 40; size(); } } // 手机吃力就把底片画布放小一点
};
(async () => {
  try {
    const P = { W: 704, H: 1344, tan: Math.tan(37 * Math.PI / 180) }, L = { W: 1280, H: 720, tan: Math.tan(25 * Math.PI / 180) }; measure(); set = portrait() ? 'p' : 'l'; const k = new Walk(cv, set === 'p' ? P : L); k.set = v => k.shape(v === 'p' ? P : L); await k.ready; K = k; size(); use(set); K.ok = 1;
    cv.addEventListener('webglcontextlost', () => { K.ok = 0; pin.classList.remove('lit'); });
  } catch (e) { console.warn('改用静态图文：', e); root.classList.remove('js'); }
})();
start();
})();
