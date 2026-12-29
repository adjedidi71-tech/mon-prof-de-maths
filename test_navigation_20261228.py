"""Anomalies du test général du 28/12/2026 : clic perdu, chapitres vides, adresses."""
import ast
import pathlib
import re
import sys
import unittest
from unittest import mock

with mock.patch.dict(sys.modules, {"streamlit": mock.MagicMock()}):
    import mathicap_accueil
    import mathicap_clic

from mathicap_chapitres import chapitres_ouverts
from mathicap_historique import dernier_niveau

RACINE = pathlib.Path(__file__).resolve().parent
APP = (RACINE / "app.py").read_text(encoding="utf-8")


class Relance(Exception):
    pass


class FauxStreamlit:
    def __init__(self, vue="exercices"):
        self.session_state = {}
        self.query_params = {"vue": vue}
        self.cliques = set()

    def button(self, _libelle, *, key, on_click, args, **_options):
        return key in self.cliques

    def rerun(self):
        raise Relance


class TestClic(unittest.TestCase):
    def setUp(self):
        self.st = FauxStreamlit()
        correctif = mock.patch.object(mathicap_clic, "st", self.st)
        correctif.start()
        self.addCleanup(correctif.stop)

    def page(self, cle="b"):
        """Affichage de la page entière : renvoie l'état du bouton."""
        mathicap_clic.debut_de_page()
        clique = mathicap_clic.bouton("B", key=cle)
        mathicap_clic.noter_page_affichee()
        mathicap_clic.relancer_si_clic_perdu()
        return clique

    def test_sans_clic_rien_ne_change(self):
        self.assertFalse(self.page())
        mathicap_clic.relancer_si_clic_perdu()

    def test_clic_normal_compte_une_fois(self):
        self.page()
        mathicap_clic.noter_clic("b")
        self.st.cliques = {"b"}
        self.assertTrue(self.page())
        self.st.cliques = set()
        self.assertFalse(self.page())

    def test_clic_perdu_est_retrouve_une_seule_fois(self):
        self.page()
        mathicap_clic.noter_clic("b")  # rappel exécuté, seul le fragment suit
        with self.assertRaises(Relance):
            mathicap_clic.relancer_si_clic_perdu()
        self.assertTrue(self.page())
        self.assertFalse(self.page())

    def test_changement_de_page_perdu(self):
        self.page()
        self.st.query_params["vue"] = "accueil"
        with self.assertRaises(Relance):
            mathicap_clic.relancer_si_clic_perdu()

    def test_reglage_perdu_puis_stable(self):
        self.page()
        mathicap_clic.noter_clic()
        with self.assertRaises(Relance):
            mathicap_clic.relancer_si_clic_perdu()
        self.page()  # aucune relance en boucle

    def test_un_clic_oublie_ne_revient_pas_plus_tard(self):
        self.page()
        mathicap_clic.noter_clic("supprimer")
        mathicap_clic.debut_de_page()  # autre page, sans ce bouton
        mathicap_clic.debut_de_page()
        self.assertFalse(mathicap_clic.bouton("S", key="supprimer"))


class TestBranchement(unittest.TestCase):
    def test_aucun_bouton_lu_directement_hors_fragment(self):
        """Dans la partie des pages avec exercices, `if st.button` perdrait le clic."""
        debut = APP.index("page_mathicap = afficher_interface_mathicap()")
        fin = APP.index("def generer_code_reprise")
        self.assertNotRegex(APP[debut:fin].replace("confirmer = st.button", "")
                            .replace("annuler = st.button", ""),
                            r"(if|and|=) st\.button\(")
        for nom in ("mathicap_accueil.py", "mathicap_tableau_bilan.py"):
            self.assertNotRegex((RACINE / nom).read_text(encoding="utf-8"),
                                r"if st\.button\(\s*f?\"(← Mon profil|M'entraîner|Générer 3)")

    def test_fragments_proteges(self):
        for fichier, fonction in (("app.py", "_mathicap_afficher_serie_et_reponses"),
                                  ("mathicap_evaluation_page.py", "_passer")):
            source = (RACINE / fichier).read_text(encoding="utf-8")
            corps = source[source.index(f"def {fonction}("):][:260]
            self.assertIn("relancer_si_clic_perdu()", corps, fichier)


class TestChapitres(unittest.TestCase):
    def test_seul_le_chapitre_1_est_ouvert(self):
        self.assertEqual(chapitres_ouverts("https://mon-prof-de-maths.streamlit.app/"),
                         ("1. Opérations",))
        self.assertIn("CHAPITRES_DISPONIBLES = _mc_chapitres.chapitres_ouverts(st.context.url)", APP)
        bloc = APP[APP.index('with st.container(key="mathicap_action_generer"):'):][:600]
        self.assertIn("disabled=not chapitre_disponible", bloc)
        self.assertIn(") and chapitre_disponible", bloc)
        recherche = APP[APP.index('key=f"mathicap_recherche_resultat_') - 300:][:300]
        self.assertIn("if nom in CHAPITRES_DISPONIBLES:", recherche)


class TestAdresses(unittest.TestCase):
    def test_chaque_page_a_son_adresse_et_y_revient(self):
        bloc = re.search(r"_page_depuis_url = (\{.*?\})\.get\(_vue_mathicap or \"accueil\"\)",
                         APP, re.S)
        retour = ast.literal_eval(bloc.group(1))
        faux = FauxStreamlit()
        with mock.patch.object(mathicap_accueil, "st", faux):
            for page in mathicap_accueil.PAGES:
                mathicap_accueil._mathicap_url_pour_page(page)
                vue = faux.query_params["vue"]
                self.assertEqual("Mon profil" if vue == "profil" else retour.get(vue), page)


class TestNiveauDeDepart(unittest.TestCase):
    CHAPITRE = "1. Opérations"

    @staticmethod
    def serie(niveau, chapitre="1. Opérations"):
        return {"exercices": [{"mathicap_niveau": niveau, "mathicap_chapitre": chapitre}]}

    def test_dernier_niveau(self):
        self.assertIsNone(dernier_niveau([], self.CHAPITRE))
        self.assertIsNone(dernier_niveau(None, self.CHAPITRE))
        self.assertEqual(dernier_niveau([self.serie(5), self.serie(2)], self.CHAPITRE), 5)
        # Séries vides des chapitres à venir, anciennes séries sans niveau.
        self.assertEqual(dernier_niveau(
            [self.serie(9, "2. Nombres relatifs"), {"exercices": []}, self.serie(None),
             self.serie(3)], self.CHAPITRE), 3)

    def test_niveau_1_par_defaut(self):
        bloc = APP[:APP.index('key="mathicap_difficulte_exercice"')][-60:]
        self.assertIn("index=0", bloc)


if __name__ == "__main__":
    unittest.main()
