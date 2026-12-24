"""MathiCap - diagnostic des problèmes, niveaux 6 à 9 du chapitre 1.

Règles validées par Amor le 24/12/2026 (fonctions pures, sans Streamlit) :
1. Le conseil porte sur les 6 DERNIERS problèmes évalués : au moins 80 % des
   questions, et les difficultés répétées cherchées sur ces 6 problèmes.
   L'historique complet reste affiché.
2. On compte la première réponse vérifiée de chaque question, comme en N1-N5.
   Un problème incomplet attend (« à terminer ») ; si la correction est ouverte
   avant, les cases vides sont non réussies. Une case vide placée après une
   question ratée n'est pas signalée comme une difficulté : l'appli ne sait
   pas si l'élève était bloqué ou s'il a abandonné.
3. N6 : les 5 notions sont vues à tour de rôle et chacune se juge sur ses
   derniers problèmes (voir `etat_notions_n6`).
4. Pas de Défi de passage à ces niveaux.
5. Exercices ciblés N7-N9 : 3 problèmes différents, même raisonnement.

Seules les séries créées depuis ce lot suivent la règle 2 : chaque problème
porte MARQUEUR_REGLE. Les anciennes séries ne sont pas recalculées.
"""

CHAPITRE = "1. Opérations"
NIVEAUX = (6, 7, 8, 9)
MARQUEUR_REGLE = "mathicap_premieres_reponses_n6_n9_v1"
PROBLEMES_CONSEIL = 6
ETAPE_FINALE = "Résolution finale"


def marquer_exercices(exercices):
    """Pose le marqueur sur les problèmes N6-N9 d'une NOUVELLE série."""
    for ex in exercices if isinstance(exercices, list) else []:
        if (isinstance(ex, dict) and ex.get("mathicap_chapitre") == CHAPITRE
                and ex.get("mathicap_niveau") in NIVEAUX):
            ex[MARQUEUR_REGLE] = True
    return exercices


def suit_la_regle(exercice):
    return (isinstance(exercice, dict) and exercice.get(MARQUEUR_REGLE) is True
            and exercice.get("mathicap_chapitre") == CHAPITRE
            and exercice.get("mathicap_niveau") in NIVEAUX)


# --- N6 : une notion se juge sur ses derniers problèmes --------------------

def etat_notions_n6(points):
    """{notion: {"etat", "bonnes", "total"}} d'après les derniers problèmes.

    3/4 ou plus au dernier problème : « acquise ». Sinon on remonte jusqu'au
    dernier problème à 3/4 : 2/4 une seule fois est « signalee » ; 2/4 deux
    fois de suite, ou 0-1/4, est « bloquante » jusqu'à un problème à 3/4.
    """
    par_notion = {}
    for p in sorted(points, key=lambda p: (p.get("date") or "", p.get("numero") or 0),
                    reverse=True):
        qs = p.get("questions_pedagogiques") or []
        nom = p.get("notion")
        if qs and isinstance(nom, str) and nom.strip():
            par_notion.setdefault(nom.strip(), []).append(
                (sum(bool(q["bonne"]) for q in qs), len(qs)))
    sortie = {}
    for nom, scores in par_notion.items():
        rates = []
        for bonnes, total in scores:
            if 4 * bonnes >= 3 * total:
                break
            rates.append((bonnes, total))
        bonnes, total = scores[0]
        if not rates:
            etat = "acquise"
        elif len(rates) >= 2 or 2 * rates[0][0] < rates[0][1]:
            etat = "bloquante"
        else:
            etat = "signalee"
        sortie[nom] = {"etat": etat, "bonnes": bonnes, "total": total}
    return sortie


def difficultes_n6(points):
    """Même format que les autres niveaux ; les bloquantes d'abord."""
    liste = [{"label": f"Notion : {nom}", "nature": "notion", "total": e["total"],
              "erreurs": e["total"] - e["bonnes"], "bloquante": e["etat"] == "bloquante"}
             for nom, e in etat_notions_n6(points).items() if e["etat"] != "acquise"]
    return sorted(liste, key=lambda d: (not d["bloquante"], -d["erreurs"], d["label"]))


# --- N6 : tour de rôle -----------------------------------------------------

def _travaille(reponse):
    champs = reponse.get("champs") if isinstance(reponse, dict) else None
    return isinstance(champs, dict) and any(
        str(v).strip() not in ("", "None", "Choisir...", "Choisir…")
        for v in champs.values())


def notions_a_tour_de_role(series, notions, nombre, melanger):
    """`nombre` notions, de la moins récemment travaillée à la plus récente.

    `series` : séries de l'élève, de la plus récente à la plus ancienne. Une
    notion jamais travaillée passe d'abord. Un problème tiré mais pas commencé
    ne fait pas passer le tour. `melanger` : random.shuffle, pour les égalités.
    """
    rang = {}
    position = 0
    for ligne in series or []:
        exercices = ligne.get("exercices") if isinstance(ligne, dict) else None
        reponses = ligne.get("reponses") if isinstance(ligne, dict) else None
        reponses = reponses if isinstance(reponses, dict) else {}
        exercices = exercices if isinstance(exercices, list) else []
        for numero in range(len(exercices), 0, -1):
            ex = exercices[numero - 1]
            if (not isinstance(ex, dict) or ex.get("mathicap_chapitre") != CHAPITRE
                    or ex.get("mathicap_niveau") != 6
                    or not _travaille(reponses.get(str(numero)))):
                continue
            position += 1
            rang.setdefault(ex.get("mathicap_partie"), position)
    ordre = list(notions)
    melanger(ordre)
    jamais = position + 1
    ordre.sort(key=lambda n: rang.get(n, jamais), reverse=True)
    return [ordre[i % len(ordre)] for i in range(nombre)] if ordre else []


# --- N7-N9 : exercices ciblés, même raisonnement, contextes différents ------

def modeles_cibles(source, etape, candidats, recents=(), nombre=3):
    """Problèmes différents de `source`, du plus proche raisonnement au moins.

    `candidats` : un exemplaire de chaque modèle du niveau. Si la difficulté
    est un type de tâche, les modèles qui en contiennent passent d'abord ;
    pour la résolution finale, ceux qui finissent par la même tâche. Puis la
    même famille de raisonnement, puis les modèles vus le moins récemment.
    """
    from mathicap_competences import competences_par_question
    from mathicap_familles import famille

    def taches(ex):
        parq = competences_par_question(ex)
        return [t for q in sorted(parq) for t in parq[q]]

    siennes = taches(source)
    recents = [m for m in recents if isinstance(m, str)]

    def cle(ex):
        t = taches(ex)
        meme_famille = (famille(source.get("id")) is not None
                        and famille(ex.get("id")) == famille(source.get("id")))
        meme_fin = bool(t and siennes and t[-1] == siennes[-1])
        if etape in siennes:  # difficulté = un type de tâche
            proche = (etape in t, meme_famille, meme_fin)
        else:                 # difficulté = une étape du problème
            proche = (meme_famille and meme_fin, meme_famille, meme_fin)
        anciennete = recents.index(ex["id"]) if ex["id"] in recents else len(recents)
        communes = len(set(t) & set(siennes))
        return proche + (communes, anciennete)

    choix = [ex for ex in candidats if ex.get("id") != source.get("id")]
    return sorted(choix, key=cle, reverse=True)[:nombre]


# --- Textes ----------------------------------------------------------------

def _s(n):
    return "s" if n > 1 else ""


def _nom(d):
    return d["label"].removeprefix("Notion : ")


def _designation(d):
    if d.get("nature") == "etape":
        return {"Résolution finale": "la dernière question des problèmes",
                "Début du problème": "la première question des problèmes",
                }.get(d["label"], "les questions du milieu des problèmes")
    if d.get("nature") == "notion":
        return f"« {_nom(d)} »"
    return f"les questions « {d['label']} »"


def explication_page(niveau):
    """Texte de la page Exercices, sous « Générer mes exercices »."""
    if niveau not in NIVEAUX:
        return None
    debut = ("**Comment réussir le dernier niveau ?** " if niveau == 9
             else "**Comment passer au niveau suivant ?** ")
    if niveau == 6:
        debut += "À partir du niveau 6, il n'y a plus de Défi : tu résous des problèmes. "
    regle = "Réussis au moins 80 % des questions sur tes 6 derniers problèmes"
    if niveau == 6:
        regle += ", en travaillant les 5 notions du chapitre"
    return (debut + regle + ". Seule ta première réponse vérifiée compte. "
            "Termine un problème avant d'ouvrir sa correction : une case vide "
            "compte comme non réussie.")


def _rappel_a_terminer(g):
    n = g.get("a_terminer") or 0
    if not n:
        return ""
    return (f" {n} problème{_s(n)} à terminer : complète les cases vides et vérifie, "
            f"{'ils compteront' if n > 1 else 'il comptera'} ensuite.")


def conseil(g):
    """(constat, interprétation, proposition) pour un groupe N6-N9."""
    n, s, r = g["niveau"], g["stats"], g["recents"]
    nb, bonnes = s["questions"], s["questions_bonnes"]
    evalues = len(g["points"])
    taux = round(100 * bonnes / nb) if nb else 0
    constat = (f"Niveau {n} : {bonnes}/{nb} questions réussies ({taux} %) "
               f"sur {evalues} problème{_s(evalues)}.")
    recent = (f"{r['questions_bonnes']} question{_s(r['questions_bonnes'])} sur "
              f"{r['questions']}")
    bloquantes = [d for d in g["difficultes"] if d.get("bloquante", True)]
    signalees = [d for d in g["difficultes"] if not d.get("bloquante", True)]

    def score(d):
        b = d["total"] - d["erreurs"]
        return f"{b} réussie{_s(b)} sur {d['total']}"

    fenetre = "tes 6 derniers problèmes" if evalues >= PROBLEMES_CONSEIL else "tes problèmes"
    if g["difficultes"]:
        base = ("Au dernier problème de chaque notion" if n == 6
                else f"Sur {fenetre}")
        interpretation = base + " : " + " ; ".join(
            f"{_designation(d)}, {score(d)}" for d in g["difficultes"][:3]) + "."
    elif evalues < PROBLEMES_CONSEIL:
        interpretation = "Aucune difficulté répétée pour le moment."
    else:
        interpretation = "Aucune difficulté répétée sur tes 6 derniers problèmes."
    surveiller = (" À surveiller : " + ", ".join(
        f"{_designation(d)} ({score(d)})" for d in signalees[:3]) + "." if signalees else "")

    statut = g["statut"]
    noms = ", ".join(_designation(d) for d in bloquantes[:3])
    if statut == "echantillon_insuffisant":
        reste = PROBLEMES_CONSEIL - evalues
        proposition = (f"Continue au niveau {n} : {evalues} problème{_s(evalues)} sur "
                       f"{PROBLEMES_CONSEIL} évalué{_s(evalues)}. Encore {reste} pour "
                       "recevoir un conseil fiable.")
        if bloquantes:
            proposition += f" Travaille d'abord {noms}."
        proposition += surveiller
    elif statut == "a_completer":
        manquent = ", ".join(f"« {x} »" for x in g["notions_manquantes"])
        proposition = (f"Tu as réussi {recent} sur tes 6 derniers problèmes, bravo. "
                       f"Avant de passer au niveau {n + 1}, fais au moins un problème "
                       f"sur : {manquent}." + surveiller)
    elif statut in ("encourageant", "progression_envisageable",
                    "progression_sous_reserve_redaction"):
        proposition = f"Tu as réussi {recent} sur tes 6 derniers problèmes. "
        proposition += ("Bravo, tu as réussi le niveau 9, le dernier du chapitre. "
                        "Tu peux continuer pour rester en forme." if n == 9
                        else f"Tu peux envisager le niveau {n + 1}.")
        proposition += surveiller
        if statut == "progression_sous_reserve_redaction":
            proposition += (" Les réponses rédigées ne sont pas notées "
                            "automatiquement : relis-les avec la correction.")
    else:
        proposition = (f"Tu as réussi {recent} sur tes 6 derniers problèmes. "
                       + ("Continue au niveau 9" if n == 9
                          else f"Reste au niveau {n} pour le moment"))
        faible_taux = 5 * r["questions_bonnes"] < 4 * r["questions"]
        if bloquantes:
            proposition += f" et travaille d'abord {noms}."
        else:
            proposition += " et refais des problèmes."
        if faible_taux:
            proposition += (" Il faut 80 % pour réussir le niveau." if n == 9 else
                            " Il faut 80 % pour envisager le niveau suivant.")
        proposition += surveiller
    return constat, interpretation, proposition + _rappel_a_terminer(g)
