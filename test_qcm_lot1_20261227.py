"""Lot 1 « QCM » (validé par Amor le 27/12/2026).

Questions corrigées, tirage varié sans répétition, correction gardée après la
fin du QCM, page conservée après une actualisation. Streamlit et Supabase sont
simulés : aucun accès réseau.
"""
import collections
import importlib
import pathlib
import random
import re
import sys
import types
import unittest
from fractions import Fraction
from unittest import mock

RACINE = pathlib.Path(__file__).resolve().parent


class FausseBase:
    """Table QCM en mémoire ; « refuser_contenu » imite une contrainte SQL."""

    def __init__(self):
        self.lignes, self.refuser_contenu = [], False

    def table(self, _nom):
        return Requete(self)


class Requete:
    def __init__(self, base):
        self.base, self.filtres, self.action, self.tri, self.nombre = base, [], None, None, None

    def select(self, *_):
        return self

    def eq(self, colonne, valeur):
        self.filtres.append((colonne, valeur))
        return self

    def order(self, colonne, desc=False):
        self.tri = (colonne, desc)
        return self

    def limit(self, nombre):
        self.nombre = nombre
        return self

    def insert(self, valeurs):
        self.action = ('insert', valeurs)
        return self

    def update(self, valeurs):
        self.action = ('update', valeurs)
        return self

    def upsert(self, valeurs, on_conflict=None):
        self.action = ('upsert', valeurs)
        return self

    def execute(self):
        lignes = self.base.lignes
        choisies = [l for l in lignes if all(l.get(c) == v for c, v in self.filtres)]
        if self.action:
            genre, valeurs = self.action
            if (self.base.refuser_contenu and valeurs.get('statut') == 'termine'
                    and valeurs.get('questions')):
                raise RuntimeError('contrainte refusée')
            if genre == 'update':
                for ligne in choisies:
                    ligne.update(valeurs)
            else:
                choisies = [l for l in lignes if l['id'] == valeurs['id']]
                if choisies:
                    choisies[0].update(valeurs)
                else:
                    lignes.append(dict(valeurs))
                    choisies = [lignes[-1]]
        if self.tri:
            choisies = sorted(choisies, key=lambda l: l.get(self.tri[0]) or '', reverse=self.tri[1])
        return types.SimpleNamespace(data=choisies[:self.nombre])


class AvecQCM(unittest.TestCase):
    def setUp(self):
        self.base = FausseBase()
        faux_st = mock.MagicMock()
        faux_st.session_state = {'eleve_id': 'eleve', 'jeton_persistant': 'jeton'}
        faux_st.query_params = {}
        faux_st.fragment = lambda f: f
        modules = {
            'streamlit': faux_st,
            'supabase': types.SimpleNamespace(create_client=lambda *a: self.base),
            'auth_persistante': types.SimpleNamespace(
                verifier_session=lambda *a, **k: 'eleve'),
        }
        # patch.dict retire aussi, à la fin, les modules importés avec le faux st.
        corr = mock.patch.dict(sys.modules, modules)
        corr.start()
        self.addCleanup(corr.stop)
        for nom in ('mathicap_qcm_resultats', 'mathicap_cours_qcm'):
            sys.modules.pop(nom, None)
        self.st = faux_st
        self.res = importlib.import_module('mathicap_qcm_resultats')
        self.qcm = importlib.import_module('mathicap_cours_qcm')

    def terminer(self, notion='priorites', justes=10):
        self.qcm._demarrer(notion)
        partie = self.st.session_state['mathicap_qcm_partie']
        for i, q in enumerate(partie['questions']):
            partie['reponses'][q['id']] = q['answer'] if i < justes else (q['answer'] + 1) % 4
        partie.update(terminee=True, index=10)
        return partie, self.res.enregistrer_resultat(partie)


class TestBanque(AvecQCM):
    def test_aucun_enonce_en_double(self):
        for notion, questions in self.qcm.QUESTION_BANK.items():
            enonces = collections.Counter(q['question'] for q in questions)
            self.assertEqual([e for e, n in enonces.items() if n > 1], [], notion)

    def test_calculs_justes_et_jamais_negatifs(self):
        verifies = 0
        for questions in self.qcm.QUESTION_BANK.values():
            for q in questions:
                m = re.fullmatch(r'([\d ,×÷+−()\[\]]+) = \?', q['question'])
                if not m or any(re.search(r'[^\d,−]', o) for o in q['options']):
                    continue
                calcul = re.sub(r'\d+(?:,\d+)?',
                                lambda n: f"F('{n[0].replace(',', '.')}')", m[1])
                calcul = calcul.replace('×', '*').replace('÷', '/').replace('−', '-')
                calcul = calcul.replace('[', '(').replace(']', ')')
                valeur = eval(calcul, {'F': Fraction})
                options = [Fraction(o.replace(',', '.').replace('−', '-')) for o in q['options']]
                self.assertEqual(options[q['answer']], valeur, q['id'])
                self.assertEqual(len(set(options)), 4, q['id'])
                self.assertTrue(all(o >= 0 for o in options), q['id'])
                verifies += 1
        self.assertGreater(verifies, 134)

    def test_la_virgule_ne_se_deplace_pas(self):
        for questions in self.qcm.QUESTION_BANK.values():
            for q in questions:
                self.assertNotRegex(q['explain'], r'[Dd]éplace')
                self.assertNotIn('(s)', q['explain'])


class TestTirage(AvecQCM):
    def test_varie_et_complet(self):
        hasard = random.Random(1)
        for notion, pool in self.qcm.QUESTION_BANK.items():
            for _ in range(300):
                choix = self.qcm._choisir_questions(pool, 10, [], 3, hasard)
                self.assertEqual(len({q['id'] for q in choix}), 10)
                modeles = collections.Counter(map(self.qcm._modele_question, choix))
                self.assertLessEqual(max(modeles.values()), 3, notion)

    def test_rien_de_repose_dans_les_deux_qcm_suivants(self):
        for notion in self.qcm.COURSE_IDS:
            self.st.session_state.pop('mc_qcm_questions_deja_vues', None)
            tirages = [{q['id'] for q in self.qcm._tirer_questions(notion)} for _ in range(8)]
            for i, tirage in enumerate(tirages[:-1]):
                self.assertFalse(tirage & tirages[i + 1], (notion, i))
            self.assertFalse(tirages[0] & tirages[2], notion)

    def test_banque_insuffisante(self):
        pool = [q for q in self.qcm.QUESTION_BANK['priorites']
                if self.qcm._modele_question(q) == '# × (# + #) = ?']
        choix = self.qcm._choisir_questions(pool, 10, [], 3, random.Random(1))
        self.assertEqual(len({q['id'] for q in choix}), 10)

    def test_melange_deux_questions_par_notion(self):
        questions = self.qcm._tirer_questions(self.qcm.ALL_KEY)
        for pool in self.qcm.QUESTION_BANK.values():
            ids = {q['id'] for q in pool}
            self.assertEqual(sum(q['id'] in ids for q in questions), 2)


class TestCorrectionGardee(AvecQCM):
    def test_correction_relue_apres_une_nouvelle_connexion(self):
        partie, (ok, message) = self.terminer(justes=7)
        self.assertTrue(ok, message)
        ligne, gardee = self.res.dernier_qcm_termine()
        self.assertEqual((ligne['bonnes'], gardee), (7, True))
        relue, erreur = self.res.charger_partie(partie['id'])
        self.assertIsNone(erreur)
        self.assertTrue(relue['terminee'] and relue['sauvegarde_confirmee'])
        self.assertEqual(self.qcm._score_qcm(relue), 7)
        self.assertEqual(relue['questions'], partie['questions'])

    def test_questions_retenues_apres_une_nouvelle_connexion(self):
        partie, _ = self.terminer()
        self.st.session_state.pop('mc_qcm_questions_deja_vues')
        suivantes = {q['id'] for q in self.qcm._tirer_questions('priorites')}
        self.assertFalse(suivantes & {q['id'] for q in partie['questions']})

    def test_score_enregistre_meme_si_la_base_refuse_le_contenu(self):
        self.base.refuser_contenu = True
        partie, (ok, message) = self.terminer(justes=6)
        self.assertTrue(ok, message)
        ligne, gardee = self.res.dernier_qcm_termine()
        self.assertEqual((ligne['bonnes'], gardee), (6, False))
        self.assertIsNone(self.res.charger_partie(partie['id'])[0])

    def test_qcm_termine_non_modifiable_et_absent_des_reprises(self):
        partie, _ = self.terminer()
        self.assertEqual(self.res.charger_parties()[0], [])
        relue, _ = self.res.charger_partie(partie['id'])
        relue['terminee'] = False
        self.assertFalse(self.res.enregistrer_partie(relue)[0])


class TestPageConservee(AvecQCM):
    def test_actualisation_rouvre_le_qcm_en_cours(self):
        self.qcm._demarrer('decimaux')
        partie = self.st.session_state.pop('mathicap_qcm_partie')
        self.st.query_params['qcm'] = partie['id']
        self.qcm._rouvrir_apres_actualisation()
        self.assertEqual(self.st.session_state['mathicap_qcm_partie']['questions'],
                         partie['questions'])

    def test_identifiant_inconnu_ignore(self):
        self.st.query_params['qcm'] = 'inconnu-12345'
        self.qcm._rouvrir_apres_actualisation()
        self.assertNotIn('mathicap_qcm_partie', self.st.session_state)
        self.assertNotIn('qcm', self.st.query_params)

    def test_menu_et_url_concordent(self):
        accueil = (RACINE / 'mathicap_accueil.py').read_text(encoding='utf-8')
        app = (RACINE / 'app.py').read_text(encoding='utf-8')
        for page, vue in (('Cours', 'cours'), ('QCM', 'qcm')):
            self.assertIn(f'"{page}": "{vue}"', accueil)
            self.assertIn(f'"{vue}": "{page}"', app)


if __name__ == '__main__':
    unittest.main()
