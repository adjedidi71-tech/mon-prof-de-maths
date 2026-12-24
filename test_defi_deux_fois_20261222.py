"""Notion ratée à deux Défis réussis : entraînement obligatoire (Amor, 22/12, 1a 2a 3a)."""
import random
import unittest

import mathicap_defi as d
from mathicap_saisie import groupes_questions
from mathicap_tableau_bilan import CLE_PREMIERES_REPONSES, noter_premieres_reponses


def _txt(v):
    return str(v).replace(".", ",")


def _serie(code, date, exercices, fausses_par_exercice):
    """Ligne series_exercices avec premières réponses (questions fausses = index)."""
    premieres = {}
    for rang, (ex, fausses) in enumerate(zip(exercices, fausses_par_exercice), 1):
        champs = {}
        for i, groupe in enumerate(groupes_questions(ex["champs_reponse"])):
            for c in groupe:
                champs[c["id"]] = _txt(c["attendu"] + 1 if i in fausses else c["attendu"])
        premieres.update(noter_premieres_reponses({}, rang, ex, champs))
    return {"code_reprise": code, "created_at": date, "exercices": exercices,
            "reponses": {CLE_PREMIERES_REPONSES: premieres}}


def _defi(niveau, notion, autre=None):
    """Défi réussi où seule(s) la (les) question(s) de `notion` sont fausses."""
    ex = d.composer_defi(niveau, {}, set())
    groupes = groupes_questions(ex["champs_reponse"])
    fausses = set()
    for i, g in enumerate(groupes):
        nom = d._notion_du_champ(g[0], ex)
        if nom in (notion, autre) and len(fausses) < 2:
            fausses.add(i)
    return ex, fausses


def _entrainement(niveau, notion, reussi, obligatoires=()):
    ex = d.entrainement_sur(niveau, [notion], {}, set(), defi_reussi=True,
                            obligatoires=obligatoires)
    return ex, [set() if reussi else {0, 1, 2}]


class DeuxFois(unittest.TestCase):
    def setUp(self):
        random.seed(22)

    def _histo(self, *elements):
        series = []
        for k, (exercices, fausses) in enumerate(elements):
            series.append(_serie(f"S{k}", f"2026-12-2{k}T10:00:00+00:00", exercices, fausses))
        return d.historique(series)

    def test_meme_notion_1a(self):
        self.assertTrue(d.meme_notion(1, "Multiples", 2, "Multiples"))
        self.assertFalse(d.meme_notion(1, "Multiples", 2, "Diviseurs"))
        self.assertTrue(d.meme_notion(1, "Divisibilité par 2, 3, 4, 5, 9 et 10",
                                      2, "Divisibilité par 3 et par 9"))
        self.assertTrue(d.meme_notion(2, "Diviseurs", 3, "Division euclidienne, multiples et diviseurs"))
        self.assertFalse(d.meme_notion(2, "Diviseurs", 3, "Priorités opératoires"))
        self.assertTrue(d.meme_notion(3, "Priorités opératoires", 4, "Priorités opératoires"))

    def test_n1_puis_n2_meme_operation(self):
        e1, f1 = _defi(1, "Multiples")
        e2, f2 = _defi(2, "Multiples")
        h = self._histo(([e1], [f1]), ([e2], [f2]))
        self.assertEqual([x["reussi"] for x in h], [True, True])
        self.assertEqual(d.obligations_par_niveau(h), {2: ["Multiples"]})
        o = d.obligations(h, 2, ["Multiples"], h[1]["date"])
        self.assertEqual(o["restantes"], ["Multiples"])
        self.assertIn("« Multiples » est ratée pour la 2e fois", d.message_deux_fois(2, ["Multiples"]))
        self.assertIn("valider ton passage au niveau 3", d.message_deux_fois(2, ["Multiples"]))

    def test_operation_differente_pas_d_obligation(self):
        e1, f1 = _defi(1, "Multiples")
        e2, f2 = _defi(2, "Diviseurs")
        h = self._histo(([e1], [f1]), ([e2], [f2]))
        self.assertEqual(d.obligations_par_niveau(h), {})

    def test_n2_puis_n3_meme_partie(self):
        e2, f2 = _defi(2, "Diviseurs")
        e3, f3 = _defi(3, "Division euclidienne, multiples et diviseurs")
        h = self._histo(([e2], [f2]), ([e3], [f3]))
        self.assertEqual(d.obligations_par_niveau(h),
                         {3: ["Division euclidienne, multiples et diviseurs"]})

    def test_entrainement_reussi_entre_les_defis_efface_3a(self):
        e1, f1 = _defi(1, "Multiples")
        t, ft = _entrainement(1, "Multiples", reussi=True)
        e2, f2 = _defi(2, "Multiples")
        h = self._histo(([e1], [f1]), (t, ft), ([e2], [f2]))
        self.assertEqual(d.obligations_par_niveau(h), {})

    def test_entrainement_rate_entre_les_defis_n_efface_pas(self):
        e1, f1 = _defi(1, "Multiples")
        t, ft = _entrainement(1, "Multiples", reussi=False)
        e2, f2 = _defi(2, "Multiples")
        h = self._histo(([e1], [f1]), (t, ft), ([e2], [f2]))
        self.assertEqual(d.obligations_par_niveau(h), {2: ["Multiples"]})

    def test_entrainement_reussi_apres_le_2e_defi_leve_l_obligation(self):
        e1, f1 = _defi(1, "Multiples")
        e2, f2 = _defi(2, "Multiples")
        rate, frate = _entrainement(2, "Multiples", reussi=False, obligatoires=["Multiples"])
        ok, fok = _entrainement(2, "Multiples", reussi=True, obligatoires=["Multiples"])
        h = self._histo(([e1], [f1]), ([e2], [f2]), (rate, frate))
        self.assertEqual(d.obligations_par_niveau(h), {2: ["Multiples"]})
        h = self._histo(([e1], [f1]), ([e2], [f2]), (rate, frate), (ok, fok))
        self.assertEqual(d.obligations_par_niveau(h), {})
        o = d.obligations(h, 2, ["Multiples"], h[1]["date"])
        self.assertEqual((o["deux_fois"], o["restantes"]), (["Multiples"], []))

    def test_premier_defi_rate_ne_compte_pas(self):
        ex = d.composer_defi(1, {}, set())
        e2, f2 = _defi(2, "Multiples")
        h = self._histo(([ex], [set(range(5))]), ([e2], [f2]))
        self.assertFalse(h[0]["reussi"])
        self.assertEqual(d.obligations_par_niveau(h), {})

    def test_fin_entrainement_obligatoire_rate(self):
        ex = d.entrainement_sur(2, ["Multiples", "Diviseurs"], {}, set(), defi_reussi=True,
                                obligatoires=["Multiples"])
        from test_defi_passage_20261222 import rater
        fin = d.fin_entrainement(ex, rater(ex, {"Multiples": 3}))
        self.assertEqual(fin["obligatoires"], ["Multiples"])
        self.assertIn("ratée à deux Défis", fin["message"])
        self.assertIn("valider ton passage au niveau 3", fin["message"])
        self.assertNotIn("tu peux passer", fin["message"])
        fin = d.fin_entrainement(ex, rater(ex, {"Diviseurs": 4}))
        self.assertEqual(fin["obligatoires"], [])
        self.assertIn("reste réussi", fin["message"])
        fin = d.fin_entrainement(ex, [[True] * 4, [True] * 4])
        self.assertTrue(fin["reussi"])


class Branchement(unittest.TestCase):
    def test_app_et_tableau(self):
        import ast
        source = open("app.py", encoding="utf-8").read()
        arbre = ast.parse(source)
        noms = {n.name: n.lineno for n in arbre.body if isinstance(n, ast.FunctionDef)}
        bloc = next(n for n in arbre.body if isinstance(n, ast.If)
                    and "_mc_historique_defis()" in ast.unparse(n))
        self.assertLess(noms["_mc_historique_defis"], bloc.lineno)
        self.assertIn("obligations_defi=_mc_oblig_niveaux", source)
        self.assertIn('"obligatoires": list(restantes)', source)
        self.assertIn('obligatoires=commande_defi.get("obligatoires") or ()', source)
        tableau = open("mathicap_tableau_bilan.py", encoding="utf-8").read()
        self.assertIn("proposition_avec_obligations(g, proposition, obligations_defi)", tableau)


if __name__ == "__main__":
    unittest.main()


class Audit20261223(unittest.TestCase):
    def test_libelles_renumerotes(self):
        random.seed(3)
        for n in (1, 2, 3, 4, 5):
            ex = d.composer_defi(n, {}, set())
            for c in ex["champs_reponse"]:
                self.assertTrue(c["libelle"].endswith(f" {c['question']}"), c["libelle"])

    def test_proposition_avec_obligations(self):
        g = {"niveau": 3, "statut": "defi_reussi", "defi": {"bonnes": 8, "total": 10}}
        p = d.proposition_avec_obligations(g, "X", {3: ["Priorités opératoires"]})
        self.assertIn("« Priorités opératoires » est ratée pour la 2e fois", p)
        self.assertEqual(d.proposition_avec_obligations(g, "X", {}), "X")
        self.assertEqual(d.proposition_avec_obligations(dict(g, statut="encourageant"), "X",
                                                        {3: ["a"]}), "X")

    def test_sources(self):
        app = open("app.py", encoding="utf-8").read()
        self.assertIn("questions_attendues = len(_mc_groupes_questions(evaluables))", app)
        self.assertIn("proposition_avec_obligations(\n                    _groupes_profil[0]", app)
        self.assertIn("Deux façons de passer au niveau suivant.", app)
        self.assertIn('st.subheader(f"🎯 Défi niveau {exercice.get(\'mathicap_niveau\')}")', app)
        self.assertNotIn("Un entraînement automatique pour cette notion n'est pas",
                         open("mathicap_tableau_bilan.py", encoding="utf-8").read())
