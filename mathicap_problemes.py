"""MathiCap - diagnostic des problèmes, niveaux 6 à 9 du chapitre 1.

Règles validées par Amor le 24/12/2026, allégées le 25/12/2026 (fonctions
pures, sans Streamlit) :
1. Le conseil porte sur les DERNIERS problèmes évalués : 5 en N6, 4 en N7-N9.
   Sur cette même fenêtre, il faut au moins 80 % des questions (16/20 ; 13/16
   en N7) ET la dernière question de tous les problèmes sauf un au plus.
   N7-N9 : un type de tâche raté au moins 2 fois sur 3 questions ou plus,
   avec au moins 50 % d'erreurs, bloque aussi le niveau suivant.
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
PROBLEMES_CONSEIL = {6: 5, 7: 4, 8: 4, 9: 4}
QUESTIONS_PAR_PROBLEME = {6: 4, 7: 4, 8: 5, 9: 5}
DIFFICULTE_QUESTIONS = 3
DIFFICULTE_ERREURS = 2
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


def problemes_conseil(niveau):
    """Nombre de derniers problèmes sur lesquels porte le conseil."""
    return PROBLEMES_CONSEIL.get(niveau, 4)


def questions_demandees(total):
    """80 % arrondis à la question supérieure : 13 sur 16, 16 sur 20."""
    return -(-4 * total // 5)


def dernieres_questions(points):
    """{"total", "bonnes", "suffisant"} : dernières questions des problèmes.

    Une case vide compte comme non réussie. Un ancien problème dont la vraie
    dernière question n'est pas notée automatiquement n'est pas jugé.
    """
    finales = [bool(max(p["questions_pedagogiques"], key=lambda q: q["numero"])["bonne"])
               for p in points
               if p.get("questions_pedagogiques") and p.get("numero_question_fiable")]
    return {"total": len(finales), "bonnes": sum(finales),
            "suffisant": finales.count(False) <= 1}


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
    nb = problemes_conseil(niveau)
    total = nb * QUESTIONS_PAR_PROBLEME[niveau]
    regle = (f"Réussis au moins {questions_demandees(total)} questions sur {total} dans "
             f"tes {nb} derniers problèmes, et la dernière question d'au moins "
             f"{nb - 1} d'entre eux")
    if niveau == 6:
        regle += ". Travaille aussi les 5 notions du chapitre"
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
    fenetre = problemes_conseil(n)
    recent = (f"{r['questions_bonnes']} question{_s(r['questions_bonnes'])} sur "
              f"{r['questions']} dans tes {fenetre} derniers problèmes")
    finales = g["dernieres_questions"]
    bloquantes = [d for d in g["difficultes"] if d.get("bloquante", True)]
    signalees = [d for d in g["difficultes"] if not d.get("bloquante", True)]

    def score(d):
        b = d["total"] - d["erreurs"]
        return f"{b} réussie{_s(b)} sur {d['total']}"

    if g["difficultes"]:
        base = ("Au dernier problème de chaque notion" if n == 6
                else f"Sur tes {fenetre} derniers problèmes" if evalues >= fenetre
                else "Sur tes problèmes")
        interpretation = base + " : " + " ; ".join(
            f"{_designation(d)}, {score(d)}" for d in g["difficultes"][:3]) + "."
    elif evalues < fenetre:
        interpretation = "Aucune difficulté répétée pour le moment."
    else:
        interpretation = f"Aucune difficulté répétée sur tes {fenetre} derniers problèmes."
    surveiller = (" À surveiller : " + ", ".join(
        f"{_designation(d)} ({score(d)})" for d in signalees[:3]) + "." if signalees else "")

    statut = g["statut"]
    noms = [_designation(d) for d in bloquantes[:3]]
    noms = " et ".join(filter(None, [", ".join(noms[:-1]), *noms[-1:]]))
    if statut == "echantillon_insuffisant":
        reste = fenetre - evalues
        proposition = (f"Continue au niveau {n} : {evalues} problème{_s(evalues)} sur "
                       f"{fenetre} évalué{_s(evalues)}. Encore {reste} pour "
                       "recevoir un conseil fiable.")
        if bloquantes:
            proposition += f" Travaille d'abord {noms}."
        proposition += surveiller
    elif statut == "a_completer":
        manquent = ", ".join(f"« {x} »" for x in g["notions_manquantes"])
        proposition = (f"Tu as réussi {recent}, bravo. "
                       f"Avant de passer au niveau {n + 1}, fais au moins un problème "
                       f"sur : {manquent}." + surveiller)
    elif statut in ("encourageant", "progression_envisageable",
                    "progression_sous_reserve_redaction"):
        proposition = f"Tu as réussi {recent}"
        if finales["total"]:
            proposition += (", et la dernière question de "
                            f"{finales['bonnes']} problèmes sur {finales['total']}")
        proposition += ". "
        proposition += ("Bravo, tu as réussi le niveau 9, le dernier du chapitre. "
                        "Tu peux continuer pour rester en forme." if n == 9
                        else f"Tu peux envisager le niveau {n + 1}.")
        proposition += surveiller
        if statut == "progression_sous_reserve_redaction":
            proposition += (" Les réponses rédigées ne sont pas notées "
                            "automatiquement : relis-les avec la correction.")
    else:
        demandees = questions_demandees(r["questions"])
        faible_taux = r["questions_bonnes"] < demandees
        proposition = f"Tu as réussi {recent}"
        proposition += (f" : il en faut au moins {demandees}. " if faible_taux
                        else ", c'est assez. ")
        if not finales["suffisant"]:
            proposition += (f"{'Il faut aussi' if faible_taux else 'Mais il faut'} savoir "
                            "aller au bout : tu "
                            + ("as" if finales["bonnes"] else "n'as")
                            + " réussi la dernière question "
                            + (f"de {finales['bonnes']} problème{_s(finales['bonnes'])} "
                               f"sur {finales['total']}" if finales["bonnes"]
                               else f"d'aucun de tes {finales['total']} problèmes")
                            + f", il en faut au moins {finales['total'] - 1}. ")
        elif bloquantes and not faible_taux:
            proposition += "Mais il reste une difficulté à retravailler. "
        proposition += ("Continue au niveau 9" if n == 9
                        else f"Reste au niveau {n} pour le moment")
        if bloquantes:
            proposition += f" et travaille d'abord {noms}."
        elif not finales["suffisant"]:
            proposition += " et refais des problèmes, jusqu'à la dernière question."
        else:
            proposition += " et refais des problèmes."
        proposition += surveiller
    return constat, interpretation, proposition + _rappel_a_terminer(g)
