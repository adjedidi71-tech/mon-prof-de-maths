"""Choix du chapitre dans les pages Cours, QCM, Fiches et Évaluations.

Tant qu'un seul chapitre est proposé, rien ne s'affiche. Le dernier chapitre
choisi est gardé d'une page à l'autre.
"""

import streamlit as st

import mathicap_chapitres as chapitres

_DERNIER = "_mc_dernier_chapitre"


def proposes(contenu):
    """Chapitres ouverts qui ont ce contenu (« cours » ou « evaluation »)."""
    return [nom for nom in chapitres.chapitres_ouverts(st.context.url)
            if getattr(chapitres.CHAPITRES[nom], contenu)]


def dernier(noms):
    garde = st.session_state.get(_DERNIER)
    return garde if garde in noms else noms[0]


def noter(nom):
    st.session_state[_DERNIER] = nom


def choisir(noms, cle):
    """Liste déroulante, ou directement le seul chapitre proposé."""
    if len(noms) == 1:
        return noms[0]
    nom = st.selectbox("Chapitre", noms, index=noms.index(dernier(noms)), key=cle, width=500)
    noter(nom)
    return nom
