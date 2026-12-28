"""Ne jamais perdre un clic donné juste après la saisie d'une réponse.

Quand un élève tape une réponse puis touche aussitôt un bouton placé hors de la
zone des exercices (logo, « ← Accueil », « Générer »…), Streamlit réunit les
deux actions et ne réaffiche que cette zone (st.fragment) : le rappel du bouton
est exécuté, mais la page ne change pas et le clic semble perdu
(constaté avec Streamlit 1.66 et 1.69, test général du 28/12/2026).

- `bouton()` remplace `st.button()` quand son résultat est lu directement ;
- `noter_clic` sert de rappel aux réglages (st.radio, st.checkbox) ;
- chaque fragment appelle `relancer_si_clic_perdu()` en premier, et la page
  appelle `noter_page_affichee()` juste avant d'afficher ce fragment.
"""

import streamlit as st

_CLIC = "_mc_clic_en_attente"
_PAGE = "_mc_page_affichee"


def _page_demandee():
    """Adresses que seuls les boutons placés hors des fragments modifient."""
    return tuple(st.query_params.get(nom) for nom in ("vue", "ms_hote", "ms_page"))


def noter_clic(nom="reglage"):
    """Rappel (on_click, on_change) : exécuté même si l'affichage est perdu."""
    st.session_state[_CLIC] = {"nom": nom, "passages": 0}


def debut_de_page():
    """Tout en haut de l'application : un clic ne sert qu'à un seul affichage."""
    clic = st.session_state.get(_CLIC)
    if clic:
        clic["passages"] += 1
        if clic["passages"] > 1:
            del st.session_state[_CLIC]


def clic_en_attente(nom):
    return (st.session_state.get(_CLIC) or {}).get("nom") == nom


def bouton(libelle, *, key, **options):
    """Comme st.button, mais le clic perdu par Streamlit est retrouvé."""
    clique = st.button(libelle, key=key, on_click=noter_clic, args=(key,), **options)
    if clic_en_attente(key):
        del st.session_state[_CLIC]
        return True
    return clique


def noter_page_affichee():
    """Juste avant l'affichage d'un fragment par la page entière."""
    st.session_state.pop(_CLIC, None)
    st.session_state[_PAGE] = _page_demandee()


def relancer_si_clic_perdu():
    """Première ligne d'un fragment : la page entière est réaffichée au besoin."""
    if (st.session_state.get(_CLIC)
            or st.session_state.get(_PAGE) != _page_demandee()):
        st.rerun()
