# -*- coding: utf-8 -*-
"""Sort un objet 3D du moteur de l'usine (montre, burger, fusee…) pour Blender :  python -X utf8 blender/sortir_objet.py <objet> [film]
Écrit blender/objets/<objet>.json : pour chaque pièce, ses maillages (points, normales, triangles) et la matière du moteur. L'objet reste celui de l'usine : rien n'est redessiné."""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R)); import atelier
from playwright.sync_api import sync_playwright
objet, film = sys.argv[1], (sys.argv[2:] or ["montre-elle"])[0]
JS = """nom => { const b64 = a => { const u = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s) };
 const o = objet3(nom); regle3(o, { s: 1, t: 0 }); o.g.position.set(0, 0, 0); o.g.rotation.set(0, 0, 0); o.g.quaternion.identity(); o.g.updateMatrixWorld(true); const cles = new Map([...MATS].map(([k, m]) => [m, k])), L = [];
 o.P.forEach((p, i) => { const M = []; p.traverse(x => { if (!x.isMesh) return; const g = x.geometry.clone(); g.applyMatrix4(x.matrixWorld); if (!g.attributes.normal) g.computeVertexNormals(); const n = g.attributes.position.count, ix = g.index ? Uint32Array.from(g.index.array) : Uint32Array.from({ length: n }, (_, k) => k), m = [].concat(x.material)[0]; const flip = x.matrixWorld.determinant() < 0;
   M.push({ mat: cles.get(m) || m.type, couleur: m.color ? '#' + m.color.getHexString() : '#888888', metal: m.metalness ?? 0, rugosite: m.roughness ?? .5, vernis: m.clearcoat ?? 0, emission: m.emissive ? '#' + m.emissive.getHexString() : '#000000', forceE: m.emissiveIntensity ?? 0, transp: m.transmission ?? 0, opac: m.opacity ?? 1, flip, p: b64(Float32Array.from(g.attributes.position.array)), n: b64(Float32Array.from(g.attributes.normal.array)), i: b64(ix) }) });
   const u = p.userData; L.push({ nom: u.nom || 'piece ' + i, ecart: (u.e ? u.e.toArray() : [0, 0, 0]).map(v => v * o.z), mailles: M }) }); return L }"""
with sync_playwright() as p:
    atelier.ecrire_donnees(film); n, g, _ = atelier.page(p, film, "vertical"); L = g.evaluate(JS, objet); n.close()
D = R / "blender/objets"; D.mkdir(exist_ok=True); f = D / f"{objet}.json"; f.write_text(json.dumps(L), encoding="utf-8")
print(f"✓ {f.relative_to(R)} : {f.stat().st_size / 1e6:.1f} Mo, {len(L)} pièces,", ", ".join(f"{x['nom']} ({len(x['mailles'])})" for x in L)); print("matières :", sorted({(m['mat'], m['couleur']) for x in L for m in x['mailles']}))
