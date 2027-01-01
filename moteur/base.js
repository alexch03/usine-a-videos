"use strict";
// Outils de dessin et couleurs. Tout ce qui est dessiné dépend du temps t : même instant, même image.
let FILM, PLAN, ctx, DUR = 0, CONS = 5.6;
let ACCENT, ACCENT_CLAIR, SUR_ACCENT, NUIT, PAPIER, LUEUR, HALO, FOND = 'nuit', REG = { x: 540, y: 960, s: 1, o: 1 };
const BLANC = '#FFFFFF', ENCRE = '#120D06', ROUGE = '#FF3B2F', VERT = '#27D07C';
const cl = u => u < 0 ? 0 : u > 1 ? 1 : u, pas = (t, a, b) => cl((t - a) / (b - a)), lerp = (a, b, u) => a + (b - a) * u;
const lent = u => { u = cl(u); return u * u * (3 - 2 * u) }, vite = u => 1 - (1 - cl(u)) ** 3;
const ressort = u => u <= 0 ? 0 : 1 - Math.exp(-8.5 * u) * Math.cos(13 * u);
const h1 = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x) };

// ── couleurs : tout part de la couleur d'accent du film
const rvb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const hex = c => '#' + c.map(v => Math.round(Math.max(0, Math.min(255, v))).toString(16).padStart(2, '0')).join('').toUpperCase();
const melange = (a, b, u) => { const p = rvb(a), q = rvb(b); return hex(p.map((v, i) => lerp(v, q[i], u))) };
const voile = (h, a) => `rgba(${rvb(h).join(',')},${a})`;
const clarte = h => { const [r, v, b] = rvb(h).map(x => (x /= 255) <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * v + .0722 * b };
function couleurs(c = {}) {
  const C = (x, y) => /^#[0-9a-f]{6}$/i.test(x) ? x : y;      // une couleur, rien d'autre : un projet reçu de quelqu'un pouvait y mettre l'adresse d'une machine, et la page allait l'appeler (30.12.2026)
  ACCENT = C(c.accent, '#FFC629').toUpperCase();
  ACCENT_CLAIR = ACCENT; while (clarte(ACCENT_CLAIR) < .3) ACCENT_CLAIR = melange(ACCENT_CLAIR, BLANC, .15);
  SUR_ACCENT = clarte(ACCENT) > .24 ? ENCRE : BLANC;
  // le jaune mélangé à la nuit vire au brun et à l'orange : sa nuit et son halo (la lumière derrière les objets) sont bleus
  const [r, v, b] = rvb(ACCENT), jaune = r > 200 && v > 130 && b < 120;
  LUEUR = C(c.lueur, jaune ? '#2456FF' : melange(ACCENT, '#000000', .18)); HALO = C(c.lueur, jaune ? LUEUR : ACCENT);
  NUIT = C(c.nuit, jaune ? '#05070D' : melange(ACCENT, '#050505', .93)); PAPIER = C(c.papier, '#F4F7FB');
}

// ── dessin
let MOT = null;                                 // l'atelier dans une autre langue : voir studio-en.js
function T(s, x, y, sz, col, o = {}) { if (MOT) s = MOT(s);
  ctx.font = `${o.w || 600} ${sz}px ${o.f || 'Inter'}`; ctx.letterSpacing = (o.ls || 0) + 'px'; ctx.textAlign = o.a || 'left'; ctx.textBaseline = 'alphabetic'; ctx.fillStyle = col;
  let q = s; if (o.max) { while (q.length > 2 && ctx.measureText(q).width > o.max) q = q.slice(0, -1); if (q !== s) q = q.slice(0, -1) + '…' }
  ctx.fillText(q, x, y); return ctx.measureText(q).width;
}
function R(x, y, w, h, r, f, s, lw) { if (w <= 0 || h <= 0) return; ctx.beginPath(); ctx.roundRect(x, y, w, h, Array.isArray(r) ? r : Math.min(r, w / 2, h / 2)); if (f) { ctx.fillStyle = f; ctx.fill() } if (s) { ctx.strokeStyle = s; ctx.lineWidth = lw || 1; ctx.stroke() } }
const fenetre = (x, y, w, h, r, f) => { ctx.save(); ctx.beginPath(); ctx.roundRect(x, y, Math.max(0, w), Math.max(0, h), r); ctx.clip(); f(); ctx.restore() };
const opacite = (a, f) => { if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; f(); ctx.restore() };
const zoom = (x, y, k, f) => { ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.translate(-x, -y); f(); ctx.restore() };

// ── vocabulaire des scènes (toile de 1080 x 1920)
let BASE = null;      // une scène déplacée ou rétrécie garde son décor plein cadre
const fond = c => { FOND = c; ctx.save(); if (BASE) { ctx.setTransform(BASE); ctx.globalAlpha = 1 } ctx.fillStyle = c; ctx.fillRect(0, 0, 1080, 1920); ctx.restore() };
function lueur(x, y, r, a) { const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, voile(LUEUR, .78 * a)); g.addColorStop(.45, voile(melange(LUEUR, NUIT, .38), .5 * a)); g.addColorStop(1, voile(NUIT, 0)); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r) }
const nuit = (x, y, a) => { fond(NUIT); FOND = 'nuit'; lueur(x, y, 1050, a) };
const papier = () => { fond(PAPIER); FOND = 'papier' };
function poussiere(t, a) { for (let i = 0; i < 46; i++) { const x = (h1(i) * 1080 + t * 14 * (h1(i + 90) - .5) + 1080) % 1080, y = (h1(i + 40) * 1920 - t * (16 + 30 * h1(i + 7)) + 3840) % 1920; ctx.fillStyle = `rgba(255,240,214,${a * (.13 + .5 * h1(i + 3) * (.6 + .4 * Math.sin(t * 3 + i)))})`; ctx.beginPath(); ctx.arc(x, y, 1.6 + 2.6 * h1(i + 5), 0, 7); ctx.fill() } }
function mot(s, y, sz, col, t0, t) {
  const u = t - t0; if (!s || u < 0) return; const e = ressort(u * 1.15);
  ctx.save(); ctx.globalAlpha *= cl(u / .07); ctx.translate(540, y + (1 - e) * 70); const k = .72 + .28 * e; ctx.scale(k, k); if (u < .1) ctx.filter = `blur(${(1 - u / .1) * 14}px)`;
  ctx.font = `900 ${sz}px Inter`; ctx.letterSpacing = -sz * .052 + 'px'; const w = ctx.measureText(s).width; if (w > 1000) ctx.scale(1000 / w, 1000 / w);
  T(s, 0, sz * .36, sz, col, { w: 900, a: 'center', ls: -sz * .052 }); ctx.restore();
}
// La vidéo seule (1080 x 1920) se regarde dans Instagram, dont les boutons couvrent la droite à partir de 920 px : les grands mots y tiennent entre 140 et 940. Filmée sur un portable, ils prennent toute la largeur.
const SEULE = () => typeof FORMAT != 'undefined' && FORMAT == 'vertical', LARGE = () => SEULE() ? 800 : 940;
// un titre d'une à trois lignes, la taille s'adapte à la plus longue
function titre(L, y, sz, col, t0, t) {
  L = [].concat(L || []); ctx.font = `900 ${sz}px Inter`; ctx.letterSpacing = -sz * .052 + 'px';
  const w = Math.max(1, ...L.map(s => ctx.measureText(s).width)), z = sz * Math.min(1, LARGE() / w); L.forEach((s, i) => mot(s, y + i * z * 1.04, z, col, t0 + i * .1, t)); return z * 1.04 * L.length;
}
// L'accroche : l'idée entière, lisible sans le son dès la toute première image (aucune arrivée), jusqu'au premier titre ou à la première scène qui arrive une fois qu'on l'a lue. Ses lignes viennent du plan (accrocheDe, moteur/plan.js).
// Mesuré sur nos reels : un mot seul, un écran de logiciel ou une pub à la première image, 69 à 82 personnes sur 100 partent avant 3 s (31.12.2026) ; la phrase entière, 37, contre 57 pour toutes les autres (01.01.2027, 3 vidéos, 575 vues).
const SERRE = .76, seAccroche = t => t < PLAN.accroche && t < PLAN.S[0].b && ['detail', 'frappe', 'duel', 'gros_plan', 'carte', 'planche', 'ambiance', 'mouvement', 'suite', 'couleurs'].includes(PLAN.S[0].type);          // ces scènes rangent leur objet hors de la phrase (sousAccroche, moteur/scenes.js ; sousAccroche3, moteur/plans3.js)
// sa place : la taille des lettres, le pas des lignes, son haut, sa hauteur. Une scène qui montre un objet se range au-dessus (ou au-dessous) d'elle
function placeAccroche() {
  const haut = (FILM.accroche_place || PLAN.S[0].type == 'duel' && 'haut') == 'haut', L = PLAN.phrase.map(l => l[0].toUpperCase()); ctx.save(); ctx.font = '900 100px Inter'; ctx.letterSpacing = '-4px'; ctx.wordSpacing = '7px'; const z = Math.min(haut ? 140 : 172, 740 / L.length, 86000 / SERRE / Math.max(...L.map(l => ctx.measureText(l).width))), pas = z * 1.03, h = pas * L.length; ctx.restore(); return { haut, z, pas, h, y: haut ? 236 : 1644 - h };
}
function accroche(t) {
  const { haut, z, pas, h, y } = placeAccroche(), rangee = seAccroche(t), clair = rangee && FOND != 'nuit', [un, deux] = !clair ? [BLANC, ACCENT_CLAIR] : FOND == ACCENT ? [SUR_ACCENT, SUR_ACCENT] : [ENCRE, melange(ACCENT, ENCRE, clarte(ACCENT) > .3 ? .5 : .12)]; ctx.save(); ctx.globalAlpha *= 1 - lent((t - PLAN.accroche + .16) / .16);
  if (!rangee) { const g = ctx.createLinearGradient(0, y - 230, 0, y + h + 230); g.addColorStop(0, voile(NUIT, 0)); g.addColorStop(.3, voile(NUIT, .4)); g.addColorStop(.7, voile(NUIT, .4)); g.addColorStop(1, voile(NUIT, haut ? 0 : .4)); ctx.fillStyle = g; ctx.fillRect(0, y - 230, 1080, h + (haut ? 460 : 2000)) }
  ctx.textAlign = 'center'; ctx.lineJoin = 'round'; ctx.font = `900 ${z}px Inter`; ctx.letterSpacing = -z * .04 + 'px'; ctx.wordSpacing = z * .07 + 'px'; PLAN.phrase.forEach(([l, c], i) => { const s = l.toUpperCase(); ctx.save(); ctx.translate(540, y + i * pas + z * .86); ctx.scale(SERRE, 1); ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 26; ctx.lineWidth = z * .15; ctx.strokeStyle = 'rgba(8,6,10,.92)'; if (!clair) ctx.strokeText(s, 0, 0); ctx.shadowBlur = 0; ctx.fillStyle = c ? deux : un; ctx.fillText(s, 0, 0); ctx.restore() }); ctx.restore();
}
// un texte posé sur une image : une ombre large le détache
const detache = f => { ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.72)'; ctx.shadowBlur = 46; ctx.shadowOffsetY = 6; f(); ctx.restore() };
const barre = (x, y, w, h, c) => R(x, y, w, h, h / 2, c);
// un trait par ligne, juste plus large que le titre qu'il barre
const rature = (L, y, sz, k, h) => { L = [].concat(L || []); const pas = hauteur(L, sz) / L.length, z = pas / 1.04; L.forEach((s, i) => { ctx.font = `900 ${z}px Inter`; ctx.letterSpacing = -z * .052 + 'px'; const w = ctx.measureText(s).width + 44; barre(540 - w / 2, y + i * pas - 5, w * cl(k * L.length - i), h, ROUGE) }) };
const carte = (x, y, w, h, c, r) => { ctx.save(); ctx.shadowColor = 'rgba(30,20,8,.35)'; ctx.shadowBlur = 26; ctx.shadowOffsetY = 12; R(x - w / 2, y - h / 2, w, h, r, c); ctx.restore() };
const decoupe = (x, y, w, h, r, f) => fenetre(x - w / 2, y - h / 2, w, h, r, f);
const etiquette = (s, x, y, t0, t) => { const e = ressort(t - t0); if (e <= 0 || !s) return; ctx.save(); ctx.translate(x, y); ctx.font = '600 44px Mono'; ctx.letterSpacing = '0px'; const w = ctx.measureText(s).width + 56, k = e * Math.min(1, 980 / w); ctx.scale(k, k); R(-w / 2, -42, w, 84, 16, ACCENT); T(s, 0, 15, 44, SUR_ACCENT, { f: 'Mono', a: 'center' }); ctx.restore() };
function lettres(x, y, e) { ctx.save(); ctx.translate(x, y); ctx.scale(e, e); T('Aa', -12, 46, 132, SUR_ACCENT, { w: 900, a: 'right', ls: -8 }); T('Aa', 10, 46, 150, SUR_ACCENT, { f: 'Instru', w: 400 }); ctx.restore() }
function orbite(x, y, a, b, u) { ctx.save(); ctx.strokeStyle = voile(ACCENT_CLAIR, .85); ctx.lineWidth = 5; ctx.setLineDash([22, 18]); ctx.lineDashOffset = -u * 60; ctx.beginPath(); ctx.ellipse(x, y, a, b, 0, 0, 7); ctx.stroke(); ctx.restore(); const q = u * 4.2 + 2; ctx.fillStyle = ACCENT_CLAIR; ctx.beginPath(); ctx.arc(x + a * Math.cos(q), y + b * Math.sin(q), 20, 0, 7); ctx.fill() }
function reperes(x, y, w, u, d) { ctx.fillStyle = 'rgba(255,255,255,.5)'; ctx.fillRect(x - w / 2, y - 2, w, 4); for (let i = 0; i < 5; i++) { const e = ressort(u - .15 - i * .08); ctx.save(); ctx.translate(x - w / 2 + i * w / 4, y); ctx.rotate(Math.PI / 4); ctx.scale(e, e); ctx.fillStyle = ACCENT_CLAIR; ctx.fillRect(-15, -15, 30, 30); ctx.restore() } ctx.fillStyle = BLANC; ctx.fillRect(x - w / 2 + w * cl(u / d) - 4, y - 46, 8, 92) }
function cadre(x, y, w, h, c) { R(x - w / 2, y - h / 2, w, h, 46, null, c, 14); ctx.save(); ctx.strokeStyle = c; ctx.lineWidth = 4; ctx.setLineDash([18, 14]); ctx.beginPath(); ctx.moveTo(x - w / 2, y); ctx.lineTo(x + w / 2, y); ctx.moveTo(x, y - h / 2); ctx.lineTo(x, y + h / 2); ctx.stroke(); ctx.restore() }
function pastille(s, x, y, c) { ctx.font = '800 58px Inter'; ctx.letterSpacing = '-1px'; const w = ctx.measureText(s).width + 80, k = Math.min(1, 980 / w); ctx.save(); ctx.translate(x, y); ctx.scale(k, k); R(-w / 2, -54, w, 108, 24, c); T(s, 0, 20, 58, c == VERT ? ENCRE : BLANC, { w: 800, a: 'center', ls: -1 }); ctx.restore() }
const chemin = (s, x, y, t0, t) => T(s.slice(0, Math.max(0, Math.floor((t - t0) / .03))), x, y, 76, ACCENT_CLAIR, { f: 'Mono', w: 600, a: 'center' });
function etage(n, i, u, on) {
  const e = ressort(u); if (e <= 0) return; const y = 560 + i * 170 + (1 - e) * -260, x = 540, w = 760; ctx.save(); ctx.globalAlpha *= cl(u / .08);
  ctx.beginPath(); ctx.moveTo(x - w / 2, y); ctx.lineTo(x - w / 2 + 90, y - 74); ctx.lineTo(x + w / 2 + 70, y - 74); ctx.lineTo(x + w / 2, y); ctx.closePath(); ctx.fillStyle = voile(ACCENT_CLAIR, .3); ctx.fill(); ctx.strokeStyle = voile(ACCENT_CLAIR, .8); ctx.lineWidth = 3; ctx.stroke();
  ctx.beginPath(); ctx.moveTo(x + w / 2, y); ctx.lineTo(x + w / 2 + 70, y - 74); ctx.lineTo(x + w / 2 + 70, y + 6); ctx.lineTo(x + w / 2, y + 88); ctx.closePath(); ctx.fillStyle = voile(melange(LUEUR, '#000000', .35), .85); ctx.fill();
  ctx.fillStyle = on ? ACCENT : '#FFFDF6'; ctx.fillRect(x - w / 2, y, w, 88); T(n, x - w / 2 + 40, y + 62, 54, on ? SUR_ACCENT : '#3A2C18', { f: 'Mono', w: 600, max: w - 70 }); ctx.restore();
}
function fiche(F, x, y, z, u) {
  const w = 900, L = F.lignes.slice(0, 12), h = 150 + L.length * 72; ctx.save(); ctx.globalAlpha *= cl(z * 2); ctx.translate(x, y + (1 - z) * 220); ctx.scale(.7 + .3 * z, .7 + .3 * z); ctx.rotate(-.015); ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 60; R(-w / 2, -h / 2, w, h, 24, '#FFFDF6'); ctx.shadowBlur = 0;
  fenetre(-w / 2, -h / 2, w, 92, [24, 24, 0, 0], () => { ctx.fillStyle = '#1D150B'; ctx.fillRect(-w / 2, -h / 2, w, 92) }); T(F.nom, -w / 2 + 36, -h / 2 + 60, 40, BLANC, { f: 'Mono', w: 600, max: w - 70 });
  const n = 1 + Math.floor(cl(u / 1.1) * Math.min(4.99, L.length - 1)); L.forEach((s, i) => { const yy = -h / 2 + 168 + i * 72; if (i == n) { ctx.fillStyle = ACCENT; ctx.fillRect(-w / 2 + 20, yy - 48, w - 40, 66) } T(s, -w / 2 + 38, yy, 42, i == n ? SUR_ACCENT : s[0] == '#' ? '#7A5410' : '#3A2C18', { f: 'Mono', w: s[0] == '#' ? 700 : 500, ls: -1, max: w - 70 }) }); ctx.restore();
}
function bouton(x, y, e, verbe, s, fini) {
  if (e <= 0) return; ctx.save(); ctx.translate(x, y); ctx.font = '700 66px Inter'; ctx.letterSpacing = '-2.5px'; const a = ctx.measureText(verbe).width; ctx.font = '900 66px Inter'; ctx.letterSpacing = '-1px'; const b = ctx.measureText(fini).width, w = a + b + 150, k = e * Math.min(1, 980 / w); ctx.scale(k, k);
  ctx.shadowColor = voile(ACCENT_CLAIR, .5); ctx.shadowBlur = 50; R(-w / 2, -78, w, 156, 44, BLANC); ctx.shadowBlur = 0; T(verbe, -w / 2 + 40, 24, 66, ENCRE, { w: 700, ls: -2.5 });
  const q = -w / 2 + a + 66; ctx.font = '900 66px Inter'; ctx.letterSpacing = '-1px'; const c = ctx.measureText(s).width; if (s) R(q, -52, c + 44, 104, 20, ACCENT); T(s, q + 22, 24, 66, SUR_ACCENT, { w: 900, ls: -1 }); if (s.length < fini.length) { ctx.fillStyle = ENCRE; ctx.fillRect(q + 26 + c, -36, 6, 72) } ctx.restore();
}
// Mesuré sur un téléphone le 29.12.2026 : Instagram pose le nom du compte à partir de 1 698 px (sur 1 920) et ses boutons à droite de 920 px. Les sous-titres finissent donc à 1 638 px et tiennent entre 150 et 930.
function sousTitres(t) {
  const P = PLAN.P, W = PLAN.W, p = P.find(([a, b], i) => t >= W[a][1] - .06 && t < (P[i + 1] ? W[P[i + 1][0]][1] - .06 : DUR)); if (!p) return; let L = W.slice(p[0], p[1]);
  while (L.length > 4) { const m = Math.ceil(L.length / 2); L = t >= L[m][1] - .04 ? L.slice(m) : L.slice(0, m) }
  const clair = FOND != 'nuit', sz = 58, e = 25; ctx.font = `800 ${sz}px Inter`; ctx.letterSpacing = '-1.5px'; const ws = L.map(w => ctx.measureText(w[0]).width), tot = ws.reduce((a, b) => a + b, 0) + e * (L.length - 1), k = Math.min(1, 780 / tot); ctx.save(); ctx.translate(540, 1615); ctx.scale(k, k); let x = -tot / 2;
  L.forEach((w, i) => { const on = t >= w[1] - .03 && t < (L[i + 1] ? L[i + 1][1] - .03 : w[2] + .25); if (on) R(x - 13, -55, ws[i] + 26, 78, 14, clair ? ENCRE : ACCENT); ctx.shadowColor = clair || on ? 'transparent' : 'rgba(10,6,2,.85)'; ctx.shadowBlur = clair || on ? 0 : 16; if (!on) { ctx.font = `800 ${sz}px Inter`; ctx.letterSpacing = '-1.5px'; ctx.lineJoin = 'round'; ctx.lineWidth = 16; ctx.strokeStyle = clair ? voile(FOND == ACCENT ? ACCENT : FOND == 'papier' ? PAPIER : BLANC, .9) : 'rgba(10,6,2,.72)'; ctx.textAlign = 'left'; ctx.strokeText(w[0], x, 0) } T(w[0], x, 0, sz, on ? (clair ? ACCENT_CLAIR : SUR_ACCENT) : clair ? (FOND == ACCENT ? SUR_ACCENT : ENCRE) : BLANC, { w: 800, ls: -1.5 }); ctx.shadowBlur = 0; x += ws[i] + e }); ctx.restore();
}

// ── les scènes sans produit
const decor = n => { if (n == 'papier') { papier(); return ENCRE } if (n == 'accent') { fond(ACCENT); return SUR_ACCENT } if (n == 'blanc') { fond(BLANC); return ENCRE } nuit(540, 960, .9); return BLANC };
const hauteur = (L, sz) => { L = [].concat(L || []); ctx.font = `900 ${sz}px Inter`; ctx.letterSpacing = -sz * .052 + 'px'; return sz * Math.min(1, LARGE() / Math.max(1, ...L.map(s => ctx.measureText(s).width))) * 1.04 * L.length };
// un texte ordinaire coupé en lignes
function lignes(s, sz, w, g = 600) { ctx.font = `${g} ${sz}px Inter`; ctx.letterSpacing = '0px'; const L = ['']; for (const m of String(s).replace(/« /g, '«\u00a0').replace(/ (?=[?!:;»%€](\s|$))/g, '\u00a0').split(/[ \n\t]+/)) { const q = (L.at(-1) + ' ' + m).trim(); if (L.at(-1) && ctx.measureText(q).width > w) L.push(m); else L[L.length - 1] = q } return L }
const legende = (s, y, c, t0, t, sz = 52) => opacite(cl((t - t0) / .25), () => lignes(s, sz, 900).slice(0, 3).forEach((x, i) => T(x, 540, y + i * sz * 1.25 + (1 - vite((t - t0) / .4)) * 24, sz, c, { a: 'center', w: 600 })));
const ligne = (s, x, y, sz, c) => { ctx.font = `400 ${sz}px Instru`; ctx.letterSpacing = '-1px'; const k = Math.min(1, 900 / ctx.measureText(s).width); T(s, x, y, sz * k, c, { f: 'Instru', w: 400, ls: -1 }) };
function plein(ref, u, i = 0) { const m = brute(ref, u * 30); REG = { x: 540, y: 960, s: 1 + u * .03, o: 1 }; FOND = 'nuit'; ctx.fillStyle = NUIT; ctx.fillRect(0, 0, 1080, 1920); if (!m) return; const w = m.naturalWidth || m.width, h = m.naturalHeight || m.height, k = Math.max(1080 / w, 1920 / h) * (1.03 + u * .025), d = SUITES[String(ref).split(':')[0]] ? 0 : (i % 2 ? -1 : 1) * u * 9; ctx.drawImage(m, 540 - w * k / 2 + d, 960 - h * k / 2, w * k, h * k) }
const voileBas = bas => { for (const [a, b, f] of [[bas ? 900 : 1380, 1920, .82], ...(bas ? [] : [[640, 0, .7]])]) { const g = ctx.createLinearGradient(0, a, 0, b); g.addColorStop(0, voile(NUIT, 0)); g.addColorStop(.75, voile(NUIT, f)); g.addColorStop(1, voile(NUIT, f)); ctx.fillStyle = g; ctx.fillRect(0, Math.min(a, b), 1080, Math.abs(b - a)) } };
function point(s, i, y, u, on, puce) { const e = ressort(u * 1.1); if (u <= 0) return; ctx.save(); ctx.globalAlpha *= cl(u / .08); ctx.translate((1 - e) * -160, 0); const sombre = FOND == 'nuit'; R(70, y - 92, 940, 184, 36, on ? ACCENT : sombre ? 'rgba(255,255,255,.07)' : 'rgba(18,13,6,.07)'); const c = on ? SUR_ACCENT : sombre ? BLANC : ENCRE; R(102, y - 60, 120, 120, 30, on ? SUR_ACCENT : ACCENT); const d = on ? (SUR_ACCENT == BLANC ? ACCENT : ACCENT_CLAIR) : SUR_ACCENT; if (puce == 'oui' || puce == 'non') { ctx.strokeStyle = d; ctx.lineWidth = 11; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath(); if (puce == 'oui') { ctx.moveTo(136, y + 2); ctx.lineTo(156, y + 23); ctx.lineTo(190, y - 20) } else { ctx.moveTo(140, y - 22); ctx.lineTo(184, y + 22); ctx.moveTo(184, y - 22); ctx.lineTo(140, y + 22) } ctx.stroke() } else T(String(i + 1), 162, y + 27, 76, d, { w: 900, a: 'center' }); const x = [].concat(s).join(' '); ctx.font = '800 76px Inter'; ctx.letterSpacing = '-2.6px'; const k = Math.min(1, 720 / ctx.measureText(x).width); T(x, 258, y + 27 * k, 76 * k, c, { w: 800, ls: -2.6 * k }); ctx.restore() }
const nombre = (v, fin) => { const d = (String(fin).split('.')[1] || '').length; return v.toFixed(d).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '\u202f') };
const jauge = (x, y, r, u, c) => { ctx.lineCap = 'round'; ctx.lineWidth = 46; ctx.strokeStyle = voile(c == BLANC ? BLANC : ENCRE, .12); ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.stroke(); if (u > .003) { ctx.strokeStyle = c == SUR_ACCENT && FOND == ACCENT ? c : ACCENT; ctx.beginPath(); ctx.arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.min(.9999, u)); ctx.stroke() } };
function compteur(v, unite, x, y, u, c) { const f = nombre(v, v); ctx.font = '900 260px Inter'; ctx.letterSpacing = '-13px'; const cote = unite && unite.length < 4, wn = ctx.measureText(f).width; ctx.font = '900 130px Inter'; ctx.letterSpacing = '-5px'; const wu = cote ? ctx.measureText(unite).width + 26 : 0, k = Math.min(1, 640 / (wn + wu)), g = x - (wn + wu) * k / 2;
  T(nombre(v * u, v), g + wn * k, y + 92 * k - (unite && !cote ? 30 : 0), 260 * k, c, { w: 900, a: 'right', ls: -13 * k }); if (cote) T(unite, g + (wn + 26) * k, y + 92 * k, 130 * k, c, { w: 900, ls: -5 * k }); else if (unite) T(unite, x, y + 150, 64, c, { w: 700, a: 'center', max: 620 }) }
function moitie(d, p, u, a, t0, t) { const x = d * 540; fenetre(x, 0, 540, 1920, 0, () => { ctx.fillStyle = d ? NUIT : melange(NUIT, BLANC, .16); ctx.fillRect(x, 0, 540, 1920); FOND = 'nuit'; if (u <= 0) return; const m = p.image && brute(p.image, u * 30); if (m) { const w = m.naturalWidth || m.width, h = m.naturalHeight || m.height, k = Math.max(540 / w, 1920 / h) * (1.02 + u * .015); ctx.save(); ctx.globalAlpha = a; if (!d) ctx.filter = 'saturate(.5)'; ctx.drawImage(m, x + 270 - w * k / 2, 960 - h * k / 2, w * k, h * k); ctx.restore(); const g = ctx.createLinearGradient(0, 0, 0, 760); g.addColorStop(0, voile(NUIT, .85)); g.addColorStop(.6, voile(NUIT, .7)); g.addColorStop(1, voile(NUIT, 0)); ctx.fillStyle = g; ctx.fillRect(x, 0, 540, 760) } else if (d) lueur(x + 270, 960, 700, .9);
  ctx.globalAlpha = a; ctx.save(); ctx.translate(x - 270 + 0, 0); zoom(540, 470, .5, () => titre(p.ecrit, 470, 210, d ? ACCENT_CLAIR : BLANC, t0, t)); ctx.restore(); const Q = p.lignes || [], bon = p.puce ? p.puce == 'oui' : d; Q.forEach((s, i) => opacite(cl((u - .1 - i * .1) / .16), () => { let y = 760 + i * 230; ctx.strokeStyle = bon ? VERT : ROUGE; ctx.lineWidth = 10; ctx.lineCap = 'round'; ctx.beginPath(); if (bon) { ctx.moveTo(x + 46, y - 14); ctx.lineTo(x + 60, y); ctx.lineTo(x + 84, y - 32) } else { ctx.moveTo(x + 48, y - 32); ctx.lineTo(x + 80, y); ctx.moveTo(x + 80, y - 32); ctx.lineTo(x + 48, y) } ctx.stroke(); lignes(s, 50, 380, 700).slice(0, 3).forEach((l, j) => T(l, x + 116, y + j * 58, 50, BLANC, { w: 700 })) })) }) }
const bandeau = (s, t0, t) => opacite(cl((t - t0) / .2), () => { const c = FOND == 'nuit' ? BLANC : ENCRE; ctx.fillStyle = ACCENT; ctx.beginPath(); ctx.arc(150, 280, 58, 0, 7); ctx.fill(); T(s.trim()[0].toUpperCase(), 150, 302, 62, SUR_ACCENT, { w: 900, a: 'center' }); T(s, 236, 298, 54, c, { w: 800, max: 740 }); ctx.fillStyle = voile(c, .15); ctx.fillRect(90, 374, 900, 3) });
// rend la hauteur de la bulle ; ne dessine que si son instant est venu
function bulle(p, y, u) { const nous = p.de == 'nous', L = lignes([].concat(p.ecrit || '').join(' '), 62, 660), w = Math.max(...L.map(s => ctx.measureText(s).width)) + 84, h = L.length * 78 + 64; if (u < 0) return h; const e = ressort(u * 1.1), x = nous ? 990 - w : 90; ctx.save(); ctx.globalAlpha *= cl(u / .07); ctx.translate(nous ? 990 : 90, y + h); ctx.scale(.6 + .4 * e, .6 + .4 * e); ctx.translate(nous ? -990 : -90, -y - h); R(x, y, w, h, nous ? [44, 44, 10, 44] : [44, 44, 44, 10], nous ? ACCENT : FOND == 'nuit' ? melange(NUIT, BLANC, .16) : BLANC); L.forEach((s, i) => T(s, x + 42, y + 88 + i * 78, 62, nous ? SUR_ACCENT : FOND == 'nuit' ? BLANC : ENCRE, { w: 600 })); ctx.restore(); return h }
function telephone(ref, x, y, w, h, defile, montre, u) { REG = { x, y, s: 1, o: 1 }; ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 80; R(x - w / 2 - 18, y - h / 2 - 18, w + 36, h + 36, 78, '#0B0B0D', melange(NUIT, BLANC, .35), 4); ctx.restore(); const m = brute(ref, 0); fenetre(x - w / 2, y - h / 2, w, h, 62, () => { ctx.fillStyle = BLANC; ctx.fillRect(x - w / 2, y - h / 2, w, h); if (!m) return; const mw = m.naturalWidth || m.width, mh = m.naturalHeight || m.height, k = w / mw, reste = Math.max(0, mh * k - h), dy = -reste * (montre ? cl((montre[1] * mh * k - h / 2) / Math.max(1, reste)) : defile); ctx.drawImage(m, x - w / 2, y - h / 2 + dy, w, mh * k); if (montre) { const e = ressort(u - .15), px = x - w / 2 + montre[0] * w, py = y - h / 2 + dy + montre[1] * mh * k; if (e > 0) { ctx.strokeStyle = ACCENT; ctx.lineWidth = 12; ctx.beginPath(); ctx.arc(px, py, 90 * e, 0, 7); ctx.stroke(); ctx.fillStyle = voile(ACCENT, .18); ctx.fill() } } }) }
