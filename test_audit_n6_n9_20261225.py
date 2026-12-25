"""Anomalies trouvées par l'audit fonctionnel N6-N9 du 25/12/2026."""
import re
import unittest
from pathlib import Path

import banque_priorites as banque
import mathicap_problemes as mp
from mathicap_adaptatif import conseil_argumente, questions_pedagogiques
from mathicap_competences import competences_par_question
from mathicap_familles import famille
from mathicap_tableau_bilan import noter_premieres_reponses, CLE_PREMIERES_REPONSES
from test_diagnostic_n6_n9_20261224 import Eleve, problemes

APP = Path(__file__).with_name("app.py").read_text(encoding="utf-8")


def illisible_en_dernier(e, i):
    """Dernière case « d », puis ouverture de la correction (rien n'a été compté avant)."""
    s = e.saisies(i)
    s[e.ex[i]["champs_reponse"][-1]["id"]] = "d"
    e.reponses[CLE_PREMIERES_REPONSES] = noter_premieres_reponses(
        e.reponses.get(CLE_PREMIERES_REPONSES), i + 1, e.ex[i], s, correction=True)
    e.evs[i] = dict(code_reprise="A", numero_exercice=i + 1, evenement="correction",
                    complet=False, bonnes=None, total=None, reponses_evaluables={},
                    enregistre_le=f"2026-12-24T{10 + i:02d}:00")


def exercices_numeriques(niveau, nombre):
    """Problèmes dont la dernière réponse est un nombre (une lettre y est illisible)."""
    candidats = problemes(niveau, {6: 10, 7: 26, 8: 24, 9: 33}[niveau])
    return [e for e in candidats if e["champs_reponse"][-1]["type"] == "nombre"][:nombre]


class TestDerniereQuestionIllisible(unittest.TestCase):
    def test_le_bilan_ne_plante_pas(self):
        for n in (6, 7, 8, 9):
            e = Eleve(exercices_numeriques(n, 5))
            illisible_en_dernier(e, 0)
            e.verifier(1)
            self.assertEqual(len(e.bilan()["points"]), 2, n)

    def test_elle_compte_comme_non_reussie_pour_le_passage(self):
        for n in (6, 7, 8, 9):
            nb = mp.problemes_conseil(n)
            e = Eleve(exercices_numeriques(n, nb))
            for i in range(nb):
                illisible_en_dernier(e, i) if i < 2 else e.verifier(i)
            g = e.groupe()
            self.assertEqual(g["dernieres_questions"],
                             {"total": nb, "bonnes": nb - 2, "suffisant": False})
            self.assertEqual(g["statut"], "a_consolider", n)
            self.assertIn("la dernière question", conseil_argumente(g)[2])


class TestTypesDeTaches(unittest.TestCase):
    def test_le_diagnostic_suit_les_annotations_relues(self):
        for d, nombre in ((1, 26), (2, 24), (3, 33)):
            for ex in banque.generer_exercices_priorites(d, nombre):
                qs = questions_pedagogiques(ex, [True] * len(ex["champs_reponse"]))[0]
                self.assertEqual({q["numero"]: q["competences"] for q in qs},
                                 competences_par_question(ex), ex["id"])

    def test_corrections_d_amor_du_1er_decembre(self):
        ex = next(e for e in banque.generer_exercices_priorites(3, 33) if e["id"] == "P8-M03")
        qs = questions_pedagogiques(ex, [True] * 5)[0]
        self.assertEqual([q["competences"] for q in qs[:3]], [["Restes et écarts"]] * 3)


class TestCiblesEtConseil(unittest.TestCase):
    def test_la_priorite_annoncee_est_celle_des_cibles(self):
        for n in (7, 8, 9):
            e = Eleve(problemes(n, 4))
            dernier = 4 if n == 7 else 5
            for i in range(4):
                e.verifier(i, faux=(dernier,))
            g = e.groupe()
            self.assertEqual(g["cible"]["etape"], "Résolution finale")
            self.assertIn("Ta priorité est la dernière question", conseil_argumente(g)[2])

    @staticmethod
    def _relances(d, nombre):
        """(source, 3 ciblés, 3 ciblés de la relance) pour chaque modèle du niveau."""
        candidats = banque.generer_exercices_priorites(d, nombre)
        for source in candidats:
            a = mp.modeles_cibles(source, "Résolution finale", candidats)
            b = mp.modeles_cibles(source, "Résolution finale",
                                  banque.generer_exercices_priorites(d, nombre),
                                  recents=[e["id"] for e in a] + [source["id"]])
            yield source, a, b

    def test_relance_avec_de_nouveaux_modeles_n7_n8(self):
        repris = total = 0
        for d, nombre in ((1, 26), (2, 24)):
            for _, a, b in self._relances(d, nombre):
                repris += len({e["id"] for e in a} & {e["id"] for e in b})
                total += 3
        self.assertLess(repris / total, .4)

    def test_relance_n9_meme_raisonnement_autres_nombres(self):
        """Choix d'Amor du 25/12/2026 : au N9, la relance garde le raisonnement.

        Les mêmes problèmes peuvent revenir, mais avec d'autres nombres.
        """
        identiques = repris = 0
        for source, a, b in self._relances(3, 33):
            if famille(source["id"]) != "F8":  # un seul modèle dans cette famille
                self.assertEqual({famille(e["id"]) for e in b}, {famille(source["id"])},
                                 source["id"])
            avant = {e["id"]: e["enonce"] for e in a}
            for e in b:
                if e["id"] in avant:
                    repris += 1
                    identiques += e["enonce"] == avant[e["id"]]
        self.assertGreater(repris, 0)
        self.assertLess(identiques / repris, .05)

    def test_plus_de_trois_notions_faibles_annoncees(self):
        e = Eleve(problemes(6, 5))
        for i in range(5):
            e.verifier(i, faux=(1, 2, 3, 4))
        self.assertIn("et 2 autres (voir les tableaux)", conseil_argumente(e.groupe())[2])

    def test_listes_de_plus_de_trois(self):
        noms = ["les questions de restes et d'écarts", "les questions de lots et de partages",
                "les questions de coûts et de budgets", "la dernière question"]
        self.assertEqual(mp._citer(noms[:2]),
                         "les questions de restes et d'écarts et de lots et de partages")
        self.assertEqual(mp._citer(noms),
                         "les questions de restes et d'écarts, de lots et de partages, "
                         "de coûts et de budgets et 1 autre (voir les tableaux)")

    def test_un_seul_compte_pour_la_derniere_question(self):
        e = Eleve(exercices_numeriques(8, 4))
        illisible_en_dernier(e, 0)
        for i in (1, 2, 3):
            e.verifier(i, faux=(5,))
        texte = " ".join(conseil_argumente(e.groupe()))
        self.assertIn("la dernière question : aucune réussie sur 4", texte)
        self.assertIn("la dernière question des problèmes, aucune réussie sur 4", texte)

    def test_but_des_cibles(self):
        self.assertEqual(mp.but_des_cibles("Notion : Distributivité simple"),
                         "« Distributivité simple »")
        self.assertEqual(mp.but_des_cibles("Résolution finale"),
                         "la dernière question des problèmes")
        self.assertEqual(mp.but_des_cibles("Restes et écarts"),
                         "les questions de restes et d'écarts")


class TestPages(unittest.TestCase):
    def test_message_a_terminer_affiche_au_clic(self):
        bloc = APP.split("def _mc_diag_enregistrer(")[1].split("\ndef ")[0]
        self.assertIn('st.session_state.pop("mc_diag_message_dernier", None)', bloc)
        self.assertIn("st.toast(message", bloc)

    def test_filtre_avancement_hors_du_bilan(self):
        self.assertRegex(APP, r'st\.session_state\["eleve_id"\], fiches_bilan,')
        bloc = APP.split("fiches_bilan = fiches_visibles")[0].rsplit("fiches_visibles = [", 1)[1]
        self.assertNotIn("filtre_etat", re.sub(r"#.*", "", bloc))


if __name__ == "__main__":
    unittest.main()
