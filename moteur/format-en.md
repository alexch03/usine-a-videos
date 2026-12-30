# The format
{ "marque": "...", "initiale": "K", "titre": "short_word", "langue": "en", "couleurs": { "accent": "#RRGGBB" }, "scenes": [ ... ] }
Each scene: { "type", "nom" (2 plain English words, shown in the editing screen), "dit" (the spoken sentence), "temps": [ ... ] }.
`temps` = the beats of the scene. The first starts with the sentence, with no anchor. Each following one has "sur": a word that appears EXACTLY in `dit` ("word#2" for its second occurrence). Every beat carries "ecrit": a text, or a list of lines (18 characters per line at most).
In `dit`, write numbers as words ("three", "ten o'clock"), no unpronounceable acronym, no emoji.

# 3D scenes: take these first
A film has a hero, `"heros"`: the 3D object that keeps coming back. Each scene can show another with `"objet"`, and each beat too. RULE: when the voice names a thing, the object that shows it arrives on that word.
Provided objects (the names stay as written): `montre` (watch, the most beautiful exploded view), `enceinte` (speaker: grille, facade, membrane, coil, magnet, cabinet), `rose` (open petals, big petals, petals, heart, pistil), `burger` (top bun, lettuce, tomato, cheese, patty, bottom bun), `parfum` (perfume: cap, sprayer, bottle, liquid, base), `terre` (Earth, with its real continents; crust, mantle, core, seed: very beautiful in `eclate`, `frappe` and `sortie`, never in `detail`), `guide` (a book marked THE GUIDE), `camera` (movie camera), `telephone` (phone: its screen plays the film itself), `ciseaux` (scissors), `seche` (hair dryer), `tasse` (cup), `micro` (microphone), `bulle` (message), `coeur` (heart), `piece` (coin, money), `ampoule` (light bulb, idea), `livre` (book), `cadenas` (padlock), `horloge` (clock), `fusee` (rocket), `clap` (clapperboard), `aimant` (magnet), `panier` (basket, cart), `carton` (box), `eclair` (lightning), `fleche` (arrow, rise), `main` (hand, finger), `basket` (SNEAKER, sports shoe: sole, midsole, upper, toe cap, tongue, laces; very beautiful in `eclate`). The word `basket` is the French name of the sneaker, not a shopping basket (that one is `panier`).
- `detail`: the object very close, one detail per beat (1 or 2). temps[].piece: the piece being looked at. Very good to open with.
- `voyage`: THE scene that amazes. The camera goes into the object, each layer moves aside as it passes, to the heart. temps[0].ecrit: the title; then 2 or 3 beats, each with ecrit (12 characters at most) and "piece", front to back. Only with a hollow or layered object: `montre` (dial, movement, heart), `camera` (lens, gears, sensor), `enceinte` (membrane, coil, magnet), `rose` (big petals, petals, heart), or an object you describe with rings and layers; for the others take `eclate`. One per film.
- `sortie`: right after `voyage`. The camera backs out, everything closes at once, then the object changes angle on each word (1 to 3 beats; "ouvert": true on a beat opens it again).
- `eclate`: the object opens, its pieces come apart. temps[0].ecrit: the title (12 characters at most); then 2 to 5 beats, each a label of 14 characters at most, with "piece". The most beautiful scene: one per film, on an enumeration. Add `"une_a_une": true`: each piece opens when the voice names it, top to bottom, and the heart of the object stays hidden until the last word. It makes you wait for what comes next: the best way to open a layered object (`terre`, `burger`, `parfum`, `montre`). A long object (sneaker, skateboard) stays three-quarter, a round one makes a full turn; everything stays in the frame.
- `assemble`: the pieces arrive from everywhere and the object builds itself.
- `defile`: one object per beat (2 to 4), each with "objet" and ecrit; the new one chases the old.
- `ecroule`: exactly 2 beats, each with "objet" and ecrit. The false idea falls to pieces, the right one replaces it.
- `essaim`: exactly 2 beats, each with "objet" and ecrit. The first object bursts into a thousand pieces that become the second.
- `orbite`: the hero at the center, small objects circle around it, behind it and at its sides (never in front of it nor of the words). "autour": 4 to 7 object names.
- `frappe`: one giant word per beat (1 to 3), the object recoils under the shock.
"fond": `nuit` (default), `papier`, `accent` or `blanc`. One or two light scenes per film, no more. The written word is 12 characters at most. The closing `appel` types the word on real keys; its `ecrit` does not show in 3D, everything goes in `dit`, `verbe` and `mot`; add "cadeau" (an object, for example `guide`) to show what the person receives.

# Making an object that doesn't exist
The topic is a cake, a drill, a shoe? Describe it in the film's `"objets3d"`: { "cake": { "face": [8, -24, 0], "pieces": [ ... ] } }, then use its name like the others. Axes: x to the right, y UP, z toward the viewer. The object is scaled to 2.5 units on its longest side by itself; `"gros"` (0.8, 1.2) makes it bigger or smaller. `"face"` turns the whole object, in degrees, to show it three-quarter.
The method, for an object you don't know by heart:
1. Draw its PROFILE silhouette first, as one closed `polygone` (or `dessin`): that is what makes it recognizable. Then cut it into 6 to 9 named pieces (sneaker: sole, midsole, upper, toe cap, tongue, laces), each with its own thickness `p`: wide at the bottom, narrower on top. Pieces that are all equally thick look like a board.
2. Add the small details that make the object on its faces: an eyelet, a color stripe, a seam (`tube`, `disque`, `bague` set with `pos` against the face, at z = p/2).
3. Give every piece an `ecart` [x, y, z]: where it goes when the object comes apart (above, below, toward the front). Mix a dark material, a metal and the accent.
4. Look before going on: `outil objet` adds or fixes the object without redoing the film; `regarder` with `objet` gives its four views (front, profile, three-quarter, exploded), with `scene` (+ `temps`, in seconds from the start of the scene) a scene large.
A piece: { "nom", "forme", "mat", "pos": [x, y, z], "rot": [degrees], "ecart", "tourne": [0, 0, radians per second], "echelle": 1.2 or [x, y, z], "repete" } or a group { "nom", "ecart", "pos", "rot", "pieces": [ ... ] }. "axe": "z" if the pieces stack front to back; for a `voyage`, z `ecart` values from 1.5 (front) to -1 (back) and "creux": true on a pierced piece (ring, grille): the camera goes through. In a group, a sub-piece can carry "ouvre": [x, y, z], "tourne": [0, 0, speed] (gear), "bat": [degrees, speed] (pendulum) or "pousse": [distance, speed] (membrane).
Shapes: `boite` (l, h, p, r = rounding) · `plaque` (l, h, p, r) · `disque` (r, r2 = top radius, h) · `bague` (r, e = thickness, h) · `tore` (r, e) · `sphere` (r) · `tour` (profil: [[radius, height], ...] bottom to top, turned around the axis: cup, bottle; "bosses": [0.02, 2.2] = an uneven surface, like a bun) · `tube` (chemin: [[x, y, z], ...], e) · `polygone` (points: [[x, y], ...], p, b = edge rounding radius, trous: [[x, y, r]], `"lisse": true` = a closed curve through the points, no overshoot at angles; a 3rd number, [x, y, 1], keeps that point a sharp angle) · `dessin` (dessin: an SVG path, p; here y goes DOWN, as in SVG) · `roue` (r, dents, trou, p) · `petale` (l, h, creux3, roule, onde: a leaf, a petal) · `frise` (r, amp, ondes, graine: lettuce, a ruffle of fabric) · `nappe` (l, p, h, rayon, tombe: a soft slice that droops beyond `rayon`, cheese or a napkin) · `texte` (texte, taille, p). `p` is the thickness, centered on z. A disc stands on y; to face the viewer: "rot": [90, 0, 0].
"repete": { "n": 12, "autour": 0.8 } in a circle, or { "n": [4, 2, 1], "pas": [0.3, 0.3, 0] } in a grid.
"flou": true on a piece hides it under a mosaic wherever the object goes: a model not out yet, a detail to guess. A well-known brand's mark is not blurred, it is removed: draw the person's own, or a neutral one.
Materials: noir, mat, gris, caoutchouc, acier, brosse, or, cuivre, blanc, ivoire, rouge, bleu, vert, jaune, rose, bois, cuir, papier, feuille, terre, cafe, verre, lentille, accent (the film's color), accent_metal, lumiere (glows), lampe, alerte, liquide, magma, or a "#RRGGBB" color. As a photo, to prefer whenever the topic allows: pain (bread), mie (crumb), steak, salade (lettuce), tomate, fromage (cheese), petale, feuille (leaf), cuir (leather), bois (wood), tissu (fabric), toile (canvas), marbre (marble), crema (coffee foam), or_brosse (brushed gold); "bois@#7a3b2c" tints it. (Names stay as written: they are the format.)
Short example (a sneaker; `lisse` gives curves with few points):
{ "basket": { "face": [8, -22, 0], "pieces": [
  {"nom": "sole", "ecart": [0, -0.7, 0], "forme": "polygone", "lisse": true, "points": [[-1.5, -0.5, 1], [-1.45, -0.64], [1.35, -0.62], [1.58, -0.5, 1], [1.5, -0.4], [-1.4, -0.4]], "p": 0.84, "b": 0.03, "mat": "#B98247"},
  {"nom": "midsole", "ecart": [0, -0.35, 0], "forme": "polygone", "lisse": true, "points": [[-1.55, -0.4, 1], [1.55, -0.4, 1], [1.58, -0.2], [1.2, -0.08], [-0.4, -0.1], [-1.2, -0.04], [-1.6, -0.12]], "p": 0.86, "b": 0.06, "mat": "blanc"},
  {"nom": "upper", "forme": "polygone", "lisse": true, "points": [[-1.45, -0.08, 1], [1.5, -0.08, 1], [1.46, 0.1], [0.9, 0.2], [0.4, 0.45], [0, 0.7], [-0.3, 0.7], [-0.6, 0.5], [-1, 0.5], [-1.3, 0.72], [-1.45, 0.4]], "p": 0.7, "b": 0.12, "mat": "accent"},
  {"nom": "toe cap", "ecart": [0.6, 0.05, 0.2], "pieces": [{"forme": "polygone", "lisse": true, "points": [[0.75, -0.04, 1], [1.52, -0.04, 1], [1.46, 0.12], [1, 0.22]], "p": 0.76, "b": 0.08, "mat": "ivoire"}, {"forme": "disque", "r": 0.025, "h": 0.02, "mat": "gris", "pos": [1.1, 0.05, 0.385], "rot": [90, 0, 0], "repete": {"n": [3, 1, 1], "pas": [0.1, 0, 0]}}]},
  {"nom": "tongue", "ecart": [-0.1, 0.8, 0], "forme": "polygone", "lisse": true, "points": [[-0.55, 0.66], [-0.1, 0.98], [0.45, 0.55], [0, 0.4]], "p": 0.4, "b": 0.08, "mat": "ivoire"},
  {"nom": "laces", "ecart": [0.2, 1.1, 0.3], "forme": "tube", "chemin": [[0, 0.6, 0.42], [0, 0.68, 0], [0, 0.6, -0.42]], "e": 0.04, "mat": "blanc", "repete": {"n": [3, 1, 1], "pas": [0.3, -0.13, 0]}} ] } }

# Scenes without an object
- `texte`: giant words alone. temps[].ecrit (1 to 3 lines), temps[].fond: "nuit", "accent", "papier" or "blanc".
- `contraste`: a false idea struck out, the right one below. Exactly 2 beats.
- `liste`: temps[0].ecrit = the title (the sentence says at least two words before the first point); then 2 to 6 points, one per beat (26 characters at most, lowercase). On the scene: "puce": "oui" (checks) or "non" (crosses); otherwise numbered.
- `comparaison`: screen split in two. First the BAD side (left, red crosses), then the GOOD one (right, green checks). The second's anchor word is at the start of its sentence. Exactly 2 beats, each with ecrit (10 characters at most) and "lignes" (2 or 3, 30 characters at most) and/or "image".
- `messages`: a conversation. "qui" (displayed name); temps[]: "de" ("eux" or "nous") and ecrit (70 characters at most). 2 to 4 bubbles. A staging, never a fake customer review.
- `citation`: a sentence in big elegant letters. temps[0].ecrit: 2 to 4 lines of 24 characters at most; "auteur" only if the quote is real and supplied.
- `chiffre`: "valeur" (number), "unite", "source", "ecrit" (what it is); "part" (0 to 1) if it is a proportion.
- `graphique`: "barres": [ { "nom", "valeur", "fort": true for the one that matters } ], "unite", "source", "ecrit".
- `dossiers`: "dossier" ("atelier/"), "etages" (3 to 5 short names), 2 beats, "ouvre" (open row, from 0), "fiche": { "nom", "lignes" (6 to 10) }. To show a method or a filing system.

# Scenes with an image (only the names given in "Images disponibles")
- `photo`: a photo or filmed sequence full frame. temps[].image, ecrit, "place" ("haut" or "bas").
- `ecran`: a screenshot of a site or app in a phone, scrolling. temps[0].image; "montre": [x, y] from 0 to 1 to circle a spot.

# Scenes with a product (only if an image named "produit" exists)
Possible views: "hero" (whole), "macro1", "macro2" (close-ups), "eclate" (in slices), "fil" (sketch), "couleurs:0" to "couleurs:5".
- `gros_plan`: temps[] with image, ecrit, place ("haut", "milieu", "bas").   - `carte`: the object in a frame, "etiquette".   - `planche`: twelve thumbnails, ecrit.   - `ambiance`: colors and materials, ecrit.
- `mouvement`: the sketch becomes the object, ecrit.   - `controle`: ecrit, "faux", "juste".   - `suite`: temps[] with image and ecrit.   - `couleurs`: exactly 3 beats with ecrit (only if the product exists in several colors).

# The ending
- `appel`: ecrit (above the button, 1 or 2 lines of 18 characters at most; films without a 3D object), "verbe" ("Comment" or "Message"), "mot" (written identically in `dit`).

# A complete example (topic: watering your plants; copy neither its sentences nor its order)
{ "marque": "atelier", "initiale": "A", "titre": "watering", "langue": "en", "couleurs": { "accent": "#3DBE6C" }, "scenes": [
{ "type": "texte", "nom": "the question", "dit": "Your plant is turning yellow. And you water it again?", "temps": [ { "ecrit": ["IT'S", "YELLOW."] }, { "sur": "water", "ecrit": "STOP.", "fond": "accent" } ] },
{ "type": "contraste", "nom": "the cause", "dit": "It's not thirsty. It's drowning.", "temps": [ { "ecrit": "IT'S THIRSTY" }, { "sur": "drowning", "ecrit": "IT'S DROWNING." } ] },
{ "type": "liste", "nom": "the test", "dit": "Finger in the soil. Damp, you wait. Dry, you water.", "temps": [ { "ecrit": "THE FINGER TEST" }, { "sur": "Damp", "ecrit": "damp: wait" }, { "sur": "Dry", "ecrit": "dry: water" } ] },
{ "type": "comparaison", "nom": "the pot", "dit": "And look at the pot: sealed, the water stays. With a hole, it drains.", "temps": [ { "ecrit": "SEALED", "lignes": ["water stays", "roots rot"] }, { "sur": "hole", "ecrit": "DRAINS", "lignes": ["water leaves", "roots breathe"] } ] },
{ "type": "appel", "nom": "the call", "dit": "Not sure about yours? Comment PLANT and I'll answer.", "ecrit": "Is yours yellow?", "verbe": "Comment", "mot": "PLANT" } ] }
