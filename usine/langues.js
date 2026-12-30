"use strict";
// La page en français ou en anglais. UNE table pour tout : usine/en.json (clé = la phrase française, valeur = l'anglais ; « {} » = un morceau variable).
// En français, ce fichier ne change rien (seulement le petit bouton FR / EN). En anglais, il traduit ce qui est affiché, une fois au départ puis à chaque changement,
// et dit au serveur la langue de la page. Les noms (scènes, tâches, types) restent français dans le code : seule leur apparence change.
(() => {
  const nav = (navigator.language || 'fr').toLowerCase().startsWith('en') ? 'en' : 'fr', q = new URLSearchParams(location.search), ask = q.get('lang') || q.get('langue');
  if (ask === 'fr' || ask === 'en') localStorage.usineLangue = ask;
  const L = window.UI_LANGUE = localStorage.usineLangue || nav; window.UI_EN = L == 'en';
  const bouton = Object.assign(document.createElement('button'), { type: 'button', id: 'langue', title: L == 'en' ? 'Langue / Language' : 'Language / Langue', innerHTML: L == 'en' ? '<b>EN</b> / FR' : '<b>FR</b> / EN' });
  document.head.append(Object.assign(document.createElement('style'), { textContent: '#langue{all:unset;cursor:pointer;font:600 12px/1 Inter,system-ui,sans-serif;padding:6px 8px;border-radius:8px;opacity:.75;color:inherit;white-space:nowrap}#langue:hover,#langue:focus-visible{opacity:1;outline:1px solid currentColor}#langue b{opacity:1}' }));
  bouton.onclick = () => { localStorage.usineLangue = L == 'en' ? 'fr' : 'en'; location.reload() };
  addEventListener('DOMContentLoaded', () => { const h = document.querySelector('header'), p = document.getElementById('partager'); h && (p ? p.before(bouton) : h.append(bouton)) });
  if (L != 'en') return;

  // ── l'anglais
  let X = {}; try { const r = new XMLHttpRequest(); r.open('GET', '/usine/en.json', false); r.send(); X = JSON.parse(r.responseText) } catch { }
  const n = s => s.replace(/\u2019/g, "'"), exact = new Map(), modeles = [];
  for (const [k, v] of Object.entries(X)) { const c = n(k).trim(); if (c.includes('{}')) modeles.push([new RegExp('^' + c.replace(/[.*+?^$()|[\]\\]/g, '\\$&').replace(/\{\}/g, c == '{} sur {}' ? '(\\d+)' : '(.+?)') + '$', 's'), v]); else exact.set(c, v) }
  const cache = new Map();
  const tr = s => {
    if (typeof s != 'string' || !/[A-Za-zÀ-ÿ]/.test(s)) return s; const m = /^(\s*)([\s\S]*?)(\s*)$/.exec(s), c = n(m[2]); if (!c) return s;
    if (cache.has(c)) return m[1] + cache.get(c) + m[3];
    let r = exact.get(c); if (r === undefined) for (const [rx, v] of modeles) { const g = rx.exec(c); if (g) { let i = 1; r = v.replace(/\{\}/g, () => tr(g[i++])); break } }
    if (r === undefined) r = m[2]; if (cache.size > 4000) cache.clear(); cache.set(c, r); return m[1] + r + m[3];
  };
  window.traduit = tr;
  const ATTR = ['placeholder', 'aria-label', 'title', 'alt'], SAUF = 'script,style,textarea,code,#lignes,#source,[contenteditable],[data-sans-langue]';
  const garde = e => !!(e.closest && e.closest(SAUF)), saute = e => !!(e.closest && e.closest('script,style,#lignes,#source,[data-sans-langue]'));
  const texte = nd => { const p = nd.parentElement; if (!p || garde(p)) return; const v = tr(nd.nodeValue); if (v !== nd.nodeValue) nd.nodeValue = v };
  const attrs = e => { for (const a of ATTR) if (e.hasAttribute && e.hasAttribute(a)) { const v = tr(e.getAttribute(a)); if (v !== e.getAttribute(a)) e.setAttribute(a, v) } if (e.id == 'nomfilm' && e.value == 'nouvelle vidéo') e.value = tr(e.value) };
  const arbre = r => {
    if (r.nodeType == 3) return texte(r); if (r.nodeType != 1 || saute(r)) return; attrs(r);
    const w = document.createTreeWalker(r, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, { acceptNode: x => x.nodeType == 1 && saute(x) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
    for (let x = w.nextNode(); x; x = w.nextNode()) x.nodeType == 3 ? texte(x) : attrs(x);
  };
  document.documentElement.lang = 'en'; document.title = tr(document.title);
  const go = () => { arbre(document.body); new MutationObserver(M => { for (const m of M) { if (m.type == 'childList') m.addedNodes.forEach(arbre); else if (m.type == 'characterData') texte(m.target); else attrs(m.target) } }).observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTR }) };
  if (document.body) go(); else addEventListener('DOMContentLoaded', go);
  // le serveur apprend la langue de la page : à lui de choisir la langue de la voix si le sujet ne le dit pas
  const f0 = window.fetch; window.fetch = (u, o) => { try { if (typeof u == 'string' && u.startsWith('/api/')) { if (u == '/api/etat') u += '?langue=en'; if (o && typeof o.body == 'string' && o.body[0] == '{') { const d = JSON.parse(o.body); if (!d.langue_page) { d.langue_page = 'en'; o = { ...o, body: JSON.stringify(d) } } } } } catch { } return f0(u, o) };
})();
