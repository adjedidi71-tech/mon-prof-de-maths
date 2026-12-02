"""Notification courte d'une saisie illisible (décision du 2 décembre 2026).

Case « d » : « Écris seulement un nombre, ou laisse la case vide. »
Case vide : « Réponse manquante » (inchangé). Même message pour l'exercice
principal et l'exercice similaire ; rien n'est compté.
"""
import ast
import pathlib
import random
import re
import unittest

import banque_priorites as banque
import mathicap_saisie as ms

RACINE = pathlib.Path(__file__).resolve().parent
APP = (RACINE / "app.py").read_text(encoding="utf-8")


class _FauxStreamlit:
    def __init__(self):
        self.avertissements = []

    def warning(self, texte):
        self.avertissements.append(texte)


def afficheur():
    arbre = ast.parse(APP)
    code = next(ast.get_source_segment(APP, n) for n in arbre.body
                if isinstance(n, ast.FunctionDef) and n.name == "_mc_afficher_saisies_invalides")
    faux = _FauxStreamlit()
    espace = {"st": faux, "message_saisie_invalide": ms.message_saisie_invalide}
    exec(code, espace)
    return espace["_mc_afficher_saisies_invalides"], faux


class TestNotification(unittest.TestCase):
    def test_message_court(self):
        for unite in ("€", "cristaux", "", None):
            message = ms.message_saisie_invalide({"unite": unite}, ms.FORMAT)
            self.assertEqual(message, "Écris seulement un nombre, ou laisse la case vide.")
        for motif in (ms.FORMAT, ms.AMBIGU, ms.UNITE):
            self.assertLessEqual(len(ms.message_saisie_invalide({"unite": "cristaux"}, motif)), 70)

    def test_case_vide_reste_reponse_manquante(self):
        champ = {"id": "r1", "type": "nombre", "attendu": 3, "unite": "€"}
        self.assertEqual(ms.saisies_invalides([champ], {"r1": ""}), [])
        self.assertEqual(ms.saisies_invalides([champ], {"r1": "d"}), [(champ, ms.FORMAT)])
        self.assertIn("Réponse manquante", APP)

    def test_meme_message_principal_et_similaire(self):
        # Les deux boutons passent par la même détection et le même affichage.
        appels = re.findall(r"_mc_afficher_saisies_invalides\(invalides\)", APP)
        self.assertEqual(len(appels), 2)
        self.assertEqual(APP.count("saisies_invalides(exercice"), 2)
        afficher, faux = afficheur()
        random.seed(31)
        for d, cap in {1: 26, 2: 24, 3: 26}.items():
            for ex in banque.generer_exercices_priorites(d, cap):
                champs = ex["champs_reponse"]
                saisies = {c["id"]: "d" for c in champs if c["type"] == "nombre"}
                # Exercice principal et exercice similaire : mêmes champs, même saisie.
                for _ in range(2):
                    afficher(ms.saisies_invalides(champs, saisies))
                principal, similaire = faux.avertissements[-2:]
                with self.subTest(modele=ex["id"]):
                    self.assertEqual(principal, similaire)
                    self.assertTrue(principal.startswith("Rien n'a été compté"))
                    self.assertIn("Écris seulement un nombre, ou laisse la case vide.", principal)


if __name__ == "__main__":
    unittest.main()
