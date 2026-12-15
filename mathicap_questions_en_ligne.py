"""Case de réponse placée sous chaque question (décision du 15/12/2026).

Découpe l'énoncé d'un problème (niveaux 6 à 9) pour afficher chaque question
numérotée suivie de ses propres cases, au lieu d'une liste de questions puis
d'un bloc de cases regroupées en bas.

Aucune donnée n'est modifiée : l'énoncé, les champs, leurs clés et la notation
restent ceux de la banque. Si l'énoncé ne suit pas exactement la structure
attendue, la fonction renvoie None et l'application garde l'affichage habituel.
"""

import re

TITRE_QUESTIONS = "**Questions**"
_QUESTION = re.compile(r"^(\d+)\.\s+(.+)$", re.S)
_CONSIGNE_DEBUT = "*Écris tes calculs"


def _bloc_numerote(bloc):
    lignes = [l.strip() for l in bloc.strip().split("\n")]
    return bool(lignes) and all(_QUESTION.match(l) for l in lignes)


def plan_questions_en_ligne(enonce, champs):
    """Renvoie {"introduction", "consigne", "etapes"} ou None.

    etapes : liste ordonnée de
      ("texte", bloc_markdown)                 — paragraphe intercalé
                                                 (ex. « Nouveau défi : … ») ;
      ("question", numero, texte, [indices])   — question et indices des
                                                 champs qui lui répondent,
                                                 dans l'ordre de la banque.
    """
    if not isinstance(enonce, str) or not isinstance(champs, list) or not champs:
        return None
    # N1-N5 : calculs en ligne, réponse déjà en face de chaque calcul.
    if all(isinstance(c, dict) and str(c.get("id", "")).startswith("calcul_") for c in champs):
        return None
    # Deux formes reconnues :
    # - N7-N9 : titre « **Questions** », une question par paragraphe ;
    # - N6 : pas de titre, questions numérotées sur des lignes consécutives
    #   (bloc dont chaque ligne commence par « 1. », « 2. »…).
    sans_titre = TITRE_QUESTIONS not in enonce
    if sans_titre:
        blocs = enonce.split("\n\n")
        premier = next((i for i, b in enumerate(blocs) if _bloc_numerote(b)), None)
        if premier is None or premier == 0:
            return None
        introduction = "\n\n".join(blocs[:premier])
        suite = "\n\n".join(blocs[premier:])
    elif enonce.count(TITRE_QUESTIONS) != 1:
        return None
    else:
        introduction, suite = enonce.split(TITRE_QUESTIONS, 1)

    indices_par_question = {}
    for index, champ in enumerate(champs):
        numero = champ.get("question") if isinstance(champ, dict) else None
        if type(numero) is not int:
            return None
        indices_par_question.setdefault(numero, []).append(index)

    consigne = None
    etapes = []
    numeros_vus = []
    for bloc in (b.strip() for b in suite.split("\n\n")):
        if not bloc:
            continue
        lignes = bloc.split("\n")
        correspondance = _QUESTION.match(bloc)
        if sans_titre and _bloc_numerote(bloc):
            questions = [_QUESTION.match(l.strip()) for l in lignes]
        elif correspondance and not any(_QUESTION.match(l) for l in lignes[1:]):
            questions = [correspondance]
        else:
            questions = None
        if questions:
            for correspondance in questions:
                numero = int(correspondance.group(1))
                if numero not in indices_par_question or numero in numeros_vus:
                    return None
                numeros_vus.append(numero)
                etapes.append(("question", numero, correspondance.group(2).strip(),
                               indices_par_question[numero]))
        elif any(_QUESTION.match(l) for l in lignes):
            return None  # Plusieurs questions collées : structure non reconnue.
        elif bloc.startswith(_CONSIGNE_DEBUT) and consigne is None:
            consigne = bloc
        else:
            etapes.append(("texte", bloc))

    # Chaque champ doit trouver sa question, dans l'ordre 1, 2, 3…
    if numeros_vus != sorted(indices_par_question) or numeros_vus != sorted(numeros_vus):
        return None
    # Les indices de champs doivent rester dans l'ordre de la banque.
    ordre = [i for e in etapes if e[0] == "question" for i in e[3]]
    if ordre != list(range(len(champs))):
        return None
    return {
        "introduction": introduction.strip(),
        "consigne": consigne,
        "etapes": etapes,
    }
