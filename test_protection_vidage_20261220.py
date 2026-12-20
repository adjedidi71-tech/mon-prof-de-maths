"""Protection a (validée par Amor le 20/12/2026) : la sauvegarde automatique
ne remplace jamais une réponse enregistrée par un vide, sauf si l'élève a
lui-même effacé la case (un seul vidage à la fois)."""
import ast
import types
import unittest

import mathicap_protection_saisie as p

FONCTIONS = ("enregistrer_reponses_banque_auto", "_mc_ecrire_champ_banque",
             "_mc_traiter_vidages_en_attente")


class EtatSession(dict):
    def __getattr__(self, nom):
        return self[nom]


def _application(champs_enregistres):
    """Exécute les vraies fonctions d'app.py avec une session simulée."""
    arbre = ast.parse(open("app.py", encoding="utf-8").read())
    etat = EtatSession(code_actuel="ABC", eleve_id="e1", serie_version=0,
                       exercices_actuels=[{"champs_reponse": [
                           {"id": c} for c in champs_enregistres]}])
    for c, v in champs_enregistres.items():
        etat[f"banque_0_1_{c}"] = v
    etat["bilan_banque_0_1"] = {"bonnes": 2, "total": 4}
    cache = {"1": {"type": "banque", "champs": dict(champs_enregistres)}}
    ecritures = []

    def sauvegarder_reponse(code, numero, reponse, *, champ_id=None):
        ecritures.append((numero, champ_id, reponse))
        cache[str(numero)]["champs"][champ_id] = reponse
        return True

    ns = {"st": types.SimpleNamespace(session_state=etat),
          "_mc_sim_cache_reponses": lambda: cache,
          "sauvegarder_reponse": sauvegarder_reponse,
          "vidage_a_proteger": p.vidage_a_proteger,
          "trier_vidages": p.trier_vidages, "est_vide": p.est_vide}
    for n in arbre.body:
        if isinstance(n, ast.FunctionDef) and n.name in FONCTIONS:
            exec(compile(ast.Module([n], []), "app.py", "exec"), ns)
    return ns, etat, ecritures


class TestRegle(unittest.TestCase):
    def test_vidage_a_proteger(self):
        self.assertTrue(p.vidage_a_proteger("", "12"))
        self.assertTrue(p.vidage_a_proteger("  ", "12"))
        self.assertTrue(p.vidage_a_proteger("Choisir...", "oui"))
        self.assertFalse(p.vidage_a_proteger("13", "12"))
        self.assertFalse(p.vidage_a_proteger("", ""))
        self.assertFalse(p.vidage_a_proteger("12", ""))

    def test_tri(self):
        un = {"code": "A", "numero": 1, "champ_id": "q1"}
        deux = {"code": "A", "numero": 1, "champ_id": "q2"}
        self.assertEqual(p.trier_vidages([un]), ([un], []))
        self.assertEqual(p.trier_vidages([un, dict(un)]), ([un], []))
        self.assertEqual(p.trier_vidages([un, deux]), ([], [un, deux]))
        self.assertEqual(p.trier_vidages([]), ([], []))


class TestApplication(unittest.TestCase):
    def test_saisie_normale_ecrite_tout_de_suite(self):
        ns, etat, ecritures = _application({"q1": "12", "q2": ""})
        etat["banque_0_1_q2"] = "7"
        ns["enregistrer_reponses_banque_auto"](1, "q2")
        self.assertEqual(ecritures, [(1, "q2", "7")])
        self.assertNotIn("bilan_banque_0_1", etat)

    def test_eleve_efface_une_case(self):
        ns, etat, ecritures = _application({"q1": "12", "q2": "7"})
        etat["banque_0_1_q1"] = ""
        ns["enregistrer_reponses_banque_auto"](1, "q1")
        self.assertEqual(ecritures, [])  # en attente, rien d'écrit
        ns["_mc_traiter_vidages_en_attente"]()
        self.assertEqual(ecritures, [(1, "q1", "")])
        self.assertNotIn("bilan_banque_0_1", etat)
        self.assertNotIn("mc_vidages_annules", etat)

    def test_toutes_les_cases_videes_en_meme_temps(self):
        ns, etat, ecritures = _application({"q1": "12", "q2": "7", "q3": "4"})
        for c in ("q1", "q2", "q3"):
            etat[f"banque_0_1_{c}"] = ""
            ns["enregistrer_reponses_banque_auto"](1, c)
        ns["_mc_traiter_vidages_en_attente"]()
        self.assertEqual(ecritures, [])
        self.assertEqual([etat[f"banque_0_1_{c}"] for c in ("q1", "q2", "q3")],
                         ["12", "7", "4"])
        self.assertEqual(etat["bilan_banque_0_1"], {"bonnes": 2, "total": 4})
        self.assertEqual(etat["mc_vidages_annules"], 3)

    def test_serie_changee_entre_temps(self):
        ns, etat, ecritures = _application({"q1": "12"})
        etat["banque_0_1_q1"] = ""
        ns["enregistrer_reponses_banque_auto"](1, "q1")
        etat["code_actuel"] = "XYZ"
        ns["_mc_traiter_vidages_en_attente"]()
        self.assertEqual(ecritures, [])

    def test_traitement_sans_attente(self):
        ns, etat, ecritures = _application({"q1": "12"})
        ns["_mc_traiter_vidages_en_attente"]()
        self.assertEqual(ecritures, [])
        self.assertEqual(etat["banque_0_1_q1"], "12")


if __name__ == "__main__":
    unittest.main()
