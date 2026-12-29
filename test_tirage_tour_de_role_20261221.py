"""Test d'Amor du 21/12/2026 : le tirage des opérations (N1-N2) et des
sous-chapitres (N3-N5) se fait à tour de rôle d'après l'historique de
l'élève, même si la session (et son sac de tirage) repart à zéro."""
import ast
import types
import unittest
from collections import Counter

from mathicap_evaluation import SANS_EVALUATION
import banque_n1_n6 as b
import banque_n2_competences as b2


class TestPiocherEquilibre(unittest.TestCase):
    def test_moins_tires_d_abord_sans_doublon(self):
        comptes = {"a": 2, "b": 0, "c": 1, "d": 0}
        choix = b.piocher_equilibre(comptes, "abcd", 3)
        self.assertEqual(sorted(choix[:2]), ["b", "d"])
        self.assertEqual(choix[2], "c")
        self.assertEqual(len(set(b.piocher_equilibre({}, "abcd", 4))), 4)

    def test_plus_de_tirages_que_d_elements(self):
        choix = b.piocher_equilibre({}, "ab", 5)
        self.assertEqual(Counter(choix), {"a": 3, "b": 2} if choix.count("a") == 3 else {"a": 2, "b": 3})

    def test_n2_six_series_avec_session_neuve_a_chaque_fois(self):
        historique = Counter()
        for _ in range(6):  # Reboot avant chaque série : sac vide
            serie = b2.generer_serie(5, {}, comptes=dict(historique))
            historique.update(e["mathicap_competence"] for e in serie)
        self.assertEqual(len(historique), 11)
        self.assertLessEqual(max(historique.values()) - min(historique.values()), 1)


class TestComptesApp(unittest.TestCase):
    def fonction(self, lignes, eleve="e1"):
        arbre = ast.parse(open("app.py", encoding="utf-8").read())
        requete = types.SimpleNamespace()
        for nom in ("select", "eq", "is_", "order", "limit"):
            setattr(requete, nom, lambda *a, **k: requete)
        requete.execute = lambda: types.SimpleNamespace(data=lignes)
        ns = {"_MC_SANS_EVALUATION": SANS_EVALUATION,
              "st": types.SimpleNamespace(session_state={"eleve_id": eleve}),
              "supabase_privee": types.SimpleNamespace(table=lambda nom: requete)}
        for n in arbre.body:
            if isinstance(n, ast.FunctionDef) and n.name == "_mc_comptes_tirage":
                exec(compile(ast.Module([n], []), "app.py", "exec"), ns)
        return ns["_mc_comptes_tirage"]

    def test_comptes_par_niveau(self):
        ch = "1. Opérations"
        lignes = [{"exercices": [
            {"mathicap_chapitre": ch, "mathicap_niveau": 2, "mathicap_competence": "N2-MUL"},
            {"mathicap_chapitre": ch, "mathicap_niveau": 2, "mathicap_competence": "N2-MUL"},
            {"mathicap_chapitre": ch, "mathicap_niveau": 1, "mathicap_competence": "N1-ADD"},
            {"mathicap_chapitre": ch, "mathicap_niveau": 3, "mathicap_partie": "Priorités opératoires"},
            {"mathicap_chapitre": "2. Nombres relatifs", "mathicap_niveau": 2, "mathicap_competence": "X"},
        ]}, {"exercices": None}]
        f = self.fonction(lignes)
        self.assertEqual(f(ch, 2), {"N2-MUL": 2})
        self.assertEqual(f(ch, 3), {"Priorités opératoires": 1})
        self.assertIsNone(self.fonction(lignes, eleve=None)(ch, 2))


if __name__ == "__main__":
    unittest.main()


class TestSansRepetition(unittest.TestCase):
    def test_questions_de(self):
        self.assertEqual(b.questions_de({"enonce": "Calcule :\n\n1. 2 + 3\n\n2. 4 × 5"}),
                         {"2 + 3", "4 × 5"})

    def test_retire_si_deja_vue(self):
        tirages = iter([{"enonce": "1. 2 + 3"}, {"enonce": "1. 2 + 4"}])
        vues = {"2 + 3"}
        self.assertEqual(b.sans_repetition(lambda: next(tirages), vues)["enonce"], "1. 2 + 4")
        self.assertEqual(vues, {"2 + 3", "2 + 4"})

    def test_n2_dix_series_de_4_sans_question_repetee(self):
        import random
        for graine in range(10):
            random.seed(graine)
            vues, historique, total = set(), Counter(), 0
            for _ in range(10):  # Reboot avant chaque série
                for e in b2.generer_serie(4, {}, comptes=dict(historique), deja_vues=vues):
                    historique[e["mathicap_competence"]] += 1
                    total += len(b.questions_de(e))
            self.assertEqual(len(vues), total)  # aucune question en double
