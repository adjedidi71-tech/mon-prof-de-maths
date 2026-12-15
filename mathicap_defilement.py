"""Mes séries : retrouver la position de la liste après « Replier la série ».

Le lien du haut ne déplace pas la page : la carte reste là où elle était.
Le lien du bas, lui, faisait disparaître la série sous les yeux de l'élève et
le navigateur restait en bas de la liste.

Ce composant (natif Streamlit v2, sans iframe, comme le stockage du jeton) :
- note, au clic sur « Ouvrir », la hauteur de la carte dans l'écran ;
- après un repli depuis le bas, remet la carte à cette même hauteur
  (à défaut, au milieu de l'écran).
Rien n'est envoyé au serveur ; seul le navigateur de l'élève est concerné.
"""

from uuid import uuid4

import streamlit as st

_CLE_DEMANDE = "_mc_defiler_vers_carte"
_PREFIXE_CARTE = "st-key-mathicap_series_carte_"

_JS = r"""
const PREFIXE = 'st-key-mathicap_series_carte_';

function conteneurDefilant(element) {
    let n = element.parentElement;
    while (n && n !== document.body) {
        const style = getComputedStyle(n);
        if (/(auto|scroll)/.test(style.overflowY) && n.scrollHeight > n.clientHeight) {
            return n;
        }
        n = n.parentElement;
    }
    return document.scrollingElement || document.documentElement;
}

function memoriserAuClic(evenement) {
    const bouton = evenement.target.closest
        && evenement.target.closest('[class*="st-key-reprendre_serie_"] button');
    if (!bouton) return;
    const carte = bouton.closest('[class*="' + PREFIXE + '"]');
    if (!carte) return;
    const classe = [...carte.classList].find(c => c.startsWith(PREFIXE));
    if (!classe) return;
    try {
        sessionStorage.setItem('mc_carte_haut_' + classe.slice(PREFIXE.length),
                               String(carte.getBoundingClientRect().top));
    } catch (_err) { /* stockage bloqué : repli au milieu de l'écran */ }
}

export default function(component) {
    const { data } = component;
    if (!window.__mcDefilementInstalle) {
        window.__mcDefilementInstalle = true;
        document.addEventListener('click', memoriserAuClic, true);
    }
    const cible = data && data.serie;
    const jeton = data && data.jeton;
    if (!cible || !jeton || window.__mcDernierDefilement === jeton) return;
    window.__mcDernierDefilement = jeton;

    let hautVoulu = NaN;
    try { hautVoulu = parseFloat(sessionStorage.getItem('mc_carte_haut_' + cible)); }
    catch (_err) { /* rien */ }

    const placer = () => {
        const carte = document.querySelector('.' + PREFIXE + CSS.escape(String(cible)));
        if (!carte) return;
        const rect = carte.getBoundingClientRect();
        const voulu = Number.isFinite(hautVoulu)
            ? hautVoulu
            : Math.max(0, (window.innerHeight - rect.height) / 2);
        conteneurDefilant(carte).scrollTop += rect.top - voulu;
    };
    // La page se reconstruit en quelques instants : ajuster plusieurs fois.
    [60, 250, 600, 1100].forEach(delai => setTimeout(placer, delai));
}
"""

_COMPOSANT = st.components.v2.component("mathicap_defilement_series_v1", js=_JS)


def demander_retour_carte(id_serie):
    """À appeler dans le rappel du lien « Replier » situé en bas de la série."""
    st.session_state[_CLE_DEMANDE] = {"serie": str(id_serie), "jeton": uuid4().hex}


def monter_defilement_series():
    """À monter à chaque affichage de la page Mes séries (hauteur nulle)."""
    demande = st.session_state.pop(_CLE_DEMANDE, None)
    _COMPOSANT(
        key="mathicap_defilement_series",
        data=demande if isinstance(demande, dict) else {},
        height=0,
    )
