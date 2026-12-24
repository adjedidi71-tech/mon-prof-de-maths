"""Défi de passage N1-N5 (validé par Amor le 22/12/2026, choix 1a 2a 3a 4a)."""
import ast
import random
import unittest

import mathicap_defi as d
from mathicap_adaptatif import PARTIES_CHAPITRE_1, analyser_bilan, conseil_argumente
from mathicap_diagnostic import premier_bilan
from mathicap_saisie import groupes_questions
from mathicap_tableau_bilan import calculer_bilan

CH = "1. Opérations"


def bonne(v):
    return str(v).replace(".", ",")


def bilan_defi(defi, fausses=0, date="2026-12-22T10:00:00+00:00"):
    champs = {}
    for i, groupe in enumerate(groupes_questions(defi["champs_reponse"])):
        for c in groupe:
            champs[c["id"]] = "0" if i < fausses else bonne(c["attendu"])
    b = premier_bilan(defi, {"champs": champs})
    ev = {"code_reprise": "DEF", "numero_exercice": 1, "evenement": "verification",
          "complet": b["complet"], "bonnes": b["bonnes"], "total": b["total"],
          "reponses_evaluables": b["reponses"], "chapitre": CH,
          "niveau": defi["mathicap_niveau"], "enregistre_le": date}
    serie = {"id": 1, "code_reprise": "DEF", "exercices": [defi],
             "reponses": {"__mc_diag_actif_v1": True, "1": {"type": "banque", "champs": champs}}}
    points = calculer_bilan([{"serie": serie, "numero": 1}], [ev])["points"]
    return analyser_bilan(points)[0]



def rater(exercices, combien):
    """Statuts par question : `combien[notion]` premières questions de la
    notion fausses (entraînement mélangé du 24/12/2026)."""
    faits = {}
    sortie = []
    for ex in exercices:
        statuts = []
        for nom in d.notions_des_questions(ex):
            faits[nom] = faits.get(nom, 0) + 1
            statuts.append(faits[nom] > combien.get(nom, 0))
        sortie.append(statuts)
    return sortie

class TestComposition(unittest.TestCase):
    def test_nombre_de_questions_et_notions(self):
        for graine in range(15):
            random.seed(graine)
            for niveau, attendu in ((1, 10), (2, 11), (3, 10), (4, 10), (5, 10)):
                defi = d.composer_defi(niveau)
                self.assertIsNotNone(defi)
                self.assertTrue(d.est_defi(defi))
                questions = groupes_questions(defi["champs_reponse"])
                self.assertEqual(len(questions), attendu)
                lignes = defi["enonce"].split("\n\n")
                self.assertEqual(len(lignes), attendu + 1)
                self.assertEqual(len(defi["correction"].split("\n\n")), attendu)
                for i, g in enumerate(questions, 1):
                    self.assertTrue(lignes[i].startswith(f"{i}. "))
                    self.assertTrue(all(c["question"] == i and c["id"].startswith(f"calcul_{i}")
                                        for c in g))
                if niveau <= 2:
                    self.assertFalse(any(str(c.get("gabarit")).endswith("-T")
                                         for c in defi["champs_reponse"]))
                else:
                    parties = [g[0]["mathicap_partie"] for g in questions]
                    self.assertEqual(sorted(set(parties)), sorted(PARTIES_CHAPITRE_1))
                    self.assertTrue(all(parties.count(p) == 2 for p in PARTIES_CHAPITRE_1))

    def test_pas_de_question_deja_vue(self):
        random.seed(4)
        vues = set()
        for _ in range(5):
            defi = d.composer_defi(2, deja_vues=vues)
            lignes = {l.split(". ", 1)[1] for l in defi["enonce"].split("\n\n")[1:]}
            self.assertFalse(lignes & vues)
            vues |= lignes

    def test_affichage_en_ligne_reconnu(self):
        arbre = ast.parse(open("app.py", encoding="utf-8").read())
        import mathicap_saisie
        ns = {"_mc_groupes_questions": mathicap_saisie.groupes_questions}
        for n in arbre.body:
            if isinstance(n, ast.FunctionDef) and n.name == "_mc_calculs_en_ligne":
                exec(compile(ast.Module([n], []), "app.py", "exec"), ns)
        random.seed(1)
        for niveau in range(1, 6):
            consigne, lignes = ns["_mc_calculs_en_ligne"](d.composer_defi(niveau))
            self.assertTrue(consigne.endswith(":"))


class TestResultat(unittest.TestCase):
    def test_reussi_a_80_pour_cent(self):
        random.seed(2)
        defi = d.composer_defi(1)
        r = d.resultat(defi, [False, False] + [True] * 8)
        self.assertTrue(r["reussi"])
        self.assertEqual(len(r["ratees"]), 2)
        self.assertFalse(d.resultat(defi, [False] * 3 + [True] * 7)["reussi"])
        defi2 = d.composer_defi(2)
        self.assertTrue(d.resultat(defi2, [False, False] + [True] * 9)["reussi"])  # 9/11
        self.assertFalse(d.resultat(defi2, [False] * 3 + [True] * 8)["reussi"])  # 8/11

    def test_diagnostic_defi_reussi(self):
        random.seed(3)
        for niveau in (1, 2, 3, 5):
            g = bilan_defi(d.composer_defi(niveau), fausses=1)
            self.assertEqual(g["statut"], "defi_reussi", niveau)
            _, _, p = conseil_argumente(g)
            self.assertIn(f"Défi niveau {niveau} réussi", p)
            self.assertIn(f"Tu peux passer au niveau {niveau + 1}", p)
            self.assertIn("À surveiller", p)

    def test_diagnostic_defi_rate(self):
        random.seed(5)
        g = bilan_defi(d.composer_defi(3), fausses=4)
        self.assertNotEqual(g["statut"], "defi_reussi")
        self.assertIsNone(g["cible"])  # pas de « même modèle » pour un Défi
        # notions par question : 2 par partie
        self.assertEqual(sorted(g["stats"]["notions"]), sorted(PARTIES_CHAPITRE_1))
        self.assertTrue(all(v["total"] == 2 for v in g["stats"]["notions"].values()))

    def test_entrainement_sur_notions_ratees(self):
        random.seed(6)
        import mathicap_melange as m
        ex = d.entrainement_sur(1, ["Diviseurs", "Multiples"])
        self.assertEqual(m.compter_notions(ex, 1), {"Diviseurs": 4, "Multiples": 4})
        ex = d.entrainement_sur(4, ["Priorités opératoires"])
        self.assertEqual(d.notions_des_questions(ex[0]), ["Priorités opératoires"] * 4)
        self.assertEqual(ex[0]["mathicap_niveau"], 4)
        self.assertIsNone(d.composer_defi(6))


class MesSeriesLibelle(unittest.TestCase):
    def test_libelle_defi_et_entrainement(self):
        source = open("app.py", encoding="utf-8").read()
        arbre = ast.parse(source)
        fonction = next(n for n in arbre.body if isinstance(n, ast.FunctionDef)
                        and n.name == "_mc_genre_serie")
        bloc = next(n for n in arbre.body if isinstance(n, ast.If)
                    and "_mc_genre_serie(" in ast.unparse(n))
        self.assertLess(fonction.lineno, bloc.lineno)  # définie avant usage
        espace = {"_mc_defi": d}
        exec(compile(ast.Module([fonction], []), "app", "exec"), espace)
        genre = espace["_mc_genre_serie"]
        self.assertEqual(genre([d.composer_defi(1, {}, set())]), "🎯 Défi de passage")
        self.assertEqual(genre(d.entrainement_sur(1, ["Multiples"], {}, set())),
                         "Entraînement après Défi")
        self.assertIsNone(genre([{"mathicap_niveau": 1}]))
        self.assertIn('fiche.get("genre")', source)


if __name__ == "__main__":
    unittest.main()


class TestRetoursAmor(unittest.TestCase):
    def test_message_fin_entrainement(self):
        random.seed(8)
        ex = d.entrainement_sur(1, ["Diviseurs", "Multiples"], defi_reussi=True)
        self.assertIsNone(d.message_entrainement(ex, [[True] * 4, None]))
        self.assertIsNone(d.message_entrainement(ex, rater(ex, {"Multiples": 2})))
        m = d.message_entrainement(ex, rater(ex, {"Multiples": 1}))
        self.assertIn("Ton Défi niveau 1 est confirmé : tu peux passer au niveau 2", m)
        ex = d.entrainement_sur(3, ["Priorités opératoires"], defi_reussi=False)
        m = d.message_entrainement(ex, [[True] * 4])
        self.assertIn("Pour valider le niveau, réussis un nouveau Défi niveau 3, disponible demain.", m)
        self.assertIsNone(d.message_entrainement([{"id": "x"}], [[True] * 4]))

    def test_fin_entrainement_rate(self):
        random.seed(8)
        ex = d.entrainement_sur(2, ["Multiples", "Diviseurs"], defi_reussi=True)
        self.assertIsNone(d.fin_entrainement(ex, [[True] * 4, None]))
        fin = d.fin_entrainement(ex, rater(ex, {"Diviseurs": 3}))
        self.assertFalse(fin["reussi"])
        self.assertEqual(fin["a_revoir"], ["Diviseurs"])
        self.assertIn("Ton Défi niveau 2 reste réussi : tu peux passer au niveau 3.", fin["message"])
        self.assertIn("« Diviseurs » demande encore", fin["message"])
        fin = d.fin_entrainement(ex, rater(ex, {"Diviseurs": 4, "Multiples": 4}))
        self.assertIn("« Multiples », « Diviseurs » demandent encore", fin["message"])
        ex = d.entrainement_sur(4, ["Priorités opératoires"], defi_reussi=False)
        fin = d.fin_entrainement(ex, rater(ex, {"Priorités opératoires": 3}))
        self.assertEqual(fin["message"], "Pas encore sur « Priorités opératoires ». Relis la "
                         "correction et le cours, puis refais un entraînement dessus. Pour valider "
                         "le niveau, réussis un nouveau Défi niveau 4, disponible demain.")

    def test_tableau_mes_defis_et_conseil_si_echec(self):
        from mathicap_tableau_bilan import lignes_defis
        random.seed(9)
        g = bilan_defi(d.composer_defi(1), fausses=4)
        lignes = lignes_defis([p for p in g["points"] if p["defi"]])
        self.assertEqual(lignes[0]["Score"], "6/10")
        self.assertEqual(lignes[0]["Résultat"], "Pas encore")
        self.assertEqual(lignes[0]["Date"], "22/12")
        _, _, p = conseil_argumente(g)
        self.assertIn("Dernier Défi niveau 1 : 6/10", p)
        self.assertIn("puis réussis un nouveau Défi pour valider le niveau", p)
