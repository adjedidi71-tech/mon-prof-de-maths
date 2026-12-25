"""Diagnostic N6-N9 validé par Amor le 24/12/2026 (voir mathicap_problemes)."""
import random
import unittest

import banque_n1_n6 as b
import banque_priorites as banque
import mathicap_problemes as mp
from mathicap_adaptatif import PARTIES_CHAPITRE_1, analyser_bilan, conseil_argumente
from mathicap_competences import competences_par_question
from mathicap_familles import famille
from mathicap_tableau_bilan import (CLE_PREMIERES_REPONSES, _html_tableau,
                                    texte_vides_hors_tableaux,
                                    calculer_bilan, noter_premieres_reponses)

CH = "1. Opérations"


def problemes(niveau, nombre):
    if niveau == 6:
        sortie = [b.generer(PARTIES_CHAPITRE_1[i % 5], 6, {}) for i in range(nombre)]
        for i, ex in enumerate(sortie):
            ex["mathicap_partie"] = PARTIES_CHAPITRE_1[i % 5]
    else:
        sortie = banque.generer_exercices_priorites(niveau - 6, nombre)
    for ex in sortie:
        ex.update(mathicap_chapitre=CH, mathicap_niveau=niveau)
        ex.setdefault("mathicap_partie", "Priorités opératoires")
    return sortie


class Eleve:
    """Rejoue vérifications et corrections comme app.py."""

    def __init__(self, exercices, nouvelle=True):
        self.ex = mp.marquer_exercices(exercices) if nouvelle else exercices
        self.reponses, self.evs = {}, {}

    def saisies(self, i, faux=(), vides=()):
        s = {}
        for c in self.ex[i]["champs_reponse"]:
            q = c["question"]
            if q in vides:
                s[c["id"]] = "Choisir..." if c["type"] == "choix" else ""
            elif q in faux:
                s[c["id"]] = (next(o for o in c["options"] if o != c["attendu"])
                              if c["type"] == "choix" else "987654")
            else:
                s[c["id"]] = str(c["attendu"]).replace(".", ",")
        return s

    def _noter(self, i, s, correction):
        t = noter_premieres_reponses(self.reponses.get(CLE_PREMIERES_REPONSES), i + 1,
                                     self.ex[i], s, correction=correction)
        if t is not None:
            self.reponses[CLE_PREMIERES_REPONSES] = t

    def verifier(self, i, **k):
        from mathicap_diagnostic import premier_bilan
        s = self.saisies(i, **k)
        bil = premier_bilan(self.ex[i], {"champs": s})
        self.reponses[str(i + 1)] = {"type": "banque", "champs": s}
        self.evs.setdefault(i, dict(
            code_reprise="A", numero_exercice=i + 1, evenement="verification",
            complet=bil["complet"], bonnes=bil["bonnes"], total=bil["total"],
            reponses_evaluables=bil["reponses"], enregistre_le=f"2026-12-24T{10 + i:02d}:00"))
        self._noter(i, s, False)

    def ouvrir_correction(self, i, **k):
        s = self.saisies(i, **k)
        self._noter(i, s, True)
        self.evs.setdefault(i, dict(
            code_reprise="A", numero_exercice=i + 1, evenement="correction", complet=False,
            bonnes=None, total=None, reponses_evaluables={},
            enregistre_le=f"2026-12-24T{10 + i:02d}:00"))

    def bilan(self):
        serie = {"id": 1, "code_reprise": "A", "exercices": self.ex, "reponses": self.reponses}
        return calculer_bilan([{"serie": serie, "numero": 1}], list(self.evs.values()))

    def groupe(self):
        bil = self.bilan()
        return analyser_bilan(bil["points"], bil["a_terminer"])[0]


class TestPremieresReponses(unittest.TestCase):
    def test_case_oubliee_puis_remplie_compte(self):
        for n in (6, 7, 8, 9):
            e = Eleve(problemes(n, 2))
            nq = len({c["question"] for c in e.ex[0]["champs_reponse"]})
            e.verifier(1)
            e.verifier(0, vides=(nq,))
            bil = e.bilan()
            self.assertEqual((len(bil["points"]), len(bil["a_terminer"])), (1, 1))
            e.verifier(0)
            bil = e.bilan()
            self.assertEqual((len(bil["points"]), len(bil["a_terminer"])), (2, 0))
            self.assertEqual(bil["bonnes"], bil["total"])

    def test_reponse_fausse_corrigee_reste_fausse(self):
        for n in (6, 7, 9):
            e = Eleve(problemes(n, 1))
            nq = len({c["question"] for c in e.ex[0]["champs_reponse"]})
            e.verifier(0, faux=(1,), vides=(nq,))
            e.verifier(0)
            p = e.bilan()["points"][0]
            self.assertEqual(p["questions"], [False] + [True] * (nq - 1))

    def test_correction_ouverte_vides_non_reussies(self):
        e = Eleve(problemes(7, 1))
        e.ouvrir_correction(0, faux=(1,), vides=(2, 3, 4))
        bil = e.bilan()
        self.assertEqual((bil["bonnes"], bil["total"]), (0, 4))
        qs = bil["points"][0]["questions_pedagogiques"]
        self.assertEqual([bool(q.get("hors_difficulte")) for q in qs],
                         [False, True, True, True])
        g = e.groupe()
        self.assertEqual(g["stats"]["questions"], 4)
        self.assertEqual(set(g["stats"]["etapes"]), {"Début du problème"})
        self.assertIn("mc-heat-vide", _html_tableau(bil["points"]))
        self.assertIn("Q4", _html_tableau(bil["points"]))

    def test_vide_apres_question_juste_est_une_difficulte(self):
        e = Eleve(problemes(8, 1))
        e.ouvrir_correction(0, vides=(5,))
        self.assertEqual(e.groupe()["stats"]["etapes"]["Résolution finale"],
                         {"total": 1, "bonnes": 0})

    def test_reponse_apres_correction_ignoree(self):
        e = Eleve(problemes(9, 1))
        e.ouvrir_correction(0, vides=(4, 5))
        e.verifier(0)
        self.assertEqual(e.bilan()["bonnes"], 3)

    def test_anciennes_series_non_recalculees(self):
        for n in (6, 7, 8, 9):
            e = Eleve(problemes(n, 3), nouvelle=False)
            e.verifier(0, vides=(1,))
            e.verifier(0)
            e.ouvrir_correction(1)
            e.verifier(2, faux=(1,))
            e.verifier(2)
            bil = e.bilan()
            self.assertEqual((len(bil["points"]), bil["exclus"]), (1, 2))
            self.assertEqual(bil["bonnes"], bil["total"] - 1)
            self.assertNotIn(CLE_PREMIERES_REPONSES, e.reponses)

    def test_marqueur_seulement_n6_n9_chapitre_1(self):
        exs = [{"mathicap_chapitre": CH, "mathicap_niveau": 5},
               {"mathicap_chapitre": "2. X", "mathicap_niveau": 7},
               {"mathicap_chapitre": CH, "mathicap_niveau": 7}]
        mp.marquer_exercices(exs)
        self.assertEqual([mp.MARQUEUR_REGLE in e for e in exs], [False, False, True])


class TestConseil(unittest.TestCase):
    def joue(self, niveau, scores):
        """scores : nombre de questions ratées au début de chaque problème."""
        e = Eleve(problemes(niveau, len(scores)))
        for i, r in enumerate(scores):
            e.verifier(i, faux=r if isinstance(r, tuple) else tuple(range(1, r + 1)))
        return e.groupe()

    def test_progres_recents(self):
        g = self.joue(7, [3] * 8 + [0] * 5 + [1])
        self.assertEqual(g["statut"], "progression_envisageable")
        self.assertIn("15 questions sur 16 dans tes 4 derniers problèmes",
                      conseil_argumente(g)[2])

    def test_baisse_recente(self):
        g = self.joue(7, [0] * 10 + [2, 2, 2, 2])
        self.assertGreaterEqual(g["taux"], .8)
        self.assertEqual(g["statut"], "a_consolider")

    def test_nombre_de_problemes(self):
        """5 problèmes en N6, 4 en N7-N9 (allègement du 25/12/2026)."""
        for n, nb in ((6, 5), (7, 4), (8, 4), (9, 4)):
            g = self.joue(n, [0] * (nb - 1))
            self.assertEqual(g["statut"], "echantillon_insuffisant")
            self.assertIn("Encore 1", conseil_argumente(g)[2])
            g = self.joue(n, [0] * nb)
            self.assertIn(g["statut"], ("encourageant", "progression_envisageable"))

    def test_seuils_de_reussite(self):
        self.assertEqual([mp.questions_demandees(t) for t in (16, 20)], [13, 16])
        self.assertIn("13 questions sur 16", mp.explication_page(7))
        for n in (6, 8, 9):
            self.assertIn("16 questions sur 20", mp.explication_page(n))
        self.assertIn("5 derniers problèmes, et la dernière question d'au moins 4",
                      mp.explication_page(6))

    def test_derniere_question_seule_bloque(self):
        """14/16 avec 2 dernières questions sur 4 : on reste, et on dit pourquoi."""
        for n in (7, 8, 9):
            fin = 4 if n == 7 else 5
            g = self.joue(n, [(fin,), 0, (fin,), 0])
            p = conseil_argumente(g)[2]
            self.assertEqual(g["statut"], "a_consolider")
            self.assertIn("Ta priorité est la dernière question : "
                          "2 réussies sur 4, il en faut 3.", p)
            self.assertNotIn("Tu as réussi", p)  # le taux suffit : rien à en dire
        g = self.joue(6, [(4,), 0, (4,), 0, 0])
        p = conseil_argumente(g)[2]
        self.assertEqual(g["statut"], "a_consolider")
        self.assertIn("la dernière question : 3 réussies sur 5, il en faut 4.", p)
        self.assertIn("refais des problèmes, jusqu'à la dernière question", p)

    def test_une_derniere_question_ratee_est_toleree(self):
        for n, nb in ((6, 5), (7, 4)):
            g = self.joue(n, [(4,)] + [0] * (nb - 1))
            self.assertIn(g["statut"], ("encourageant", "progression_envisageable"))

    def test_derniere_question_vide_ne_compte_pas_juste(self):
        """Vide après une erreur : pas une difficulté, mais pas réussie non plus."""
        e = Eleve(problemes(8, 6))
        for i in range(6):
            if i in (3, 5):
                e.ouvrir_correction(i, faux=(4,), vides=(5,))
            else:
                e.verifier(i)
        g = e.groupe()
        self.assertEqual(g["dernieres_questions"],
                         {"total": 4, "bonnes": 2, "suffisant": False})
        self.assertNotIn("Résolution finale", {d["label"] for d in g["difficultes"]})
        self.assertEqual(g["statut"], "a_consolider")
        self.assertIn("la dernière question : 2 réussies sur 4", conseil_argumente(g)[2])

    def _points(self, types_rates, types):
        """4 problèmes N8 synthétiques : type de chaque question, questions ratées."""
        return [{"chapitre": CH, "niveau": 8, "date": f"2026-12-{i + 1:02d}", "numero": 1,
                 "total": 5, "bonnes": 0, "numero_question_fiable": True,
                 "avec_texte_libre": False,
                 "questions_pedagogiques": [
                     {"numero": q, "bonne": (i, q) not in types_rates, "explicite": True,
                      "competences": [types.get((i, q), f"T{i}{q}")]}
                     for q in range(1, 6)]} for i in range(4)]

    def test_difficulte_repetee_deux_erreurs_sur_trois(self):
        lots3 = {(0, 2): "Lots", (1, 3): "Lots", (2, 2): "Lots"}
        g = analyser_bilan(self._points({(0, 2), (1, 3)}, lots3))[0]
        self.assertEqual(g["statut"], "a_consolider")
        self.assertIn("Lots", conseil_argumente(g)[2])
        # 2 erreurs sur 5 : moins de 50 %, pas une difficulté répétée.
        lots5 = dict(lots3) | {(2, 3): "Lots", (3, 3): "Lots"}
        g = analyser_bilan(self._points({(0, 2), (1, 3)}, lots5))[0]
        self.assertEqual(g["statut"], "progression_envisageable")
        # 2 erreurs sur 2 questions : trop peu pour conclure.
        g = analyser_bilan(self._points({(0, 2), (1, 3)}, {(0, 2): "Lots", (1, 3): "Lots"}))[0]
        self.assertEqual(g["statut"], "progression_envisageable")

    def test_debut_des_problemes_signale_sans_bloquer(self):
        g = analyser_bilan(self._points({(0, 1), (1, 1)}, {}))[0]
        self.assertEqual(g["statut"], "progression_envisageable")
        self.assertIn("À surveiller : la première question", conseil_argumente(g)[2])

    def test_derniere_question_nommee_dans_la_phrase_principale(self):
        g = self.joue(8, [(5,)] * 4)
        p = conseil_argumente(g)[2]
        self.assertEqual(g["statut"], "a_consolider")
        self.assertIn("la dernière question : aucune réussie sur 4, il en faut 3", p)
        self.assertIn("Q1, Q2, Q3 et Q4 sont toujours justes", p)

    def test_cas_d_amor_n7(self):
        """Capture du 25/12/2026 : conseil court, sans phrase fausse."""
        e = Eleve(problemes(7, 6))
        e.verifier(0, faux=(4,))
        e.ouvrir_correction(1, faux=(2, 3), vides=(4,))
        for i, faux in ((2, (4,)), (3, ()), (4, (3, 4)), (5, (4,))):
            e.verifier(i, faux=faux)
        g = e.groupe()
        p = conseil_argumente(g)[2]
        self.assertTrue(p.startswith(
            "Tu commences bien : dans tes 4 derniers problèmes, Q1 et Q2 sont toujours "
            "justes. Tu as réussi 12 questions sur 16 : il en faut 13. Ta priorité est "
            "la dernière question : 1 réussie sur 4, il en faut 3."), p)
        self.assertTrue(p.endswith("Reste au niveau 7 et fais les 3 exercices ciblés."), p)
        self.assertEqual(g["stats"]["etapes"]["Résolution finale"], {"total": 5, "bonnes": 1})
        self.assertIn("1 case vide (○) après une question ratée n'est pas comptée",
                      texte_vides_hors_tableaux(1))

    def test_debut_reussi_seulement_si_vrai(self):
        p = conseil_argumente(self.joue(7, [(1, 4), 0, (4,), (4,)]))[2]
        self.assertNotIn("Tu commences bien", p)
        p = conseil_argumente(self.joue(7, [(2, 4), 0, (4,), (4,)]))[2]
        self.assertIn("Q1 est toujours juste.", p)

    def test_n9_sans_niveau_10(self):
        for scores in ([0] * 6, [0] * 3, [3] * 6, [(5,)] * 6):
            texte = " ".join(conseil_argumente(self.joue(9, scores)))
            self.assertNotIn("niveau 10", texte)
            self.assertNotIn("passage", texte)
            self.assertNotIn("niveau suivant", texte)

    def test_problemes_a_terminer_annonces(self):
        e = Eleve(problemes(7, 7))
        for i in range(6):
            e.verifier(i)
        e.verifier(6, vides=(4,))
        self.assertIn("1 problème à terminer", conseil_argumente(e.groupe())[2])


class TestN6(unittest.TestCase):
    def groupe(self, suite):
        """suite : [(indice de notion, questions justes sur 4)]."""
        pts = [{"chapitre": CH, "niveau": 6, "date": f"2026-12-{i + 1:02d}", "numero": 1,
                "notion": PARTIES_CHAPITRE_1[n], "total": 4, "bonnes": k,
                "numero_question_fiable": True, "avec_texte_libre": False,
                "questions_pedagogiques": [
                    {"numero": q, "bonne": q <= k, "explicite": True, "competences": []}
                    for q in range(1, 5)]} for i, (n, k) in enumerate(suite)]
        return analyser_bilan(pts)[0]

    def test_cinq_notions_demandees(self):
        g = self.groupe([(0, 4), (1, 4), (2, 4), (3, 4), (0, 4), (1, 4)])
        self.assertEqual(g["statut"], "a_completer")
        self.assertIn("Distributivité simple", conseil_argumente(g)[2])

    def test_deux_sur_quatre_signale_puis_bloque(self):
        base = [(i, 4) for i in range(5)]
        g = self.groupe(base + [(1, 2)])
        self.assertEqual(g["statut"], "encourageant")
        self.assertIn("À surveiller", conseil_argumente(g)[2])
        g = self.groupe(base + [(0, 4), (2, 4), (1, 2), (3, 4), (4, 4), (1, 2)])
        self.assertEqual(g["statut"], "a_consolider")

    def test_un_sur_quatre_bloque_jusqu_a_trois_sur_quatre(self):
        base = [(0, 4), (2, 4), (3, 4), (4, 4), (0, 4), (1, 1)]
        self.assertEqual(self.groupe(base)["statut"], "a_consolider")
        self.assertIn("Ta priorité : « ",
                      conseil_argumente(self.groupe(base))[2])
        # 2/4 après 1/4 ne suffit pas ; 3/4 débloque.
        self.assertEqual(self.groupe(base + [(2, 4), (3, 4), (4, 4), (0, 4), (1, 2)])
                         ["statut"], "a_consolider")
        self.assertFalse(self.groupe(base + [(1, 3)])["difficultes"])
        # Les deux seuils (16/20 et dernière question) s'appliquent en plus.
        g = self.groupe(base + [(1, 4)])
        self.assertEqual(g["statut"], "encourageant")
        self.assertFalse(g["difficultes"])

    def test_tour_de_role(self):
        notions = list(PARTIES_CHAPITRE_1)
        series, vues = [], []
        rnd = random.Random(3)
        for _ in range(10):
            tirage = mp.notions_a_tour_de_role(series, notions, 3, rnd.shuffle)
            vues += tirage
            series.insert(0, {
                "exercices": [{"mathicap_chapitre": CH, "mathicap_niveau": 6,
                               "mathicap_partie": n} for n in tirage],
                "reponses": {str(i): {"champs": {"a": "1"}} for i in (1, 2, 3)}})
        for i in range(0, 30, 5):
            self.assertEqual(len(set(vues[i:i + 5])), 5)

    def test_probleme_non_commence_ne_fait_pas_passer_le_tour(self):
        n = list(PARTIES_CHAPITRE_1)
        s = [{"exercices": [{"mathicap_chapitre": CH, "mathicap_niveau": 6,
                             "mathicap_partie": x} for x in n[:2]],
              "reponses": {"1": {"champs": {"a": "3"}}, "2": {"champs": {"a": ""}}}}]
        self.assertEqual(set(mp.notions_a_tour_de_role(s, n, 4, random.shuffle)), set(n[1:]))


class TestCibles(unittest.TestCase):
    def test_trois_modeles_differents_et_difficulte_presente(self):
        for d, capacite in ((1, 26), (2, 24), (3, 33)):
            candidats = banque.generer_exercices_priorites(d, capacite)
            for source in candidats:
                types = {t for v in competences_par_question(source).values() for t in v}
                for etape in sorted(types) + ["Résolution finale"]:
                    cibles = mp.modeles_cibles(source, etape, candidats)
                    ids = {c["id"] for c in cibles}
                    self.assertEqual(len(ids), 3)
                    self.assertNotIn(source["id"], ids)
                    if etape == "Résolution finale":
                        continue
                    possibles = sum(any(etape in v for v in competences_par_question(c).values())
                                    for c in candidats if c["id"] != source["id"])
                    presents = sum(any(etape in v for v in competences_par_question(c).values())
                                   for c in cibles)
                    self.assertEqual(presents, min(3, possibles), (source["id"], etape))

    def test_meme_famille_d_abord(self):
        candidats = banque.generer_exercices_priorites(3, 33)
        source = next(c for c in candidats if c["id"] == "P9-M17")
        cibles = mp.modeles_cibles(source, "Résolution finale", candidats)
        self.assertEqual({famille(c["id"]) for c in cibles}, {"F7"})


if __name__ == "__main__":
    unittest.main()
