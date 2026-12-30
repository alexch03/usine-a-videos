"use strict";
// Les images du film. Trois sources, dans cet ordre :
//   1. images/<nom>/  : une suite d'images (rendu 3D), 540 x 960, fond transparent ;
//   2. images/<nom>.png|webp|jpg : une photo ;
//      dans les scènes plein cadre (photo, ecran, comparaison) elle est montrée telle quelle, sans détourage ;
//   3. les vues fabriquées ici à partir de la photo « produit » : hero, macro1, macro2, eclate, fil, couleurs.
let SUITES = {}, PHOTOS = {}, RACINE = '', VUES = {}, BRUTES = {}, IM = {}, manque = [], AVIS = [];
const DERIVEES = ['hero', 'macro1', 'macro2', 'eclate', 'fil', 'couleurs'], TEINTES = [null, 'accent', '#F6F1E6', '#1F5B45', '#1B1B1E', '#C46A3C'];
// L'écran du téléphone montre VOS vidéos : F.couvertures (dix titres au plus) devient dix couvertures, collées dans la perspective du rendu.
let COUV = null, COUVS = [], HAB = new Map;
const HABITS = [['#FF3B30', '#A30F2A'], ['#2F6BFF', '#10227A'], ['#FF8A1F', '#B3400A'], ['#14A870', '#07513A'], ['#7A4DFF', '#2E1580'], ['#F4EBDD', '#DCCBAE'], ['#FF4F9A', '#8F1150'], ['#1D1D20', '#000000'], ['#18B4D8', '#0A4E78'], ['#FFC629', '#E08A00']];
function motif(g, i, c, a) {      // le bas de la couverture : une forme simple, différente à chaque fois
  const r = (x, y, w, h, q) => { g.beginPath(); g.roundRect(x, y, w, h, q); g.fill() }; g.fillStyle = c; g.strokeStyle = c; g.lineWidth = 26; g.lineCap = g.lineJoin = 'round'; g.save(); g.translate(350, 1060);
  [() => { g.rotate(-.12); r(-230, -300, 460, 600, 34); g.fillStyle = a; [240, 330, 330, 260].forEach((w, j) => r(-180, -210 + j * 80, w, 24, 12)); g.strokeStyle = a; g.lineWidth = 46; g.beginPath(); g.moveTo(-40, 170); g.lineTo(40, 235); g.lineTo(180, 60); g.stroke() },
   () => [.35, .55, .48, .8, 1].forEach((h, j) => r(-270 + j * 112, 300 - 580 * h, 82, 580 * h, 16)),
   () => { g.beginPath(); g.moveTo(-170, -250); g.lineTo(250, 0); g.lineTo(-170, 250); g.closePath(); g.lineWidth = 70; g.stroke(); g.fill() },
   () => { r(-280, -260, 400, 170, 60); r(-100, -60, 380, 170, 60); r(-280, 140, 300, 170, 60) },
   () => { for (const q of [280, 195, 110]) { g.beginPath(); g.arc(0, 0, q, 0, 7); g.stroke() } g.beginPath(); g.arc(0, 0, 46, 0, 7); g.fill() },
   () => { for (let j = 0; j < 9; j++) r(-270 + (j % 3) * 190, -270 + (j / 3 | 0) * 190, 160, 160, j == 4 ? 80 : 26) },
   () => { for (let j = 0; j < 9; j++) { const h = 120 + 440 * Math.abs(Math.sin(j * 1.35 + .6)); r(-280 + j * 64, -h / 2, 38, h, 19) } },
   () => { g.lineWidth = 60; g.beginPath(); g.moveTo(-210, 230); g.lineTo(200, -190); g.moveTo(-40, -210); g.lineTo(210, -200); g.lineTo(200, 50); g.stroke() },
   () => { for (let j = 0; j < 8; j++) { g.save(); g.rotate(j * Math.PI / 4); r(-26, -290, 52, 210, 26); g.restore() } },
   () => { g.lineWidth = 50; g.beginPath(); g.arc(0, -90, 170, 0, 7); g.stroke(); r(-75, 110, 150, 40, 20); r(-60, 180, 120, 40, 20) }][i % 10](); g.restore();
}
function couverture(titre, i) {
  const c = toile(780, 1690), g = c.getContext('2d'), [a, b] = HABITS[i % 10], sombre = clarte(a) > .5, f = sombre ? ENCRE : BLANC; g.beginPath(); g.roundRect(0, 0, 780, 1690, 118); g.clip(); const d = g.createLinearGradient(0, 0, 260, 1690); d.addColorStop(0, a); d.addColorStop(1, b); g.fillStyle = d; g.fillRect(0, 0, 780, 1690); motif(g, i, sombre ? ENCRE : i == 7 ? ACCENT_CLAIR : BLANC, sombre ? a : i ? b : ACCENT_CLAIR);
  const M = String(titre).split(/\s+/), L = ['']; for (const m of M) { const q = (L.at(-1) + ' ' + m).trim(); if (L.at(-1) && q.length > 11) L.push(m); else L[L.length - 1] = q } g.letterSpacing = '-6px'; g.font = '900 100px Inter'; const z = Math.min(134, 100 * 650 / Math.max(...L.map(x => g.measureText(x).width)), 440 / L.length); g.font = `900 ${z}px Inter`; g.letterSpacing = -z * .05 + 'px'; g.fillStyle = f; L.forEach((x, j) => g.fillText(x, 54, 200 + z * (.78 + j * .98)));
  g.fillStyle = '#000'; g.beginPath(); g.roundRect(274, 72, 232, 68, 34); g.fill(); g.strokeStyle = f; g.lineWidth = 8; g.lineJoin = 'round'; g.beginPath(); g.moveTo(707, 1090); g.bezierCurveTo(640, 1045, 672, 1005, 707, 1048); g.bezierCurveTo(742, 1005, 774, 1045, 707, 1090); g.stroke(); g.beginPath(); g.arc(707, 1190, 30, 1.1, 6.9); g.lineTo(738, 1222); g.stroke(); g.beginPath(); g.moveTo(676, 1312); g.lineTo(740, 1290); g.lineTo(712, 1350); g.lineTo(702, 1322); g.closePath(); g.stroke();
  g.fillStyle = f; g.beginPath(); g.arc(88, 1498, 40, 0, 7); g.fill(); g.globalAlpha = .75; g.beginPath(); g.roundRect(152, 1485, 260, 26, 13); g.fill(); g.globalAlpha = .4; g.fillRect(0, 1612, 780, 9); g.globalAlpha = 1; g.fillRect(0, 1612, 300, 9); const l = g.createLinearGradient(0, 0, 780, 900); l.addColorStop(0, 'rgba(255,255,255,.2)'); l.addColorStop(.42, 'rgba(255,255,255,.05)'); l.addColorStop(.43, 'rgba(255,255,255,0)'); g.fillStyle = l; g.fillRect(0, 0, 780, 1690); return c;
}
// une image plate posée dans un quadrilatère en perspective, par petits triangles
function colle(g, img, [x0, y0, x1, y1, x2, y2, x3, y3], N, M) {
  const a1 = x1 - x2, a2 = x3 - x2, sx = x0 - x1 + x2 - x3, b1 = y1 - y2, b2 = y3 - y2, sy = y0 - y1 + y2 - y3, D = a1 * b2 - a2 * b1 || 1e-6, p = (sx * b2 - a2 * sy) / D, q = (a1 * sy - sx * b1) / D, W = img.width, H = img.height, P = (u, v) => { const w = p * u + q * v + 1; return [((x1 - x0 + p * x1) * u + (x3 - x0 + q * x3) * v + x0) / w, ((y1 - y0 + p * y1) * u + (y3 - y0 + q * y3) * v + y0) / w] };
  const tri = (A, B, C, a, b, c) => { const mx = (A[0] + B[0] + C[0]) / 3, my = (A[1] + B[1] + C[1]) / 3, e = ([x, y]) => { const d = Math.hypot(x - mx, y - my) || 1; return [x + (x - mx) / d * .7, y + (y - my) / d * .7] }, d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); g.save(); g.beginPath(); g.moveTo(...e(A)); g.lineTo(...e(B)); g.lineTo(...e(C)); g.clip(); const m = k => [((B[k] - A[k]) * (c[1] - a[1]) - (C[k] - A[k]) * (b[1] - a[1])) / d, ((C[k] - A[k]) * (b[0] - a[0]) - (B[k] - A[k]) * (c[0] - a[0])) / d], [m11, m21] = m(0), [m12, m22] = m(1); g.transform(m11, m12, m21, m22, A[0] - m11 * a[0] - m21 * a[1], A[1] - m12 * a[0] - m22 * a[1]); g.drawImage(img, 0, 0); g.restore() };
  for (let i = 0; i < N; i++)for (let j = 0; j < M; j++) { const u = i / N, v = j / M, U = (i + 1) / N, V = (j + 1) / M, A = P(u, v), B = P(U, v), C = P(U, V), E = P(u, V), s = (x, y) => [x * W, y * H]; tri(A, B, C, s(u, v), s(U, v), s(U, V)); tri(A, C, E, s(u, v), s(U, V), s(u, V)) }
}
function habilleEcran(n, i, m) { const L = COUV && COINS[n] && COINS[n][i]; if (!L || !L.length) return m; const c = toile(540, 960), g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(m, 0, 0, 540, 960); for (const [k, ...q] of L) { const e = COUVS[k] || (COUVS[k] = couverture(COUV[k % COUV.length], k)), petit = n == 'mur'; colle(g, e, q.map(v => v / 2), petit ? 2 : 5, petit ? 3 : 8) } return c }
const toile = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c };
// une connexion qui tombe ne bloque pas la page : deux autres essais avant d'abandonner (une image déposée, elle, est jugée tout de suite)
const charge = (src, reste = String(src).startsWith('data:') ? 0 : 2) => new Promise((ok, ko) => { const i = new Image; i.onload = () => ok(i); i.onerror = () => reste ? setTimeout(() => charge(src + (String(src).includes('?') ? '&' : '?') + 'r' + reste, reste - 1).then(ok, ko), 500) : ko(new Error('image illisible : ' + String(src).slice(0, 80))); i.src = src });

// photo -> objet seul, rogné. Fond déjà transparent : gardé tel quel. Fond uni : retiré depuis les bords.
function detoure(img, nom) {
  const W = img.naturalWidth || img.width, H = img.naturalHeight || img.height, k = Math.min(1, 1600 / Math.max(W, H)), w = Math.round(W * k), h = Math.round(H * k), c = toile(w, h), g = c.getContext('2d', { willReadFrequently: true });
  g.drawImage(img, 0, 0, w, h); const D = g.getImageData(0, 0, w, h), d = D.data; let vide = 0; for (let i = 3; i < d.length; i += 4) if (d[i] < 250) vide++;
  if (vide < w * h * .02) {
    const bord = []; for (let x = 0; x < w; x += 4) bord.push(x, (h - 1) * w + x); for (let y = 0; y < h; y += 4) bord.push(y * w, y * w + w - 1);
    const med = [0, 1, 2].map(q => { const v = bord.map(p => d[p * 4 + q]).sort((a, b) => a - b); return v[v.length >> 1] }), loin = p => Math.max(...[0, 1, 2].map(q => Math.abs(d[p * 4 + q] - med[q])));
    if (bord.filter(p => loin(p) > 38).length > bord.length * .12) AVIS.push(`« ${nom} » : le fond de la photo n'est pas uni, il restera visible. Détourez-la d'abord (sur iPhone : appui long sur l'objet, puis Partager).`);
    else { const vu = new Uint8Array(w * h), pile = bord.filter(p => loin(p) <= 38); while (pile.length) { const p = pile.pop(); if (vu[p]) continue; const e = loin(p); if (e > 38) continue; vu[p] = 1; d[p * 4 + 3] = e > 22 ? Math.round((e - 22) / 16 * 255) : 0; const x = p % w; if (x) pile.push(p - 1); if (x < w - 1) pile.push(p + 1); if (p >= w) pile.push(p - w); if (p < w * (h - 1)) pile.push(p + w) } g.putImageData(D, 0, 0) }
  }
  let x0 = w, y0 = h, x1 = 0, y1 = 0; for (let y = 0; y < h; y++)for (let x = 0; x < w; x++)if (d[(y * w + x) * 4 + 3] > 24) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y }
  if (x1 <= x0) { AVIS.push(`« ${nom} » : l'image est vide.`); return c }
  if (Math.max(x1 - x0, y1 - y0) < 500) AVIS.push(`« ${nom} » : l'objet ne fait que ${Math.max(x1 - x0, y1 - y0)} points de haut ou de large ; les gros plans seront flous (visez 1000).`);
  const o = toile(x1 - x0 + 1, y1 - y0 + 1); o.getContext('2d').drawImage(c, -x0, -y0); return o;
}
// l'objet posé au centre d'une image 1080 x 1920, comme les rendus 3D ; cx, cy, z : le point visé et le grossissement
function pose3(o, z = 1, cx = .5, cy = .5) { const c = toile(1080, 1920), g = c.getContext('2d'), k = Math.min(720 / o.width, 980 / o.height) * z; g.imageSmoothingQuality = 'high'; g.drawImage(o, 540 - o.width * k * cx, 976 - o.height * k * cy, o.width * k, o.height * k); return c }
function traits(src) {
  const w = 540, h = 960, a = toile(w, h), g = a.getContext('2d', { willReadFrequently: true }); g.drawImage(src, 0, 0, w, h); const S = g.getImageData(0, 0, w, h).data, L = new Float32Array(w * h); for (let i = 0; i < w * h; i++) L[i] = (S[i * 4] * .3 + S[i * 4 + 1] * .59 + S[i * 4 + 2] * .11) * S[i * 4 + 3] / 255 * .75 + S[i * 4 + 3] * .5;
  const D = g.createImageData(w, h), [r, v, b] = rvb(melange(ACCENT_CLAIR, BLANC, .35)); for (let y = 1; y < h - 1; y++)for (let x = 1; x < w - 1; x++) { const p = y * w + x, gx = L[p - w + 1] + 2 * L[p + 1] + L[p + w + 1] - L[p - w - 1] - 2 * L[p - 1] - L[p + w - 1], gy = L[p + w - 1] + 2 * L[p + w] + L[p + w + 1] - L[p - w - 1] - 2 * L[p - w] - L[p - w + 1], m = Math.hypot(gx, gy); D.data.set([r, v, b, Math.max(0, Math.min(255, (m - 26) * 2.1))], p * 4) }
  g.putImageData(D, 0, 0); const c = toile(1080, 1920); c.getContext('2d').drawImage(a, 0, 0, 1080, 1920); return c;
}
function teinte(src, col) { if (!col) return src; if (col == 'accent') col = ACCENT; const c = toile(1080, 1920), g = c.getContext('2d'); g.filter = clarte(col) < .06 ? 'grayscale(1) contrast(1.05) brightness(.95)' : 'grayscale(1) contrast(.9) brightness(1.45)'; g.drawImage(src, 0, 0); g.filter = 'none'; g.globalCompositeOperation = 'multiply'; g.fillStyle = col; g.fillRect(0, 0, 1080, 1920); g.globalCompositeOperation = 'destination-in'; g.drawImage(src, 0, 0); return c }

async function chargeImages(racine, suites, photos, F) {
  RACINE = racine; SUITES = suites || {}; PHOTOS = photos || {}; VUES = {}; BRUTES = {}; IM = {}; AVIS = []; COUV = F.objet == 'telephone' && (F.couvertures || []).length ? F.couvertures.map(String) : null; COUVS = []; HAB.clear(); if (COUV) await document.fonts.load('900 100px Inter');
  const objets = new Set(['produit', ...(F.scenes || []).filter(s => !PLEINES.includes(s.type)).flatMap(s => [s.image, ...(s.temps || []).map(p => p.image), ...(s.images || [])]).filter(Boolean).map(r => String(r).split(':')[0])]);
  for (const [n, src] of Object.entries(PHOTOS)) {
    try { BRUTES[n] = await charge(/^(data|blob|https?):/.test(src) ? src : racine + src) } catch { AVIS.push(`l'image « ${n} » ne s'ouvre pas : elle est laissée de côté`); continue }      // une seule photo abîmée empêchait tout le projet de s'ouvrir
    if (!objets.has(n)) continue; const o = detoure(BRUTES[n], n), v = VUES[n] = [pose3(o)]; v.fixe = true; if (n == 'produit') { const h = v[0], plus = (k, L) => { if (!SUITES[k] && !PHOTOS[k]) { VUES[k] = L; L.fixe = true } }; plus('hero', [h]); plus('macro1', [pose3(o, 2.7, .55, .24)]); plus('macro2', [pose3(o, 2.9, .5, .68)]); plus('eclate', [h]); plus('fil', [traits(h)]); plus('couleurs', TEINTES.map(c => teinte(h, c))) } }
}
const existe = n => !!(SUITES[n] || VUES[n] || BRUTES[n]), NOMBRE = () => Object.values(SUITES).reduce((a, s) => a + s.length, 0) + Object.entries(VUES).reduce((a, [n, v]) => a + (n[0] == '#' ? 0 : v.length), 0) + Object.keys(BRUTES).filter(n => !VUES[n]).length;
const brute = (ref, k) => BRUTES[String(ref).split(':')[0]] || vue(ref, k);
function vue(ref, k = 0) {
  const [n, f] = String(ref).split(':'); if (f !== undefined) k = +f; const L = SUITES[n] || VUES[n]; if (!L) return null; const i = Math.max(0, Math.min(L.length - 1, Math.round(k))); if (VUES[n]) return L[i];
  const s = L[i]; if (!IM[s]) { const m = new Image; m.src = RACINE + s; IM[s] = { m, ok: false }; manque.push(m.decode().then(() => { IM[s].ok = true })) } if (!IM[s].ok) return null; if (!COUV || !COINS[n]) return IM[s].m;
  let h = HAB.get(s); if (!h) { HAB.set(s, h = habilleEcran(n, i, IM[s].m)); if (HAB.size > 150) HAB.delete(HAB.keys().next().value) } return h;      // les cent cinquante dernières restent prêtes
}
const remonte = (n, u) => SUITES[String(n).split(':')[0]] ? 34 - u * 52 : u * 30;      // une suite 3D se rembobine, une photo avance
const macro = n => String(n).startsWith('macro');
// un objet à l'écran. Une suite 3D tourne d'elle-même ; une photo reçoit une arrivée et une dérive lente.
function objet(ref, k, x, y, s) {
  const n = String(ref).split(':')[0], i = vue(ref, k); REG = { x, y, s, o: ctx.globalAlpha }; if (!i) return; if (SUITES[n]) { ctx.drawImage(i, x - 540 * s, y - 960 * s, 1080 * s, 1920 * s); return }
  const u = k / 30, e = macro(n) ? 1 : vite(u / .4), r = macro(n) ? 0 : (1 - e) * -.16 + .016 * Math.sin(u * 1.7), q = s * (macro(n) ? 1 + u * .05 : .84 + .16 * e + u * .012); ctx.save(); ctx.translate(x, y + 16 * s); ctx.rotate(r); ctx.scale(macro(n) ? 1 : lerp(.72, 1, e) * (1 - .035 * (1 + Math.sin(u * 1.3)) / 2), 1);
  if (n == 'eclate') { const N = 5, o = ressort(u / 1.5), h = 1200 / N; ctx.scale(.86, .86); for (let j = 0; j < N; j++) { const dy = (j - (N - 1) / 2) * 74 * o; ctx.drawImage(i, 0, 376 + j * h, 1080, h + 1, -540 * q, (-600 + j * h + dy) * q, 1080 * q, (h + 1) * q) } }
  else ctx.drawImage(i, -540 * q, -976 * q, 1080 * q, 1920 * q); ctx.restore();
}
// une vignette carrée qui cadre l'objet
function vignette(ref, x, y, w, c, s = 1) { if (w < 4) return; carte(x, y, w, w, c, w * .1); decoupe(x, y, w, w, w * .1, () => { const m = vue(ref), n = String(ref).split(':')[0], z = macro(n) ? w / 620 * s : w / 1240 * s; if (m) ctx.drawImage(m, x - 540 * z, y - 972 * z, 1080 * z, 1920 * z) }) }
