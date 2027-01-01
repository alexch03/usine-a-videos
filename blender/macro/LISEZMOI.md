# MACRO : une photo, une caméra qui frôle le sujet

Une seule image au départ. À l'arrivée : un film où la caméra descend au menton, à la bouche, dans l'œil, fait le tour de l'oreille, sans coupe.
Notre montage l'enchaîne avec trois sujets inventés (une femme, un héros masqué, un chien) sur **le même mouvement de caméra**, et les échange en plein plan dans un glitch : on voit tout de suite que rien n'est vrai.

## La recette, en six étapes

1. **La photo.** Un portrait de face, net, fond uni sombre, lumière douce de côté. La nôtre est générée (Z-Image Turbo), donc personne de réel.
2. **La forme en 3D.** TripoSG (licence MIT) fabrique un maillage à partir de cette seule photo.
3. **Les points.** Un modèle qui voit repère menton, bouche, œil, oreille, sommet, nez. Des coordonnées écrites à la main marchent aussi.
4. **La caméra dans Blender** (`scene.py`). Elle passe de point en point sur une courbe lisse, repousse les collisions, et sort deux vidéos : l'aperçu texturé et la profondeur (`vue` et `fond`), plus la distance objectif-peau image par image.
5. **Les photos macro.** Toutes les 60 images (2,5 s), Qwen-Image-Edit reçoit l'aperçu Blender (le cadrage) et la photo (le sujet), puis Z-Image Turbo repasse à 0,3 pour le grain de peau.
6. **Le film.** Wan 2.2 Fun VACE 14B suit la profondeur, par morceaux de 121 images (photos macro au début, au milieu et à la fin) qui partagent leur image frontière : le raccord ne se voit pas. L'image modèle donnée à Wan est la photo macro du milieu, jamais le portrait. SeedVR2 agrandit à la fin.

## La phrase pour la photo macro

```
Image 1 is a rough 3D preview that gives the exact camera position, framing and shapes. Image 2 is the real subject: <qui>.
Make a real extreme macro photograph with exactly the framing, angle and placement of image 1, showing the same subject as image 2: <quoi, par ex. one light blue eye seen very close, wet reflection, skin pores>.
Fine natural surface detail, individual hairs, soft side light, dark green-black background, shallow depth of field, 35mm film look.
```

## Ce qu'on a appris

- La forme tirée d'une seule photo est bonne de face, fausse sur les côtés : rester à 35° au plus de chaque côté.
- Avec une photo macro seulement toutes les 5 s, Wan revient au visage entier au milieu du morceau et ne suit plus la caméra : il en faut une toutes les 2,5 s.
- « Peach fuzz » (duvet) dans la phrase donne une barbe blanche en gros plan : à éviter.
- La vidéo de Blender est un guide, pas le rendu : elle est laide, c'est normal.
- Sur les surfaces vues de biais, flouter la texture évite les traînées.
- Un seul trajet pour tous les sujets : on peut alors changer de sujet à n'importe quelle image.

## Ce qu'il faut

Blender et ComfyUI (gratuits), une carte graphique de 16 Go, et les modèles nommés ci-dessus à télécharger une fois.
`scene.py` se lance seul : `blender -b --factory-startup --python scene.py -- plan.json dossier vue` (puis `fond`).
