"use strict";
// Ouvre un film et le dessine. format « studio » : l'écran à filmer ; « vertical » : la vidéo seule, 1080 x 1920 ; « cote » : la vidéo à côté de l'atelier qui la monte, 1080 x 1920 ; « large » : une vidéo YouTube, 1920 x 1080 (large.js).
let FORMAT = 'studio', TOTAL = 0;
async function ouvre(canvas, F, o = {}) {
  FORMAT = o.format || 'studio'; const couche = FORMAT == 'studio' || FORMAT == 'large'; canvas.width = couche ? 1920 : 1080; canvas.height = couche ? 1080 : 1920; ctx = canvas.getContext('2d', { alpha: false }); FILM = complete(F); couleurs(F.couleurs);
  await Promise.all(['800 20px Inter', '500 20px Mono', '400 20px Instru'].map(p => document.fonts.load(p))); await chargeImages(o.racine || '', o.suites, o.photos, F); const E = erreurs(F); if (E.length) return { erreurs: E, avis: AVIS };
  PLAN = faitPlan(F, o.voix); DUR = PLAN.DUR; CONS = FORMAT == 'cote' ? DUR + .35 : PLAN.CONS; TOTAL = FORMAT == 'studio' ? CONS + DUR : DUR; AVIS.push(...avisFilm(F), ...avisLecture(PLAN)); if (FORMAT == 'studio' || FORMAT == 'cote') await miniatures(); if (PLAN.S.some(s => SCENES[s.type].trois)) { ouvre3(); eclaire(); BOBINE3 = null } if (FORMAT != 'large') prepareStudio(); if (FORMAT == 'cote') prepareCote(); await dessineA(0); return { erreurs: [], avis: AVIS, total: TOTAL };
}
// une miniature par scène : la bibliothèque et la bande d'images de l'écran montrent le vrai film, même sans aucune photo
async function miniatures() { const vrai = ctx; for (const [i, s] of PLAN.S.entries()) { const c = toile(540, 960); ctx = c.getContext('2d'); const t = Math.min(s.b - .03, s.q.at(-1) + .9); do { const m = manque; manque = []; await Promise.all(m); ctx.setTransform(.5, 0, 0, .5, 0, 0); film(t) } while (manque.length); VUES['#' + i] = [c]; VUES['#' + i].fixe = true } ctx = vrai }
const trace = t => { ctx.save(); FORMAT == 'studio' ? ecran(t) : FORMAT == 'cote' ? cote(t) : FORMAT == 'large' ? large(Math.min(t, DUR - 1e-3)) : film(Math.min(t, DUR - 1e-3)); ctx.restore() };
async function dessineA(t) { manque = []; trace(t); while (manque.length) { const m = manque; manque = []; await Promise.all(m); trace(t) } return true }
