"""La langue d'une vidéo : « fr » (par défaut) ou « en ». Trois outils, rien de plus :
  normalise(x)    « en », « English », « en-US », « anglais » -> « en » ; tout le reste -> « fr »
  detecte(texte)  « fr », « en », ou None quand le texte ne permet pas de choisir (mots trop rares, ou à égalité)
  tr(texte, l)    la phrase française de la table usine/en.json, dite en anglais ; sans traduction connue, la phrase telle quelle
La table usine/en.json est la seule : la page (usine/langues.js) et le serveur la lisent, la clé est la phrase française."""
import json, re
from pathlib import Path

ICI = Path(__file__).resolve().parent
LANGUES = ("fr", "en")
_FR = set("le la les un une des du de et est que qui pas pour dans vous votre vos nous ce cette ces il elle ils elles je tu on mon ma mes son sa ses au aux avec sur par plus ne mais ou où comment pourquoi quand très aussi sans sont être avoir fait faire ça c l d j n s qu y en à".split())
_EN = set("the a an and is are was were be been to of in on for with you your we our it this that these those they he she i my me not no but or how why when what who which from by at as can will do does did have has had just so very also more if then than there here their its into over out about up down all any one".split())


def normalise(x):
    x = str(x or "").strip().lower()
    return "en" if x.startswith(("en", "ang")) else "fr"


def detecte(texte):
    mots = re.findall(r"[a-zà-ÿ']+", str(texte or "").lower().replace("’", "'"))
    fr = sum(m in _FR or m.split("'")[0] in ("l", "d", "j", "qu", "c", "n", "s") and "'" in m for m in mots) + 2 * sum(bool(re.search(r"[àâçéèêëîïôùûœ]", m)) for m in mots)
    en = sum(m in _EN for m in mots) + sum(m.endswith(("n't", "'s", "'ll", "'re", "'ve")) for m in mots)
    if len(mots) < 3 or max(fr, en) < 2 or fr == en: return None
    return "fr" if fr > en else "en"


_T = {}
def _n(s): return s.replace("\u2019", "'").strip()
def table():
    if not _T:
        try: X = {_n(k): v for k, v in json.loads((ICI / "en.json").read_text(encoding="utf-8")).items()}
        except (OSError, ValueError): X = {}
        _T["mots"] = X; _T["modeles"] = [(re.compile("^" + re.escape(k).replace(r"\{\}", r"(\d+)" if k == "{} sur {}" else "(.+?)") + "$", re.S), v) for k, v in X.items() if "{}" in k]
    return _T


def tr(texte, langue="en"):
    """Une phrase du serveur, dans la langue de la personne. Les « {} » de la table reprennent les morceaux variables (eux-mêmes traduits s'ils sont connus)."""
    if normalise(langue) != "en" or not isinstance(texte, str): return texte
    T = table(); t = _n(texte)
    if t in T["mots"]: return T["mots"][t]
    for rx, v in T["modeles"]:
        m = rx.match(t)
        if m:
            morceaux = iter([tr(g) for g in m.groups()])
            return re.sub(r"\{\}", lambda _: next(morceaux), v)
    return texte
