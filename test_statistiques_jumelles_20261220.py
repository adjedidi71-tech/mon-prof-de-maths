"""Statistiques générales (20/12/2026) : les deux cases jumelles de la
division euclidienne comptent pour une seule réponse."""
import ast
import unittest

import banque_n1_competences as b1
import mathicap_defi
from mathicap_saisie import groupes_questions


def _fonctions():
    arbre = ast.parse(open("app.py", encoding="utf-8").read())
    ns = {"_mc_groupes_questions": groupes_questions, "_mc_defi": mathicap_defi}
    for n in arbre.body:
        if isinstance(n, ast.FunctionDef) and n.name in (
                "_mathicap_reponse_renseignee", "_mathicap_statistiques_progression",
                "_pluriel", "_mc_detail_genres", "_mc_origine_questions"):
            exec(compile(ast.Module([n], []), "app.py", "exec"), ns)
    _fonctions.ns = ns
    return ns["_mathicap_statistiques_progression"]


class TestJumelles(unittest.TestCase):
    def test_une_division_euclidienne_compte_une_fois(self):
        ex = b1.generer_competence("N1-EUC", {})
        ex.update(mathicap_chapitre="1. Opérations", mathicap_niveau=1)
        champs = {c["id"]: str(c["attendu"]) for c in ex["champs_reponse"]}
        self.assertEqual(len(champs), 8)
        quotient_seul = dict(champs)
        reste = [c["id"] for c in ex["champs_reponse"] if c.get("jumelle")][1]
        quotient_seul[reste] = ""
        stats = _fonctions()([{"exercices": [ex], "reponses": {
            "1": {"type": "banque", "champs": quotient_seul,
                  "bilan": {"bonnes": 3, "total": 4}}}}])
        self.assertEqual(stats["reponses_renseignees"], 4)
        self.assertEqual(stats["questions_verifiees"], 4)
        self.assertEqual(stats["par_chapitre_niveau"][("1. Opérations", 1)]["serie"], 1)

    def test_textes_ma_progression(self):
        # Maquette validée par Amor le 23/12/2026.
        _fonctions()
        ns = _fonctions.ns
        self.assertEqual(ns["_mc_detail_genres"]({"serie": 4}), "")
        self.assertEqual(ns["_mc_detail_genres"]({"defi": 1, "apres_defi": 2}),
                         "Enregistrés : 1 Défi et 2 exercices d'entraînement. ")
        q = [{"bonne": True}] * 8 + [{"bonne": False}] * 2
        self.assertEqual(
            ns["_mc_origine_questions"]([{"defi": True, "niveau": 3,
                                          "questions_pedagogiques": q}], 10),
            "10 questions vérifiées : celles du Défi niveau 3 (réussi, 8/10).")
        self.assertEqual(ns["_mc_origine_questions"]([{}] * 14, 56),
                         "56 questions vérifiées dans 14 exercices.")


if __name__ == "__main__":
    unittest.main()
