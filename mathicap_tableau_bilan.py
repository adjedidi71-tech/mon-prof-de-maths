"""Tableau de diagnostic visuel MathiCap : lecture seule, version 1.

Ne confond jamais réponses sauvegardées a posteriori avec première vérification.
Les tentatives anciennes / partielles / après correction sont exclues du score.
"""

from html import escape

import mathicap_chapitres as chapitres
from mathicap_diagnostic import premier_bilan, valeur_renseignee
from mathicap_format import pourcentage as _pourcentage
from mathicap_problemes import suit_la_regle
from mathicap_saisie import (groupes_questions, statuts_champs,
                             statuts_questions, JUSTE, INVALIDE, MANQUANT)

# Lot du 20/12/2026 (décision d'Amor, choix a) : en N1-N5 du chapitre 1, les
# questions sont indépendantes ; ce que l'élève avait écrit en ouvrant la
# correction compte comme une première réponse autonome. Une case vide à ce
# moment-là compte fausse ; une case illisible n'est pas comptée. Le contenu
# des cases est figé au premier clic, sous cette clé du JSON « reponses ».
CLE_AVANT_CORRECTION = "__mc_avant_correction_v1"  # version du 20/12 midi (relue)
# Version de 20/12 après-midi (Amor) : première réponse de CHAQUE case,
# notée à chaque vérification si la case était encore vide, puis fermée au
# premier clic sur « Voir la correction » (cases encore vides = fausses).
# {numero: {"champs": {id: valeur}, "correction": bool}}
CLE_PREMIERES_REPONSES = "__mc_premieres_reponses_v1"
NIVEAU_MAX_AVANT_CORRECTION = 5


def avant_correction_admis(exercice):
    """Vrai si les réponses écrites avant la correction comptent (ch. 1).

    N1-N5 : toujours. N6-N9 : séries créées depuis le lot du 24/12/2026.
    """
    return (isinstance(exercice, dict)
            and exercice.get("mathicap_chapitre") in chapitres.CHAPITRES
            and type(exercice.get("mathicap_niveau")) is int
            and (1 <= exercice["mathicap_niveau"] <= NIVEAU_MAX_AVANT_CORRECTION
                 or suit_la_regle(exercice))
            and exercice.get("reponse_attendue") is None
            and bool(exercice.get("champs_reponse")))


def cases_affichage(exercice, saisies):
    """N1-N5 : état affiché de chaque question (choix A d'Amor, 20/12/2026).

    'juste', 'faux', 'vide', 'illisible', ou pour deux cases jumelles dont une
    seule est juste : 'moitie_faux' (l'autre fausse) / 'moitie_vide'.
    """
    if not avant_correction_admis(exercice) or not isinstance(saisies, dict):
        return None
    champs = [c for c in exercice["champs_reponse"]
              if isinstance(c, dict) and c.get("type") != "texte_libre"]
    par_id = {id(c): st for c, st in statuts_champs(champs, saisies)}
    sortie = []
    for groupe in groupes_questions(champs):
        statuts = [par_id.get(id(c)) for c in groupe]
        if any(x == INVALIDE for x in statuts):
            sortie.append("illisible")
        elif all(x is MANQUANT for x in statuts):
            sortie.append("vide")
        elif all(x is JUSTE for x in statuts):
            sortie.append("juste")
        elif len(groupe) > 1 and any(x is JUSTE for x in statuts):
            sortie.append("moitie_vide" if any(x is MANQUANT for x in statuts)
                          else "moitie_faux")
        else:
            sortie.append("faux")
    return sortie


def repartition_avant_correction(exercice, saisies):
    """[True | False | None] par question ; None = illisible, non comptée.

    Choix a (20/12/2026) : une question vide compte fausse.
    """
    if not avant_correction_admis(exercice) or not isinstance(saisies, dict):
        return None
    champs = [c for c in exercice["champs_reponse"]
              if isinstance(c, dict) and c.get("type") != "texte_libre"]
    if not champs:
        return None
    return [None if statut == INVALIDE else statut is JUSTE
            for _, statut in statuts_questions(champs, saisies)]
from mathicap_adaptatif import (analyser_bilan, questions_pedagogiques,
                                conseil_argumente, resumer_questions)


def charger_evenements(client, eleve_id):
    """Lit uniquement les premières actions immuables de cet élève (pagination)."""
    if not eleve_id:
        return []
    sortie = []
    page_size = 400
    for i in range(100):
        lot = (client.table("mathicap_diagnostic_premiers")
               .select("code_reprise,numero_exercice,evenement,complet,bonnes,total,"
                       "reponses_evaluables,chapitre,niveau,enregistre_le")
               .eq("eleve_id", eleve_id)
               .order("enregistre_le", desc=True)
               .range(i * page_size, (i + 1) * page_size - 1)
               .execute().data)
        if not isinstance(lot, list):
            raise RuntimeError("Lecture diagnostique incomplète")
        sortie.extend(lot)
        if len(lot) < page_size:
            return sortie
    raise RuntimeError("Trop d'événements diagnostiques à lire")


def _details_verification(exercice, saisies, bonnes=None):
    """Détaille un bilan enregistré, sans jamais le recalculer.

    La règle de saisie actuelle est essayée d'abord ; si elle ne retrouve pas
    le score enregistré (événement antérieur au 2/12/2026, par exemple
    « 1 000 » ou une lettre alors comptés faux), la règle de l'époque sert à
    la relecture. Le score officiel reste toujours celui de l'événement.
    """
    for historique in (False, True):
        details = _details_selon_regle(exercice, saisies, historique)
        if details is not None and (bonnes is None or sum(details) == bonnes):
            return details
    return None


def _details_selon_regle(exercice, saisies, historique):
    """Détaille un bilan à l'aide du correcteur PREMIER_BILAN existant.

    Pour les choix avec dépendances, soustrait les points de leurs dépendances
    au bilan du sous-ensemble, sans reproduire la formule de correction.
    """
    if not isinstance(exercice, dict) or not isinstance(saisies, dict):
        return None
    if exercice.get("reponse_attendue") is not None:
        b = premier_bilan(exercice, {"valeur": saisies.get("valeur")}, historique=historique)
        return [bool(b["bonnes"])] if b and b["complet"] and b["total"] == 1 else None

    champs = [c for c in (exercice.get("champs_reponse") or [])
              if isinstance(c, dict) and c.get("type") != "texte_libre"]
    if not champs:
        return None
    reponses = {"champs": saisies}
    complet = premier_bilan(exercice, reponses, historique=historique)
    groupes = groupes_questions(champs)
    if not complet or not complet["complet"] or complet["total"] not in (len(champs), len(groupes)):
        return None
    par_id = {c.get("id"): c for c in champs if c.get("id")}
    resultat = []
    for champ in champs:
        dependances = [par_id[d] for d in (champ.get("dependances") or [])
                       if d in par_id and d != champ.get("id")]
        # Le correcteur traite les choix dépendants avec leurs réponses liées.
        bloc = premier_bilan({"champs_reponse": [champ, *dependances]}, reponses,
                             historique=historique)
        dep = (premier_bilan({"champs_reponse": dependances}, reponses,
                             historique=historique)
               if dependances else None)
        if bloc is None:
            return None
        points = bloc["bonnes"] - (dep["bonnes"] if dep else 0)
        if points not in (0, 1):
            return None
        resultat.append(bool(points))
    if complet["total"] != len(champs):
        # Cases jumelles (division euclidienne) : une question juste
        # seulement si toutes ses cases sont justes.
        par_champ = {id(c): r for c, r in zip(champs, resultat)}
        resultat = [all(par_champ[id(c)] for c in g) for g in groupes]
    if sum(resultat) != complet["bonnes"]:
        return None
    return resultat


def _etat_redaction_actuelle(exercice, reponses_sauvegardees):
    """Lecture seule : toutes les rédactions sont-elles ACTUELLEMENT renseignées ?

    L'événement immuable ne contient que les champs notables. On ne peut donc
    pas attester que la rédaction était présente lors du premier contrôle.
    None signifie : l'exercice ne comporte aucune rédaction distincte.
    """
    champs = [c for c in (exercice.get("champs_reponse") or [])
              if isinstance(c, dict) and c.get("type") == "texte_libre"]
    if not champs:
        return None
    if not isinstance(reponses_sauvegardees, dict):
        return False
    if reponses_sauvegardees.get("type") != "banque":
        return False
    saisies = reponses_sauvegardees.get("champs")
    if not isinstance(saisies, dict):
        return False
    return all(
        isinstance(saisies.get(c.get("id")), str)
        and valeur_renseignee(saisies.get(c.get("id")))
        for c in champs
    )


def noter_premieres_reponses(toutes, numero, exercice, saisies, correction=False):
    """Nouvelle valeur de CLE_PREMIERES_REPONSES, ou None si rien ne change.

    Vérification : une case remplie pour la première fois est notée ; une
    réponse déjà notée n'est jamais remplacée. Premier clic sur la correction :
    les cases encore absentes sont notées telles quelles (vide, « d »…) et la
    fiche est fermée. Fiche fermée : plus rien ne change.
    """
    from copy import deepcopy
    from mathicap_saisie import valeur_renseignee
    if not avant_correction_admis(exercice):
        return None
    toutes = deepcopy(toutes) if isinstance(toutes, dict) else {}
    saisies = saisies if isinstance(saisies, dict) else {}
    fiche = toutes.get(str(numero))
    if not isinstance(fiche, dict) or not isinstance(fiche.get("champs"), dict):
        fiche = {"champs": {}, "correction": False}
    if fiche.get("correction") is True:
        return None
    change = False
    for champ in exercice.get("champs_reponse") or []:
        if not isinstance(champ, dict) or champ.get("type") == "texte_libre":
            continue
        cid = champ.get("id")
        if not cid or cid in fiche["champs"]:
            continue
        valeur = saisies.get(cid, "")
        if correction or valeur_renseignee(valeur):
            fiche["champs"][cid] = valeur if isinstance(valeur, str) else str(valeur)
            change = True
    if correction:
        fiche["correction"] = True
        change = True
    if not change:
        return None
    toutes[str(numero)] = fiche
    return toutes


def _premieres_reponses(reponses, numero):
    """Premières réponses notées pour cet exercice (cases absentes = vides)."""
    toutes = reponses.get(CLE_PREMIERES_REPONSES) if isinstance(reponses, dict) else None
    fiche = toutes.get(str(numero)) if isinstance(toutes, dict) else None
    champs = fiche.get("champs") if isinstance(fiche, dict) else None
    return dict(champs) if isinstance(champs, dict) else None


def _source_detail(exercice, comptees, actuelle):
    """Données du détail d'un exercice N1-N5 (réponses comptées / actuelles)."""
    if not avant_correction_admis(exercice):
        return None
    champs = actuelle.get("champs") if isinstance(actuelle, dict) else None
    return {"exercice": exercice,
            "comptees": comptees if isinstance(comptees, dict) else {},
            "actuelles": champs if isinstance(champs, dict) else {}}


def _texte(valeur):
    if valeur is None or (isinstance(valeur, str) and not valeur.strip()):
        return "(vide)"
    if isinstance(valeur, (int, float)) and not isinstance(valeur, bool):
        from mathicap_format import nombre_fr
        return nombre_fr(valeur)
    return str(valeur).replace(".", ",")


SYMBOLES = {"juste": "✓ juste", "faux": "× fausse", "vide": "○ vide (fausse)",
            "illisible": "— illisible (non comptée)",
            "moitie_faux": "× une case sur deux", "moitie_vide": "× une case sur deux"}


def lignes_detail(detail):
    """Une ligne par question : réponse comptée, actuelle, attendue, résultat."""
    if not isinstance(detail, dict):
        return []
    exercice = detail["exercice"]
    champs = [c for c in exercice.get("champs_reponse") or []
              if isinstance(c, dict) and c.get("type") != "texte_libre"]
    etats = cases_affichage(exercice, detail["comptees"]) or []
    lignes = []
    for i, groupe in enumerate(groupes_questions(champs)):
        def joindre(source):
            return " ; ".join(_texte(source.get(c.get("id"))) for c in groupe)
        lignes.append({
            "Question": f"Q{i + 1}",
            "Réponse comptée": joindre(detail["comptees"]),
            "Ta réponse actuelle": joindre(detail["actuelles"]),
            "Réponse attendue": " ; ".join(_texte(c.get("attendu")) for c in groupe),
            "Résultat": SYMBOLES.get(etats[i], "") if i < len(etats) else "",
        })
    return lignes


# Problème N6-N9 vérifié avec des cases vides, correction pas encore ouverte.
A_TERMINER = "a_terminer"


def _reste_a_terminer(reponses, numero, ev, exercice, saisies):
    if ev.get("evenement") == "correction":
        return False
    toutes = reponses.get(CLE_PREMIERES_REPONSES)
    fiche = toutes.get(str(numero)) if isinstance(toutes, dict) else None
    if isinstance(fiche, dict) and fiche.get("correction") is True:
        return False
    return any(not valeur_renseignee(saisies.get(c.get("id")))
               for c in exercice["champs_reponse"]
               if isinstance(c, dict) and c.get("type") != "texte_libre")


def _completer_questions_probleme(questions, repartition, cases, niveau):
    """N6-N9 : étape fixée avant de retirer les questions illisibles ; case vide
    après une question ratée : non réussie, mais pas signalée en difficulté."""
    from mathicap_adaptatif import _etape
    etapes = [_etape(q, questions, niveau) for q in questions]
    ratee = False
    for q, r, case, etape in zip(questions, repartition, cases or [], etapes):
        if etape:
            q["etape"] = etape
        if ratee and case == "vide":
            q["hors_difficulte"] = True
        if r is False:
            ratee = True


def _point_avant_correction(ev, serie, fiche, code):
    """Point du diagnostic N1-N5 sans vérification complète.

    - correction ouverte d'abord : cases figées au premier clic ;
    - première vérification incomplète : cases de cette vérification
      (décision d'Amor du 20/12/2026 : une case vide reste non réussie).
    """
    numero = ev.get("numero_exercice")
    exercices = serie.get("exercices") or []
    if type(numero) is not int or not 1 <= numero <= len(exercices):
        return None
    exercice = exercices[numero - 1]
    reponses = serie.get("reponses") if isinstance(serie.get("reponses"), dict) else {}
    premieres = _premieres_reponses(reponses, numero)
    if premieres is not None:
        saisies = premieres
    elif ev.get("evenement") == "correction":
        figees = reponses.get(CLE_AVANT_CORRECTION)
        saisies = figees.get(str(numero)) if isinstance(figees, dict) else None
    else:
        saisies = ev.get("reponses_evaluables")
    repartition = repartition_avant_correction(exercice, saisies)
    if not repartition or all(r is None for r in repartition):
        return None
    problemes = suit_la_regle(exercice)
    if problemes and _reste_a_terminer(reponses, numero, ev, exercice, saisies):
        return A_TERMINER
    # Les questions illisibles sont retirées APRÈS le regroupement pédagogique.
    questions, texte_libre, numerotation = questions_pedagogiques(
        exercice, [bool(r) for r in repartition])
    if len(questions) != len(repartition):
        return None
    if problemes:
        _completer_questions_probleme(
            questions, repartition, cases_affichage(exercice, saisies),
            exercice["mathicap_niveau"])
    questions = [q for q, r in zip(questions, repartition) if r is not None]
    comptees = [r for r in repartition if r is not None]
    return {
        "chapitre": exercice.get("mathicap_chapitre"),
        "niveau": exercice["mathicap_niveau"], "serie": fiche.get("numero", "?"),
        "numero": numero, "questions": repartition,
        "bonnes": sum(comptees), "total": len(comptees),
        "date": ev.get("enregistre_le") or "",
        "questions_pedagogiques": questions,
        "avec_texte_libre": texte_libre,
        "redaction_actuellement_renseignee": None,
        "numero_question_fiable": numerotation,
        "notion": exercice.get("mathicap_partie"),
        "exercice_id": exercice.get("id"),
        "code_reprise": code, "serie_id": serie.get("id"),
        "entrainement_cible": bool(exercice.get("mathicap_entrainement_cible_v1")),
        "defi": bool(exercice.get("mathicap_defi_v1")),
        "apres_defi": bool(exercice.get("mathicap_defi_entrainement_v1")),
        "avant_correction": ev.get("evenement") == "correction",
        "cases": cases_affichage(exercice, saisies),
        "detail": _source_detail(exercice, saisies, reponses.get(str(numero))),
    }


def calculer_bilan(series_filtrees, evenements):
    """Sépare répartition par position, chapitres et niveaux ; non évalué != erreur."""
    index = {}
    for fiche in series_filtrees:
        s = fiche.get("serie") or {}
        code = str(s.get("code_reprise") or "").upper()
        if code and isinstance(s.get("exercices"), list):
            index[code] = (s, fiche)
    points = []
    nb_exclus = 0
    a_terminer = []  # N6-N9 : problèmes vérifiés mais incomplets
    for ev in evenements:
        if not isinstance(ev, dict):
            continue
        cle = str(ev.get("code_reprise") or "").upper()
        if cle not in index:
            continue
        s, fiche = index[cle]
        numero_ev = ev.get("numero_exercice")
        exercice_ev = (s["exercices"][numero_ev - 1]
                       if type(numero_ev) is int and 1 <= numero_ev <= len(s["exercices"])
                       else None)
        if (ev.get("evenement") == "correction"
                or (ev.get("evenement") == "verification"
                    and ev.get("complet") is not True)
                or (ev.get("evenement") == "verification"
                    and avant_correction_admis(exercice_ev)
                    and _premieres_reponses(s.get("reponses"), numero_ev) is not None)):
            point = _point_avant_correction(ev, s, fiche, cle)
            if point == A_TERMINER:
                a_terminer.append((exercice_ev["mathicap_chapitre"],
                                   exercice_ev["mathicap_niveau"]))
            elif point is None:
                nb_exclus += 1
            else:
                points.append(point)
            continue
        if ev.get("evenement") != "verification" or ev.get("complet") is not True:
            nb_exclus += 1
            continue
        numero = ev.get("numero_exercice")
        if type(numero) is not int or not 1 <= numero <= len(s["exercices"]):
            continue
        exercice = s["exercices"][numero - 1]
        if not isinstance(exercice, dict):
            continue
        bonnes, total = ev.get("bonnes"), ev.get("total")
        if (type(bonnes) is not int or type(total) is not int
                or total < 1 or not 0 <= bonnes <= total):
            continue
        repartition = _details_verification(exercice, ev.get("reponses_evaluables") or {},
                                             bonnes)
        # Préserver les totaux officiels ; exclure du tableau les métadonnées
        # non cohérentes plutôt que présenter des cases trompeuses.
        if repartition is None or len(repartition) != total or sum(repartition) != bonnes:
            nb_exclus += 1
            continue
        niveau = exercice.get("mathicap_niveau")
        chapitre = exercice.get("mathicap_chapitre")
        if type(niveau) is not int or not 1 <= niveau <= 9:
            continue
        questions, texte_libre, numerotation = questions_pedagogiques(
            exercice, repartition
        )
        reponses_actuelles = s.get("reponses") or {}
        if not isinstance(reponses_actuelles, dict):
            reponses_actuelles = {}
        etat_redaction = _etat_redaction_actuelle(
            exercice, reponses_actuelles.get(str(numero))
        )
        points.append({
            "chapitre": chapitre if isinstance(chapitre, str) else "",
            "niveau": niveau, "serie": fiche.get("numero", "?"),
            "numero": numero, "questions": repartition,
            "bonnes": bonnes, "total": total,
            "date": ev.get("enregistre_le") or "",
            # Métadonnées additionnelles pour l'analyse, sans nouvelle
            # écriture Supabase et sans remplacer les scores d'origine.
            "questions_pedagogiques": questions,
            "avec_texte_libre": texte_libre,
            "redaction_actuellement_renseignee": etat_redaction,
            "numero_question_fiable": numerotation,
            "notion": exercice.get("mathicap_partie"),
            "exercice_id": exercice.get("id"),
            "code_reprise": cle, "serie_id": s.get("id"),
            "entrainement_cible": bool(
                exercice.get("mathicap_entrainement_cible_v1")
            ),
            "defi": bool(exercice.get("mathicap_defi_v1")),
            "apres_defi": bool(exercice.get("mathicap_defi_entrainement_v1")),
            "cases": cases_affichage(exercice, ev.get("reponses_evaluables") or {}),
            "detail": _source_detail(exercice, ev.get("reponses_evaluables") or {},
                                     reponses_actuelles.get(str(numero))),
        })

    points.sort(key=lambda x: x["date"], reverse=True)
    bonnes = sum(x["bonnes"] for x in points)
    total = sum(x["total"] for x in points)
    # Positions comptées avec leur dénominateur propre : Q5 ne concerne
    # que les exercices comportant au moins cinq questions.
    positions = {}
    for p in points:
        for i, correct in enumerate(p["questions"], 1):
            if correct is None:  # illisible : non comptée
                continue
            g = positions.setdefault(i, {"bonnes": 0, "total": 0})
            g["bonnes"] += int(correct)
            g["total"] += 1
    # Dernière question illisible (None) : ni juste ni fausse (audit du 25/12/2026,
    # la somme plantait et rendait tout le bilan indisponible).
    syntheses = [x for x in points if x["niveau"] >= 7 and len(x["questions"]) >= 2
                 and x["questions"][-1] is not None]
    reussites_finales = sum(p["questions"][-1] for p in syntheses)
    return {
        "points": points, "bonnes": bonnes, "total": total,
        "positions": positions, "exclus": nb_exclus, "a_terminer": a_terminer,
        "finales_total": len(syntheses), "finales_bonnes": reussites_finales,
    }


def _tranches_bilan(nombre, taille=10):
    """Tranches d'affichage uniquement ; les scores utilisent le bilan complet."""
    if type(nombre) is not int or nombre <= 0 or type(taille) is not int or taille <= 0:
        return []
    return [(debut, min(debut + taille, nombre))
            for debut in range(0, nombre, taille)]


def _tranche_choisie(st, eleve_id, points, *, taille=10):
    """Sélection 1–10, 11–20… ; mémorisée dans l'URL, par contexte de filtre.

    Aucune information d'élève ou de réponse n'est placée dans l'URL.
    La sélection n'affecte ni les résultats ni l'analyse pédagogique.
    """
    tranches = _tranches_bilan(len(points), taille)
    if not tranches:
        return [], (0, 0)

    cle = f"mathicap_bilan_tranche_{eleve_id}"
    cle_contexte = "_mc_bilan_tranche_contexte"
    contexte = (
        str(eleve_id),
        str(st.query_params.get("ms_chapitre", "")),
        str(st.query_params.get("ms_niveau", "")),
        str(st.query_params.get("ms_avancement", "")),
    )
    ancien_contexte = st.session_state.get(cle_contexte)
    if ancien_contexte is not None and ancien_contexte != contexte:
        # Changer de filtre ou d'élève : repartir des lignes récentes.
        st.session_state[cle] = 0
        st.query_params.pop("mb_tranche", None)
    st.session_state[cle_contexte] = contexte

    if cle not in st.session_state:
        try:
            numero_url = int(st.query_params.get("mb_tranche", "1")) - 1
        except (TypeError, ValueError):
            numero_url = 0
        st.session_state[cle] = numero_url if 0 <= numero_url < len(tranches) else 0

    if (type(st.session_state.get(cle)) is not int
            or not 0 <= st.session_state[cle] < len(tranches)):
        st.session_state[cle] = 0
        st.query_params.pop("mb_tranche", None)

    def memoriser_tranche():
        st.query_params["mb_tranche"] = str(st.session_state[cle] + 1)
        st.query_params["vue"] = "series"

    if len(tranches) > 1:
        st.selectbox(
            "Exercices affichés", list(range(len(tranches))),
            format_func=lambda i: f"{tranches[i][0] + 1} à {tranches[i][1]}",
            key=cle, on_change=memoriser_tranche,
            help="Parcourir les exercices évalués, du plus récent au plus ancien. "
                 "Le diagnostic porte toujours sur l'ensemble des exercices filtrés.",
        )
    debut, fin = tranches[st.session_state[cle]]
    return points[debut:fin], (debut, fin)


def modifie_apres_correction(point):
    """📖 (Amor, 20/12/2026) : seulement si une réponse a changé après
    l'ouverture de la correction ; c'est ce qui explique un ○ ou un ×."""
    detail = point.get("detail")
    if (not point.get("avant_correction") or not isinstance(detail, dict)
            or not detail["actuelles"]):
        return False
    def norme(v):
        return str(v).strip() if v is not None else ""
    return any(norme(detail["actuelles"].get(cid)) != norme(v)
               for cid, v in detail["comptees"].items()) or any(
        cid not in detail["comptees"] and norme(v)
        for cid, v in detail["actuelles"].items())


def _tous_n1_n5(points):
    return bool(points) and all(p["niveau"] <= NIVEAU_MAX_AVANT_CORRECTION
                                for p in points)


def _une_colonne_par_question(points):
    """N1-N5, et problèmes N6-N9 dont chaque question a une seule colonne."""
    return bool(points) and all(
        p["niveau"] <= NIVEAU_MAX_AVANT_CORRECTION
        or len(p["questions"]) == len(p.get("questions_pedagogiques") or [])
        or p.get("detail") is not None
        for p in points)


def _activite_n1_n5(series_filtrees, evenements, chapitre, niveau):
    """(exercices travaillés, exercices dont la correction a été ouverte d'abord)."""
    travailles, codes = 0, {}
    for fiche in series_filtrees:
        s = fiche.get("serie") or {}
        reponses = s.get("reponses") if isinstance(s.get("reponses"), dict) else {}
        for numero, ex in enumerate(s.get("exercices") or [], 1):
            if (not isinstance(ex, dict) or ex.get("mathicap_chapitre") != chapitre
                    or ex.get("mathicap_niveau") != niveau):
                continue
            codes.setdefault(str(s.get("code_reprise") or "").upper(), set()).add(numero)
            rep = reponses.get(str(numero))
            champs = rep.get("champs") if isinstance(rep, dict) else None
            valeurs = (list(champs.values()) if isinstance(champs, dict)
                       else [rep.get("valeur")] if isinstance(rep, dict) else [])
            if any(isinstance(v, str) and v.strip() not in ("", "Choisir...")
                   or isinstance(v, (int, float)) and not isinstance(v, bool)
                   for v in valeurs):
                travailles += 1
    consultes = sum(
        1 for ev in evenements
        if isinstance(ev, dict) and ev.get("evenement") == "correction"
        and ev.get("numero_exercice") in codes.get(
            str(ev.get("code_reprise") or "").upper(), ()))
    return travailles, consultes


def texte_vides_hors_tableaux(n):
    """Pourquoi le total des étapes est plus petit que la grille (25/12/2026)."""
    s = "s" if n > 1 else ""
    return (f"{n} case{s} vide{s} (○) après une question ratée "
            + ("ne sont pas comptées" if n > 1 else "n'est pas comptée")
            + " dans ces tableaux : on ne sait pas si tu savais y répondre. "
            + ("Elles comptent" if n > 1 else "Elle compte")
            + " quand même comme non réussie" + s + " dans ton score.")


def _html_tableau(points):
    recents = points
    if not recents:
        return ""
    maxi = max(len(x["questions"]) for x in recents)
    # N1-N5 : une colonne = une question (cases jumelles regroupées).
    lettre = "Q" if _une_colonne_par_question(recents) else "C"
    titres = "".join(f"<th scope='col'>{lettre}{i}</th>" for i in range(1, maxi + 1))
    lignes = []
    for p in recents:
        type_ligne = "P" if p["niveau"] >= 7 else "Ex"
        titre = f"N{p['niveau']} · S{p['serie']} · {type_ligne}{p['numero']}"
        if p.get("apres_defi"):
            titre += " · après Défi"
        if modifie_apres_correction(p):
            titre += " 📖"
        cases = p.get("cases")
        if not (isinstance(cases, list) and len(cases) == len(p["questions"])):
            cases = None
        colonnes = []
        for i in range(maxi):
            if cases and i < len(cases) and cases[i] == "vide":
                colonnes.append("<td class='mc-heat-vide' aria-label='Case vide, "
                                "comptée fausse'>○</td>")
            elif cases and i < len(cases) and cases[i].startswith("moitie"):
                classe = ("mc-heat-half-ko" if cases[i] == "moitie_faux"
                          else "mc-heat-half-vide")
                colonnes.append(f"<td class='{classe}' aria-label='Une case juste "
                                "sur deux : question comptée fausse'>×</td>")
            elif i >= len(p["questions"]):
                colonnes.append("<td class='mc-heat-none' aria-label='Question absente'>—</td>")
            elif p["questions"][i] is None:
                colonnes.append("<td class='mc-heat-none' aria-label='Réponse illisible, non comptée'>—</td>")
            elif p["questions"][i]:
                colonnes.append("<td class='mc-heat-ok' aria-label='Bonne réponse'>✓</td>")
            else:
                colonnes.append("<td class='mc-heat-ko' aria-label='Réponse incorrecte'>×</td>")
        lignes.append(f"<tr><th scope='row'>{escape(titre)}</th>{''.join(colonnes)}</tr>")
    return """
    <style>
    .mc-heat-wrap{overflow-x:auto;width:100%;max-width:100%;margin:5px 0 10px}
    .mc-heat{border-collapse:separate;border-spacing:4px;width:100%;font-size:.88rem}
    .mc-heat th,.mc-heat td{text-align:center;white-space:nowrap;padding:7px 5px;border-radius:5px}
    .mc-heat thead th{color:#47617a;font-weight:650;font-size:.8rem}
    .mc-heat tbody th{color:#253a51;font-size:.8rem;text-align:left;background:#f3f6fa}
    .mc-heat td{min-width:29px;font-size:1.02rem;font-weight:700}
    .mc-heat-ok{background:#dcf4e6;color:#136b3e}
    .mc-heat-ko{background:#fce6e5;color:#af2525}
    .mc-heat-none{background:#f1f2f4;color:#81858c}
    .mc-heat-vide{background:#fff0d9;color:#b45f06}
    .mc-heat-half-ko{background:linear-gradient(135deg,#dcf4e6 50%,#fce6e5 50%);color:#af2525}
    .mc-heat-half-vide{background:linear-gradient(135deg,#dcf4e6 50%,#e3e5e8 50%);color:#af2525}
    @media(max-width:540px){.mc-heat{border-spacing:2px;font-size:.74rem}
      .mc-heat th,.mc-heat td{padding:6px 3px}.mc-heat td{min-width:24px}}
    </style><div class='mc-heat-wrap' role='region' aria-label='Répartition des réponses par exercice'>
    <table class='mc-heat'><thead><tr><th scope='col'>Exercice</th>""" + titres + "</tr></thead><tbody>" + "".join(lignes) + "</tbody></table></div>"


def lignes_par_notion(vues, chapitre, niveau):
    """[(notion, {"bonnes", "total"})] dans l'ordre du cours.

    Chapitre 1, N1-N5 (demande d'Amor du 21/12/2026) : les notions du niveau
    pas encore travaillées apparaissent aussi, avec 0/0.
    """
    from mathicap_adaptatif import notions_attendues
    attendues = notions_attendues(chapitre, niveau) or []
    if niveau == 6 and chapitre in chapitres.CHAPITRES:
        attendues = list(chapitres.CHAPITRES[chapitre].parties)
    vide = {"bonnes": 0, "total": 0}
    lignes = [(nom, vues.get(nom, vide)) for nom in attendues]
    lignes += [(nom, v) for nom, v in sorted(vues.items()) if nom not in attendues]
    return lignes


def lignes_defis(defis):
    """Une ligne par Défi de passage : date, niveau, score, résultat, notions ratées."""
    from mathicap_adaptatif import SEUIL_DEFI, _jour_local
    lignes = []
    for p in sorted(defis, key=lambda x: x.get("date") or "", reverse=True):
        qs = p.get("questions_pedagogiques") or []
        bonnes = sum(bool(q["bonne"]) for q in qs)
        ratees = []
        for q in qs:
            if not q["bonne"]:
                nom = ((q.get("competences") or [None])[0] if p["niveau"] <= 2
                       else q.get("notion"))
                if nom and nom not in ratees:
                    ratees.append(nom)
        jour = _jour_local(p.get("date"))
        lignes.append({
            "Date": f"{jour[8:10]}/{jour[5:7]}" if jour else "—",
            "Niveau": p["niveau"],
            "Score": f"{bonnes}/{len(qs)}",
            "Résultat": "Réussi" if qs and bonnes >= SEUIL_DEFI * len(qs) else "Pas encore",
            "Notions ratées": ", ".join(ratees) or "—",
        })
    return lignes


def html_lignes(lignes):
    """Tableau simple à partir de dictionnaires : toutes les colonnes restent visibles.

    Le texte passe à la ligne au lieu de pousser « Réussite » et « Erreurs »
    hors d'un écran de téléphone (Amor, 27/12/2026).
    """
    if not lignes:
        return ""
    colonnes = list(lignes[0])

    def cellule(nom, valeur, premiere):
        texte = escape(str(valeur))
        if premiere:
            return f"<th scope='row'>{texte}</th>"
        court = " class='mc-court'" if len(str(valeur)) <= 8 else ""
        return f"<td{court}>{texte}</td>"

    tete = "".join(f"<th scope='col'>{escape(c)}</th>" for c in colonnes)
    corps = "".join(
        "<tr>" + "".join(cellule(c, ligne.get(c, ""), i == 0)
                         for i, c in enumerate(colonnes)) + "</tr>"
        for ligne in lignes)
    return """
    <style>
    .mc-tab-wrap{overflow-x:auto;width:100%;margin:4px 0 10px}
    .mc-tab{border-collapse:collapse;width:100%;font-size:.9rem;color:#253a51}
    .mc-tab th,.mc-tab td{padding:8px 9px;border-bottom:1px solid #dfe6ee;
      text-align:left;vertical-align:top;font-weight:400;overflow-wrap:break-word}
    .mc-tab thead th{background:#f3f6fa;color:#47617a;font-weight:650;font-size:.8rem}
    .mc-tab .mc-court{white-space:nowrap}
    @media(max-width:540px){.mc-tab{font-size:.82rem}
      .mc-tab thead th{font-size:.72rem}.mc-tab th,.mc-tab td{padding:7px 5px}}
    </style><div class='mc-tab-wrap'><table class='mc-tab'><thead><tr>""" + (
        tete + "</tr></thead><tbody>" + corps + "</tbody></table></div>")


def _tableau(st, lignes):
    st.html(html_lignes(lignes))


def resultats_par_serie(points):
    """{id de série: (questions justes, questions comptées)}, comme dans le bilan."""
    resultats = {}
    for p in points:
        questions = p.get("questions_pedagogiques") or []
        bonnes, total = resultats.get(p.get("serie_id"), (0, 0))
        resultats[p.get("serie_id")] = (
            bonnes + sum(bool(q["bonne"]) for q in questions), total + len(questions))
    return {k: v for k, v in resultats.items() if v[1]}


def resultats_series_affichees(st, eleve_id, fiches):
    """Résultat de chaque série, sans nouvelle lecture : le bilan vient de lire."""
    memo = st.session_state.get("_mc_heat_cache")
    if not isinstance(memo, dict) or memo.get("compte") != eleve_id:
        return {}
    try:
        return resultats_par_serie(calculer_bilan(fiches, memo["lignes"])["points"])
    except Exception:
        return {}  # Le résultat est un complément : la liste doit toujours s'afficher.


def afficher_tableau_series(st, client, eleve_id, series_filtrees, suivi_defis=None):
    """Affichage automatique dans Mes séries, après les filtres, avant la liste.

    `suivi_defis` : mathicap_defi.suivi_par_chapitre."""
    st.markdown("#### Mon bilan de compétences")
    st.caption("Tes premières réponses, avant vérification ou consultation de la correction · niveaux 1 à 9")
    memo = st.session_state.get("_mc_heat_cache")
    import time
    if (not isinstance(memo, dict)
            or memo.get("compte") != eleve_id
            or memo.get("jeton") != st.session_state.get("jeton_persistant")
            or time.monotonic() - memo.get("lu_a", -9999) > 60):
        try:
            lignes = charger_evenements(client, eleve_id)
        except Exception:
            st.info("Le tableau des réponses est momentanément indisponible.")
            return
        st.session_state["_mc_heat_cache"] = {
            "compte": eleve_id, "jeton": st.session_state.get("jeton_persistant"),
            "lu_a": time.monotonic(), "lignes": lignes,
        }
    else:
        lignes = memo["lignes"]
    bilan = calculer_bilan(series_filtrees, lignes)
    if not bilan["points"]:
        if bilan["a_terminer"]:
            nb = len(bilan["a_terminer"])
            st.info(f"{nb} problème{'s' if nb > 1 else ''} à terminer : complète les "
                    "cases vides et vérifie pour voir ton bilan.")
            return
        st.info("Pas encore de vérification autonome complète pour ces filtres. "
                "Les anciennes tentatives ne sont pas reconstituées.")
        return
    # La sélection de la tranche ne change jamais le groupe diagnostiqué.
    points = bilan["points"]
    somme = resumer_questions(points)
    groupes = analyser_bilan(points, bilan["a_terminer"])
    groupe_unique = groupes[0] if len(groupes) == 1 else None
    suivi = (suivi_defis or {}).get(groupe_unique["chapitre"], {}) if groupe_unique else {}
    obligations_defi, etats_defi = suivi.get("obligations"), suivi.get("etats")
    taux = _pourcentage(somme["questions_bonnes"], somme["questions"])

    # Trois indicateurs faciles à comprendre, avec leurs dénominateurs.
    # Sur téléphone, ils restent côte à côte (style mc_bilan_indicateurs, app.py).
    with st.container(key="mc_bilan_indicateurs"):
        col_score, col_finale, col_volume = st.columns(3, gap="small")
    if groupe_unique and groupe_unique["niveau"] <= NIVEAU_MAX_AVANT_CORRECTION:
        # N1-N5 (20/12/2026) : relier travail, évaluation et consultation.
        travailles, consultes = _activite_n1_n5(
            series_filtrees, lignes, groupe_unique["chapitre"],
            groupe_unique["niveau"])
        with col_score:
            st.metric("Questions réussies", f"{taux} %")
            st.caption(f"{somme['questions_bonnes']}/{somme['questions']} questions")
        with col_finale:
            st.metric("Exercices évalués", str(len(points)))
            nb_defis = sum(1 for p in points if p.get("defi"))
            st.caption(f"sur {travailles} travaillé{'s' if travailles > 1 else ''}"
                       + (f" · dont {nb_defis} Défi{'s' if nb_defis > 1 else ''}" if nb_defis else ""))
        with col_volume:
            st.metric("Correction consultée", str(consultes))
            st.caption(("exercices" if consultes > 1 else "exercice") + ", avant la vérification")
    else:
        with col_score:
            st.metric("Questions réussies", f"{taux} %")
            st.caption(f"{somme['questions_bonnes']}/{somme['questions']} questions notées")
    if groupe_unique and groupe_unique["niveau"] <= NIVEAU_MAX_AVANT_CORRECTION:
        pass
    elif groupe_unique:
        # N6-N9 (25/12/2026) : le conseil porte sur les derniers problèmes.
        from mathicap_problemes import problemes_conseil
        nb_conseil = problemes_conseil(groupe_unique["niveau"])
        recents = groupe_unique["recents"]
        nb_points = len(groupe_unique["points"])
        with col_finale:
            st.metric(f"{nb_conseil} derniers problèmes",
                      f"{_pourcentage(recents['questions_bonnes'], recents['questions'])} %"
                      if nb_points >= nb_conseil and recents["questions"] else "—")
            st.caption(f"{recents['questions_bonnes']}/{recents['questions']} questions"
                       if nb_points >= nb_conseil
                       else f"{nb_points} problème{'s' if nb_points > 1 else ''} sur "
                            f"{nb_conseil} pour l'instant")
        with col_volume:
            st.metric("Problèmes évalués", str(nb_points))
            reste = groupe_unique["a_terminer"]
            st.caption(f"{reste} à terminer" if reste else "du niveau sélectionné")
    else:
        with col_finale:
            st.metric("Questions notées", str(somme["questions"]))
            st.caption("Parties évaluables automatiquement")
        with col_volume:
            st.metric("Exercices évalués", str(len(points)))
            st.caption("Premières vérifications autonomes")

    # Le conseil doit être visible AVANT les longs tableaux explicatifs.
    if len(groupes) == 1:
        g = groupes[0]
        stats = g["stats"]
        constat, interpretation, proposition = conseil_argumente(g)
        from mathicap_defi import proposition_avec_obligations, proposition_niveau
        proposition = proposition_avec_obligations(g, proposition, obligations_defi)
        proposition = proposition_niveau(g, proposition, etats_defi)
        from mathicap_defi import interpretation_niveau
        interpretation = interpretation_niveau(g, interpretation, etats_defi)
        with st.container(border=True):
            st.markdown("##### Mon conseil pour progresser")
            st.write(proposition)
            st.caption(interpretation)
    elif len(groupes) > 1:
        with st.container(border=True):
            st.markdown("##### Mon conseil pour progresser")
            st.write("Les résultats sont analysés séparément par chapitre et par niveau. "
                     "Choisis un chapitre et un niveau dans les filtres pour recevoir "
                     "un conseil personnalisé.")
        _tableau(st, [
            {
                "Chapitre": grp["chapitre"],
                "Niveau": grp["niveau"],
                "Questions évaluées": grp["stats"]["questions"],
                "Réussite": (f"{_pourcentage(grp['stats']['questions_bonnes'], grp['stats']['questions'])} %"
                            if grp["taux"] is not None else "—"),
                "Conseil": "Dernier niveau réussi" if (
                    grp["niveau"] == 9
                    and grp["statut"] == "progression_envisageable") else {
                    "echantillon_insuffisant": "Continuer à s'entraîner",
                    "verification_humaine_necessaire": "Vérifier les réponses rédigées",
                    "progression_sous_reserve_redaction": "Passage envisageable, rédaction à vérifier",
                    "a_consolider": "Consolider",
                    "a_completer": "Bon taux, niveau à compléter",
                    "defi_reussi": "Défi réussi",
                    "analyse_incomplete": "Données à compléter",
                    "encourageant": "Résultats encourageants",
                    "progression_envisageable": "Passage envisageable",
                }.get(grp["statut"], "À suivre"),
            } for grp in groupes
        ])

    # L'action conseillée suit le conseil ; tout le détail est replié pour que
    # la liste des séries reste proche (Amor, 27/12/2026).
    demande = (_action_conseillee(st, groupe_unique, obligations_defi, etats_defi)
               if groupe_unique else None)
    with st.expander("📊 Voir le détail de mon bilan", expanded=False):
        _afficher_detail(st, eleve_id, bilan, somme, taux, groupe_unique)
    return demande


def _afficher_detail(st, eleve_id, bilan, somme, taux, groupe):
    """Répartition des réponses, Défis, mode de calcul, points forts."""
    points = bilan["points"]
    # Défis de passage (22/12/2026) : tableau à part, pour ne pas créer de
    # colonnes vides (10 questions) dans la répartition des exercices.
    defis = [p for p in points if p.get("defi")]
    points_tableau = [p for p in points if not p.get("defi")]
    n1_n5 = _tous_n1_n5(points)
    selection, debut, fin = [], 0, 0
    if points_tableau:
        # Pagination visuelle, indépendante du calcul précédent.
        gauche, droite = st.columns([4, 1.5], gap="small")
        with gauche:
            st.markdown("##### Répartition de mes réponses")
            pluriel = "s" if len(points_tableau) > 1 else ""
            st.caption(f"{len(points_tableau)} exercice{pluriel} évalué{pluriel}, du plus récent au plus ancien"
                       + (" · les Défis sont dans « Mes Défis », plus bas" if defis else ""))
        with droite:
            selection, (debut, fin) = _tranche_choisie(st, eleve_id, points_tableau)
        st.html(_html_tableau(selection))
    if points_tableau and not n1_n5 and _une_colonne_par_question(points_tableau):
        st.caption(
            f"Lignes {debut + 1} à {fin} sur {len(points_tableau)} · "
            "✓ juste · × fausse · ○ vide, non réussie · — question absente ou "
            "illisible · 📖 réponse modifiée après l'ouverture de la correction "
            "(seule la réponse d'avant compte)."
        )
    elif points_tableau and n1_n5:
        st.caption(
            f"Lignes {debut + 1} à {fin} sur {len(points_tableau)} · "
            "✓ juste · × fausse · ○ vide, comptée fausse · case coupée : "
            "division euclidienne à moitié juste (comptée fausse) · — "
            "illisible, non comptée · 📖 réponse modifiée après l'ouverture de la "
            "correction (seule la réponse d'avant compte)."
        )
    elif points_tableau:
        st.caption(
            f"Lignes {debut + 1} à {fin} sur {len(points_tableau)} · "
            "✓ correcte · × incorrecte · — champ absent. "
            "C1, C2… désignent les champs de réponse, pas nécessairement des questions distinctes."
        )
    if defis:
        st.markdown("##### Mes Défis")
        _tableau(st, lignes_defis(defis))
    details = [p for p in selection + defis if isinstance(p.get("detail"), dict)]
    if details:
        with st.expander("Voir le détail d'un exercice", expanded=False):
            choix = st.selectbox(
                "Exercice", list(range(len(details))),
                format_func=lambda i: (f"N{details[i]['niveau']} · S{details[i]['serie']}"
                                       + (" · Défi" if details[i].get("defi")
                                          else f" · Ex{details[i]['numero']}")
                                       + (" 📖" if modifie_apres_correction(details[i]) else "")),
                # Une clé par liste : sinon, après un changement de filtre, le nom
                # de l'ancien exercice reste affiché (vu le 27/12/2026).
                key=(f"mc_bilan_detail_{eleve_id}_{len(details)}_"
                     f"{details[0].get('code_reprise')}_{details[0]['numero']}"))
            _tableau(st, lignes_detail(details[choix]["detail"]))
            st.caption("Réponse comptée : ta première réponse, vérifiée avant "
                       "l'ouverture de la correction. Ta réponse actuelle peut "
                       "avoir été modifiée ensuite : elle ne change pas le bilan.")
    if n1_n5:
        illisibles = sum(1 for p in points for r in p["questions"] if r is None)
        with st.expander("Comment sont calculés mes résultats ?", expanded=False):
            st.caption(
                f"{somme['questions_bonnes']} questions justes sur "
                f"{somme['questions']} ({taux} %), sur {len(points)} exercice{'s' if len(points) > 1 else ''}.")
            st.caption(
                "Comptée : la première réponse de chaque case, si elle a été "
                "vérifiée avant l'ouverture de la correction. Une case encore "
                "vide quand tu ouvres la correction compte fausse.")
            non_comptes = []
            if bilan["exclus"]:
                non_comptes.append(f"{bilan['exclus']} exercice{'s' if bilan['exclus'] > 1 else ''} d'anciennes séries")
            if illisibles:
                non_comptes.append(f"{illisibles} réponse{'s illisibles' if illisibles > 1 else ' illisible'}")
            if non_comptes:
                st.caption("Non comptées : " + " ; ".join(non_comptes) + ".")
    else:
        with st.expander("Comment sont calculés mes résultats ?", expanded=False):
            st.write(
                "Le pourcentage principal compte les **questions pédagogiques** : "
                "une question à plusieurs champs n'est réussie que si tous "
                "ses champs évaluables sont corrects."
            )
            st.caption(
                f"Questions : {somme['questions_bonnes']}/{somme['questions']} correctes "
                f"({taux} %). Champs de réponse : {bilan['bonnes']}/{bilan['total']} "
                f"corrects ({_pourcentage(bilan['bonnes'], bilan['total'])} %). "
                "Ces résultats portent sur tous les exercices des filtres, "
                "quelle que soit la tranche affichée."
            )
            st.caption(
                "Comptée : la première réponse à chaque question, si elle a été "
                "vérifiée avant l'ouverture de la correction. Un problème incomplet "
                "attend d'être terminé ; si tu ouvres la correction avant, les cases "
                "vides comptent comme non réussies.")
            st.caption(
                "Le conseil porte sur tes derniers problèmes : 5 au niveau 6, 4 aux "
                "niveaux 7 à 9. La dernière question doit être réussie dans tous ces "
                "problèmes, sauf un au plus. Une case laissée "
                "vide après une question ratée n'est pas signalée comme une difficulté.")
            if bilan["exclus"]:
                st.caption("Dans les anciennes séries, les problèmes incomplets ou "
                           "ouverts à la correction ne sont pas comptés.")

    if groupe:
        _afficher_points_forts(st, groupe)


def _afficher_points_forts(st, g):
    """Réussite par opération, type de tâche, étape ou notion."""
    stats = g["stats"]
    st.markdown("##### Mes points forts et difficultés")
    if stats["competences"]:
        operations = g["niveau"] <= 2
        fiche = chapitres.CHAPITRES.get(g["chapitre"])
        mot = fiche.mot_competence if fiche else "opération"
        colonne = mot.capitalize() if operations else "Type de tâche"
        st.markdown(f"**Réussite par {mot}**" if operations
                    else "**Types de tâches mathématiques**")
        _tableau(st, [
            {colonne: nom,
             "Réussite": f"{v['bonnes']}/{v['total']}",
             "Erreurs": v["total"] - v["bonnes"]}
            for nom, v in lignes_par_notion(
                stats["competences"], g["chapitre"], g["niveau"])
        ])
        st.caption("Ce tableau indique où apparaissent les erreurs ; "
                   "il ne permet pas, à lui seul, d'en connaître la cause.")
    if g["niveau"] >= 7 and stats["etapes"]:
        st.markdown("**Réussite selon l'étape du problème**")
        ordre = ("Début du problème", "Étapes intermédiaires", "Résolution finale")
        _tableau(st, [
            {"Étape": label,
             "Réussite": f"{stats['etapes'][label]['bonnes']}/{stats['etapes'][label]['total']}",
             "Erreurs": stats["etapes"][label]["total"] - stats["etapes"][label]["bonnes"]}
            for label in ordre if label in stats["etapes"]
        ])
        vides = sum(bool(q.get("hors_difficulte")) for p in g["points"]
                    for q in p.get("questions_pedagogiques") or [])
        if vides:
            st.caption(texte_vides_hors_tableaux(vides))
    elif stats["notions"] and not (g["niveau"] <= 2 and stats["competences"]):
        # N1-N2 : le tableau des opérations, plus précis, suffit (20/12/2026).
        st.markdown("**Réussite selon la notion travaillée**")
        _tableau(st, [
            {"Notion": nom, "Réussite": f"{v['bonnes']}/{v['total']}",
             "Erreurs": v["total"] - v["bonnes"]}
            for nom, v in lignes_par_notion(
                stats["notions"], g["chapitre"], g["niveau"])
        ])

    if stats["problemes_redaction_manquante"]:
        st.caption(
            f"Rédactions : {stats['problemes_redaction_manquante']} problème(s) "
            "ont encore une rédaction vide dans les réponses enregistrées. "
            "Elles ne sont pas évaluées automatiquement et ne retirent aucun point."
        )
    if stats["problemes_avec_texte_libre"]:
        with st.expander("Détail des réponses rédigées", expanded=False):
            st.caption(
                f"Parmi les exercices évalués : {stats['problemes_sans_redaction']} "
                "sans rédaction, "
                f"{stats['problemes_redaction_renseignee']} avec rédaction "
                "actuellement renseignée et "
                f"{stats['problemes_redaction_manquante']} avec rédaction "
                "non renseignée dans les sauvegardes. "
                "Une rédaction complétée n'est jamais comptée automatiquement "
                "comme correcte et son état au premier contrôle est inconnu."
            )
    if stats["sans_numerotation"] and g["niveau"] >= 7:
        st.caption("Certaines séries ne précisent pas la numérotation des "
                   "questions : aucune compétence finale n'est inférée pour elles.")
    if g["apres"]["questions"]:
        avant, apres = g["avant"], g["apres"]
        st.caption("Comparaison indicative : exercices habituels / entraînement "
                   "ciblé du même niveau (échantillons et modèles potentiellement différents).")
        _tableau(st, [
            {"Période": "Hors entraînement ciblé",
             "Questions": avant["questions"],
             "Réussite": (f"{_pourcentage(avant['questions_bonnes'], avant['questions'])} %"
                         if avant["questions"] else "—")},
            {"Période": "Entraînement ciblé",
             "Questions": apres["questions"],
             "Réussite": (f"{_pourcentage(apres['questions_bonnes'], apres['questions'])} %"
                         if apres["questions"] else "—")},
        ])


def _action_conseillee(st, g, obligations_defi, etats_defi):
    """Bouton d'entraînement proposé ; renvoie la demande après un clic."""
    from mathicap_clic import bouton  # import tardif : module lisible sans Streamlit
    restantes = (obligations_defi or {}).get(g["niveau"])
    if g["statut"] == "defi_reussi" and restantes:
        # Notion ratée à deux Défis : l'entraînement obligatoire se lance
        # aussi d'ici (audit du 23/12).
        noms = ", ".join(f"« {n} »" for n in restantes)
        if bouton(f"M'entraîner sur {noms}",
                  key=f"mathicap_defi_obligation_{g['niveau']}", type="primary"):
            return {"defi_obligation": True, "chapitre": g["chapitre"], "niveau": g["niveau"],
                    "notions": list(restantes)}
        return None
    etat = (etats_defi or {}).get(g["niveau"])
    if (etat and not etat["dernier"]["reussi"] and etat["restantes"]
            and not etat["rattrape"] and g["statut"] != "defi_reussi"):
        # Dernier Défi raté (rattrapage, 2e échec de suite…) : l'entraînement
        # sur ses notions se lance aussi d'ici (test d'Amor du 23/12 : le
        # bouton sous le Défi disparaît quand on replie la série).
        noms = ", ".join(f"« {n} »" for n in etat["restantes"])
        # Un seul bouton d'entraînement (test d'Amor du 24/12) : celui du
        # Défi, qui compte pour le rattraper ; pas de second bouton ciblé.
        st.caption(f"Entraînement après le Défi niveau {g['niveau']} : exercices "
                   f"mélangés sur {noms}.")
        if bouton(f"M'entraîner sur {noms}",
                  key=f"mathicap_defi_avant_{g['niveau']}", type="primary"):
            d = etat["dernier"]
            return {"defi_obligation": True, "chapitre": g["chapitre"], "niveau": g["niveau"],
                    "notions": list(etat["restantes"]), "defi_reussi": False,
                    "score": [d.get("bonnes"), d.get("total")]}
        return None
    cible = g["cible"]
    # Audit du 23/12 : le bouton reste proposé quand une difficulté répétée
    # existe, même après un Défi réussi (sinon message contradictoire).
    if (cible and g["statut"] in ("a_consolider", "echantillon_insuffisant",
                                  "defi_reussi", "encourageant", "a_completer",
                                  "progression_envisageable")
            and cible["chapitre"] in chapitres.CHAPITRES):
        # N1-N5 (demande d'Amor du 23/12/2026) : 3 exercices mélangés dont
        # les questions portent sur toutes les notions à retravailler.
        from mathicap_adaptatif import _nom_difficulte
        tri = sorted(g["difficultes"], key=lambda x: not x.get("bloquante", True))
        notions = list(dict.fromkeys(_nom_difficulte(x) for x in tri))
        if 1 <= g["niveau"] <= 5 and notions:
            st.caption("Exercices ciblés : 3 exercices du niveau " + str(g["niveau"])
                       + " sur " + ", ".join(f"« {n} »" for n in notions)
                       + ". Ils permettront une nouvelle première vérification autonome.")
        elif g["niveau"] == 6:
            st.caption(f"Exercices ciblés : 3 problèmes du niveau 6 sur « {notions[0]} ». "
                       "Ils compteront dans ton bilan.")
        else:
            st.caption(f"Exercices ciblés : 3 problèmes différents du niveau {g['niveau']}, "
                       "avec un raisonnement proche de celui à retravailler. "
                       "Ils compteront dans ton bilan.")
        if bouton("Générer 3 exercices pour m'améliorer",
                  key=f"mathicap_entrainement_adaptatif_{g['niveau']}",
                  type="primary"):
            return dict(cible, notions=notions) if 1 <= g["niveau"] <= 5 else cible
    elif g["difficultes"]:
        st.caption("Pour retravailler cette notion, crée une nouvelle série "
                   "au même niveau.")
    return None
