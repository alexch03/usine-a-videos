"use strict";
// « Mon métier » : des vidéos déjà écrites pour un métier. On remplit trois cases une fois, on choisit, l'usine fabrique. Trois films offerts par métier ; le pack entier arrive avec sa clé.
(() => {
  // {plat}, {nom}, {ville} dans le texte. En milieu de phrase, « Le burger » devient « le burger », et « de le » devient « du ».
  const remplir = (texte, v) => Object.entries(v).reduce((t, [k, x]) => t.replace(new RegExp(`(^|[.?!»] )?((?:de|à|chez) )?\\{${k}\\}`, 'g'), (tout, debut, avant) => {
    const seul = debut !== undefined || tout.startsWith('{') && t.startsWith(tout); let m = String(x).trim();
    if (!(seul && !avant)) m = m.replace(/^(Le|La|Les|L['’]|Un|Une|Notre|Nos|Mon|Mes|Des) ?/, y => y.toLowerCase());
    if (avant === 'chez ') m = m.replace(/^chez /i, '');
    let r = (avant || '') + m; r = r.replace(/^de le /, 'du ').replace(/^de les /, 'des ').replace(/^à le /, 'au ').replace(/^à les /, 'aux '); return (debut || '') + r;
  }), texte);
  if (typeof module !== 'undefined') { module.exports = remplir; return }
  if (window.UI_EN) return;                                            // les packs sont écrits en français
  const $ = i => document.getElementById(i), El = (n, k = {}, ...e) => { const x = Object.assign(document.createElement(n), k); x.append(...e); return x }, garde = () => { localStorage.usineMetier = JSON.stringify(M) };
  // La mise en scène du pack : les mêmes cases remplies partout, et « plat » devient le burger ou la cloche selon le plat de la maison.
  let MISE = null; const habille = (x, v) => Array.isArray(x) ? x.map(y => habille(y, v)) : x && typeof x == 'object' ? Object.fromEntries(Object.entries(x).map(([k, y]) => [k, ['objet', 'heros'].includes(k) && y == 'plat' ? /burger/i.test(v.plat) ? 'burger' : 'cloche' : habille(y, v)])) : typeof x == 'string' ? remplir(x, v) : x;
  let M = {}; try { M = JSON.parse(localStorage.usineMetier || '{}') } catch { }
  document.head.append(El('style', { textContent: `#metier{width:min(760px,94vw)}#metier h2{font-size:30px}#metier .cases{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:16px 0 4px}#metier .cases label{display:grid;gap:5px;color:var(--gris);font-size:14px}#metier .cases input{width:100%;box-sizing:border-box;background:#0006;color:var(--clair);border:1px solid var(--bord);border-radius:10px;padding:10px;font:16px Inter}#met-films{max-height:46vh;overflow:auto;margin-top:12px}#met-films .film{display:grid;grid-template-columns:1fr auto;gap:4px 14px;align-items:center;padding:12px 0;border-bottom:1px solid var(--bord)}#met-films p{margin:0;font-size:14px;line-height:1.45;color:var(--gris);grid-column:1}#met-films .voir{color:var(--or)}#met-films button{grid-row:1/span 3;grid-column:2}#met-plus{margin-top:16px;border:1px solid var(--or);border-radius:14px;padding:14px 16px;display:flex;gap:14px;align-items:center;justify-content:space-between;flex-wrap:wrap}#met-plus a{display:inline-block;padding:10px 16px;border-radius:10px;background:var(--or);color:var(--suror);text-decoration:none;font-weight:700}` }));
  const D = El('dialog', { id: 'metier' }); document.body.append(D);
  const bouton = El('button', { type: 'button', id: 'versmetier', textContent: 'Mon métier' }); $('versserie').before(bouton);
  async function ouvrir() {
    const r = await (await fetch('/api/packs')).json().catch(() => ({})), P = (r.packs || [])[0]; if (!P) return; const v = M[P.id] ||= {}, faits = v.faits ||= [];
    const films = El('div', { id: 'met-films' }), dessine = () => films.replaceChildren(...P.films.map(ligne));
    const valeurs = () => Object.fromEntries(P.champs.map(c => [c.id, v[c.id] || c.exemple])), ligne = f => El('div', { className: 'film' }, El('strong', { textContent: `${faits.includes(f.mot) ? '✓ ' : ''}Jour ${f.jour}. ${f.titre}` }), El('button', { type: 'button', className: 'or', textContent: 'Fabriquer', onclick: () => fabrique(f) }), El('p', {}, El('b', { textContent: P.series[f.serie].nom + '. ' }), remplir(f.texte, valeurs())), ...(f.a_verifier ? [El('p', { className: 'voir', textContent: 'À vérifier : ' + f.a_verifier })] : []));
    const fabrique = f => { const vide = P.champs.find(c => f.texte.includes(`{${c.id}}`) && !v[c.id]); if (vide) { const c = D.querySelector(`[data-c=${vide.id}]`); c.focus(); c.placeholder = 'À remplir : ' + vide.exemple; return }
      if (!faits.includes(f.mot)) faits.push(f.mot); garde(); D.close(); $('sujet').value = remplir(f.texte, valeurs()); $('objet').value = f.objet; MISE = f.mise ? { texte: $('sujet').value, ...habille(f.mise, valeurs()) } : null; if (v.nom && !$('marque').value) $('marque').value = v.nom.slice(0, 24); $('sujet').dispatchEvent(new Event('input')); $('demande').requestSubmit() };
    const cases = El('div', { className: 'cases' }, ...P.champs.map(c => { const i = El('input', { value: v[c.id] || '', placeholder: c.exemple, maxLength: 60, oninput: () => { v[c.id] = i.value.trim(); garde(); dessine() } }); i.dataset.c = c.id; return El('label', {}, c.nom, i) }));
    const base = (r.achat || '').replace(/\/$/, ''), plus = El('div', { id: 'met-plus', hidden: !P.essai || !base }, El('span', { textContent: `Les ${P.total || 30} vidéos, une par jour pendant un mois, et sans signature.` }), El('a', { textContent: 'Prendre le pack', target: '_blank', rel: 'noopener', href: base + '/' + P.id, onclick: e => window.Licence && Licence.versAchat && Licence.versAchat(e.currentTarget, '/' + P.id) }));
    dessine(); D.replaceChildren(El('h2', { textContent: P.essai ? `${P.nom} : trois vidéos offertes` : `${P.nom} : ${P.films.length} vidéos prêtes` }), El('p', { textContent: 'Remplissez les cases une fois. Cliquez sur « Fabriquer » : la vidéo se monte, mot pour mot.' }), ...(P.souci ? [El('p', { className: 'voir', textContent: P.souci })] : []), cases, films, plus, El('div', { className: 'actions' }, El('button', { type: 'button', textContent: 'Fermer', onclick: () => D.close() }))); D.open || D.showModal();
  }
  bouton.onclick = ouvrir; window.Metier = { ouvrir, mise: sujet => MISE && MISE.texte.trim() == sujet.trim() ? MISE : undefined };
})();
