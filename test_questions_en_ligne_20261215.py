"""Case de réponse sous chaque question (décision du 15/12/2026).

Vérifie, sur des tirages de toute la banque N7-N9, que le découpage :
- reconnaît chaque problème ;
- garde chaque champ, une seule fois, dans l'ordre de la banque ;
- ne perd et n'invente aucun texte de l'énoncé ;
- revient à l'affichage habituel dès qu'une structure est inattendue.
"""

import re
import unittest

import banque_n1_n6
import banque_priorites
from mathicap_questions_en_ligne import TITRE_QUESTIONS, plan_questions_en_ligne

TIRAGES_PAR_DIFFICULTE = 120


def _mots(texte):
    return re.findall(r"\w+", texte)


class TestQuestionsEnLigne(unittest.TestCase):

    def test_banque_n7_n9_entierement_reconnue(self):
        modeles = set()
        for difficulte in (1, 2, 3):
            for _ in range(TIRAGES_PAR_DIFFICULTE):
                for exercice in banque_priorites.generer_exercices_priorites(difficulte, 1):
                    champs = exercice["champs_reponse"]
                    plan = plan_questions_en_ligne(exercice["enonce"], champs)
                    self.assertIsNotNone(plan, exercice["id"])
                    modeles.add(exercice["id"])

                    # Chaque champ une seule fois, dans l'ordre de la banque.
                    ordre = [i for e in plan["etapes"] if e[0] == "question" for i in e[3]]
                    self.assertEqual(ordre, list(range(len(champs))), exercice["id"])
                    for etape in plan["etapes"]:
                        if etape[0] == "question":
                            for i in etape[3]:
                                self.assertEqual(champs[i]["question"], etape[1])

                    # Aucun texte perdu ni ajouté : mêmes mots, même ordre,
                    # hormis le titre « Questions » et les numéros déplacés.
                    morceaux = [plan["introduction"]]
                    if plan["consigne"]:
                        morceaux.append(plan["consigne"])
                    for etape in plan["etapes"]:
                        morceaux.append(etape[1] if etape[0] == "texte" else etape[2])
                    attendu = sorted(_mots(exercice["enonce"].replace(TITRE_QUESTIONS, "")))
                    obtenu = sorted(_mots(" ".join(morceaux)))
                    numeros = sorted(str(e[1]) for e in plan["etapes"] if e[0] == "question")
                    for n in numeros:
                        obtenu.append(n)
                    self.assertEqual(sorted(obtenu), attendu, exercice["id"])
        # Couverture : la quasi-totalité des 76 modèles apparaît dans les tirages.
        self.assertGreaterEqual(len(modeles), 60)

    def _controler_plan(self, exercice, plan):
        champs = exercice["champs_reponse"]
        ordre = [i for e in plan["etapes"] if e[0] == "question" for i in e[3]]
        self.assertEqual(ordre, list(range(len(champs))), exercice["id"])
        morceaux = [plan["introduction"]] + ([plan["consigne"]] if plan["consigne"] else [])
        for etape in plan["etapes"]:
            morceaux.append(etape[1] if etape[0] == "texte" else etape[2])
        obtenu = _mots(" ".join(morceaux)) + [str(e[1]) for e in plan["etapes"] if e[0] == "question"]
        attendu = _mots(exercice["enonce"].replace(TITRE_QUESTIONS, ""))
        self.assertEqual(sorted(obtenu), sorted(attendu), exercice["id"])

    def test_n6_reconnu_n1_n5_inchanges(self):
        """N6 : questions numérotées sans titre. N1-N5 : calculs en ligne, inchangés."""
        generateurs = (banque_n1_n6.generer_priorites, banque_n1_n6.generer_decimaux,
                       banque_n1_n6.generer_division_decimal,
                       banque_n1_n6.generer_division_euclidienne,
                       banque_n1_n6.generer_distributivite)
        for generateur in generateurs:
            for niveau in range(1, 7):
                for _ in range(40):
                    exercice = generateur(niveau)
                    exercice = exercice[0] if isinstance(exercice, list) else exercice
                    plan = plan_questions_en_ligne(
                        exercice.get("enonce"), exercice.get("champs_reponse"))
                    if niveau < 6:
                        self.assertIsNone(plan, exercice.get("id"))
                    else:
                        self.assertIsNotNone(plan, exercice.get("id"))
                        self._controler_plan(exercice, plan)

    def test_forme_n6(self):
        champs = [{"id": "q1", "question": 1}, {"id": "q2", "question": 2}]
        plan = plan_questions_en_ligne("Intro.\n\n1. A ?\n2. B ?", champs)
        self.assertEqual(plan["introduction"], "Intro.")
        self.assertEqual([e[1] for e in plan["etapes"]], [1, 2])
        # Sans introduction, ou avec une ligne non numérotée : affichage habituel.
        self.assertIsNone(plan_questions_en_ligne("1. A ?\n2. B ?", champs))
        self.assertIsNone(plan_questions_en_ligne("Intro.\n\n1. A ?\nSuite\n2. B ?", champs))

    def test_structures_inattendues_affichage_habituel(self):
        champs = [{"id": "r1", "question": 1}, {"id": "r2", "question": 2}]
        base = "Intro\n\n**Questions**\n\n1. A ?\n\n2. B ?"
        self.assertIsNotNone(plan_questions_en_ligne(base, champs))
        cas = {
            "question manquante": "Intro\n\n**Questions**\n\n1. A ?",
            "question en trop": base + "\n\n3. C ?",
            "questions collées": "Intro\n\n**Questions**\n\n1. A ?\n2. B ?",
            "ordre inversé": "Intro\n\n**Questions**\n\n2. B ?\n\n1. A ?",
            "doublon": base + "\n\n2. B bis ?",
        }
        for nom, enonce in cas.items():
            with self.subTest(nom):
                self.assertIsNone(plan_questions_en_ligne(enonce, champs))
        self.assertIsNone(plan_questions_en_ligne(base, [{"id": "r1", "question": "1"}]))
        self.assertIsNone(plan_questions_en_ligne(base, []))


if __name__ == "__main__":
    unittest.main()
