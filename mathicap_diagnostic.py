"""MathiCap - projet 2, lot 1 : premier événement pédagogique immuable.

Aucun impact sur les scores visibles et les variantes du projet 1.
La base PostgreSQL fait respecter l'unicité atomique.
"""

MARQUEUR = "__mc_diag_actif_v1"

from mathicap_saisie import (bilan_champs, bilan_champs_historique,
                             lire_nombre, valeur_renseignee)


def premier_bilan(exercice, reponses, *, historique=False):
    """Score du 1er clic, selon la règle commune de mathicap_saisie.

    Une vérification partielle est enregistrée, mais n'est PAS autonome.
    Les textes libres n'entrent jamais dans le dénominateur. Une saisie
    illisible n'est ni juste ni fausse : le bilan n'est pas complet (l'appli
    bloque d'ailleurs la vérification avant tout enregistrement).
    `historique=True` relit un événement enregistré avant le 2/12/2026
    avec la règle de l'époque, sans le recalculer.
    """
    if not isinstance(exercice, dict):
        return None
    attendu_simple = exercice.get("reponse_attendue")
    if attendu_simple is not None:
        valeur = reponses.get("valeur") if isinstance(reponses, dict) else None
        if not valeur_renseignee(valeur):
            return {"bonnes": 0, "total": 1, "complet": False, "reponses": {}}
        if historique:
            correcte = valeur == attendu_simple
        else:
            statut, nombre = lire_nombre(valeur)
            if statut != "valide":
                return {"bonnes": 0, "total": 1, "complet": False, "reponses": {}}
            correcte = abs(nombre - float(attendu_simple)) < 1e-6
        return {
            "bonnes": int(correcte), "total": 1, "complet": True,
            "reponses": {"valeur": valeur},
        }
    champs = [c for c in (exercice.get("champs_reponse") or [])
              if isinstance(c, dict) and c.get("type") != "texte_libre"]
    if not champs:
        return None
    saisies = reponses.get("champs", {}) if isinstance(reponses, dict) else {}
    if not isinstance(saisies, dict):
        saisies = {}
    copies = {c.get("id"): saisies.get(c.get("id")) for c in champs if c.get("id")}
    bilan = (bilan_champs_historique if historique else bilan_champs)(champs, copies)
    return {"bonnes": bilan["bonnes"], "total": bilan["total"],
            "complet": bilan["complet"], "reponses": copies}


def enregistrer_premier_evenement(client, eleve_id, code_reprise, numero,
                                evenement, exercice, reponses=None):
    """PostgREST RPC à INSERT ... ON CONFLICT DO NOTHING, première action unique.

    L'application appelle ceci AVANT de donner une aide ou un retour correctif.
    Si la RPC échoue, lever : on ne doit pas exposer le corrigé sans trace.
    """
    if evenement not in ("correction", "verification"):
        raise ValueError("Type d'événement pédagogique inconnu")
    bilan = premier_bilan(exercice, reponses or {}) if evenement == "verification" else None
    if evenement == "verification" and bilan is None:
        return None  # Exercice purement rédigé, non noté automatiquement.
    data = client.rpc("mc_diagnostic_premiere_action_v1", {
        "p_eleve_id": eleve_id,
        "p_code_reprise": code_reprise,
        "p_numero_exercice": int(numero),
        "p_evenement": evenement,
        "p_complet": bool(bilan["complet"]) if bilan else False,
        "p_bonnes": int(bilan["bonnes"]) if bilan else None,
        "p_total": int(bilan["total"]) if bilan else None,
        "p_reponses": bilan["reponses"] if bilan else {},
    }).execute().data
    if not isinstance(data, dict) or data.get("statut") not in ("verification", "correction"):
        raise RuntimeError("Enregistrement du diagnostic non confirmé")
    return data


def charger_indicateurs_autonomes(client, eleve_id):
    """Lecture filtrée par élève, côté serveur uniquement, sans exposer les réponses.

    Pagination explicite pour ne pas tronquer silencieusement les statistiques
    lorsque Supabase dépasse sa limite de lignes retournées.
    """
    if not eleve_id:
        raise ValueError("Élève non connecté")
    lignes = []
    pas = 500
    for page in range(100):
        debut = page * pas
        resultat = (
            client.table("mathicap_diagnostic_premiers")
            .select("chapitre,niveau,evenement,complet,bonnes,total,enregistre_le")
            .eq("eleve_id", eleve_id)
            .order("enregistre_le", desc=True)
            .range(debut, debut + pas - 1)
            .execute()
        )
        lot = resultat.data
        if not isinstance(lot, list):
            raise RuntimeError("Lecture du diagnostic non confirmée")
        lignes.extend(lot)
        if len(lot) < pas:
            return lignes
    raise RuntimeError("Trop de résultats pour calculer un diagnostic complet")


def resumer_indicateurs_autonomes(lignes):
    """Agrège les QUESTIONS, pas les séries ; n'infère aucune aide passée.

    Les premières actions de correction et les vérifications incomplètes sont
    hors score. Les données anciennes ne figurent pas dans cette table.
    """
    resume = {
        "bonnes": 0, "total": 0, "exercices_autonomes": 0,
        "consultation_avant_verification": 0,
        "verifications_partielles": 0,
        "groupes": [],
    }
    groupes = {}
    for ligne in lignes:
        if not isinstance(ligne, dict):
            continue
        evenement = ligne.get("evenement")
        if evenement == "correction":
            resume["consultation_avant_verification"] += 1
            continue
        if evenement != "verification":
            continue
        if ligne.get("complet") is not True:
            resume["verifications_partielles"] += 1
            continue
        bonnes, total = ligne.get("bonnes"), ligne.get("total")
        chapitre, niveau = ligne.get("chapitre"), ligne.get("niveau")
        if (type(bonnes) is not int or type(total) is not int
                or not 0 <= bonnes <= total or total <= 0
                or not isinstance(chapitre, str) or not chapitre.strip()
                or type(niveau) is not int or not 1 <= niveau <= 9):
            continue
        resume["bonnes"] += bonnes
        resume["total"] += total
        resume["exercices_autonomes"] += 1
        cle = (chapitre.strip(), niveau)
        if cle not in groupes:
            groupes[cle] = {
                "chapitre": chapitre.strip(), "niveau": niveau,
                "bonnes": 0, "total": 0, "exercices_autonomes": 0,
            }
        groupes[cle]["bonnes"] += bonnes
        groupes[cle]["total"] += total
        groupes[cle]["exercices_autonomes"] += 1
    resume["groupes"] = [groupes[k] for k in sorted(groupes, key=lambda k:(k[0].casefold(), k[1]))]
    return resume
