"""Lot validé par Amor le 23/12/2026 : exercices mélangés N1-N5, seuils du
conseil par niveau, Défi rattrapé et règle du 2e échec de suite (3a)."""

import re
import unittest
from pathlib import Path

import mathicap_defi as d
import mathicap_melange as m
from mathicap_adaptatif import analyser_bilan, conseil_argumente

CH = "1. Opérations"
APP = Path(__file__).with_name("app.py").read_text(encoding="utf-8")


def notions_de(exercice, niveau):
    return [n for n, _ in m.compter_notions([exercice], niveau).items() for _ in range(_)]


class Melange(unittest.TestCase):
    def test_quatre_notions_differentes_par_exercice(self):
        for niveau in m.NIVEAUX:
            for graine in range(15):
                serie = m.generer_serie(niveau, 5, {}, comptes={}, deja_vues=set())
                self.assertEqual(len(serie), 5)
                for ex in serie:
                    self.assertTrue(m.est_melange(ex))
                    vues = m.compter_notions([ex], niveau)
                    self.assertEqual(len(vues), 4, (niveau, vues))
                    self.assertEqual(sum(vues.values()), 4)
                    numeros = {c.get("question") for c in ex["champs_reponse"]}
                    self.assertEqual(numeros, {1, 2, 3, 4})

    def test_tour_de_role_une_notion_ne_revient_pas_trop_tot(self):
        # N1 : 10 notions, 5 exercices = chaque notion 2 fois exactement.
        for _ in range(10):
            serie = m.generer_serie(1, 5, {}, comptes={}, deja_vues=set())
            comptes = m.compter_notions(serie, 1)
            self.assertEqual(sorted(comptes.values()), [2] * 10)
            # Les 10 premières questions couvrent les 10 notions.
            premieres = m.compter_notions(serie[:2], 1)
            self.assertEqual(len(premieres), 8)
        # N3-N5 : 5 parties, 5 exercices = 4 questions par partie.
        for niveau in (3, 4, 5):
            comptes = m.compter_notions(m.generer_serie(niveau, 5, {}, {}, set()), niveau)
            self.assertEqual(sorted(comptes.values()), [4] * 5)

    def test_tour_de_role_suit_l_historique(self):
        serie = m.generer_serie(2, 2, {}, comptes={}, deja_vues=set())
        comptes = m.compter_notions(serie, 2)
        suite = m.generer_serie(2, 1, {}, comptes=comptes, deja_vues=set())
        nouvelles = m.compter_notions(suite, 2)
        # 8 notions vues sur 11 : les 3 restantes passent en premier.
        manquantes = {n for n, _ in m.notions_du_niveau(2)} - set(comptes)
        self.assertTrue(manquantes <= set(nouvelles))

    def test_styles_varies_n3_n5(self):
        attendu = {3: ["calcul", "calcul", "calcul", "trou"],
                   4: ["autre", "calcul", "calcul", "trou"],
                   5: ["autre", "calcul", "calcul", "trou"]}
        for niveau in (3, 4, 5):
            for ex in m.generer_serie(niveau, 10, {}, {}, set()):
                styles = sorted(m.style_question(q) for q in d._questions(ex))
                self.assertEqual(styles, attendu[niveau])

    def test_exercice_similaire_et_cible(self):
        ex = m.generer_serie(4, 1, {}, {}, set())[0]
        noms = ex[m.MARQUEUR]["notions"]
        autre = m.exercice_sur(4, noms, {})
        self.assertEqual(set(m.compter_notions([autre], 4)), set(noms))
        mono = m.exercice_mono(4, noms[0], {})
        self.assertFalse(m.est_melange(mono))
        self.assertEqual(mono.get("mathicap_partie"), noms[0])
        lib = m.notions_du_niveau(1)[0][0]
        mono = m.exercice_mono(1, lib, {})
        mono["mathicap_niveau"] = 1  # posé par l'appli
        self.assertEqual(m.compter_notions([mono], 1), {lib: 4})

    def test_exercices_cibles_melanges(self):
        # Demande d'Amor du 23/12 : 3 exercices mélangés sur les notions à retravailler.
        trois = ["Multiples", "Diviseurs", "Divisibilité par 2, 3, 4, 5, 9 et 10"]
        for _ in range(10):
            serie = m.exercices_cibles(1, trois, 3, {}, set())
            self.assertEqual(len(serie), 3)
            total = m.compter_notions(serie, 1)
            self.assertEqual(set(total), set(trois))
            self.assertEqual(sorted(total.values()), [4, 4, 4])  # 12 questions
            for ex in serie:
                self.assertEqual(len(m.compter_notions([ex], 1)), 3)
            cinq = list(m.PARTIES_N3_N5) if hasattr(m, "PARTIES_N3_N5") else [
                n for n, _ in m.notions_du_niveau(4)]
            for ex in m.exercices_cibles(4, cinq, 3, {}, set()):
                self.assertEqual(len(m.compter_notions([ex], 4)), 4)  # jamais 2 fois
        une = m.exercices_cibles(3, ["Priorités opératoires"], 3, {}, set())
        self.assertEqual(m.compter_notions(une, 3), {"Priorités opératoires": 12})
        self.assertEqual(m.exercices_cibles(1, ["Inconnue"]), [])
        tableau = Path(__file__).with_name("mathicap_tableau_bilan.py").read_text()
        self.assertIn("return dict(cible, notions=notions)", tableau)
        self.assertIn("_mc_melange.exercices_cibles(", APP)
        self.assertIn('return "Exercices ciblés"', APP)  # liste des séries

    def test_retours_23_12_soir(self):
        # Bouton d'entraînement d'un Défi ouvert dans Mes séries : renvoi vers Exercices.
        i = APP.index('isinstance(st.session_state.get("_mc_defi_entrainement_v1"), dict)):')
        self.assertIn('st.query_params["vue"] = "exercices"', APP[i:i + 400])
        self.assertLess(i, APP.index('commande_defi = st.session_state.pop("_mc_defi_entrainement_v1"'))
        # Tour de rôle : seuls les exercices vérifiés comptent.
        i = APP.index("def _mc_comptes_notions(")
        self.assertIn("str(rang) in premieres", APP[i:i + 2500])
        tableau = Path(__file__).with_name("mathicap_tableau_bilan.py").read_text()
        self.assertIn('not etat["dernier"]["reussi"] and etat["restantes"]', tableau)

    def test_branchement_app(self):
        self.assertIn("exercices_melanges = _mc_melange.generer_serie(", APP)
        self.assertIn("comptes=_mc_comptes_notions(chapitre, niveau_reel)", APP)
        self.assertIn("if _mc_melange.est_melange(exercice):\n        return True", APP)
        self.assertIn("_mc_melange.exercice_mono(", APP)
        # La fonction est définie avant son usage de haut niveau.
        self.assertLess(APP.index("def _mc_comptes_notions("),
                        APP.index("exercices_melanges = _mc_melange.generer_serie("))


def point(niveau, notions, resultats, date, numero=1):
    """Exercice mélangé : une notion par question."""
    qs = []
    for i, (nom, r) in enumerate(zip(notions, resultats), 1):
        q = {"numero": i, "bonne": r, "explicite": True,
             "competences": [nom] if niveau <= 2 else []}
        if niveau > 2:
            q["notion"] = nom
        qs.append(q)
    return {"chapitre": CH, "niveau": niveau, "date": date,
            "questions_pedagogiques": qs, "total": len(qs), "bonnes": sum(resultats),
            "notion": m.PARTIE_MELANGE, "numero_question_fiable": True,
            "avec_texte_libre": False, "code_reprise": "X", "numero": numero}


def serie_points(niveau, rate=None, combien=1):
    """5 (N1) / 6 (N2) / 5 (N3-N5) exercices mélangés ; `rate` : notion ratée
    `combien` fois (sur ses 2 ou 4 questions)."""
    noms = [n for n, _ in m.notions_du_niveau(niveau)]
    file, pts, faits = [], [], {}
    nb = 6 if niveau == 2 else 5
    for k in range(nb):
        groupe = []
        while len(groupe) < 4:
            if not file:
                file = list(noms)
            nom = file.pop(0)
            if nom not in groupe:
                groupe.append(nom)
            else:
                file.append(nom)
        res = []
        for nom in groupe:
            faits[nom] = faits.get(nom, 0) + 1
            res.append(not (nom == rate and faits[nom] <= combien))
        pts.append(point(niveau, groupe, res, f"2026-12-23T1{k}:00:00+00:00", k + 1))
    return pts


def groupe(points):
    gs = analyser_bilan(points)
    assert len(gs) == 1
    return gs[0]


class Conseil(unittest.TestCase):
    def test_niveau_suivant_apres_5_ou_6_exercices(self):
        self.assertEqual(groupe(serie_points(1))["statut"], "encourageant")
        self.assertEqual(groupe(serie_points(2))["statut"], "encourageant")
        for n in (3, 4, 5):
            self.assertEqual(groupe(serie_points(n))["statut"], "encourageant")

    def test_4_exercices_ne_suffisent_pas_en_n1(self):
        g = groupe(serie_points(1)[:4])
        self.assertNotEqual(g["statut"], "encourageant")
        _, _, p = conseil_argumente(g)
        self.assertNotIn("Tu peux envisager le niveau 2", p)

    def test_n1_zero_sur_deux_bloque(self):
        lib = m.notions_du_niveau(1)[4][0]
        g = groupe(serie_points(1, rate=lib, combien=2))
        _, _, p = conseil_argumente(g)
        self.assertIn("Reste au niveau 1", p)
        self.assertIn(f"« {lib} »", p)

    def test_n1_un_sur_deux_signale_sans_bloquer(self):
        lib = m.notions_du_niveau(1)[4][0]
        g = groupe(serie_points(1, rate=lib, combien=1))
        self.assertEqual(g["statut"], "encourageant")
        _, _, p = conseil_argumente(g)
        self.assertIn("Tu peux envisager le niveau 2", p)
        self.assertIn(f"« {lib} » (1 réussie sur 2)", p)

    def test_n1_un_sur_deux_confirme_sur_quatre_bloque(self):
        lib = m.notions_du_niveau(1)[4][0]
        pts = serie_points(1, rate=lib, combien=1)
        # 5 nouveaux exercices : la notion revient 2 fois, ratée 1 fois.
        suite = serie_points(1, rate=lib, combien=1)
        for k, p in enumerate(suite):
            p["date"] = f"2026-12-24T1{k}:00:00+00:00"
        g = groupe(pts + suite)
        _, _, p = conseil_argumente(g)
        self.assertIn("Reste au niveau 1", p)  # 2/4 : confirmé

    def test_n3_n5_inchanges(self):
        g = groupe(serie_points(4, rate="Priorités opératoires", combien=2))
        _, _, p = conseil_argumente(g)
        self.assertIn("Tu peux envisager le niveau 5", p)  # 2/4 : signalé
        g = groupe(serie_points(4, rate="Priorités opératoires", combien=3))
        _, _, p = conseil_argumente(g)
        self.assertIn("Reste au niveau 4", p)  # 1/4 : bloque


def defi(niveau, date, bonnes, total, ratees, code="D"):
    return {"type": "defi", "niveau": niveau, "date": date, "code": code,
            "reussi": bonnes >= 0.8 * total, "ratees": ratees,
            "bonnes": bonnes, "total": total}


def entr(niveau, date, notion, reussi=True):
    return {"type": "entrainement", "niveau": niveau, "date": date, "code": "E",
            "notion": notion, "reussi": reussi}


class Rattrapage(unittest.TestCase):
    def test_seuil(self):
        self.assertTrue(d.rattrapable(6, 10))
        self.assertTrue(d.rattrapable(7, 11))   # N2 : au plus 4 notions ratées
        self.assertFalse(d.rattrapable(5, 10))
        self.assertFalse(d.rattrapable(6, 11))
        self.assertFalse(d.rattrapable(8, 10))  # Défi réussi

    def test_messages_fin_entrainement(self):
        ex = d.entrainement_sur(3, ["Priorités opératoires", "Distributivité simple"], {},
                                defi_reussi=False, score=(7, 10))
        from test_defi_passage_20261222 import rater
        fin = d.fin_entrainement(ex, rater(ex, {"Distributivité simple": 1}))
        self.assertEqual(fin["message"], "Bravo, tu as rattrapé « Priorités opératoires », "
                         "« Distributivité simple ». Ton niveau 3 est validé : tu peux passer "
                         "au niveau 4.")
        fin = d.fin_entrainement(ex, rater(ex, {"Distributivité simple": 2}))
        self.assertFalse(fin["reussi"])
        self.assertTrue(fin["rattrapage"])
        self.assertEqual(fin["a_revoir"], ["Distributivité simple"])
        self.assertIn("s'il est réussi, ton niveau 3 sera validé", fin["message"])
        ex = d.entrainement_sur(3, ["Priorités opératoires"], {}, score=(5, 10))
        fin = d.fin_entrainement(ex, [[True] * 4])
        self.assertEqual(fin["message"], "Bravo, tu as réussi l'entraînement sur « Priorités "
                         "opératoires ». Ton Défi (5/10) était sous 60 %, donc l'entraînement "
                         "ne suffit pas. Pour valider le niveau, réussis un nouveau Défi "
                         "niveau 3, disponible demain.")
        self.assertNotIn("Retente", fin["message"])

    def test_entrainement_melange_historique(self):
        # Demande d'Amor du 24/12 : entraînement mélangé, bilan par notion.
        from test_defi_passage_20261222 import rater
        import mathicap_melange as mel
        trois = ["Division euclidienne", "Multiples", "Distributivité : calcul astucieux"]
        ex = d.entrainement_sur(2, trois, {}, score=(7, 11))
        self.assertEqual(len(ex), 3)
        self.assertEqual(mel.compter_notions(ex, 2), {n: 4 for n in trois})
        six = [n for n, _ in mel.notions_du_niveau(2)][:6]
        self.assertEqual(len(d.entrainement_sur(2, six, {})), 5)  # 5 exercices au plus
        self.assertEqual(set(mel.compter_notions(d.entrainement_sur(2, six, {}), 2)), set(six))
        statuts = rater(ex, {"Multiples": 2})
        bilan = d.reussite_par_notion(ex, statuts)
        self.assertEqual(bilan["Multiples"], [2, 4])
        self.assertFalse(d.notion_reussie(*bilan["Multiples"]))
        self.assertTrue(d.notion_reussie(*bilan["Division euclidienne"]))

    def test_etat_rattrape(self):
        h = [defi(1, "2026-12-23T10", 7, 10, ["Multiples", "Diviseurs"]),
             entr(1, "2026-12-23T11", "Multiples")]
        e = d.etat_niveau(h, 1)
        self.assertFalse(e["rattrape"])
        self.assertEqual(e["restantes"], ["Diviseurs"])
        e = d.etat_niveau(h + [entr(1, "2026-12-23T12", "Diviseurs")], 1)
        self.assertTrue(e["rattrape"])
        self.assertEqual(e["a_reussir"], [])
        # Sous 60 % : jamais rattrapé.
        h = [defi(1, "2026-12-23T10", 5, 10, ["Multiples"]),
             entr(1, "2026-12-23T11", "Multiples")]
        self.assertFalse(d.etat_niveau(h, 1)["rattrape"])

    def test_deuxieme_echec(self):
        h = [defi(2, "2026-12-22T10", 5, 11, ["Multiples"], "A")]
        self.assertEqual(d.etat_niveau(h, 2)["a_reussir"], [])  # 1er échec
        h.append(defi(2, "2026-12-23T10", 4, 11, ["Diviseurs", "Multiples"], "B"))
        e = d.etat_niveau(h, 2)
        self.assertEqual(e["echecs"], 2)
        self.assertEqual(e["a_reussir"], ["Diviseurs", "Multiples"])
        h.append(entr(2, "2026-12-23T11", "Diviseurs"))
        h.append(entr(2, "2026-12-23T12", "Multiples", reussi=False))
        self.assertEqual(d.etat_niveau(h, 2)["a_reussir"], ["Multiples"])
        h.append(entr(2, "2026-12-23T13", "Multiples"))
        self.assertEqual(d.etat_niveau(h, 2)["a_reussir"], [])  # Défi rouvert
        # 3e échec : même règle.
        h.append(defi(2, "2026-12-24T10", 5, 11, ["Diviseurs"], "C"))
        self.assertEqual(d.etat_niveau(h, 2)["a_reussir"], ["Diviseurs"])
        # Un Défi réussi remet le compteur à zéro.
        h.append(defi(2, "2026-12-25T10", 10, 11, [], "D"))
        h.append(defi(2, "2026-12-26T10", 5, 11, ["Diviseurs"], "E"))
        self.assertEqual(d.etat_niveau(h, 2)["a_reussir"], [])

    def test_message_trop_tot(self):
        self.assertEqual(
            d.message_trop_tot(["Diviseurs"]),
            "Ce Défi est encore un peu tôt. Ce n'est pas grave : entraîne-toi sur "
            "« Diviseurs », le Défi reviendra dès que tu l'auras réussie.")
        self.assertIn("les auras réussies.", d.message_trop_tot(["A", "B"]))

    def test_conseil(self):
        g = {"niveau": 1, "statut": "a_consolider"}
        h = [defi(1, "2026-12-23T10", 7, 10, ["Multiples"]),
             entr(1, "2026-12-23T11", "Multiples")]
        p = d.proposition_niveau(g, "Texte. Dernier Défi niveau 1 : 7/10. Retente.",
                                 d.etats_par_niveau(h))
        self.assertEqual(p, "Défi niveau 1 rattrapé : 7/10, puis entraînement réussi sur "
                         "« Multiples ». Ton niveau 1 est validé : tu peux passer au "
                         "niveau 2.")
        h = [defi(1, "2026-12-22T10", 5, 10, ["Multiples"], "A"),
             defi(1, "2026-12-23T10", 5, 10, ["Multiples"], "B")]
        p = d.proposition_niveau(g, "Texte. Dernier Défi niveau 1 : 5/10. Retente.",
                                 d.etats_par_niveau(h))
        self.assertTrue(p.startswith("Dernier Défi niveau 1 : 5/10. Ce Défi est "
                                     "encore un peu tôt."))
        self.assertIn("séries d'exercices du niveau 1", p)
        self.assertNotIn("Retente", p)
        g = {"niveau": 1, "statut": "defi_reussi"}
        self.assertEqual(d.proposition_niveau(g, "X", d.etats_par_niveau(h)), "X")
        # Défi rouvert après l'entraînement : plus de « retente demain ».
        h.append(entr(1, "2026-12-23T11", "Multiples"))
        g = {"niveau": 1, "statut": "a_consolider"}
        p = d.proposition_niveau(g, "Texte. Dernier Défi niveau 1 : 5/10. Retente.",
                                 d.etats_par_niveau(h, "2026-12-23"))
        self.assertEqual(p, "Dernier Défi niveau 1 : 5/10. Tu as réussi l'entraînement sur "
                         "ses notions. Ton Défi (5/10) était sous 60 %, donc l'entraînement "
                         "ne suffit pas. Pour valider le niveau, réussis un nouveau Défi "
                         "niveau 1, disponible demain.")
        # Un entraînement d'un autre niveau ne compte pas.
        h = [defi(3, "2026-12-22T10", 5, 10, ["Priorités opératoires"], "A"),
             defi(3, "2026-12-23T10", 5, 10, ["Priorités opératoires"], "B"),
             entr(4, "2026-12-23T11", "Priorités opératoires")]
        self.assertEqual(d.etat_niveau(h, 3)["a_reussir"], ["Priorités opératoires"])
        # 2e échec mais Défi rattrapable : le conseil parle du rattrapage.
        h = [defi(3, "2026-12-22T10", 5, 10, ["Priorités opératoires"], "A"),
             defi(3, "2026-12-23T10", 7, 10, ["Priorités opératoires"], "B")]
        p = d.proposition_niveau({"niveau": 3, "statut": "a_consolider"}, "Texte.",
                                 d.etats_par_niveau(h))
        self.assertIn("Tu es tout près : réussis l'entraînement sur « Priorités "
                      "opératoires » et ton niveau 3 sera validé.", p)

    def test_branchement_app(self):
        self.assertIn('key="mathicap_defi_avant"', APP)
        self.assertIn('_mc_etat_garde["a_reussir"]', APP)
        self.assertIn("_mc_defi.proposition_niveau(", APP)
        self.assertIn('"score": [r["bonnes"], r["total"]]', APP)
        self.assertIn("score=commande_defi.get(\"score\")", APP)
        self.assertLess(APP.index("def _mc_etat_defi("),
                        APP.index('_mc_etat_bouton = _mc_etat_defi(chapitre, niveau_reel)'))
        tableau = Path(__file__).with_name("mathicap_tableau_bilan.py").read_text()
        self.assertIn("proposition_niveau(g, proposition, etats_defi)", tableau)
        self.assertIn("suivi_defis=_mc_suivi_defis", APP)
        self.assertNotRegex(APP, re.compile(r"Retente ta chance demain avec un nouveau Défi\.\""))


if __name__ == "__main__":
    unittest.main()


class ParcoursDefi24(unittest.TestCase):
    """Test d'Amor du 24/12 : la page Exercices et Mes séries / Ma progression
    donnent la même suite pour chaque parcours du Défi."""
    JOUR = "2026-12-24"
    NOTIONS = ["Multiples", "Diviseurs"]

    def g(self, classiques=False):
        points = [{"defi": True}, {"apres_defi": True}]
        if classiques:
            points.append({})
        return {"niveau": 2, "statut": "a_consolider", "points": points}

    BASE = ("Ton taux de réussite est de 72 %. Il faut 80 % pour envisager le niveau "
            "suivant. Continue au niveau 2 : refais des séries pour consolider. "
            "Dernier Défi niveau 2 : 5/11. Entraîne-toi sur « Multiples ».")

    def etat(self, h, jour=None):
        return d.etats_par_niveau(h, jour or self.JOUR)

    def fin(self, bonnes, ratees, aujourdhui):
        from test_defi_passage_20261222 import rater
        ex = d.entrainement_sur(2, self.NOTIONS, {}, score=(bonnes, 11))
        return d.fin_entrainement(ex, rater(ex, {n: 4 for n in ratees}),
                                  defi_aujourdhui=aujourdhui)

    def test_cas_amor_sous_60_meme_jour(self):
        h = [defi(2, "2026-12-24T08:00:00+00:00", 5, 11, self.NOTIONS)]
        h += [entr(2, "2026-12-24T09:00:00+00:00", n) for n in self.NOTIONS]
        p = d.proposition_niveau(self.g(), self.BASE, self.etat(h))
        self.assertNotIn("taux de réussite", p)   # aucune série classique
        self.assertNotIn("repasser", p)
        self.assertIn("disponible demain.", p)
        self.assertIn("était sous 60 %", p)
        fin = self.fin(5, [], True)
        # Même suite sur les deux pages.
        self.assertTrue(fin["message"].endswith(d.phrase_nouveau_defi(2, True)))
        self.assertTrue(p.endswith(d.phrase_nouveau_defi(2, True)))

    def test_lendemain(self):
        h = [defi(2, "2026-12-23T08:00:00+00:00", 5, 11, self.NOTIONS)]
        h += [entr(2, "2026-12-24T09:00:00+00:00", n) for n in self.NOTIONS]
        p = d.proposition_niveau(self.g(), self.BASE, self.etat(h))
        self.assertTrue(p.endswith("disponible dès maintenant."))
        self.assertTrue(self.fin(5, [], False)["message"].endswith("disponible dès maintenant."))

    def test_avec_series_classiques(self):
        h = [defi(2, "2026-12-24T08:00:00+00:00", 5, 11, self.NOTIONS)]
        p = d.proposition_niveau(self.g(True), self.BASE, self.etat(h))
        self.assertTrue(p.startswith("Dernier Défi niveau 2 : 5/11. Entraîne-toi sur "
                                     "« Multiples », « Diviseurs ». Pour valider le niveau, "
                                     "réussis un nouveau Défi niveau 2, disponible demain."))
        self.assertIn(" Avec tes séries d'exercices : ton taux de réussite est de 72 %.", p)
        self.assertEqual(p.count("Dernier Défi"), 1)

    def test_entrainement_non_fait_ou_partiel(self):
        h = [defi(2, "2026-12-24T08:00:00+00:00", 5, 11, self.NOTIONS)]
        p = d.proposition_niveau(self.g(), self.BASE, self.etat(h))
        self.assertEqual(p, "Dernier Défi niveau 2 : 5/11. Entraîne-toi sur « Multiples », "
                         "« Diviseurs ». Pour valider le niveau, réussis un nouveau Défi "
                         "niveau 2, disponible demain.")
        h.append(entr(2, "2026-12-24T09:00:00+00:00", "Multiples"))
        h.append(entr(2, "2026-12-24T09:00:00+00:00", "Diviseurs", reussi=False))
        p = d.proposition_niveau(self.g(), self.BASE, self.etat(h))
        self.assertIn("Entraîne-toi sur « Diviseurs ».", p)
        fin = self.fin(5, ["Diviseurs"], True)
        self.assertTrue(fin["message"].startswith("Pas encore sur « Diviseurs »."))
        self.assertTrue(fin["message"].endswith(d.phrase_nouveau_defi(2, True)))

    def test_rattrapable(self):
        h = [defi(2, "2026-12-24T08:00:00+00:00", 7, 11, self.NOTIONS)]
        p = d.proposition_niveau(self.g(), self.BASE, self.etat(h))
        self.assertIn("Tu es tout près", p)
        self.assertIn("sera validé", self.fin(7, ["Diviseurs"], True)["message"])
        h += [entr(2, "2026-12-24T09:00:00+00:00", n) for n in self.NOTIONS]
        p = d.proposition_niveau(self.g(), self.BASE, self.etat(h))
        self.assertTrue(p.startswith("Défi niveau 2 rattrapé : 7/11"))
        self.assertIn("Ton niveau 2 est validé", self.fin(7, [], True)["message"])

    def test_defi_reussi(self):
        h = [defi(2, "2026-12-24T08:00:00+00:00", 10, 11, ["Multiples"])]
        g = dict(self.g(), statut="defi_reussi")
        self.assertEqual(d.proposition_niveau(g, "Défi réussi.", self.etat(h)), "Défi réussi.")

    def test_deuxieme_echec(self):
        h = [defi(2, "2026-12-23T08:00:00+00:00", 5, 11, self.NOTIONS, "A"),
             defi(2, "2026-12-24T08:00:00+00:00", 5, 11, self.NOTIONS, "B")]
        p = d.proposition_niveau(self.g(), self.BASE, self.etat(h))
        self.assertIn("Ce Défi est encore un peu tôt", p)
        self.assertNotIn("taux de réussite", p)

    def test_sous_le_conseil(self):
        h = [defi(2, "2026-12-24T08:00:00+00:00", 5, 11, self.NOTIONS)]
        self.assertIn("pas encore fait de série",
                      d.interpretation_niveau(self.g(), "Aucune notion faible.", self.etat(h)))
        self.assertEqual(d.interpretation_niveau(self.g(True), "X", self.etat(h)), "X")
        self.assertIn("interpretation_niveau(", APP)
        tableau = Path(__file__).with_name("mathicap_tableau_bilan.py").read_text()
        self.assertIn("interpretation_niveau(g, interpretation, etats_defi)", tableau)

    def test_jour_paris(self):
        self.assertEqual(d._jour_paris("2026-12-24T23:30:00+00:00"), "2026-12-25")
        self.assertEqual(d._jour_paris("2026-12-24T10"), "2026-12-24")


class Audit24Soir(unittest.TestCase):
    """Audit « comme un prof » du 24/12 au soir : textes du conseil."""

    def test_series_suffisent_malgre_defi_rate(self):
        g = {"niveau": 4, "statut": "encourageant", "points": [{"defi": True}, {}]}
        h = [defi(4, "2026-12-24T08:00:00+00:00", 5, 10, ["Distributivité simple"])]
        base = ("Tu as réussi 88 % des questions, sans notion faible. Tu peux envisager le "
                "niveau 5, tout en continuant à consolider tes acquis. Dernier Défi niveau 4 : 5/10.")
        p = d.proposition_niveau(g, base, d.etats_par_niveau(h, "2026-12-24"))
        self.assertTrue(p.startswith("Tu as réussi 88 %"))
        self.assertTrue(p.endswith("Ton dernier Défi niveau 4 : 5/10. " + d.phrase_series_suffisent(4)))
        self.assertIn("_mc_series_suffisent(chapitre, niveau)", APP)
        self.assertNotIn("réussis un nouveau Défi", p)

    def test_deux_fois_garde_a_surveiller(self):
        g = {"niveau": 4, "statut": "defi_reussi", "defi": {"bonnes": 8, "total": 10}}
        prop = ("Défi niveau 4 réussi : 8/10. Tu peux passer au niveau 5. À surveiller : "
                "« Addition, soustraction et multiplication de nombres décimaux », "
                "« Priorités opératoires ».")
        p = d.proposition_avec_obligations(
            g, prop, {4: ["Addition, soustraction et multiplication de nombres décimaux"]})
        self.assertIn("est ratée pour la 2e fois", p)
        self.assertTrue(p.endswith("À surveiller : « Priorités opératoires »."))

    def test_deuxieme_echec_ordre(self):
        g = {"niveau": 3, "statut": "a_consolider", "points": [{}]}
        h = [defi(3, "2026-12-23T08:00:00+00:00", 4, 10, ["Distributivité simple"], "A"),
             defi(3, "2026-12-24T08:00:00+00:00", 3, 10, ["Distributivité simple"], "B")]
        p = d.proposition_niveau(g, "Reste au niveau 3 pour le moment.", d.etats_par_niveau(h, "2026-12-24"))
        self.assertLess(p.index("elles mènent elles aussi"), p.index("Avec tes séries"))

    def test_pluriels(self):
        from mathicap_adaptatif import _reussies_sur
        self.assertEqual(_reussies_sur({"total": 2, "erreurs": 1}), "1 réussie sur 2")
        self.assertEqual(_reussies_sur({"total": 4, "erreurs": 1}), "3 réussies sur 4")
        self.assertEqual(_reussies_sur({"total": 2, "erreurs": 2}), "0 réussie sur 2")

    def test_plus_grand_diviseur_explique(self):
        import banque_n1_competences as b1, banque_n2_competences as b2
        for banque, code in ((b1, "N1-DVS"), (b2, "N2-DVS")):
            trouve = False
            for _ in range(300):
                ex = banque.generer_competence(code, {})
                if "Le plus grand diviseur de" in ex["enonce"]:
                    self.assertRegex(ex["correction"], r"le plus grand diviseur de \d+ autre que \d+ est \d+ ÷ \d+ = \d+")
                    trouve = True
                    break
            self.assertTrue(trouve, code)


class Audit24SoirSuite(unittest.TestCase):
    """Réponses d'Amor du 24/12 au soir."""

    def test_nouvelle_serie_oublie_la_carte_de_mes_series(self):
        debut = APP.index("def sauvegarder_serie(")
        corps = APP[debut:APP.index("\ndef ", debut + 10)]
        self.assertIn('st.session_state.pop(f"_mc_serie_depliee_{st.session_state[\'eleve_id\']}", None)', corps)
        self.assertIn('st.session_state.pop(f"_mc_serie_active_{st.session_state[\'eleve_id\']}", None)', corps)

    def test_comparer_n5_sans_crochets_seuls(self):
        import re
        import banque_n5 as b5
        for f in (b5.comparer5_dec, b5.comparer5_pri, b5.comparer5_div):
            for _ in range(40):
                q = f(1)[0]
                self.assertNotRegex(q, r"\[[^\[\]()]*\]")

    def test_rappel_n2_chiffre_cache(self):
        import banque_n2_competences as b2
        for _ in range(20):
            self.assertTrue(b2.dvb_g1(1)[2].startswith(b2.RAPPEL_9))
            self.assertTrue(b2.dvb_g2(1)[2].startswith(b2.RAPPEL_3))
