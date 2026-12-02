"""Lot pédagogique du 1er décembre 2026 (décisions de l'utilisateur).

- P8-M24 Q5 : minutes restantes ou manquantes, nombre positif ; plus de
  formulation « écart signé ». Recalcul indépendant depuis l'énoncé.
- P7-M09 Q4 : une seule question lorsque l'achat est impossible.
- Aucune question des 76 modèles ne contient « signé/signée ».
- Le contrôle automatique du kit V2 détecte « écart signé ».
"""
import importlib.util
import pathlib
import random
import re
import unittest

import banque_priorites as banque

RACINE = pathlib.Path(__file__).resolve().parent
SIGNE = re.compile(r"\bsign(?:é|ée|és|ées)\b", re.I)
Q5_P8M24 = ("Combien de minutes resteront après le tournoi ou combien de "
            "minutes manqueront pour le terminer ?")


def questions(enonce):
    return enonce.split("**Questions**", 1)[1].split("*Écris tes calculs", 1)[0]


def capturer(texte, motif):
    m = re.search(motif, texte, re.S)
    if not m:
        raise AssertionError(f"Donnée introuvable : {motif}")
    return [int(g) for g in m.groups()]


class TestP8M24(unittest.TestCase):
    def test_reste_ou_manque_recalcule_depuis_enonce(self):
        sens = {"reste": 0, "manque": 0}
        for graine in range(300):
            ex = banque.generer_modele_p8_m24(seed=graine)
            s = ex["enonce"]
            equipes, duree_match = capturer(s, r"(\d+) équipes doivent se rencontrer.*?dure (\d+) minutes")
            (terrains,) = capturer(s, r"dispose de (\d+) terrains")
            (pause,) = capturer(s, r"il y a (\d+) minutes de pause")
            (reserve,) = capturer(s, r"réserve (\d+) minutes")
            matchs = equipes * (equipes - 1) // 2
            simultanes = min(terrains, equipes // 2)
            series = -(-matchs // simultanes)
            duree = series * duree_match + (series - 1) * pause
            r5 = ex["champs_reponse"][4]
            corr5 = ex["correction"].split("**Réponse 5")[1]
            with self.subTest(graine=graine):
                self.assertEqual([c["attendu"] for c in ex["champs_reponse"]],
                                 [matchs, simultanes, series, duree, abs(reserve - duree)])
                self.assertEqual(r5["libelle"], "Minutes restantes ou manquantes")
                self.assertGreaterEqual(r5["attendu"], 0)
                self.assertIn(Q5_P8M24, questions(s))
                self.assertNotRegex(questions(s), SIGNE)
                self.assertNotIn("**-", corr5)
                if reserve > duree:
                    sens["reste"] += 1
                    self.assertIn(f"Il restera {reserve - duree} min", corr5)
                elif reserve < duree:
                    sens["manque"] += 1
                    self.assertIn(f"Il manquera {duree - reserve} min", corr5)
                else:
                    self.assertIn("ni ne manquera", corr5)
        # Les deux situations restent proposées (équilibrage inchangé).
        self.assertGreater(sens["reste"], 100)
        self.assertGreater(sens["manque"], 100)

    def test_cas_egalite_redige(self):
        """L'équilibrage écarte l'égalité, mais la correction la prévoit."""
        source = (RACINE / "banque_priorites.py").read_text(encoding="utf-8")
        self.assertIn("Il ne restera ni ne manquera de temps.", source)


class TestP7M09(unittest.TestCase):
    def test_une_seule_question_en_q4(self):
        vus = set()
        for graine in range(200):
            random.seed(graine)
            ex = banque.generer_modele_p7_jeu_video()
            q4 = re.search(r"^4\.\s+(.+)$", questions(ex["enonce"]), re.M)[1]
            champ = ex["champs_reponse"][3]
            with self.subTest(graine=graine):
                self.assertEqual(len(ex["champs_reponse"]), 4)
                self.assertEqual(q4.count("?"), 1)
                if champ["libelle"] == "Pièces manquantes":
                    vus.add("impossible")
                    self.assertEqual(q4, "Combien de pièces lui manque-t-il pour acheter cet équipement ?")
                    self.assertIn("Il lui manque", ex["correction"])
                else:
                    vus.add("possible")
                    self.assertEqual(q4, "S’il achète cet équipement, combien de pièces lui restera-t-il ?")
        self.assertEqual(vus, {"impossible", "possible"})


class TestFormulationsSignees(unittest.TestCase):
    def test_aucune_question_signee_sur_les_76_modeles(self):
        for d, cap in ((1, 26), (2, 24), (3, 26)):
            for graine in range(30):
                random.seed(6000 + 10 * d + graine)
                for ex in banque.generer_exercices_priorites(d, cap):
                    with self.subTest(modele=ex["id"], graine=graine):
                        self.assertNotRegex(questions(ex["enonce"]), SIGNE)

    def test_controle_du_kit_detecte_ecart_signe(self):
        chemin = RACINE / "docs/production/MathiCap_Kit_V2/audit_mathicap.py"
        spec = importlib.util.spec_from_file_location("audit_kit_v2", chemin)
        audit = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(audit)
        ex = banque.generer_modele_p8_m24(seed=1)
        modele = {"id": "P8-M24", "niveau": 8}
        self.assertNotIn("consigne opératoire ou signée", audit.check(ex, modele))
        ancien = dict(ex, enonce=ex["enonce"].replace(
            Q5_P8M24, "Quel est l’écart signé entre la durée réservée et la durée du tournoi ?"))
        self.assertIn("consigne opératoire ou signée", audit.check(ancien, modele))
        for texte in ("différence signée", "soldes signés", "variation signée"):
            autre = dict(ex, enonce=ex["enonce"].replace(Q5_P8M24, f"Quelle est la {texte} ?"))
            self.assertIn("consigne opératoire ou signée", audit.check(autre, modele))
        # « signe » seul (futur chapitre sur les relatifs) n'est pas visé.
        relatif = dict(ex, enonce=ex["enonce"].replace(Q5_P8M24, "Quel est le signe du résultat ?"))
        self.assertNotIn("consigne opératoire ou signée", audit.check(relatif, modele))


if __name__ == "__main__":
    unittest.main()
