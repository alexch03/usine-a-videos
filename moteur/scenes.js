"use strict";
// Les scènes. t : l'instant du film. s : la scène décrite dans film.json ; s.q[0] : son début, s.q[1]… : ses temps forts, calés sur des mots.
// Les scènes « produit » demandent un objet (photo ou 3D) ; toutes les autres marchent sans aucune image.
const PRODUIT = ['gros_plan', 'carte', 'planche', 'ambiance', 'mouvement', 'controle', 'suite', 'couleurs'], PLEINES = ['photo', 'ecran', 'comparaison'];
const quel = (t, s) => s.q.reduce((k, q, i) => t >= q - 1e-6 ? i : k, 0), an = s => s.temps[0].image || 'hero';
const PLANCHE = ['hero', 'macro2', 'eclate:60', 'fil', 'macro1', 'couleurs:3', 'hero:60', 'couleurs:1', 'eclate:12', 'macro2:29', 'couleurs:5', 'fil:50'];
// le décor d'une scène avec objet : la nuit par défaut, ou « papier », « accent », « blanc »
const scenefond = (s, x, y, a) => s.fond && s.fond != 'nuit' ? decor(s.fond) : (nuit(x, y, a), BLANC);
// un titre au-dessus d'une image : sur deux lignes, il rapetisse et monte, il ne passe pas dessous
const entete = (e, y, sz, c, t0, t) => { const n = [].concat(e || []).length, z = n > 1 ? sz * .74 : sz; titre(e, y - (n - 1) * z * 1.04, z, c, t0, t) };
// Sous l'accroche, le produit entier, au-dessus de la phrase (ou en dessous), qui s'approche doucement : elle en cachait le bas, et une carte ou une planche s'ouvrait sur un écran vide (01.01.2027). La même règle que pour un objet en 3D (sousAccroche3, moteur/plans3.js). Rend vrai si c'est fait.
const CADRES = new WeakMap;          // les bords de l'objet dans son image, cherchés une fois
function cadreDe(m) {
  let b = CADRES.get(m); if (b) return b; const g = toile(108, 192).getContext('2d', { willReadFrequently: true }); g.drawImage(m, 0, 0, 108, 192); const d = g.getImageData(0, 0, 108, 192).data; let x0 = 108, y0 = 192, x1 = -1, y1 = -1;
  for (let i = 0; i < 108 * 192; i++) if (d[i * 4 + 3] > 24) { const x = i % 108, y = i / 108 | 0; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y) } CADRES.set(m, b = x1 < 0 ? [180, 490, 900, 1470] : [x0 * 10, y0 * 10, x1 * 10 + 10, y1 * 10 + 10]); return b;
}
function sousAccroche(t, s) {
  if (!seAccroche(t)) return false; const u = t - s.a, n = existe('hero') ? 'hero' : an(s).split(':')[0], tourne = !!SUITES[n], k = tourne ? 36 : 14, A = placeAccroche(), haut = A.haut ? A.y + A.h + 60 : 190 - u * 12, bas = A.haut ? 1540 : A.y - 60, c = scenefond(s, 540, (haut + bas) / 2, .8), m = vue(n, k);
  if (m) { const [x0, y0, x1, y1] = cadreDe(m), z = Math.min(1.6, (800 + u * 28) / (x1 - x0), (bas - haut) / (y1 - y0)); objet(n, k + u * (tourne ? 14 : 30), 540 - ((x0 + x1) / 2 - 540) * z, (haut + bas) / 2 - ((y0 + y1) / 2 - 960) * z, z) }
  if (c == BLANC) poussiere(t, .6); return true;
}
const SCENES = {
gros_plan: { geste: 'pop', dessin(t, s) {
  if (sousAccroche(t, s)) return;
  // on montre l'objet d'abord, en très gros plan
  const i = quel(t, s), p = s.temps[i], u = t - s.q[i], bas = p.place == 'bas';
  const c = scenefond(s, 540, 1300, .7), ombre = c == BLANC ? detache : f => f();
  objet(p.image || 'hero', u * 30, 540, bas ? 800 : 1040, (p.taille || 1.1) + u * .04);
  ombre(() => titre(p.ecrit, bas ? 1430 : p.place == 'milieu' ? 560 : 230, 230, i && c == BLANC ? ACCENT_CLAIR : c, s.q[i] - .05, t));
  if (c == BLANC) poussiere(t, .6);
} },
contraste: { geste: 'ressort', dessin(t, s) {
  // une idée barrée, la bonne à la place
  const c = scenefond(s, 540, 1000, .85);
  objet(an(s), (t - s.q[0]) * 30, 545, 1010, .94);
  const k = pas(t, s.q[1] - .12, s.q[1] + .1), seul = !existe(an(s).split(':')[0]), y = seul ? 700 : 180, z = seul ? 1.35 : 1;
  opacite(1 - k * .72, () => titre(s.temps[0].ecrit, y, 112 * z, c, s.q[0] + .08, t));
  rature(s.temps[0].ecrit, y, 112 * z, k, 13 * z);
  titre(s.temps[1].ecrit, y + hauteur(s.temps[0].ecrit, 112 * z) + 36 * z, 158 * z, c == BLANC ? ACCENT_CLAIR : c, s.q[1], t);
  if (c == BLANC) poussiere(t, 1);
} },
carte: { geste: 'monte', dessin(t, s) {
  if (sousAccroche(t, s)) return;
  papier();
  const e = ressort(t - s.q[0]);
  carte(540, 800, 720 * e, 900 * e, NUIT, 46);
  decoupe(540, 800, 720 * e, 900 * e, 46, () => {
    lueur(540, 900, 620, .8);
    objet(an(s), (t - s.q[0]) * 30 + 24, 545, 790, .8);
  });
  etiquette(s.etiquette, 540, 330, s.q[0] + .2, t);
  titre(s.temps[0].ecrit, 1400, 120, ENCRE, s.q[0] + .15, t);
} },
planche: { geste: 'pop', dessin(t, s) {
  if (sousAccroche(t, s)) return;
  nuit(540, 1000, .6);
  entete(s.temps[0].ecrit, 330, 176, BLANC, s.q[0], t);
  const L = s.images || PLANCHE;
  for (let i = 0; i < 12; i++) {
    const e = ressort(t - s.q[0] - .12 - i * .055);
    vignette(L[i % L.length], 270 + (i % 3) * 270, 560 + (i / 3 | 0) * 270, 250 * e, [melange(NUIT, BLANC, .1), PAPIER, NUIT, melange(NUIT, ACCENT, .2)][(i * 3 + 1) % 4]);
  }
} },
ambiance: { geste: 'monte', dessin(t, s) {
  if (sousAccroche(t, s)) return;
  papier();
  entete(s.temps[0].ecrit, [].concat(s.temps[0].ecrit || []).length > 1 ? 380 : 260, 140, ENCRE, s.q[0], t);
  const e = i => ressort(t - s.q[0] - .1 - i * .11);
  carte(330, 760, 460 * e(0), 520 * e(0), NUIT, 34);
  decoupe(330, 760, 460 * e(0), 520 * e(0), 34, () => objet(an(s), 60, 332, 754, .46));
  carte(790, 640, 380 * e(1), 280 * e(1), ACCENT, 34);
  lettres(790, 640, e(1));
  carte(690, 920, 180 * e(2), 200 * e(2), NUIT, 30);
  carte(890, 920, 180 * e(3), 200 * e(3), melange(PAPIER, ENCRE, .1), 30);
  carte(540, 1190, 880 * e(4), 260 * e(4), melange(ACCENT, PAPIER, .82), 34);
  decoupe(540, 1190, 880 * e(4), 260 * e(4), 34, () => objet('macro2', 29, 560, 1200, .95));
} },
mouvement: { geste: 'ressort', dessin(t, s) {
  if (sousAccroche(t, s)) return;
  // le croquis devient l'objet
  nuit(540, 1000, .7);
  const u = t - s.q[0], k = pas(u, .5 * s.d, .7 * s.d);
  entete(s.temps[0].ecrit, 330, 168, BLANC, s.q[0], t);
  orbite(540, 1330, 430, 110, u);
  opacite(1 - k, () => objet('fil', u * 34 + 12, 540, 930, 1));
  opacite(k, () => objet(an(s), u * 30 + 12, 540, 930, 1));
  reperes(540, 1540, 760, u, s.d * .9);
} },
controle: { geste: 'pop', dessin(t, s) {
  fond(ACCENT);
  const u = t - s.q[0], bon = u > .55 * s.d;
  entete(s.temps[0].ecrit, 350, 164, SUR_ACCENT, s.q[0], t);
  const e = ressort(u + .05);
  carte(540, 850, 700 * e, 820 * e, NUIT, 46);
  decoupe(540, 850, 700 * e, 820 * e, 46, () => {
    ctx.filter = bon ? 'none' : 'saturate(.42) brightness(1.3) blur(3px)';
    objet(an(s), u * 30 + 12, 540, 838, .74);
    ctx.filter = 'none';
  });
  cadre(540, 850, 700 * e, 820 * e, bon ? VERT : ROUGE);
  if (u > .2 * s.d) pastille(bon ? s.juste : s.faux, 540, 1370, bon ? VERT : ROUGE);
} },
dossiers: { geste: 'calme', dessin(t, s) {
  // un étage par dossier, puis on ouvre celui qui compte
  nuit(540, 900, .8);
  const u = t - s.q[0], z = s.q[1] ? lent(pas(t, s.q[1] - .1, s.q[1] + .4)) : 0;
  zoom(540, 960, 1 + z * .5, () => {
    opacite(1 - z, () => chemin(s.dossier || '', 540, 330, s.q[0], t));
    s.etages.forEach((n, i) => etage(n, i, u - .12 - i * .13, z > 0 && i == (s.ouvre ?? 3)));
  });
  if (z > 0 && s.fiche) fiche(s.fiche, 540, 900, z, t - s.q[1]);
  poussiere(t, .8);
} },
suite: { geste: 'pop', dessin(t, s) {
  if (sousAccroche(t, s)) return;
  // plusieurs produits, le même décor
  const c = scenefond(s, 540, 1000, .8), ombre = c == BLANC ? detache : f => f(), i = quel(t, s), p = s.temps[i];
  objet(p.image || 'hero', (t - s.q[i]) * 30, 540, 1010, p.taille || 1.08);
  let y = 230; ombre(() => s.temps.forEach((x, j) => { if (x.ecrit) y += 24 + titre(x.ecrit, y, 130, j && c == BLANC ? ACCENT_CLAIR : c, s.q[j], t) }));
  if (c == BLANC) poussiere(t, 1);
} },
couleurs: { geste: 'ressort', dessin(t, s) {
  if (sousAccroche(t, s)) return;
  const i = quel(t, s);
  if (!i) {
    nuit(540, 1000, .9);
    objet(an(s), remonte(an(s), t - s.q[0]), 540, 980, 1.08);
    titre(s.temps[0].ecrit, 290, 200, BLANC, s.q[0] + .15, t);
  } else {
    fond(i == 1 ? ACCENT : BLANC);
    titre(s.temps[i].ecrit, 330, 172, i == 1 ? SUR_ACCENT : ENCRE, s.q[i], t);
    for (let j = 0; j < 6; j++)
      vignette('couleurs:' + j, 300 + (j % 2) * 480, 630 + (j / 2 | 0) * 350, 330 * ressort(t - s.q[1] - .1 - j * .09), [PAPIER, NUIT, '#0F3B2E', '#F3E3C4', '#EDE9E0', '#2A1508'][j]);
  }
} },
texte: { geste: 'pop', dessin(t, s) {
  // les mots seuls, en très grand ; le décor change à chaque temps
  const i = quel(t, s), p = s.temps[i], c = decor(p.fond || s.fond || ['nuit', 'accent', 'papier'][i % 3]), L = [].concat(p.ecrit || []);
  const u = t - s.q[i], sz = L.length > 2 ? 200 : 250, h = hauteur(L, sz);
  zoom(540, 860, 1 + .06 * (1 - Math.exp(-u / 2.5)), () => titre(L, 860 - h / 2 + h / L.length / 2, sz, c, s.q[i] - .04, t));
  if (p.petit) legende(p.petit, 860 + h / 2 + 90, c, s.q[i] + .2, t);
} },
photo: { geste: 'calme', dessin(t, s) {
  // votre photo ou votre séquence filmée, plein cadre, qui avance doucement
  const i = quel(t, s), p = s.temps[i], n = p.image || s.temps[0].image, u = t - (p.image ? s.q[i] : s.q[0]);
  plein(n, u, i);
  ctx.save(); if (PLAN.accroche) ctx.globalAlpha *= lent((t - PLAN.accroche + .16) / .16); voileBas(p.place == 'haut' ? 0 : 1); ctx.restore();          // sous l'accroche, son propre voile suffit : les deux ensemble noyaient le bas de l'image, le carton où trônait le chat (31.12.2026)
  s.temps.forEach((x, j) => j == i && titre(x.ecrit, x.place == 'haut' ? 260 : 1290 - hauteur(x.ecrit, 170) + 100, 170, BLANC, s.q[j] - .04, t));
} },
liste: { geste: 'ressort', dessin(t, s) {
  // un titre, puis un point par temps, chacun sur son mot ; le dernier s'arrête au-dessus des sous-titres
  const c = decor(s.fond || 'nuit'), P = s.temps.slice(1), n = P.length, z = n > 5 ? .8 : 1, pas1 = Math.min(236, (1520 - 92 * z - 570) / Math.max(1, n - 1)), haut = Math.max(570, 1010 - pas1 * (n - 1) / 2);
  titre(s.temps[0].ecrit, Math.max(270, haut - 150 - hauteur(s.temps[0].ecrit, 150)), 150, c, s.q[0], t);
  P.forEach((p, i) => zoom(540, haut + i * pas1, z, () => point(p.ecrit, i, haut + i * pas1, t - s.q[i + 1], i == quel(t, s) - 1, s.puce)));
} },
chiffre: { geste: 'monte', dessin(t, s) {
  // un seul chiffre, qui monte ; sa source reste à l'écran
  const c = decor(s.fond || 'accent'), u = t - s.q[0];
  titre(s.temps[0].ecrit, 270, 130, c, s.q[0], t);
  jauge(540, 890, 400, vite(u / 1.1) * (s.part ?? 1), c);
  compteur(s.valeur, s.unite, 540, 890, vite(u / 1.1), c);
  if (s.source) legende((FILM && FILM.langue == 'en' ? 'source: ' : 'source : ') + s.source, 1420, c, s.q[0] + .5, t, 40);
} },
comparaison: { geste: 'pop', dessin(t, s) {
  // à gauche avant, à droite après : le même cadre, deux temps
  const [a, b] = s.temps, k = ressort(t - s.q[1]);
  moitie(0, a, t - s.q[0], 1 - .55 * cl(k), s.q[0], t);
  moitie(1, b, t - s.q[1], 1, s.q[1], t);
  ctx.fillStyle = ACCENT; ctx.fillRect(536, 0, 8, 1530 * vite((t - s.q[0]) / .4));
} },
messages: { geste: 'pop', dessin(t, s) {
  // une conversation : chaque bulle arrive sur son mot
  decor(s.fond || 'papier'); const plein1 = s.temps.reduce((x, p) => x + bulle(p, 0, -1) + 34, 0); ctx.save(); ctx.translate(0, Math.max(0, 1010 - plein1) * .4);
  bandeau(s.qui || 'Client', s.q[0], t);
  let y = 470; const H = s.temps.map(p => bulle(p, 0, -1)), voit = quel(t, s), trop = Math.max(0, H.slice(0, voit + 1).reduce((x, h) => x + h + 34, 0) - 1010);
  fenetre(0, 400, 1080, 1130, 0, () => s.temps.forEach((p, j) => { bulle(p, y - trop, t - s.q[j]); y += H[j] + 34 }));
  ctx.restore();
} },
citation: { geste: 'calme', dessin(t, s) {
  // une phrase, son auteur, rien d'autre
  const c = decor(s.fond || 'papier'), L = [].concat(s.temps[0].ecrit); ctx.font = '400 100px Instru'; ctx.letterSpacing = '-1px'; const k = Math.min(190, 88000 / Math.max(...L.map(x => ctx.measureText(x).width))) / 140, haut = 900 - L.length * 75 * k;
  T('“', 90, haut - 20, 520, c == BLANC ? ACCENT_CLAIR : melange(ACCENT, ENCRE, .1), { f: 'Instru', w: 400 });
  L.forEach((x, i) => { const u = lent((t - s.q[0] - i * .22) / .5); opacite(u, () => ligne(x, 100, haut + i * 150 * k + (1 - u) * 40, 140 * k, c)) });
  if (s.auteur) opacite(cl((t - s.q[0] - .5) / .4), () => { ctx.fillStyle = c; ctx.fillRect(100, haut + 10 + L.length * 150 * k, 90, 6); T(s.auteur, 215, haut + 24 + L.length * 150 * k, 44, c, { w: 600, max: 760 }) });
} },
ecran: { geste: 'monte', dessin(t, s) {
  // la capture de votre site ou de votre application, dans un téléphone ; elle défile
  nuit(540, 1000, .9);
  const i = quel(t, s), u = t - s.q[0], p = s.temps[i];
  titre(p.ecrit, 210, 130, i ? ACCENT_CLAIR : BLANC, s.q[i], t);
  telephone(s.temps[0].image, 540, 1000 + (1 - ressort(u)) * 300, 560, 1130, lent(u / Math.max(1, s.d)), p.montre, t - s.q[i]);
} },
graphique: { geste: 'monte', dessin(t, s) {
  // des barres comparables : même échelle, valeurs écrites
  const c = decor(s.fond || 'papier'), B = s.barres, max = Math.max(...B.map(b => b.valeur)), h = Math.min(290, 960 / B.length), haut = 960 - h * B.length / 2, z = Math.min(1.25, h / 180);
  titre(s.temps[0].ecrit, 270, 130, c, s.q[0], t);
  B.forEach((b, i) => { const u = vite((t - s.q[0] - .2 - i * .14) / .7), y = haut + i * h, f = b.fort ? ACCENT : melange(c == BLANC ? NUIT : PAPIER, c, .28); T(b.nom, 90, y, 46 * z, c, { w: 700, max: 900 }); R(90, y + 24, Math.max(12, 720 * u * b.valeur / max), h * .46, 16, f); opacite(cl(u * 1.5 - .4), () => T(nombre(b.valeur * u, b.valeur) + (s.unite ? ' ' + s.unite : ''), 114 + 720 * u * b.valeur / max, y + 24 + h * .23 + 17 * z, 48 * z, c, { w: 800 })) });
  if (s.source) legende((FILM && FILM.langue == 'en' ? 'source: ' : 'source : ') + s.source, 1490, c, s.q[0] + .6, t, 38);
} },
saisie: { geste: 'monte', dessin(t, s) {
  // une case à remplir : le sujet s'écrit tout seul, sur deux lignes s'il est long ; le bouton s'enfonce et se remplit
  const c = decor(s.fond || 'papier'), e = ressort(t - s.q[0]), [a, b, p] = frappe(s), L = lignes(s.champ || '', 62, 780, 700), h = 146 + 84 * L.length, bas = 785 + h, appui = t > p;
  let n = Math.max(0, Math.floor((t - a) / (b - a) * L.join(' ').length));
  titre(s.temps[0].ecrit, 420, 170, c, s.q[0], t);
  carte(540, 785 + h / 2, 920 * e, h * e, BLANC, 40); R(80, 785, 920 * e, h * e, 40, null, ACCENT, 9);
  if (e > .8) for (let i = 0; i < L.length && n >= 0; i++) { const k = T(L[i].slice(0, n), 130, 922 + i * 84, 62, ENCRE, { w: 700, max: 820 }), ici = n < L[i].length || i == L.length - 1; if (ici && (t < b || t % .5 < .25)) { ctx.fillStyle = ENCRE; ctx.fillRect(138 + k, 862 + i * 84, 6, 78) } n -= L[i].length + 1; if (ici) break }
  zoom(540, bas + 145, ressort(t - s.q[0] - .15) * (appui ? .93 : 1), () => {
    R(80, bas + 55, 920, 180, 90, appui ? ENCRE : ACCENT);
    if (appui) { ctx.save(); ctx.beginPath(); ctx.roundRect(80, bas + 55, 920, 180, 90); ctx.clip(); ctx.globalAlpha *= .4; ctx.fillStyle = ACCENT; ctx.fillRect(80, bas + 55, 920 * doux((t - p) / Math.max(.4, s.b - p - .1)), 180); ctx.restore() }
    T(s.bouton || (FILM && FILM.langue == 'en' ? 'Create the video' : 'Créer la vidéo'), 540, bas + 169, 70, appui ? ACCENT_CLAIR : SUR_ACCENT, { w: 800, a: 'center' }) });
} },
script: { geste: 'pop', dessin(t, s) {
  // le texte se pose ligne par ligne
  const c = decor(s.fond || 'papier'), u = t - s.q[0], L = s.lignes || [];
  titre(s.temps[0].ecrit, 300, 210, c, s.q[0] - .05, t);
  L.forEach((x, i) => { const k = cl((u - .05 - i * .1) / .22), y = 640 + i * 150; if (k <= 0) return; const m = String(x).slice(0, Math.ceil(k * x.length)); if (i == L.length - 1) { ctx.font = '700 66px Inter'; ctx.letterSpacing = '0px'; R(70, y - 78, Math.min(940, ctx.measureText(m).width) + 40, 108, 18, FOND == ACCENT ? c : ACCENT) } T(m, 90, y, 66, i == L.length - 1 ? FOND == ACCENT ? ACCENT : SUR_ACCENT : c, { w: 700, max: 900 }) });
} },
onde: { geste: 'ressort', dessin(t, s) {
  // la voix, en très grand
  const c = decor(s.fond || 'accent'), u = t - s.q[0], E = PLAN.env, a = Math.floor(t / .03);
  entete(s.temps[0].ecrit, [].concat(s.temps[0].ecrit || []).length > 1 ? 430 : 300, 210, c, s.q[0] - .05, t);
  for (let i = 0; i < 23; i++) { const v = E ? E[Math.max(0, a - 22 + i)] || 0 : .3 + .6 * h1(i), h = Math.max(26, 900 * v * ressort(u + .1 - Math.abs(i - 11) * .012)); R(72 + i * 41, 990 - h / 2, 25, h, 13, c) }
} },
appel: { geste: 'monte', dessin(t, s) {
  // une seule demande, à la fin
  nuit(540, 900, 1);
  const u = t - s.q[0], n = s.mot || '', avec = existe(an(s).split(':')[0]);
  if (avec) zoom(540, 800, 1 + u * .012, () => objet(an(s), u * 30 + 2, 540, 690, 1));
  const L = [].concat(s.temps[0].ecrit || []), z = avec ? 104 : 190; detache(() => titre(L, (avec ? 1290 : 800) - (L.length - 1) * z * 1.04, z, BLANC, s.q[0] + .2, t));      // deux lignes montent, elles ne passent pas sous le bouton
  bouton(540, 1430, ressort(u - .4), s.verbe || (FILM && FILM.langue == 'en' ? 'Comment' : 'Commentez'), n.slice(0, Math.max(0, (u - .62) / .055 | 0)), n);
  poussiere(t, 1);
} },
};
// « saisie » : quand on commence à taper, quand la phrase est écrite, quand le bouton s'enfonce. Un 2e et un 3e temps (« sur » un mot de la voix) le disent ; sans eux, une part de la scène.
const frappe = s => { const a = s.q[1] ?? s.q[0] + .25, p = s.q[2] ?? s.q[0] + .82 * s.d; return [a, s.q[1] === undefined ? a + .5 * s.d : Math.max(a + .3, p - .3), p] };
// les bruits de chaque scène, aux mêmes instants que l'image : [bruit, instant, force]
const serie = (n, b, t, p, v) => Array.from({ length: n }, (_, i) => [b, t + i * p, v]);
const BRUITS = {
  contraste: s => [['cran', s.q[1], 1], ['ouvre', s.q[0], 1]], planche: s => serie(12, 'tic', s.q[0] + .12, .055, .7), ambiance: s => serie(5, 'pose', s.q[0] + .1, .11, .7), mouvement: s => serie(4, 'tic', s.q[0] + .15, .2, .6),
  controle: s => [['alerte', s.q[0] + .2 * s.d, 1], ['valide', s.q[0] + .55 * s.d, 1]], dossiers: s => [...serie(s.etages.length, 'pose', s.q[0] + .12, .13, .8), ...(s.q[1] ? serie(6, 'tic', s.q[1] + .2, .1, .6) : [])],
  saisie: s => { const [a, b, p] = frappe(s), n = Math.max(1, Math.min(16, (s.champ || '').length)); return [...serie(n, 'tic', a, (b - a) / n, .6), ['valide', p, 1]] }, script: s => serie((s.lignes || []).length, 'pose', s.q[0] + .05, .1, .6), onde: s => [['ouvre', s.q[0], .8]],
  liste: s => s.q.slice(1).map(q => ['pose', q, 1]), chiffre: s => [...serie(14, 'tic', s.q[0] + .05, .07, .5), ['valide', s.q[0] + 1.1, .8]], messages: s => s.q.map(q => ['note', q, .8]), comparaison: s => [['cran', s.q[1], .9]], graphique: s => serie((s.barres || []).length, 'pose', s.q[0] + .25, .14, .8), ecran: s => [['ouvre', s.q[0], .9]],
  couleurs: s => [['ferme', s.q[0] + .35, 1], ...(s.q[1] ? serie(6, 'note', s.q[1] + .1, .09, .85) : [])], appel: s => [...serie((s.mot || '').length + 1, 'tic', s.q[0] + .62, .055, .8), ['valide', s.q[0] + 1.2, 1]],
};
