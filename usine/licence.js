"use strict";
// « Premium » : la fenêtre où l'on voit ce que la clé ajoute et où l'on colle sa clé, la ligne sous la vidéo exportée, et le choix de sa propre signature.
// Rien ici ne bloque le travail : on peut toujours fermer et continuer gratuitement. Le reste de l'usine ne sait rien de ça.
(() => {
  const $ = i => document.getElementById(i), api = async (u, d) => (await fetch(u, d ? { method: 'POST', body: JSON.stringify(d) } : {})).json();
  document.head.append(Object.assign(document.createElement('style'), { textContent: `#licence a#lic-achat{color:#14110a}#licence p{margin:12px 0 0;line-height:1.5;color:var(--clair)}#licence p.gris{color:var(--gris);font-size:14px}#licence ul{margin:14px 0 0;padding-left:20px;line-height:1.7;color:var(--clair)}#licence textarea,#licence input[type=text]{width:100%;box-sizing:border-box;margin-top:12px;background:#0006;color:var(--clair);border:1px solid var(--bord);border-radius:10px;padding:10px;font:13px/1.35 'Geist Mono',monospace;word-break:break-all}#licence textarea{min-height:84px}#licence .actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px;align-items:center}#licence a.achat{display:inline-block;padding:10px 16px;border-radius:10px;border:1px solid var(--bord);color:var(--clair);text-decoration:none}#licence a.achat.or{border-color:transparent}#licence #lic-erreur{color:#ff8b8b;min-height:1.2em}#licence #lic-bon{color:#7de0a8}#licence .lien{background:none;border:0;color:var(--gris);text-decoration:underline;cursor:pointer;padding:0}#debloquer{background:none;border:1px solid var(--bord);color:var(--gris);border-radius:8px;padding:0 12px}#debloquer.ok{color:#7de0a8}#lic-apres{margin:10px 0 0;color:var(--gris);font-size:14px}#lic-apres button{margin-left:8px}` }));
  const D = Object.assign(document.createElement('dialog'), { id: 'licence', innerHTML: `<h2 id="lic-titre">Premium</h2><p id="lic-corps"></p><ul id="lic-liste"><li>Plus de signature sur vos vidéos, ou la vôtre à la place</li><li>Toute une série : plusieurs vidéos d’affilée</li><li>Le guide « De la vidéo au client », reçu avec la clé</li><li>Les 30 vidéos de restaurant déjà écrites</li></ul><div id="lic-sig" hidden><p>Votre signature, à la fin de chaque vidéo :</p><input id="lic-texte" type="text" maxlength="60" placeholder="Votre nom ou votre marque" aria-label="Votre signature"><div class="actions"><button type="button" id="lic-texte-ok">Poser ce texte</button><label class="fichier"><span>Ou une image PNG</span><input id="lic-image" type="file" accept="image/png"></label><button type="button" class="lien" id="lic-sans">Aucune signature</button></div></div><div id="lic-cle-bloc" hidden><textarea id="lic-cle" spellcheck="false" placeholder="Collez ici votre clé, elle commence par KIB1" aria-label="Votre clé"></textarea><div class="actions"><button class="or" type="button" id="lic-ok">Activer ma clé</button></div></div><p id="lic-erreur" role="status"></p><p id="lic-bon" role="status"></p><div class="actions"><a class="achat or" id="lic-achat" target="_blank" rel="noopener">Passer en Premium</a><a class="achat" id="lic-pack" target="_blank" rel="noopener">Pack 10 vidéos</a><button type="button" class="lien" id="lic-deja">J’ai déjà une clé</button><button type="button" id="lic-ferme">Rester en Lite, gratuit</button></div><p class="gris">Premium se paie au mois, ou une seule fois. Lite reste gratuite pour toujours : toute l’usine, autant de vidéos que vous voulez, avec « Fait avec Kibernai » à la fin. Vos vidéos restent à vous, clé ou pas.</p>` });
  document.body.append(D); let E = {}, voixPlus = [];
  const bouton = document.createElement('button'); bouton.id = 'debloquer'; bouton.type = 'button'; ($('partager') || $('exporter')).before(bouton);
  const ligne = Object.assign(document.createElement('p'), { id: 'lic-apres', hidden: true }); $('sortie').querySelector('.actions').before(ligne);
  // Débloquer sans copier-coller : la page d'achat reçoit une référence au hasard ; l'usine la présente toutes les 3 s pendant 15 min et active la clé seule
  let sonde = 0;
  const attend = () => { clearInterval(sonde); const t0 = Number(localStorage.usineRefT || 0); if (!localStorage.usineRef || Date.now() - t0 > 15 * 60e3) return localStorage.removeItem('usineRef');
    sonde = setInterval(async () => { if (Date.now() - Number(localStorage.usineRefT || 0) > 15 * 60e3) { clearInterval(sonde); return localStorage.removeItem('usineRef') }
      const r = await api('/api/attendre', { ref: localStorage.usineRef }).catch(() => ({})); if (r.etat == 'pret' || r.etat == 'lue') { clearInterval(sonde); localStorage.removeItem('usineRef'); if (r.etat == 'pret') { await ouvrir(); $('lic-bon').textContent = 'C’est débloqué. ' + (r.plan == 'pack' ? 'Dix vidéos sans signature de plus.' : String(r.plan).startsWith('metier_') ? 'Votre pack est là : bouton « Mon métier ».' : 'Exportez comme vous voulez.') } } }, 3000) };
  const versAchat = (a, page = '') => { const o = crypto.getRandomValues(new Uint8Array(24)); localStorage.usineRef = btoa(String.fromCharCode(...o)).replace(/\+/g, '-').replace(/\//g, '_'); localStorage.usineRefT = Date.now(); a.href = (window.UI_EN && E.achat_en || E.achat || '').replace(/\/$/, '') + (page || '/') + '?app=' + localStorage.usineRef + '#prix'; attend() };
  $('lic-achat').addEventListener('click', e => versAchat(e.currentTarget)); $('lic-pack').addEventListener('click', e => versAchat(e.currentTarget)); attend();
  const pluriel = (n, m) => `${n} ${m}${n > 1 ? 's' : ''}`;
  function marqueVoix() {                                              // les voix « + » portent un + ; le choix revient à une voix gratuite si la clé manque
    const s = $('voix'); if (!s) return; for (const o of s.options) { const p = voixPlus.includes(o.value); o.textContent = o.textContent.replace(/ \+$/, '') + (p ? ' +' : ''); }
    if (!E.plus && voixPlus.includes(s.value)) s.value = [...s.options].find(o => !voixPlus.includes(o.value))?.value || s.value;
  }
  function majLigne() {                                                // la ligne sous la vidéo : une phrase, jamais une fenêtre
    const d = E.derniere; ligne.hidden = true; if (!d || E.plus || !$('sortie').open) return;
    const bout = t => `<button type="button" class="lien" id="lic-ligne-bouton">${t}</button>`;
    if (d.signee) ligne.innerHTML = `Cette vidéo porte « ${E.signature} ».${E.ouverte === false ? '' : bout('Enlever la signature')}`;
    else if (E.pack_restantes > 0 && E.pack_restantes <= 2) ligne.innerHTML = `Pack : plus que ${pluriel(E.pack_restantes, 'vidéo')} sans signature.${bout('Passer en Premium')}`;
    else if (E.pack) ligne.innerHTML = `Pack : ${pluriel(E.pack_restantes, 'vidéo')} sans signature restante${E.pack_restantes > 1 ? 's' : ''}.`; else return;
    ligne.hidden = false; $('lic-ligne-bouton')?.addEventListener('click', () => ouvrir({ e: 'plus', raison: d.signee ? 'export' : 'pack' }));
  }
  async function rafraichit() {
    E = await api('/api/licence').catch(() => ({})); voixPlus = E.voix_plus || []; bouton.className = E.plus ? 'ok' : ''; bouton.hidden = !E.plus && E.ouverte === false;
    bouton.textContent = E.plus ? 'Premium ✓' : E.pack_restantes > 0 ? `Pack : ${E.pack_restantes} sans signature` : 'Premium';
    const base = (window.UI_EN && E.achat_en || E.achat || '#').replace(/\/$/, ''); if (!localStorage.usineRef) { $('lic-achat').href = base + '/#prix'; $('lic-pack').href = base + '/#prix' } $('lic-achat').hidden = $('lic-pack').hidden = $('lic-deja').hidden = !!E.plus;
    $('lic-sig').hidden = !E.plus; $('lic-liste').hidden = !!E.plus; if (E.plus) $('lic-cle-bloc').hidden = true; marqueVoix(); majLigne(); return E;
  }
  const RAISONS = { export: 'Pour enlever « Fait avec Kibernai » de vos vidéos :', serie: 'Les séries, c’est-à-dire plusieurs vidéos d’affilée, sont dans Premium.', voix: 'Cette voix est dans Premium.', pack: 'Votre pack arrive à sa fin. Avec Premium, plus rien ne se compte.' };
  async function ouvrir(raison) {
    const e = await rafraichit(), r = raison && raison.raison; if ($('sortie').open) $('sortie').close(); $('lic-erreur').textContent = $('lic-bon').textContent = '';
    $('lic-corps').textContent = e.plus ? 'Premium est ouvert sur cet ordinateur : aucune signature, pas de limite, séries et packs métier ouverts.' : (RAISONS[r] || 'Ce que vous gagnez :') + (e.pack ? ` Votre pack : ${pluriel(e.pack_restantes, 'vidéo')} sans signature restante${e.pack_restantes > 1 ? 's' : ''}.` : '');
    $('lic-titre').textContent = 'Premium'; $('lic-cle-bloc').hidden = true; if (!D.open) D.showModal();
  }
  $('lic-deja').onclick = () => { $('lic-cle-bloc').hidden = false; $('lic-cle').focus() };
  $('lic-ok').onclick = async () => {
    $('lic-erreur').textContent = $('lic-bon').textContent = ''; const r = await api('/api/licence', { cle: $('lic-cle').value }).catch(() => ({ erreur: 'L’usine ne répond pas.' }));
    if (r.erreur) return $('lic-erreur').textContent = r.erreur; $('lic-cle').value = ''; await ouvrir(); $('lic-bon').textContent = r.plan == 'pack' ? 'C’est ajouté : dix vidéos sans signature de plus.' : 'C’est débloqué. Exportez comme vous voulez.';
  };
  const signature = async d => { $('lic-erreur').textContent = $('lic-bon').textContent = ''; const r = await api('/api/signature', d).catch(() => ({ erreur: 'L’usine ne répond pas.' })); if (r.erreur) return $('lic-erreur').textContent = r.erreur; await rafraichit(); $('lic-bon').textContent = d.texte || d.image ? 'Votre signature sera sur vos prochaines vidéos.' : 'Vos prochaines vidéos n’auront aucune signature.' };
  $('lic-texte-ok').onclick = () => signature({ texte: $('lic-texte').value }); $('lic-sans').onclick = () => signature({});
  $('lic-image').onchange = e => { const f = e.target.files[0]; if (!f) return; const l = new FileReader(); l.onload = () => signature({ image: l.result }); l.readAsDataURL(f) };
  $('lic-ferme').onclick = () => D.close(); bouton.onclick = () => ouvrir();
  // les séries et les voix + : une seule phrase, au moment où on les ouvre
  const ouvreDialogue = HTMLDialogElement.prototype.showModal;
  HTMLDialogElement.prototype.showModal = function () { if (this.id == 'serie' && E.plus === false) return void ouvrir({ raison: 'serie' }); return ouvreDialogue.call(this) };
  $('voix')?.addEventListener('change', e => { if (!E.plus && voixPlus.includes(e.target.value)) { marqueVoix(); ouvrir({ raison: 'voix' }) } });
  rafraichit(); window.Licence = { ouvrir, rafraichit, versAchat };
  if ($('voix')) new MutationObserver(marqueVoix).observe($('voix'), { childList: true });          // la liste des voix peut arriver après la clé : les « + » se posent quand même
  new MutationObserver(() => rafraichit()).observe($('tsortie'), { childList: true, characterData: true, subtree: true });   // après un export : la ligne sous la vidéo
})();
