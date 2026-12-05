"""Audit complet du lot 5 (référentiel N1-N9) : les 5 parties du chapitre 1,
niveaux N1 à N6, après la fusion des lots 1 à 4.

Usage, depuis la racine du dépôt :
    python docs/production/audits/lot5_n1n6_20261204/audit_lot5.py

Partie A : relance des audits par gabarit des lots 2 et 4 (oracle : chaque
réponse est recalculée à partir du seul texte affiché ; 1 000 tirages par
gabarit). Le lot 2 couvre Priorités, Décimaux et Division par un décimal ;
le lot 4 couvre Division euclidienne et Distributivité.
Partie B : 1 000 exercices complets par partie et par niveau (30 cases),
contrôlés comme l'élève les voit. Écrit RESULTATS.md à côté du script.
"""
import pathlib
import random
import re
import subprocess
import sys

RACINE = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
import banque_n1_n6 as b  # noqa: E402
import mathicap_saisie as ms  # noqa: E402
import mathicap_unites as mu  # noqa: E402

TIRAGES = 1000
SORTIE = pathlib.Path(__file__).with_name("RESULTATS.md")
AUDITS = ("docs/production/audits/lot1_n1n6_20261202/audit_lot1_priorites.py",
          "docs/production/audits/lot2_n1n6_20261202/audit_lot2.py",
          "docs/production/audits/lot4_n6_20261203/audit_lot4.py")
PARTIES = dict(b.GENERATEURS_PAR_PARTIE)
MODELES = dict(zip(PARTIES, (
    (b.GABARITS_CALCUL_PRIORITES, b.GABARITS_PROBLEMES_PRIORITES),
    (b.GABARITS_CALCUL_DECIMAUX, b.GABARITS_PROBLEMES_DECIMAUX),
    (b.GABARITS_CALCUL_DIVISION_DECIMAL, b.GABARITS_PROBLEMES_DIVISION_DECIMAL),
    (b.GABARITS_CALCUL_EUCLIDIENNE, b.GABARITS_PROBLEMES_EUCLIDIENNE),
    (b.GABARITS_CALCUL_DISTRIBUTIVITE, b.GABARITS_PROBLEMES_DISTRIBUTIVITE),
)))

DEFAUTS = {
    "point décimal": r"\d\.\d", "tiret pour moins": r" - ", "résultat négatif": r"=\s*−",
    "plus de 2 décimales": r",\d{3,}", "milliers sans espace": r"(?<![\d,])\d{4,}",
    "montant ,00": r",00 €", "montant à 1 décimale": r"(?<![\d,])\d+,\d €",
}


def controler(ex, niveau, calculs_niveau=None):
    """Liste des anomalies d'un exercice complet."""
    pb = []
    champs = ex.get("champs_reponse") or []
    groupes = ms.groupes_questions(champs)
    if len(groupes) != 4:
        pb.append(f"{len(groupes)} questions au lieu de 4")
    if sorted({c.get("question") for c in champs}) != [1, 2, 3, 4]:
        pb.append("numéros de questions")
    if ex.get("reponse_attendue") is not None:
        pb.append("case unique number_input")
    for c in champs:
        v = c.get("attendu")
        if c.get("type") != "nombre":
            pb.append(f"type {c.get('type')}")
        if not isinstance(v, (int, float)) or v < 0:
            pb.append(f"réponse négative ou absente ({v})")
            continue
        if abs(v * 100 - round(v * 100)) > 1e-6:
            pb.append(f"plus de 2 décimales ({v})")
        if c.get("unite") and not mu.unite_connue(c["unite"]):
            pb.append(f"unité inconnue ({c['unite']})")
        if c.get("jumelle") and c["id"].endswith("_reste") and v == 0:
            pb.append("reste nul")
    for g in groupes:
        if len(g) == 2 and [c["id"].rsplit("_", 1)[-1] for c in g] != ["quotient", "reste"]:
            pb.append("cases jumelles mal formées")
    texte = ex.get("enonce", "") + "\n" + ex.get("correction", "")
    pb += [nom for nom, motif in DEFAUTS.items() if re.search(motif, texte)]
    if niveau <= 5:
        # Répartition (Amor, 5/12/2026) : tous les types d'opérations du niveau
        # sont présents dans chaque exercice.
        attendus = set(calculs_niveau) if calculs_niveau else set()
        presents = {c.get("gabarit") for c in champs}
        if attendus and len(presents) != min(len(attendus), 4):
            pb.append(f"{len(presents)} types d'opérations sur {len(attendus)}")
        lignes = [l for l in ex["enonce"].split("\n") if re.match(r"\d\. ", l)]
        if len(lignes) != len(set(l[3:] for l in lignes)):
            pb.append("deux calculs identiques")
    if len(ex.get("correction", "").split("\n\n")) != 4 and niveau == 6:
        pb.append("correction N6 sans 4 blocs")
    return pb


lignes = ["# Audit lot 5 — Chapitre 1, 5 parties, N1 à N6 (4 décembre 2026)", ""]
total = 0

lignes += ["## A. Audits par gabarit (oracle sur le texte affiché)", ""]
for chemin in AUDITS:
    resultat = subprocess.run([sys.executable, str(RACINE / chemin)], cwd=RACINE,
                              capture_output=True, text=True)
    derniere = (resultat.stdout.strip().splitlines() or ["(aucune sortie)"])[-1]
    ok = resultat.returncode == 0
    total += not ok
    lignes.append(f"- `{chemin}` : {'réussi' if ok else 'ÉCHEC'} — {derniere.split(' — ')[0].split('. Résultats')[0]}")
lignes += ["", "Le détail gabarit par gabarit est dans le RESULTATS.md de chaque audit.", ""]

lignes += ["## B. Exercices complets (1 000 par partie et par niveau)", "",
           "| Partie | Niveau | Modèles | Modèles vus | Énoncés différents | Anomalies |",
           "| --- | --- | --- | --- | --- | --- |"]
detail = []
for nom, generer in PARTIES.items():
    for niveau in range(1, 7):
        vus, enonces, anomalies = set(), set(), 0
        for i in range(TIRAGES):
            random.seed(i)
            ex = generer(niveau)
            enonces.add(ex["enonce"])
            if niveau == 6:
                vus.add(ex["id"])
            else:
                vus.update(c.get("gabarit") for c in ex["champs_reponse"])
            pb = controler(ex, niveau, MODELES[nom][0].get(niveau))
            if pb:
                anomalies += 1
                if len(detail) < 30:
                    detail.append(f"- {nom} N{niveau}, graine {i} : {', '.join(sorted(set(pb)))}")
        calculs, problemes = MODELES[nom]
        modeles = len(problemes) if niveau == 6 else len(calculs[niveau])
        if len(vus) != modeles:
            anomalies += 1
            detail.append(f"- {nom} N{niveau} : {len(vus)} modèles tirés sur {modeles}")
        if modeles < 3:
            anomalies += 1
            detail.append(f"- {nom} N{niveau} : moins de 3 modèles")
        total += anomalies
        lignes.append(f"| {nom} | N{niveau} | {modeles} | {len(vus)} | {len(enonces)} | {anomalies} |")
lignes += [""] + (detail or ["Aucune anomalie."]) + ["", f"**Total des anomalies : {total}.**", ""]

SORTIE.write_text("\n".join(lignes), encoding="utf-8")
print(f"Anomalies : {total} — {SORTIE}")
sys.exit(1 if total else 0)
