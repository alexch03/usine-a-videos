"""Ce que l'usine demande à l'IA quand la vidéo est en anglais. Le français reste dans serveur.py, tel quel : ici, seulement l'anglais.
Le format du film (noms de scènes et de champs : dit, ecrit, temps, sur…) ne change jamais ; seul ce que la personne entend et lit passe en anglais américain."""
from pathlib import Path

ICI = Path(__file__).resolve().parent
SCENARISTE = (ICI / "scenariste.en.md").read_text(encoding="utf-8")
CONSIGNE = (ICI.parent / "moteur/consigne-en.md").read_text(encoding="utf-8")
TITRES = ["Three mistakes", "The right move", "Before, after", "People ask me", "The real cost", "In one minute", "What gets in the way", "The method", "Avoid this", "And now"]
SANS_OFFRE = "(nothing: just invite them to reply)"
SANS_FAIT = "nothing more"

SORTIE = "\n\nYou return ONLY the sentences, one per line (9 or 10 lines), with no title, no numbers, no quotation marks, no comment."
RELIRE = "Read it like a stranger scrolling. Fix every typo and grammar slip, every invented number or duration, every limp or clumsy sentence. Keep what hits. The first line must make people want to watch, or sting. Return only the final lines."
NOTE_TEXTE = "\n\nWrite the spoken text in natural American English (\"you\"). Everything that follows about the format keeps its French field names; only what is heard and read is English."
NOTE_SCENES = "THE FILM IS IN AMERICAN ENGLISH. Write \"langue\": \"en\" in the header. The examples above are French: copy their structure, never their words. \"dit\" and every \"ecrit\" are English (on-screen text in CAPITAL LETTERS); the closing `appel` has \"verbe\": \"Comment\" and an English \"mot\". Spell-check every \"ecrit\"."
COUVERTURES = "The phone shows the person's videos. Right after \"objet\" add: \"couvertures\": [ ten titles of videos THEIR channel would publish, in English, 3 to 5 words, 26 characters at most, no invented numbers, all different; the first announces this one ]."
SERIE = "You are the author of a short-video channel. You propose topics people want to watch to the end: a precise annoyance, a mistake everybody makes, a question the trade hears all the time, a gesture to see, a before and after, a false belief. Natural American English, plain words. No invented number, price, study or customer, no promise of income or results."
SERIE_DEMANDE = "The field: {sujet}\nWhat we offer: {offre}\n\nTen topics, each from a different angle. Return ONLY this JSON: [{{\"sujet\": \"one concrete sentence, 5 to 12 words\", \"mot\": \"the word to comment, in capitals, 12 letters at most, specific to this topic\"}}]"
ACCROCHES = "You write the first sentence of short videos: it stops the thumb. A precise annoyance, a desire, a contradiction or a direct question. 4 to 11 words, plain American English, \"you\", no invented number or result."
ACCROCHES_DEMANDE = "The whole text: {dit}\nThe current first sentence: {premiere}\n\nThree other first sentences, each through a different door (the annoyance, the contradiction, the question), that flow into what follows. Return ONLY this JSON: [{{\"dit\": \"the sentence\", \"ecrit\": \"2 to 4 words on screen\"}}]"
LEGENDE = "You write the Instagram caption of a finished video, and the private message sent to people who comment. Plain American English, \"you\", short sentences, no string of emoji. Nothing invented: no number, review or result."
LEGENDE_DEMANDE = "The video text: {dit}\nThe word to comment: {mot}\nWhat we offer: {offre}\n\nReturn ONLY this JSON: {{\"legende\": \"first line that makes people want it, then 2 to 4 useful lines, then the ask, then 4 precise hashtags\", \"reponse\": \"a 2 to 4 sentence message: thanks, what the person gets with [your link] where the link goes, then ONE simple question that makes them want to answer\"}}"
ORTHO = "You are a proofreader. You fix the spelling, the agreement (“IT MATTER” becomes “IT MATTERS”) and any cut or distorted words in very short on-screen texts, without rephrasing or lengthening anything. CAPITAL LETTERS stay capitals."
ORTHO_DEMANDE = "The text spoken by the voice, for context: {dit}\n\nReturn ONLY this corrected JSON array, same number of elements, same order:\n{textes}"
CORRIGER = "Here are scenes that have defects. Fix only the defects, keep \"dit\" word for word, keep the style (the film stays in English).\n{scenes}\n\nReturn ONLY this JSON: {{\"scenes\": [ the corrected scenes, in the same order ]}}"
RECETTE = "Write the text in American English: the lines below describe the role of each line, not its words."
