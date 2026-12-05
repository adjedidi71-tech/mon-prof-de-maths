"""Aperçu des 47 nouveaux modèles (non branchés à l'appli), 2 exemples
corrigés par modèle. Usage, depuis la racine du dépôt :
    python docs/production/enrichissement_n1n6_20261205/generer_apercu.py
"""
import pathlib
import random
import sys

RACINE = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
import banque_n1_n6 as b  # noqa: E402
import banque_n1_n6_enrichissement as e  # noqa: E402

PARTIES = {"PRI": "Priorités", "DEC": "Décimaux", "DIV": "Division par un décimal",
           "EUC": "Division euclidienne", "DIS": "Distributivité"}
ANCIENS = {"PRI": b.GABARITS_CALCUL_PRIORITES, "DEC": b.GABARITS_CALCUL_DECIMAUX,
           "DIV": b.GABARITS_CALCUL_DIVISION_DECIMAL, "EUC": b.GABARITS_CALCUL_EUCLIDIENNE,
           "DIS": b.GABARITS_CALCUL_DISTRIBUTIVITE}


def reponse(valeur):
    if isinstance(valeur, tuple):
        return f"quotient {b._fr(valeur[0])}, reste {b._fr(valeur[1])}"
    return b._fr(valeur)


lignes = ["# Aperçu — 47 nouveaux modèles N1 à N6 (à vérifier avant validation)", "",
          "Ces modèles ne sont pas encore dans l'appli. Pour chacun : 2 exemples tirés au "
          "hasard, avec la réponse attendue et la correction affichée à l'élève.", ""]
for niveau in range(1, 6):
    total = sum(len(ANCIENS[p][niveau]) + len(e.NOUVEAUX_CALCULS[p].get(niveau, {})) for p in PARTIES)
    lignes += [f"## Niveau {niveau} — {total} modèles après ajout", ""]
    for code, nom in PARTIES.items():
        nouveaux = e.NOUVEAUX_CALCULS[code].get(niveau, {})
        if not nouveaux:
            continue
        lignes += [f"### {nom}", "",
                   "Modèles existants : " + " ; ".join(
                       (g.__doc__ or "").strip().splitlines()[0] for g in ANCIENS[code][niveau].values()), ""]
        for ident, gabarit in nouveaux.items():
            lignes.append(f"**{ident}** — {(gabarit.__doc__ or '').strip().splitlines()[0]}")
            lignes.append("")
            for graine in (1, 2):
                random.seed(graine)
                expr, valeur, correction = gabarit(graine + 1)
                lignes.append(f"- {expr} → **{reponse(valeur)}**  ")
                lignes.append(f"  Correction : {correction}")
            lignes.append("")
lignes += ["## Niveau 6 — 25 problèmes après ajout", ""]
for code, gabarits in e.NOUVEAUX_PROBLEMES.items():
    for ident, gabarit in gabarits.items():
        lignes += [f"### {ident} — {PARTIES[code]} : {(gabarit.__doc__ or '').strip()}", ""]
        for graine in (1, 2):
            random.seed(graine)
            enonce, correction, champs = gabarit()
            lignes += [f"**Exemple {graine}**", "", "```", enonce, "```", "",
                       "Réponses attendues : " + " ; ".join(
                           (f"{c['libelle']} = {b.montant_fr(c['attendu'])} €" if c["unite"] == "€" else
                            f"{c['libelle']} = {b._fr(c['attendu'])}" + (f" {c['unite']}" if c["unite"] else ""))
                           for c in champs), "", "Correction :", "", "```", correction, "```", ""]
sortie = pathlib.Path(__file__).with_name("APERCU.md")
sortie.write_text("\n".join(lignes), encoding="utf-8")
print(sortie)
