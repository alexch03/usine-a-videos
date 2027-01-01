"use strict";
// Du film écrit (film.json) au plan minuté : chaque coupe tombe sur un mot. Une seule source pour l'image et pour le son.
const simple = m => m.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/œ/g, 'oe').replace(/[’']/g, "'").replace(/[^a-z0-9']/g, '');
function mots(dit) { const L = []; for (const m of dit.replace(/'/g, '’').split(/\s+/).filter(Boolean)) if (!simple(m).replace(/'/g, '') && L.length) L[L.length - 1] += '\u00a0' + m; else L.push(m); return L }
// sans voix : une durée plausible par mot (réglée sur trois voix mesurées le 28.12.2026 : 17,7 à 23,3 s pour 56 à 66 mots), une respiration à chaque point
function estime(textes) { let t = .1; const W = []; for (const m of textes) { const d = .085 + .04 * simple(m).length; W.push([m, +t.toFixed(3), +(t + d).toFixed(3)]); t += d + (/[.!?…]$/.test(m) ? .28 : /[,;:]$/.test(m) ? .14 : .03) } return W }
const BESOIN = { contraste: 2, couleurs: 3, liste: 3, comparaison: 2, messages: 2 };
// un texte ou une image écrits au niveau de la scène valent pour son premier temps
const complete = F => { for (const s of Array.isArray(F.scenes) ? F.scenes : []) { if (!Array.isArray(s.temps) || !s.temps.length) s.temps = [{}]; for (const k of ['ecrit', 'image']) if (s[k] !== undefined && s.temps[0][k] === undefined) s.temps[0][k] = s[k] } return F };
function erreurs(F) {
  const E = []; if (!F.scenes || !F.scenes.length) return ['aucune scène dans film.json'];
  F.scenes.forEach((s, i) => {
    const o = `scène ${i + 1} (${s.type || '?'})`; if (!SCENES[s.type]) { E.push(`${o} : type inconnu. Types possibles : ${Object.keys(SCENES).join(', ')}`); return } if (!(s.dit || '').trim() && !(s.duree > 0)) { E.push(`${o} : il manque « dit », la phrase prononcée`); return }
    const M = mots(s.dit || '').map(simple), T = s.temps || [{}]; if (T.length < (BESOIN[s.type] || 1)) E.push(`${o} : il faut ${BESOIN[s.type]} éléments dans « temps »`);
    T.forEach((p, j) => { if (!j) return; if (p.apres === undefined && !p.sur && p.part === undefined) E.push(`${o}, temps ${j + 1} : indiquez « sur » (un mot de la phrase), « part » (0.5 = au milieu de la phrase) ou « apres » (des secondes)`); else if (p.sur && rang(M, p.sur) < 0) E.push(`${o}, temps ${j + 1} : le mot « ${p.sur} » n'est pas dans « ${s.dit} »`) });
    const refs = [...T.map(p => p.image), ...(s.images || [])].filter(Boolean); for (const r of refs) if (!existe(r.split(':')[0])) E.push(`${o} : image « ${r} » introuvable dans images/`);
    if (PRODUIT.includes(s.type) && !existe(String(T[0].image || s.image || 'hero').split(':')[0])) E.push(`${o} : cette scène montre un objet. Posez sa photo dans images/produit.png, ou prenez un autre type (texte, liste, photo, messages…)`);
    if (['photo', 'ecran'].includes(s.type) && !(T[0].image || s.image)) E.push(`${o} : il manque « image », le nom d'un fichier de images/`); if (s.type == 'chiffre' && typeof s.valeur != 'number') E.push(`${o} : il manque « valeur », un nombre sans guillemets`); if (s.type == 'graphique' && !((s.barres || []).length > 1 && s.barres.every(b => b.nom && b.valeur > 0))) E.push(`${o} : il faut « barres », au moins deux, avec « nom » et « valeur »`);
    if (s.type == 'liste' && T.length > 7) E.push(`${o} : six points au plus`); if (['liste', 'messages', 'texte'].includes(s.type) && T.some(p => !p.ecrit)) E.push(`${o} : chaque temps a besoin de « ecrit »`);
    if (s.type == 'appel' && !s.mot) E.push(`${o} : il manque « mot »`); if (s.type == 'controle' && !(s.faux && s.juste)) E.push(`${o} : il manque « faux » et « juste »`); if (s.type == 'saisie' && !s.champ) E.push(`${o} : il manque « champ », le sujet qui s'écrit`); if (s.type == 'script' && !(s.lignes || []).length) E.push(`${o} : il manque « lignes », le texte qui s'écrit`); if (s.type == 'dossiers' && !(s.etages || []).length) E.push(`${o} : il manque « etages »`);
  });
  return E;
}
// « mot » ou « mot#2 » pour la deuxième fois ; un bout de mot suffit après une apostrophe (« atelier » trouve « l’atelier »)
// le mot exact d'abord ; sinon celui qui commence pareil : « Regardez » vaut pour « Regardez-la », « vidéo » pour « vidéos »
function rang(M, sur) { const [m, n] = String(sur).replace(/’/g, "'").split('#'), c = simple(m), t = f => { let k = +(n || 1); return M.findIndex(x => f(x) && !--k) }, r = t(x => x == c || x.split("'").pop() == c); return r < 0 && c.length > 3 ? t(x => x.split("'").pop().startsWith(c)) : r }

// « accroche » : l'idée entière, à l'écran dès la toute première image. true : la première phrase du film, comme la voix la dit ; un texte : le vôtre, où « | » met la suite en couleur et « / » va à la ligne.
// Sans ces signes, les lignes se coupent toutes seules : de longueurs voisines, jamais sur un petit mot. Au-delà de 66 signes, on ne lit plus d'un coup d'œil : seules les premières phrases qui tiennent restent. Rend [ [ligne, en couleur ?], … ].
const ECRIVENT = ['messages', 'liste', 'comparaison', 'citation', 'chiffre', 'graphique', 'saisie', 'texte'], PETITS = { fr: "au aux c'est ce d'un d'une de des du en et il je la le les ma mon ne qu qu'il qu'on que sa se son sur ta ton un une vos votre à", en: "a an and for her his i in is it it's its my of on or our the to we you your" };
function enLignes(p, lg) {
  const M = p.split(/(?<!«) (?![?!:;»])/), n = Math.min(M.length, Math.ceil(p.length / 16)), vise = p.length / n, vu = {}, petit = m => PETITS[lg == 'en' ? 'en' : 'fr'].split(' ').includes(m.toLowerCase().replace(/’/g, "'"));
  const va = (i, r) => { const c = i + '|' + r; if (vu[c]) return vu[c]; let B; for (let j = r == 1 ? M.length : i + 1; j <= M.length - r + 1; j++) { const l = M.slice(i, j).join(' '), s = r == 1 ? { x: 0, L: [] } : va(j, r - 1), x = s.x + (l.length - vise) ** 2 + (r > 1 && petit(M[j - 1]) ? 40 : 0) + (l.length < 5 ? 40 : 0); if (!B || x < B.x) B = { x, L: [l, ...s.L] } } return vu[c] = B };
  return va(0, n).L;
}
function accrocheDe(F) {
  const barre = /(?<!\d)\/|\/(?!\d)/;          // « 24/7 » n'est pas un retour à la ligne
  const s = (F.scenes || [])[0] || {}, seule = F.accroche === true; if (!F.accroche || seule && [...ECRIVENT, 'contraste', 'controle', 'script', 'onde', 'dossiers', 'ecran', 'appel'].includes(s.type)) return [];          // ces scènes écrivent déjà elles-mêmes
  if (!seule && (barre.test(F.accroche) || /\|/.test(F.accroche))) return String(F.accroche).split('|').flatMap((x, i) => x.split(barre).map(l => [l.trim(), i > 0])).filter(l => l[0]);
  const P = String(seule ? s.dit || '' : F.accroche).replace(/[ \n\t]+/g, ' ').trim().split(/(?<=[.!?…»”]) (?=[A-ZÀ-ÝŒ«“0-9])/).filter(Boolean); let n = seule && s.type == 'duel' ? 1 + Math.max(0, P.findIndex(p => /\?[»”]?$/.test(p))) : P.length;          // un duel : jusqu'à sa question, les deux objets se voient
  while (seule && n && P.slice(0, n).join(' ').length > 66) n--;
  if (!n || n < P.length && P.slice(0, n).join(' ').length < 16) return []; const L = P.slice(0, n).map(p => enLignes(p, F.langue));
  return n > 1 ? L.flatMap((x, i) => x.map(l => [l, i > 0])) : L[0].map((l, i) => [l, L[0].length > 1 && i >= L[0].length >> 1]);
}

// le dernier texte d'une scène reste au moins 0,8 s à l'écran : s'il tombe sur le dernier mot, la phrase d'après attend un peu (rend les secondes à ajouter ; même règle dans atelier.py)
function respire(s, v) { const p = (s.temps || []).at(-1), k = p && p.ecrit && p.sur ? rang(mots(s.dit || '').map(simple), p.sur) : -1; return k < 0 || !v.mots[k] ? 0 : Math.min(.45, Math.max(0, .8 - (v.duree + .11 - v.mots[k][1]))) }

function faitPlan(F, voix) {
  const S = F.scenes.map(s => ({ ...s, dit: s.dit || '', temps: s.temps || [{ ecrit: s.ecrit, image: s.image }] })), textes = S.flatMap(s => mots(s.dit)), dite = voix && voix.mots && voix.mots.length == textes.length; let W = dite ? textes.map((m, i) => [m, voix.mots[i][1], voix.mots[i][2]]) : estime(textes);
  // une scène muette (« dit » vide, « duree » en secondes : un extrait qui parle lui-même) : les mots d'après l'attendent. Dans une vraie voix, le silence est déjà dedans (outils/longue.py).
  if (!dite) { let k = 0, plus = 0; for (const s of S) { const l = mots(s.dit).length; if (!l) plus += (s.duree || 3) + .5; for (let i = k; i < k + l; i++) W[i] = [W[i][0], +(W[i][1] + plus).toFixed(3), +(W[i][2] + plus).toFixed(3)]; k += l } }
  let n = 0, fin = 0; S.forEach((s, i) => { const L = mots(s.dit), k = n; n += L.length; s.W = [k, n]; if (!L.length) { s.a = i ? fin + .25 : 0; fin = s.a + (s.duree || 3); s.q = [s.a]; s.temps.forEach((p, j) => { if (j) s.q.push(p.apres !== undefined ? s.q[j - 1] + p.apres : s.a + (p.part || 0) * (s.duree || 3)) }); return } s.a = i ? Math.max(fin + .02, W[k][1] - .12) : 0; fin = W[n - 1][2]; const M = L.map(simple), m0 = s.temps[0] && s.temps[0].sur ? rang(M, s.temps[0].sur) : -1; s.mot0 = m0 > 0 ? Math.max(s.a, W[k + m0][1] - .07) : s.a; s.q = [s.a]; s.temps.forEach((p, j) => { if (j) s.q.push(Math.max(s.q[j - 1] + .15, p.apres !== undefined ? s.q[j - 1] + p.apres : W[k + (p.sur ? rang(M, p.sur) : Math.min(L.length - 1, Math.round(p.part * L.length)))][1] - .07)) }) });
  const dur = +(fin + (F.fin ?? 1.4)).toFixed(2); S.forEach((s, i) => { s.b = i < S.length - 1 ? S[i + 1].a : dur; s.d = s.b - s.a; s.nom = s.nom || s.type.replace('_', ' '); s.geste = s.reglage && s.reglage.geste || SCENES[s.type].geste });
  const E = [], add = (p, t, a, b, n, k) => E.push({ p, t, a: +a.toFixed(3), b: +b.toFixed(3), n, ...k }); S.forEach((s, i) => add(0, 'scènes', s.a, s.b, `${String(i + 1).padStart(2, '0')} ${s.nom}`));
  S.forEach((s, i) => s.temps.forEach((p, j) => { if (PLEINES.includes(s.type) || !PRODUIT.includes(s.type) && !existe(an(s).split(':')[0])) { const b = s.q[j + 1] ?? s.b, e = [].concat(p.ecrit || [])[0]; add(1, 'images', s.q[j], b, p.image || s.type, { i: '#' + i }); if (e) add(3, 'texte', s.q[j], Math.min(b, s.q[j] + .62), e); return } const im = p.image || (s.type == 'planche' ? 'macro2' : s.type == 'couleurs' && j ? 'couleurs:' + j * 2 : an(s)), b = s.q[j + 1] ?? s.b; add(1, macro(im) || /^(fil|eclate)/.test(im) ? 'caméra' : 'images', s.q[j], b, im.replace(':', ' '), { i: im }); const e = [].concat(p.ecrit || [])[0]; if (e) add(3, 'texte', s.q[j], Math.min(b, s.q[j] + .62), e) }));
  const P = []; for (const s of S) { let k = s.W[0]; if (k == s.W[1]) continue; for (let i = k + 1; i < s.W[1]; i++)if (W[i][1] - W[i - 1][2] > .12) { P.push([k, i]); k = i } P.push([k, s.W[1]]) } for (const [a, b] of P) add(2, 'voix', W[a][1], W[b - 1][2], W.slice(a, b).map(w => w[0]).join(' '));
  const G = [...new Set(S.flatMap(s => s.q))].sort((a, b) => a - b), phrase = typeof FORMAT != 'undefined' && FORMAT == 'large' ? [] : accrocheDe(F), lue = Math.max(2.2, phrase.map(l => l[0]).join(' ').length / 18), tient = phrase.length ? Math.min(4.2, dur, ...S.flatMap(s => s.q.filter((a, j) => a >= lue && (!j || [].concat(s.temps[j].ecrit || []).length)))) : 0;          // le temps de la lire : 18 signes par seconde. En 16:9 rien : ce format ne la dessine pas, et le premier titre se taisait pour elle (01.01.2027)
  // l'accroche porte l'idée entière : le petit titre du même instant se tait (les bulles, les listes et les chiffres, eux, sont le sujet de leur scène)
  if (tient) for (const s of S) if (s.a < tient && !ECRIVENT.includes(s.type)) s.temps = s.temps.map((p, j) => s.q[j] < tient - .05 ? { ...p, ecrit: undefined } : p);
  G.forEach((a, i) => add(4, 'mouvement', a, G[i + 1] ?? dur, S.filter(s => s.a <= a + 1e-6).pop().geste));
  const B = []; if (F.bruits !== false) for (const a of G) B.push(['impact', a, .6], ['souffle', Math.max(0, a - .3), .6]); if (F.bruits !== false) for (const s of S) B.push(...(BRUITS[s.type] ? BRUITS[s.type](s) : []));
  // un bruit demandé par la fiche, au moment du temps : "clac", ["clac", .35], ou [["clac", 0], ["clac", .35]] (secondes après le mot, puis la force)
  const sons = b => !b ? [] : !Array.isArray(b) ? [[b]] : typeof b[1] == 'number' ? [b] : b.map(x => [].concat(x));
  if (F.bruits !== false) for (const s of S) s.temps.forEach((p, j) => sons(p.bruit).forEach(([n, a = 0, v = 1]) => B.push([n, Math.max(0, s.q[j] + a), v])));
  if (!F.souffle) B.splice(0, B.length, ...B.filter(b => b[0] != 'souffle'));      // le souffle (« whoosh ») agace à force : "souffle": true dans film.json le remet
  B.sort((a, b) => a[1] - b[1]); for (const [g, t] of B) if (t < dur) add(5, 'son', t, t + .1, g);
  E.sort((a, b) => a.a - b.a || a.p - b.p).forEach((e, k) => e.k = k); return { W, P, S, E, B, G, musique: F.musique !== false, fond: F.musique_fichier, volume_fond: F.volume_musique, extraits: S.filter(s => s.son).map(s => ({ fichier: s.son, a: s.a, b: s.b, de: s.de || 0, volume: s.volume })), DUR: dur, CONS: F.ouverture ? +Math.max(F.construction ?? 0, voix && voix.ouverture ? voix.ouverture.duree + .15 : .4 + mots(F.ouverture).length * .37).toFixed(2) : F.construction ?? 5.6, ouverture: !!(voix && voix.ouverture), env: voix && voix.env || null, forts: S.filter(s => ['contraste', 'couleurs', 'appel'].includes(s.type)).map(s => s.q[1] ?? s.a), voix: !!(voix && voix.mots), accroche: tient, phrase };
}

// ce qui n'empêche pas de fabriquer, mais qu'il faut regarder
function avisFilm(F) {
  const A = [], a = accrocheDe(F).map(l => l[0]).join(' ').length; if (a > 66) A.push(`accroche : ${a} signes ; au-delà de 66, elle ne se lit pas avant que le pouce parte`); F.scenes.forEach((s, i) => {
    const o = `scène ${i + 1} (${s.nom || s.type})`, T = s.temps || [{ ecrit: s.ecrit }]; if (s.type == 'appel') A.push(...avisMot(s).map(x => `${o} : ${x}`)); if ((s.type == 'chiffre' && (/%/.test(s.unite) || s.valeur >= 100) || s.type == 'graphique') && !s.source) A.push(`${o} : un chiffre sans « source » ; dites d'où il vient, ou enlevez-le`);
    if (['texte', 'photo', 'contraste', 'citation'].includes(s.type) && mots(s.dit).length / T.length > 9) A.push(`${o} : ${mots(s.dit).length} mots pour ${T.length > 1 ? T.length + ' images' : 'une seule image'}, l'écran reste figé ; ajoutez un temps ou coupez la phrase`);
    if (typeof LARGES == 'object' && LARGES.includes(s.type)) return; T.forEach((p, j) => { const petit = s.type == 'messages' ? 70 : s.type == 'citation' ? 24 : s.type == 'liste' && j ? 26 : 18, L = s.type == 'messages' || s.type == 'liste' && j ? [[].concat(p.ecrit || '').join(' ')] : [].concat(p.ecrit || []); for (const e of L) if (e.length > petit) A.push(`${o} : « ${e} » est long (${e.length} signes, ${petit} au plus) ; raccourcissez ou coupez en deux lignes`) });
  }); if (F.scenes.at(-1).type != 'appel' && !(typeof LARGES == 'object' && F.scenes.some(s => LARGES.includes(s.type)))) A.push('la dernière scène n\'est pas un « appel » : la personne ne saura pas quoi faire'); return A;
}
// ce qui se LIT reste à l'écran le temps d'être lu (environ 28 signes par seconde, plus un tiers de seconde pour le voir) ; un mot géant dit au même instant par la voix peut passer vite
function avisLecture(P) {
  const A = []; P.S.forEach((s, i) => s.temps.forEach((p, j) => {
    if (!['liste', 'messages', 'comparaison', 'citation'].includes(s.type) && !(s.type == 'contraste' && j)) return;
    const L = [...[].concat(p.ecrit || []), ...(p.lignes || [])].join(' '), fin = ['liste', 'messages', 'comparaison'].includes(s.type) ? s.b : s.q[j + 1] ?? s.b, d = fin - s.q[j], faut = .35 + L.length / 28;
    if (L && d < (s.type == 'contraste' ? .45 : faut * .85)) A.push(`scène ${i + 1} (${s.nom || s.type}), temps ${j + 1} : « ${L.slice(0, 40)} » reste ${d.toFixed(1).replace('.', ',')} s, il en faut ${faut.toFixed(1).replace('.', ',')} ; placez son repère plus tôt dans la phrase, ou raccourcissez`);
  })); return A;
}
// le mot à écrire : il parle du sujet de la vidéo, et la voix le dit
const VAGUES = ['OUI', 'NON', 'OK', 'GO', 'YES', 'INFO', 'INFOS', 'LIEN', 'MOI', 'DM', 'MP', 'JE VEUX', 'PRODUIT', 'ME', 'LINK', 'INFOS', 'FREE', 'WANT', 'SEND', 'PRODUCT'], nu = x => String(x || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toUpperCase().trim();
const avisMot = s => { const m = nu(s.mot), A = []; if (!m) return ['il manque « mot », le mot à écrire']; if (VAGUES.includes(m)) A.push(`« ${s.mot} » ne dit rien du sujet ; prenez un mot du sujet (un savon : SAVON)`); if (!nu(s.dit).includes(m)) A.push(`la voix ne dit pas « ${s.mot} » ; mettez-le dans la phrase`); if (m.length > 12) A.push(`« ${s.mot} » est long à écrire ; 12 lettres au plus`); return A };
