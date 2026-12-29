import streamlit as st
import time
from html import escape
from pathlib import Path
from io import BytesIO
import base64
import re
from uuid import uuid4
from PIL import Image, ImageOps, UnidentifiedImageError
from google import genai
from groq import Groq
from banque_priorites import generer_exercices_priorites
from mathicap_historique import dernier_niveau, id_modele_pour_niveau
from mathicap_saisie import groupes_questions as _mc_groupes_questions
from mathicap_saisie import statut_groupe
from mathicap_format import pourcentage as _pourcentage
from mathicap_questions_en_ligne import plan_questions_en_ligne
from mathicap_protection_saisie import est_vide, trier_vidages, vidage_a_proteger
from mathicap_defilement import demander_retour_carte, monter_defilement_series
from mathicap_saisie import (MESSAGE_FORMAT, INVALIDE, bilan_champs, lire_nombre,
                             message_saisie_invalide, saisies_invalides,
                             statuts_champs)
import banque_priorites as _mc_banque_priorites
import mathicap_chapitres as _mc_chapitres
import banque_n1_n6 as _mc_banque_n1_n6
import banque_n1_competences as _mc_banque_n1_competences
import banque_n2_competences as _mc_banque_n2_competences
import mathicap_defi as _mc_defi
from mathicap_evaluation import SANS_EVALUATION as _MC_SANS_EVALUATION
from mathicap_evaluation_page import rattraper_reponses as _mc_rattraper_evaluation
import mathicap_melange as _mc_melange
import mathicap_clic as _mc_clic
import mathicap_problemes as _mc_problemes
from copy import deepcopy
from supabase import create_client
from mathicap_accueil import afficher_interface_mathicap, afficher_menu, _styles as styles_mathicap_communs
from auth_persistante import (
    enregistrer_session,
    supprimer_session,
    effacer_jeton_navigateur,
    enregistrer_jeton_navigateur,
    lire_jeton_navigateur,
    verifier_session
)


# Configuration avant l'affichage du composant navigateur (Streamlit v2).
st.set_page_config(
    page_title="MathiCap Collège",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="auto",  # Ouvert sur PC, replié sur mobile au chargement.
)

# Mesure facultative des opérations de navigation : ?mesure_nav=1
# Cette instrumentation est désactivée en usage normal.
_mc_clic.debut_de_page()
_mc_nav_debut = time.perf_counter()
_mc_nav_mesure = st.query_params.get("mesure_nav") == "1"


def _mathicap_correction_division_euclidienne(dividende, diviseur, quotient, reste):
    """Présente le quotient, le reste et l'égalité euclidienne pour un collégien."""
    produit = diviseur * quotient
    return (
        f"**{dividende} ÷ {diviseur} → quotient {quotient}, reste {reste}.**\n\n"
        f"**Écriture de la division euclidienne :**\n\n"
        f"{dividende} = {diviseur} × {quotient} + {reste}\n\n"
        f"**Vérification :** {diviseur} × {quotient} = {produit}, "
        f"puis {produit} + {reste} = {dividende}.\n\n"
        f"Le reste {reste} est inférieur au diviseur {diviseur}."
    )

def connexion_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

if "supabase_client" not in st.session_state:
    st.session_state["supabase_client"] = connexion_supabase()

supabase = st.session_state["supabase_client"]
  
@st.cache_resource
def connexion_supabase_privee():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_SECRET_KEY"]
    )

supabase_privee = connexion_supabase_privee()


def _mc_historiques_defis():
    """{chapitre: Défis + entraînements de l'élève} (lu dans Supabase, 60 s)."""
    eleve_id = st.session_state.get("eleve_id")
    if not eleve_id:
        return {}
    memo = st.session_state.get("_mc_defi_historique_v1")
    if (isinstance(memo, dict) and memo.get("eleve_id") == eleve_id
            and time.monotonic() - memo.get("lu_a", -9999) < 60):
        return memo["histo"]
    try:
        resultat = (
            supabase_privee.table("series_exercices")
            .select("code_reprise, exercices, reponses, created_at")
            .eq("eleve_id", eleve_id)
            .is_(_MC_SANS_EVALUATION, "null")
            .order("created_at", desc=True)
            .limit(300)
            .execute()
        )
        histo = _mc_defi.historiques(resultat.data or [])
    except Exception:
        return {}
    st.session_state["_mc_defi_historique_v1"] = {
        "eleve_id": eleve_id, "lu_a": time.monotonic(), "histo": histo}
    return histo


def _mc_historique_defis(chapitre):
    return _mc_historiques_defis().get(chapitre, [])


def _mc_obligations_defi(chapitre, niveau, ratees):
    """Notions ratées à deux Défis réussis (règle 1a 2a 3a du 22/12)."""
    if not ratees:
        return {"deux_fois": [], "restantes": []}
    from datetime import datetime, timezone
    histo = _mc_historique_defis(chapitre)
    code = st.session_state.get("code_actuel")
    date = next((e["date"] for e in histo if e["type"] == "defi" and e.get("code") == code),
                None) or datetime.now(timezone.utc).isoformat()
    return _mc_defi.obligations(histo, niveau, ratees, date)


def _mc_etat_defi(chapitre, niveau, courant=None):
    """État du dernier Défi du niveau (rattrapé, 2e échec…), règles du 23/12.
    `courant` : résultat du Défi affiché, ajouté s'il n'est pas encore lu."""
    from datetime import datetime, timezone
    histo = list(_mc_historique_defis(chapitre))
    if courant is not None:
        code = st.session_state.get("code_actuel")
        date = next((e["date"] for e in histo if e["type"] == "defi" and e.get("code") == code),
                    None) or datetime.now(timezone.utc).isoformat()
        histo = [e for e in histo if e.get("code") != code or e["type"] != "defi"]
        histo.append({"type": "defi", "chapitre": chapitre, "niveau": niveau, "date": date, "code": code,
                      "reussi": courant["reussi"], "ratees": courant["ratees"],
                      "bonnes": courant["bonnes"], "total": courant["total"]})
        histo.sort(key=lambda e: e["date"])
    return _mc_defi.etat_niveau(histo, niveau)


def _pluriel(n, mot, pluriel=None):
    return f"{n} {mot if n <= 1 else (pluriel or mot + 's')}"


def _mc_detail_genres(compteurs):
    """« Enregistrés à ce niveau : 1 Défi et 2 exercices d'entraînement. »
    (vide si tous les exercices viennent de séries classiques)."""
    compteurs = compteurs or {}
    if not any(compteurs.get(g) for g in ("defi", "apres_defi", "cible")):
        return ""
    morceaux = []
    if compteurs.get("defi"):
        morceaux.append(_pluriel(compteurs["defi"], "Défi"))
    if compteurs.get("apres_defi"):
        morceaux.append(_pluriel(compteurs["apres_defi"], "exercice") + " d'entraînement")
    if compteurs.get("cible"):
        morceaux.append(_pluriel(compteurs["cible"], "exercice ciblé", "exercices ciblés"))
    if compteurs.get("serie"):
        morceaux.append(_pluriel(compteurs["serie"], "exercice") + " de séries")
    texte = (", ".join(morceaux[:-1]) + " et " + morceaux[-1]) if len(morceaux) > 1 else morceaux[0]
    return f"Enregistrés : {texte}. "


def _mc_origine_questions(points, questions):
    """« 56 questions vérifiées dans 14 exercices » ; un Défi seul est nommé
    avec son résultat (maquette validée par Amor le 23/12/2026)."""
    defis = [p for p in points if p.get("defi")]
    autres = len(points) - len(defis)
    debut = f"{_pluriel(questions, 'question')} vérifiée{'s' if questions > 1 else ''}"
    if len(defis) == 1 and not autres:
        p = defis[0]
        qs = p.get("questions_pedagogiques") or []
        bonnes, total = sum(bool(q.get("bonne")) for q in qs), len(qs)
        etat = "réussi" if total and bonnes >= 0.8 * total else "pas encore réussi"
        return f"{debut} : celles du Défi niveau {p.get('niveau')} ({etat}, {bonnes}/{total})."
    parts = []
    if autres:
        parts.append(_pluriel(autres, "exercice"))
    if defis:
        parts.append(_pluriel(len(defis), "Défi"))
    return f"{debut} dans " + " et ".join(parts) + "."


def _mc_genre_serie(exercices):
    """Libellé « Défi de passage » ou « Entraînement après Défi » (Mes séries)."""
    exercices = [ex for ex in (exercices or []) if isinstance(ex, dict)]
    if exercices and all(_mc_defi.est_defi(ex) for ex in exercices):
        return "🎯 Défi de passage"
    if exercices and all(ex.get(_mc_defi.MARQUEUR_ENTRAINEMENT) for ex in exercices):
        return "Entraînement après Défi"
    # Test d'Amor du 23/12 : les exercices ciblés se distinguent aussi.
    if exercices and all(ex.get("mathicap_entrainement_cible_v1") for ex in exercices):
        return "Exercices ciblés"
    return None




# Gestion des mots de passe : API publique Supabase Auth, sans accès administrateur.
def _mathicap_client_auth_temporaire():
    # Un client par opération évite de partager la session d'un élève avec un autre.
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])


def _mathicap_mot_de_passe_valide(valeur):
    return len(valeur) >= 10 and len(valeur) <= 128


# Champs sensibles : toujours purgés AVANT leur reconstruction par Streamlit.
# Ne jamais modifier la valeur d'un widget déjà créé pendant le même rerun.
_CHAMPS_MDP_RECUP = (
    "mathicap_recup_email",
    "mathicap_recup_code",
    "mathicap_recup_nouveau",
    "mathicap_recup_confirmation",
)
_CHAMPS_MDP_PROFIL = (
    "mathicap_mdp_profil_actuel",
    "mathicap_mdp_profil_nouveau",
    "mathicap_mdp_profil_confirmation",
)


def _mathicap_effacer_champs_mdp(champs):
    for nom in champs:
        st.session_state.pop(nom, None)


def _mathicap_formulaire_recuperation():
    """Récupération en deux étapes, avec une seule adresse e-mail."""
    st.markdown("### Réinitialiser mon mot de passe")
    adresse_confirmee = st.session_state.get("mathicap_recup_adresse", "")

    # Largeur maîtrisée sur PC, fluide sur smartphone.
    with st.container(key="mathicap_recup_etroit"):
        if not adresse_confirmee:
            st.caption("Un code de vérification sera envoyé à ton adresse e-mail.")
            with st.form("mathicap_demande_recuperation"):
                adresse = st.text_input(
                    "Adresse e-mail du compte",
                    value=st.session_state.get("email_connexion", ""),
                    key="mathicap_recup_email",
                )
                demander = st.form_submit_button("Recevoir un code")

            if demander:
                if not adresse.strip() or "@" not in adresse:
                    st.warning("Saisis une adresse e-mail valide.")
                else:
                    try:
                        _mathicap_client_auth_temporaire().auth.reset_password_for_email(
                            adresse.strip()
                        )
                        st.session_state["mathicap_recup_adresse"] = adresse.strip()
                        st.rerun()
                    except Exception:
                        st.error("Envoi momentanément impossible. Réessaie plus tard.")
        else:
            st.info(
                "Si cette adresse possède un compte, un code a été envoyé à "
                f"{adresse_confirmee}. Vérifie aussi les indésirables.",
                width=500,
            )
            with st.form("mathicap_validation_recuperation"):
                code = st.text_input(
                    "Code reçu par e-mail",
                    key="mathicap_recup_code",
                    max_chars=10,
                    help="Saisis tous les chiffres du code envoyé par Supabase. "
                         "Sa longueur dépend des réglages de ton projet (6 à 10 chiffres).",
                )
                nouveau = st.text_input(
                    "Nouveau mot de passe (10 caractères minimum)",
                    type="password",
                    key="mathicap_recup_nouveau",
                )
                confirmation = st.text_input(
                    "Confirmer le nouveau mot de passe",
                    type="password",
                    key="mathicap_recup_confirmation",
                )
                valider = st.form_submit_button("Enregistrer mon nouveau mot de passe")

            if valider:
                code_normalise = code.strip()
                if not (code_normalise.isascii() and code_normalise.isdigit()
                        and 6 <= len(code_normalise) <= 10):
                    st.warning("Saisis le code numérique complet reçu par e-mail.")
                elif not _mathicap_mot_de_passe_valide(nouveau):
                    st.warning("Choisis un mot de passe entre 10 et 128 caractères.")
                elif nouveau != confirmation:
                    st.warning("Les deux mots de passe ne correspondent pas.")
                else:
                    try:
                        client = _mathicap_client_auth_temporaire()
                        resultat = client.auth.verify_otp({
                            "email": adresse_confirmee,
                            "token": code_normalise,
                            "type": "recovery",
                        })
                        if not resultat.session or not resultat.user:
                            raise ValueError("Vérification refusée")
                        client.auth.update_user({"password": nouveau})
                        client.auth.sign_out()
                        # Les champs seront purgés avant le prochain affichage.
                        # Le formulaire disparaît, et la connexion redevient visible.
                        st.session_state["mathicap_recup_succes_email"] = adresse_confirmee
                        st.session_state["mathicap_afficher_recuperation"] = False
                        st.session_state.pop("mathicap_recup_adresse", None)
                        st.rerun()
                    except Exception:
                        st.error(
                            "Code invalide ou expiré, ou modification impossible. "
                            "Demande un nouveau code si nécessaire."
                        )

            if st.button(
                "Utiliser une autre adresse e-mail",
                key="mathicap_recup_autre_email",
            ):
                st.session_state.pop("mathicap_recup_adresse", None)
                # Effacement réalisé avant de réafficher les champs.
                st.session_state["mathicap_recup_recommencer"] = True
                st.rerun()

        if st.button("Retour à la connexion", key="mathicap_retour_connexion_mdp"):
            st.session_state["mathicap_afficher_recuperation"] = False
            st.session_state.pop("mathicap_recup_adresse", None)
            st.session_state["mathicap_recup_recommencer"] = True
            st.rerun()


def _mathicap_formulaire_changement_mdp(email_compte, identifiant):
    # Au rerun suivant une réussite : vider les trois champs et fermer le volet.
    if st.session_state.pop("mathicap_mdp_profil_replier", False):
        _mathicap_effacer_champs_mdp(_CHAMPS_MDP_PROFIL)
        st.session_state["mathicap_mdp_profil_ouvert"] = False

    if st.session_state.pop("mathicap_mdp_profil_succes", False):
        st.toast("Mot de passe modifié. Utilise-le lors de ta prochaine connexion.", icon="✅", duration=3)

    with st.expander(
        "Changer mon mot de passe",
        expanded=False,
        key="mathicap_mdp_profil_ouvert",
        width=500,
        on_change="rerun",
    ):
        st.caption("Pour protéger ton compte, confirme ton mot de passe actuel.")
        with st.container(key="mathicap_mdp_profil_etroit"):
            with st.form("mathicap_changement_mdp", border=False):
                actuel = st.text_input(
                    "Mot de passe actuel",
                    type="password",
                    key="mathicap_mdp_profil_actuel",
                )
                nouveau = st.text_input(
                    "Nouveau mot de passe (10 caractères minimum)",
                    type="password",
                    key="mathicap_mdp_profil_nouveau",
                )
                confirmation = st.text_input(
                    "Confirmer le nouveau mot de passe",
                    type="password",
                    key="mathicap_mdp_profil_confirmation",
                )
                changer = st.form_submit_button("Modifier mon mot de passe")

        if changer:
            if not email_compte or not actuel:
                st.warning("Le mot de passe actuel est nécessaire.")
            elif not _mathicap_mot_de_passe_valide(nouveau):
                st.warning("Choisis un mot de passe entre 10 et 128 caractères.")
            elif nouveau != confirmation:
                st.warning("Les deux nouveaux mots de passe ne correspondent pas.")
            elif actuel == nouveau:
                st.warning("Le nouveau mot de passe doit être différent de l'ancien.")
            else:
                try:
                    client = _mathicap_client_auth_temporaire()
                    resultat = client.auth.sign_in_with_password({
                        "email": email_compte,
                        "password": actuel,
                    })
                    if not resultat.user or resultat.user.id != identifiant:
                        raise ValueError("Compte incorrect")
                    client.auth.update_user({"password": nouveau})
                    client.auth.sign_out()
                    st.session_state["mathicap_mdp_profil_replier"] = True
                    st.session_state["mathicap_mdp_profil_succes"] = True
                    st.rerun()
                except Exception:
                    st.error(
                        "Modification impossible. Vérifie ton mot de passe actuel "
                        "ou réessaie plus tard."
                    )

# Le pont navigateur doit être monté une seule fois, à chaque exécution,
# y compris lorsque l'élève est connecté (sauvegarde/suppression du jeton).
jeton_navigateur = lire_jeton_navigateur()

if not st.session_state.get("eleve_id"):
    jeton = jeton_navigateur
    if isinstance(jeton, str) and jeton:
        try:
            eleve_id = verifier_session(supabase_privee, jeton)
        except Exception:
            eleve_id = None

        if eleve_id:
            st.session_state["eleve_id"] = eleve_id
            st.session_state["jeton_persistant"] = jeton
            
if st.session_state.get("eleve_id"):
    jeton = st.session_state.get("jeton_persistant")

    if jeton:
        try:
            # V7: verification recente reutilisee au plus 15 s, pour ce jeton uniquement.
            eleve_id = verifier_session(supabase_privee, jeton, cache_seconds=15)
        except Exception:
            eleve_id = None
    else:
        eleve_id = None

    if not eleve_id or eleve_id != st.session_state["eleve_id"]:
        st.session_state.pop("eleve_id", None)
        st.session_state.pop("jeton_persistant", None)
        st.session_state.pop("session_eleve", None)

_mc_nav_auth_ms = round((time.perf_counter() - _mc_nav_debut) * 1000)

from pathlib import Path
from mathicap_diagnostic import (
    premier_bilan,
    MARQUEUR as _MC_DIAG_MARQUEUR,
    enregistrer_premier_evenement,
    charger_indicateurs_autonomes,
    resumer_indicateurs_autonomes,
)
# EN-TÊTE MATHICAP + COMPTE ÉLÈVE
# Remplacer l'ancien affichage du grand logo ET tout l'ancien bloc
# « Mon compte élève » par ce code.
# Ne pas modifier les 2 lignes « afficher_interface_mathicap() »
# ni « chapitres = { » plus bas.
# Réinitialiser les champs AVANT leur éventuelle création.
if st.session_state.pop("vider_champs_connexion", False):
    st.session_state["email_connexion"] = ""
    st.session_state["mdp_connexion"] = ""

est_connecte = bool(st.session_state.get("eleve_id"))
# Synchronisation de la classe avec le compte Supabase
CLASSES_MATHICAP = ("6e", "5e", "4e", "3e")


def _mathicap_initiale_pseudo(pseudo):
    """Première lettre du pseudo, sans exiger de nom ni de prénom."""
    if not isinstance(pseudo, str):
        return ""
    return next((caractere.upper()[0] for caractere in pseudo if caractere.isalpha()), "")


if est_connecte:
    identifiant = st.session_state["eleve_id"]

    if st.session_state.get("_classe_identifiant") != identifiant:
        # Une autre connexion ne doit jamais reprendre l'avatar de l'ancien compte.
        st.session_state["mathicap_avatar_type"] = "defaut"
        st.session_state["mathicap_avatar_choix"] = ""
        st.session_state["mathicap_avatar_fichier"] = ""
        st.session_state["mathicap_avatar_pseudo"] = ""
        try:
            compte = supabase_privee.auth.admin.get_user_by_id(identifiant)
            donnees_compte = compte.user.user_metadata or {}
            classe_compte = donnees_compte.get("mathicap_classe")
            st.session_state["mathicap_avatar_pseudo"] = donnees_compte.get("pseudo") or ""
            st.session_state["mathicap_avatar_type"] = donnees_compte.get(
                "mathicap_avatar_type", "defaut"
            )
            st.session_state["mathicap_avatar_choix"] = donnees_compte.get(
                "mathicap_avatar_choix", ""
            )
            st.session_state["mathicap_avatar_fichier"] = donnees_compte.get(
                "mathicap_avatar_fichier", ""
            )

            st.session_state["mathicap_classe"] = (
                classe_compte
                if classe_compte in CLASSES_MATHICAP
                else "5e"
            )
            st.session_state["_classe_enregistree"] = classe_compte
            st.session_state["_classe_identifiant"] = identifiant

        except Exception:
            st.warning("Impossible de récupérer la classe du compte.")

    classe_choisie = st.session_state.get("mathicap_classe")

    if (
        st.session_state.get("_classe_identifiant") == identifiant
        and classe_choisie in CLASSES_MATHICAP
        and classe_choisie != st.session_state.get("_classe_enregistree")
    ):
        try:
            compte = supabase_privee.auth.admin.get_user_by_id(identifiant)
            infos = dict(compte.user.user_metadata or {})
            infos["mathicap_classe"] = classe_choisie

            supabase_privee.auth.admin.update_user_by_id(
                identifiant,
                {"user_metadata": infos}
            )

            st.session_state["_classe_enregistree"] = classe_choisie

        except Exception:
            st.warning("Impossible d'enregistrer la classe.")

else:
    st.session_state.pop("_classe_identifiant", None)
    st.session_state.pop("_classe_enregistree", None)
    st.session_state.pop("mathicap_avatar_type", None)
    st.session_state.pop("mathicap_avatar_choix", None)
    st.session_state.pop("mathicap_avatar_fichier", None)
    st.session_state.pop("mathicap_avatar_pseudo", None)
styles_mathicap_communs()

st.markdown("""
<style>

/* En-tête : les trois boutons ont de vraies zones de clic. */
.st-key-mathicap_zone_profil {
    position: relative !important;
    /* Plus de décalage vertical indépendant : le profil suit la grille d'en-tête. */
    transform: none !important;
    width: calc(var(--mc-avatar) + var(--mc-ico) + var(--mc-ico-gap)) !important;
    min-width: calc(var(--mc-avatar) + var(--mc-ico) + var(--mc-ico-gap)) !important;
}

.st-key-mathicap_zone_profil .st-key-mathicap_avatar_clic {
    position: static !important;
    width: var(--mc-avatar) !important;
    min-width: var(--mc-avatar) !important;
    max-width: var(--mc-avatar) !important;
    height: var(--mc-avatar) !important;
    min-height: var(--mc-avatar) !important;
    max-height: var(--mc-avatar) !important;
    margin: 0 !important;
    padding: 0 !important;
    z-index: 10 !important;
}

.st-key-mathicap_zone_profil .st-key-mathicap_avatar_clic [data-testid="stButton"],
.st-key-mathicap_zone_profil .st-key-mathicap_avatar_clic button {
    width: 100% !important;
    height: 100% !important;
    min-height: 0 !important;
}

.st-key-mathicap_zone_profil .st-key-mathicap_avatar_clic button {
    padding: 0 !important;
    border: none !important;
    border-radius: 50% !important;
    background: transparent !important;
    box-shadow: none !important;
    font-size: 0 !important;
    color: transparent !important;
    cursor: pointer !important;
}

.st-key-mathicap_zone_profil .st-key-mathicap_avatar_clic button:focus-visible {
    outline: 2px solid #2563eb !important;
    outline-offset: 3px !important;
}
.st-key-mathicap_zone_profil
.st-key-mathicap_avatar_clic button p {
    opacity: 0 !important;
}
/* ============================================================
   EN-TÊTE MATHICAP : tout est limité à l'en-tête
   (classes .mathicap-* et clé mathicap_zone_profil)
   ============================================================ */

/* Conteneur de l'en-tête : grille « logo flexible | compte à largeur automatique » */
[data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic) {
    /* Tailles ordinateur (> 1024 px) */
    /* Logo et slogan utilisent une dimension de référence commune. */
    --mc-brand-w: 250px;
    --mc-logo-w: var(--mc-brand-w);
    --mc-slogan: calc(var(--mc-brand-w) * 0.078);
    /* Taille stable sur PC, même lorsque le zoom franchit 1024 px CSS. */
    --mc-ico: 40px;
    --mc-avatar: 48px;
    --mc-ico-gap: 23px;
    /* Écart entre la loupe et la cloche : centres équilibrés avec l'avatar. */
    --mc-header-icon-gap: 24px;
    --mc-statut: 14px;
    --mc-btn-h: 32px;
    --mc-btn-fs: 13px;

    display: grid !important;
    /* La recherche occupe jusqu'à 320px, mais se réduit progressivement
       avec la fenêtre plutôt que d'empiéter sur la marque ou le profil. */
    /* Le logo garde sa place, même quand le volet gauche réduit la page. */
    grid-template-columns:
        minmax(min(var(--mc-brand-w), 45%), 1fr)
        minmax(0, clamp(180px, calc(100vw - 430px), 320px))
        auto !important;
    align-items: start !important;
    column-gap: var(--mc-header-icon-gap) !important;
    row-gap: 0 !important;
    width: 100% !important;
    max-width: 100% !important;
    overflow-x: clip !important;
}

/* Recherche ouverte dans une page étroite : le champ garde une place lisible. */
@media (min-width: 621px) and (max-width: 1200px) {
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic):has(.mc-recherche-ouverte)
    .st-key-mathicap_logo_clic button::after { visibility: hidden !important; }
}
@media (min-width: 621px) {
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic):has(.mc-recherche-ouverte) {
        grid-template-columns:
            minmax(min(var(--mc-brand-w), 24%), 1fr)
            minmax(0, clamp(180px, calc(100vw - 430px), 320px))
            auto !important;
    }
}

[data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic)
> [data-testid="stColumn"] {
    flex: none !important;
    width: auto !important;
    min-width: 0 !important;
    max-width: 100% !important;
}

/* Dans la grille de l'en-tête, chaque bloc a un emplacement identifié. */
[data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic)
> [data-testid="stColumn"]:nth-child(2) {
    width: 100% !important;
    max-width: 320px !important;
    min-width: 0 !important;
    justify-self: end !important;
}
[data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic)
> [data-testid="stColumn"]:nth-child(3) {
    justify-self: end !important;
}

/* Le vrai bouton Streamlit porte directement le logo et le slogan.
   Il n'y a plus de bouton transparent superposé à une image. */
.st-key-mathicap_logo_clic {
    width: var(--mc-brand-w) !important;
    min-width: 0 !important;
    max-width: 100% !important;
}

.st-key-mathicap_logo_clic [data-testid="stButton"] {
    display: block !important;
    width: 100% !important;
}

.st-key-mathicap_logo_clic button {
    position: relative !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: stretch !important;
    justify-content: flex-start !important;
    gap: calc(var(--mc-brand-w) * 0.016) !important;
    width: 100% !important;
    max-width: 100% !important;
    min-width: 0 !important;
    height: auto !important;
    min-height: 0 !important;
    padding: 0 !important;
    border: none !important;
    border-radius: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
    text-align: left !important;
    cursor: pointer !important;
}

/* L'image est peinte directement sur le bouton : toute l'image est cliquable.
   L'aspect-ratio réel de l'image et son contenu sont précisés plus bas. */
.st-key-mathicap_logo_clic button::before {
    content: "";
    display: block !important;
    width: 100% !important;
    flex: none !important;
    background-position: center center !important;
    background-repeat: no-repeat !important;
    background-size: 100% 100% !important;
    pointer-events: none !important;
}

.st-key-mathicap_logo_clic button::after {
    content: "J'apprends  •  Je réussis";
    display: block !important;
    width: 100% !important;
    font-size: var(--mc-slogan) !important;
    font-weight: 700 !important;
    line-height: 1.25 !important;
    letter-spacing: 0 !important;
    white-space: nowrap !important;
    text-align: left !important;
    background: linear-gradient(90deg, #0b3d91 0%, #1f7ae0 55%, #f3a11a 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    pointer-events: none !important;
}

/* Le libellé pour lecteurs d'écran n'ajoute aucune hauteur au bouton. */
.st-key-mathicap_logo_clic button [data-testid="stMarkdownContainer"] {
    position: absolute !important;
    width: 1px !important;
    height: 1px !important;
    overflow: hidden !important;
    clip-path: inset(50%) !important;
}

.st-key-mathicap_logo_clic button p {
    position: absolute !important;
    width: 1px !important;
    height: 1px !important;
    overflow: hidden !important;
    clip-path: inset(50%) !important;
    white-space: nowrap !important;
    padding: 0 !important;
    margin: 0 !important;
}

.st-key-mathicap_logo_clic button:focus-visible {
    outline: 2px solid #2563eb !important;
    outline-offset: 3px !important;
}

/* Zone compte : tout aligné à droite */
/* Les blocs CSS invisibles précédant les boutons ne doivent pas
   introduire une hauteur variable avec le zoom de Chrome. */
.st-key-mathicap_zone_profil [data-testid="stVerticalBlock"] {
    gap: 0 !important;
    align-items: flex-end !important;
}

.st-key-mathicap_zone_profil .mathicap-connecte {
    display: block !important;
    padding-bottom: 6px !important;
    margin-top: 6px !important;
}

.st-key-mathicap_zone_profil [data-testid="stElementContainer"] {
    width: 100% !important;
}

/* Cloche et avatar placés côte à côte dans un vrai conteneur horizontal.
   Aucun bouton n'est superposé : les deux restent visibles sur smartphone. */
.st-key-mathicap_icones_actions,
.st-key-mathicap_icones_actions [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    justify-content: flex-end !important;
    align-items: center !important;
    column-gap: var(--mc-ico-gap) !important;
    width: 100% !important;
    min-width: 0 !important;
    overflow: visible !important;
}
/* Les boutons utilisent le même axe vertical : pas de translation
   susceptible de créer un désalignement lors des changements de zoom. */
.st-key-mathicap_zone_profil .st-key-mathicap_icones_actions [data-testid="stElementContainer"] {
    flex: 0 0 auto !important;
    width: auto !important;
    min-width: 0 !important;
    max-width: none !important;
}
.st-key-mathicap_zone_profil .st-key-mathicap_icones_actions .st-key-mathicap_notifications_clic {
    flex: 0 0 var(--mc-ico) !important;
    width: var(--mc-ico) !important;
}
.st-key-mathicap_zone_profil .st-key-mathicap_icones_actions .st-key-mathicap_avatar_clic {
    flex: 0 0 var(--mc-avatar) !important;
    width: var(--mc-avatar) !important;
}

/* Cloche : bouton natif avec une surface de clic stable sur tous les écrans. */
.st-key-mathicap_zone_profil .st-key-mathicap_notifications_clic {
    position: static !important;
    width: var(--mc-ico) !important;
    min-width: var(--mc-ico) !important;
    max-width: var(--mc-ico) !important;
    height: var(--mc-ico) !important;
    min-height: var(--mc-ico) !important;
    max-height: var(--mc-ico) !important;
    margin: 0 !important;
    padding: 0 !important;
    z-index: 12 !important;
}
.st-key-mathicap_zone_profil .st-key-mathicap_notifications_clic [data-testid="stButton"] {
    display: block !important;
    width: var(--mc-ico) !important;
    min-width: var(--mc-ico) !important;
    height: var(--mc-ico) !important;
    margin: 0 !important;
}
/* Priorité sur la règle générique des boutons du compte plus bas. */
.st-key-mathicap_zone_profil .st-key-mathicap_notifications_clic [data-testid="stButton"] button {
    width: var(--mc-ico) !important;
    min-width: var(--mc-ico) !important;
    max-width: var(--mc-ico) !important;
    height: var(--mc-ico) !important;
    min-height: var(--mc-ico) !important;
    max-height: var(--mc-ico) !important;
    padding: 0 !important;
}
.st-key-mathicap_zone_profil .st-key-mathicap_notifications_clic button {
    position: relative !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: var(--mc-ico) !important;
    min-width: var(--mc-ico) !important;
    max-width: var(--mc-ico) !important;
    height: var(--mc-ico) !important;
    min-height: var(--mc-ico) !important;
    max-height: var(--mc-ico) !important;
    padding: 0 !important;
    border: none !important;
    border-radius: 50% !important;
    background: transparent !important;
    box-shadow: none !important;
    color: #12315f !important;
    cursor: pointer !important;
}
.st-key-mathicap_zone_profil .st-key-mathicap_notifications_clic button:hover {
    background-color: #eaf1fc !important;
}
.st-key-mathicap_zone_profil .st-key-mathicap_notifications_clic button:focus-visible {
    outline: 2px solid #2563eb !important;
    outline-offset: 2px !important;
}
.st-key-mathicap_zone_profil .st-key-mathicap_notifications_clic button p {
    position: absolute !important;
    width: 1px !important;
    height: 1px !important;
    margin: 0 !important;
    overflow: hidden !important;
    clip-path: inset(50%) !important;
}
/* Le pictogramme est peint directement sur le fond du bouton,
   comme l'avatar. Aucun pseudo-element n'est necessaire. */
.st-key-mathicap_zone_profil .st-key-mathicap_notifications_clic button {
    background-position: center center !important;
    background-repeat: no-repeat !important;
    background-size: calc(var(--mc-ico) * .72) calc(var(--mc-ico) * .72) !important;
}

.st-key-mathicap_zone_profil .mathicap-avatar {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex: none;
    width: var(--mc-avatar);
    height: var(--mc-avatar);
    border-radius: 50%;
    overflow: hidden;
    background: #dbeafe;
    color: #2563eb;
}

.st-key-mathicap_zone_profil .mathicap-avatar img {
    display: block;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center center;
}

.st-key-mathicap_zone_profil .mathicap-avatar svg {
    width: 62%;
    height: 62%;
}

/* Statut de connexion */
.st-key-mathicap_zone_profil .mathicap-connecte {
    color: #18864b !important;
    font-size: var(--mc-statut) !important;
    font-weight: 700 !important;
    line-height: 1.2 !important;
    white-space: nowrap !important;
    text-align: right !important;
    margin: 0 !important;
}

.st-key-mathicap_zone_profil .mathicap-connecte.mathicap-deconnecte {
    color: #6b7280 !important;
}

/* Bouton Déconnexion : largeur = texte, compact */
.st-key-mathicap_zone_profil [data-testid="stButton"] {
    display: flex !important;
    justify-content: flex-end !important;
    width: 100% !important;
}

.st-key-mathicap_zone_profil [data-testid="stButton"] button {
    width: auto !important;
    min-width: 0 !important;
    max-width: 100% !important;
    height: var(--mc-btn-h) !important;
    min-height: var(--mc-btn-h) !important;
    padding: 0 12px !important;
    font-size: var(--mc-btn-fs) !important;
    line-height: 1 !important;
    white-space: nowrap !important;
    box-sizing: border-box !important;
}

.st-key-mathicap_zone_profil [data-testid="stButton"] button p {
    font-size: inherit !important;
    line-height: 1 !important;
    margin: 0 !important;
}

/* Tablette : 768 à 1024 px */
@media (max-width: 1024px) {
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic) {
        --mc-brand-w: 210px;
        --mc-ico: 40px;
        --mc-avatar: 48px;
        --mc-ico-gap: 19px;
        --mc-header-icon-gap: 19px;
    }
}

/* Smartphone : moins de 768 px */
@media (max-width: 767px) {
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic) {
        --mc-brand-w: clamp(112px, 36vw, 170px);
        --mc-ico: 32px;
        --mc-avatar: 40px;
        --mc-ico-gap: 8px;
        --mc-header-icon-gap: 12px;
        --mc-statut: 12px;
        --mc-btn-h: 28px;
        --mc-btn-fs: 11px;
        column-gap: var(--mc-header-icon-gap) !important;
    }
}

/* Très petit écran : 360 px et moins (dont 320 px) */
@media (max-width: 360px) {
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic) {
        --mc-brand-w: 112px;
        --mc-ico: 28px;
        --mc-avatar: 38px;
        --mc-ico-gap: 6px;
        --mc-header-icon-gap: 11px;
        --mc-statut: 11px;
        --mc-btn-h: 26px;
        --mc-btn-fs: 10.5px;
    }
}
/* Déconnexion compacte sur smartphone uniquement : ne pas toucher aux icônes. */
@media (max-width: 767px) {
    .st-key-mathicap_zone_profil .st-key-mathicap_deconnexion_entete [data-testid="stButton"] {
        width: fit-content !important;
        margin-left: auto !important;
    }
    .st-key-mathicap_zone_profil .st-key-mathicap_deconnexion_entete button {
        width: auto !important;
        min-width: 0 !important;
        height: 24px !important;
        min-height: 24px !important;
        padding: 1px 4px !important;
    }
    .st-key-mathicap_zone_profil .st-key-mathicap_deconnexion_entete button p {
        font-size: 10px !important;
    }
}
/* Logo au plus haut sous la barre Streamlit, PC et smartphone.
   Même règle en plein écran, demi-écran et orientation paysage. */
[data-testid="stMainBlockContainer"]:has(.st-key-mathicap_logo_clic) {
    padding-top: 2rem !important;
}
/* Zone cliquable exactement aux dimensions de l'avatar */
.st-key-mathicap_zone_profil
.st-key-mathicap_avatar_clic [data-testid="stButton"] button {
    width: var(--mc-avatar) !important;
    min-width: var(--mc-avatar) !important;
    max-width: var(--mc-avatar) !important;
    height: var(--mc-avatar) !important;
    min-height: var(--mc-avatar) !important;
    max-height: var(--mc-avatar) !important;
    padding: 0 !important;
    border-radius: 50% !important;
}
/* Avatar parfaitement circulaire sur smartphone */
@media (max-width: 767px) {
    .st-key-mathicap_zone_profil
    .st-key-mathicap_avatar_clic
    [data-testid="stButton"] button {
        width: var(--mc-avatar) !important;
        min-width: var(--mc-avatar) !important;
        max-width: var(--mc-avatar) !important;
        height: var(--mc-avatar) !important;
        min-height: var(--mc-avatar) !important;
        max-height: var(--mc-avatar) !important;
        aspect-ratio: 1 / 1 !important;
        border-radius: 50% !important;
        box-sizing: border-box !important;
        background-size: cover !important;
    }
}
/* PC et smartphone paysage : rapprocher les icônes */
@media (min-width: 768px), (orientation: landscape) {

    /* Les icônes gardent leur taille de bouton à toute orientation. */
}
/* Séries enregistrées : alignement sur smartphone */
@media (max-width: 767px) {

    [data-testid="stHorizontalBlock"]:has(
        [class*="st-key-reprendre_serie_"]
    ) {
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        align-items: center !important;
        gap: 10px !important;
    }

    [data-testid="stHorizontalBlock"]:has(
        [class*="st-key-reprendre_serie_"]
    ) > [data-testid="stColumn"]:first-child {
        flex: 0 0 120px !important;
        width: auto !important;
        min-width: 0 !important;
    }

    [data-testid="stHorizontalBlock"]:has(
        [class*="st-key-reprendre_serie_"]
    ) > [data-testid="stColumn"]:last-child {
        flex: 0 0 auto !important;
        width: auto !important;
        min-width: 0 !important;
    }
}

/* Recherche MathiCap intégrée à la page (aucune fenêtre flottante).
   Au repos : loupe seule. Champ dévoilé par clic ; disparition sur clic extérieur.
   Sur smartphone : saisie sous la loupe et dans le flux normal de la page. */
.st-key-mathicap_barre_recherche {
    --mc-recherche-h: 40px;
    --mc-recherche-bouton-w: 40px;
    width: min(320px, 100%) !important;
    max-width: 100% !important;
    min-width: 0 !important;
    /* Loupe 40px : (48 - 40) / 2 = 4px, alignée sur l'avatar PC. */
    margin: 4px 0 0 !important;
    padding: 0 !important;
}
.st-key-mathicap_barre_recherche [data-testid="stForm"] {
    border: none !important;
    border-radius: 0 !important;
    padding: 0 !important;
    margin: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
}
.st-key-mathicap_barre_recherche [data-testid="stVerticalBlock"] {
    gap: 0 !important;
}
.st-key-mathicap_barre_recherche [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    justify-content: flex-end !important;
    gap: 0 !important;
    width: 100% !important;
    min-width: 0 !important;
}
.st-key-mathicap_barre_recherche [data-testid="stHorizontalBlock"]
> [data-testid="stColumn"]:first-child {
    flex: 1 1 auto !important;
    min-width: 0 !important;
    width: auto !important;
}
/* La saisie existe dans Streamlit mais ne prend aucune place tant que
   l'utilisateur n'a pas cliqué sur la loupe. */
.st-key-mathicap_barre_recherche:not(.mc-recherche-ouverte) [data-testid="stHorizontalBlock"]
> [data-testid="stColumn"]:first-child {
    display: none !important;
}
.st-key-mathicap_barre_recherche [data-testid="stHorizontalBlock"]
> [data-testid="stColumn"]:last-child {
    flex: 0 0 var(--mc-recherche-bouton-w) !important;
    width: var(--mc-recherche-bouton-w) !important;
    min-width: var(--mc-recherche-bouton-w) !important;
    max-width: var(--mc-recherche-bouton-w) !important;
}
.st-key-mathicap_barre_recherche [data-baseweb="input"] {
    height: var(--mc-recherche-h) !important;
    min-height: var(--mc-recherche-h) !important;
    border: 0 !important;
    border-bottom: 1px solid #94a3b8 !important;
    border-radius: 0 !important;
    padding: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
}
.st-key-mathicap_barre_recherche [data-baseweb="input"]:focus-within {
    border-bottom: 2px solid #2563eb !important;
}
.st-key-mathicap_barre_recherche input {
    min-width: 0 !important;
    width: 100% !important;
    height: var(--mc-recherche-h) !important;
    padding: 0 6px !important;
    font-size: 14px !important;
    background: transparent !important;
    border: 0 !important;
    box-shadow: none !important;
}
/* La loupe est le véritable bouton de validation Streamlit :
   le premier clic l'ouvre sans envoyer de formulaire ;
   une fois ouvert, elle permet aussi de lancer la recherche. */
.st-key-mathicap_barre_recherche [data-testid="stFormSubmitButton"] button {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: var(--mc-recherche-bouton-w) !important;
    min-width: var(--mc-recherche-bouton-w) !important;
    max-width: var(--mc-recherche-bouton-w) !important;
    height: var(--mc-recherche-h) !important;
    min-height: var(--mc-recherche-h) !important;
    max-height: var(--mc-recherche-h) !important;
    margin: 0 !important;
    padding: 0 !important;
    border: none !important;
    border-radius: 50% !important;
    background: transparent !important;
    box-shadow: none !important;
    color: #12315f !important;
    text-decoration: none !important;
    cursor: pointer !important;
}
.st-key-mathicap_barre_recherche [data-testid="stFormSubmitButton"] button:hover {
    background: rgba(31,122,224,.08) !important;
    text-decoration: none !important;
}
.st-key-mathicap_barre_recherche [data-testid="stFormSubmitButton"] button:focus-visible {
    outline: 2px solid #2563eb !important;
    outline-offset: 2px !important;
}
.st-key-mathicap_barre_recherche [data-testid="stFormSubmitButton"] button p {
    font-size: 23px !important;
    line-height: 1 !important;
    text-decoration: none !important;
    margin: 0 !important;
}
@media (max-width: 620px) {
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic) {
        grid-template-columns: minmax(0, 1fr) auto !important;
        row-gap: 8px !important;
    }
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic)
    > [data-testid="stColumn"]:first-child {
        grid-column: 1 !important;
        grid-row: 1 !important;
    }
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic)
    > [data-testid="stColumn"]:nth-child(2) {
        grid-column: 1 / -1 !important;
        grid-row: 2 !important;
        justify-self: start !important;
        align-self: start !important;
        width: min(230px, 100%) !important;
        max-width: 230px !important;
        margin-top: 0 !important;
    }
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic)
    > [data-testid="stColumn"]:nth-child(3) {
        grid-column: 2 !important;
        grid-row: 1 !important;
    }
    .st-key-mathicap_barre_recherche {
        --mc-recherche-h: 36px;
        --mc-recherche-bouton-w: 36px;
        width: min(230px, 100%) !important;
        max-width: 100% !important;
        margin: 0 !important;
    }
    /* La loupe reste à gauche, et le champ ouvert descend en dessous. */
    .st-key-mathicap_barre_recherche [data-testid="stHorizontalBlock"] {
        flex-direction: column-reverse !important;
        align-items: flex-start !important;
        justify-content: flex-start !important;
    }
    .st-key-mathicap_barre_recherche [data-testid="stHorizontalBlock"]
    > [data-testid="stColumn"]:last-child {
        flex: 0 0 36px !important;
    }
    .st-key-mathicap_barre_recherche [data-testid="stHorizontalBlock"]
    > [data-testid="stColumn"]:first-child {
        flex: 1 1 auto !important;
        width: 100% !important;
        max-width: 100% !important;
    }
    .st-key-mathicap_barre_recherche input {
        font-size: 13px !important;
    }
}
/* Même axe vertical, calculé selon le diamètre des boutons et non
   selon le niveau de zoom ou le type d'appareil. */
@media (min-width: 768px) and (max-width: 1024px) {
    .st-key-mathicap_barre_recherche { margin-top: 4px !important; }
}
@media (min-width: 621px) and (max-width: 767px) {
    .st-key-mathicap_barre_recherche { margin-top: 0 !important; }
}
/* Profil : lisibilite du score de correction sur smartphone uniquement */
@media (max-width: 767px) {
    .st-key-mathicap_score_corrections [data-testid="stMetricValue"],
    .st-key-mathicap_score_corrections [data-testid="stMetricValue"] > div {
        font-size: clamp(1rem, 4.6vw, 1.3rem) !important;
        line-height: 1.35 !important;
        white-space: normal !important;
        overflow-wrap: break-word !important;
        max-width: 100% !important;
    }
}

/* Galerie d'avatars : boutons circulaires de la taille de l'avatar,
   uniquement dans la fenêtre de sélection (PC et smartphone). */
[class*="st-key-mathicap_avatar_galerie_"] button {
    width: 48px !important;
    min-width: 48px !important;
    max-width: 48px !important;
    height: 48px !important;
    min-height: 48px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    box-sizing: border-box !important;
}
[class*="st-key-mathicap_avatar_galerie_"] button p {
    font-size: 27px !important;
    line-height: 1 !important;
    margin: 0 !important;
}

/* Mots de passe : panneaux compacts sur PC et adaptatifs sur mobile.
   Ne change ni les champs de connexion ni les exercices. */
.st-key-mathicap_recup_etroit {
    width: min(100%, 460px) !important;
    max-width: 460px !important;
}
.st-key-mathicap_mdp_profil_etroit {
    width: min(100%, 420px) !important;
    max-width: 420px !important;
}
/* Le champ du code est visuellement court, sans tronquer les codes existants. */
.st-key-mathicap_recup_code {
    width: min(100%, 185px) !important;
    max-width: 185px !important;
}
@media (max-width: 620px) {
    .st-key-mathicap_recup_etroit,
    .st-key-mathicap_mdp_profil_etroit {
        width: 100% !important;
        max-width: 100% !important;
    }
}

/* ===== MathiCap : présentation de la page Exercices (07/11/2026) ===== */
.mc-exos-hero {
    width: min(100%, 820px);
    padding: 19px 24px 17px;
    border: 1px solid #dbe8fa;
    border-radius: 18px;
    background: linear-gradient(110deg, #eff6ff 0%, #f7faff 62%, #fff7e9 100%);
    box-sizing: border-box;
    margin: 7px 0 14px;
}
.mc-exos-hero-tag {
    display: inline-block;
    font-size: .79rem;
    font-weight: 750;
    letter-spacing: .02em;
    color: #1555a3;
    background: rgba(255,255,255,.84);
    border: 1px solid #d9e8fb;
    border-radius: 999px;
    padding: 4px 11px;
    margin-bottom: 8px;
}
.mc-exos-hero h1 {
    font-size: clamp(1.35rem, 2.1vw, 1.88rem);
    line-height: 1.22;
    font-weight: 800;
    letter-spacing: -.02em;
    color: #183d70;
    margin: 0 0 6px;
}
.mc-exos-hero p { color: #527092; font-size: .92rem; line-height: 1.5; margin: 0; }
.st-key-mathicap_reglages_exercices {
    max-width: 820px !important;
    padding: 19px 22px 20px !important;
    background: linear-gradient(145deg, #fff 32%, #f9fbff 100%) !important;
    border: 1px solid #e0e9f7 !important;
    border-radius: 18px !important;
    box-shadow: 0 6px 24px rgba(24, 66, 116, .045) !important;
    box-sizing: border-box !important;
}
.st-key-mathicap_reglages_exercices [data-testid="stSelectbox"] label p,
.st-key-mathicap_reglages_exercices [data-testid="stRadio"] > label p {
    color: #23446d !important;
    font-weight: 650 !important;
}
.mc-exos-category {
    background: var(--mc-fond);
    border: 1px solid color-mix(in srgb, var(--mc-accent) 45%, white);
    border-left: 5px solid var(--mc-accent);
    border-radius: 12px;
    padding: 14px 17px;
    margin: 8px 0 9px;
    max-width: 600px;
    box-sizing: border-box;
}
.mc-exos-category strong { display: block; color: #263a60; font-size: 1rem; margin: 0 0 4px; }
.mc-exos-category span { color: #3c5673; font-size: .9rem; line-height: 1.45; }
.mc-exos-progress-heading {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 5px 12px;
    max-width: 600px;
    color: #29466c;
    font-weight: 650;
    font-size: .92rem;
    margin: 12px 0 7px;
}
.mc-exos-progress-heading strong { color: #123f79; font-weight: 800; }
.mc-exos-progress-track {
    position: relative;
    width: 100%;
    max-width: 600px;
    height: 15px;
    background: #e8eef6;
    overflow: hidden;
    border-radius: 100px;
    box-shadow: inset 0 1px 2px rgba(28,55,95,.07);
    margin-bottom: 10px;
}
.mc-exos-progress-fill {
    position: absolute;
    inset: 0;
    width: 100%;
    background: linear-gradient(to right,
        #d9ecff 0%,
        #2f80ed 32.8%,
        #f4d58d 33.8%,
        #f4d58d 36%,
        #e3a11a 66.2%,
        #d9c2f3 67.2%,
        #d9c2f3 70%,
        #8e56d8 100%);
    clip-path: inset(0 calc(100% - var(--mc-progress)) 0 0);
    transition: clip-path .25s ease;
}
.st-key-mathicap_zone_exercices_affichage {
    max-width: 920px !important;
    width: 100% !important;
    padding-top: 12px !important;
}
.st-key-mathicap_zone_exercices_affichage [data-testid="stHeading"] h3 {
    color: #174776 !important;
    font-size: clamp(1.2rem, 2vw, 1.45rem) !important;
    border-left: 4px solid #5c9be9;
    border-radius: 4px;
    background: linear-gradient(90deg, #eef6ff 0%, rgba(255,255,255,0) 88%);
    padding: 10px 15px;
    margin: 18px 0 10px;
}
@media (max-width: 640px) {
    .mc-exos-hero { padding: 15px 17px; margin: 5px 0 12px; }
    .mc-exos-hero h1 { font-size: 1.42rem; }
    .mc-exos-hero p { font-size: .86rem; }
    .st-key-mathicap_reglages_exercices { padding: 15px 14px 17px !important; border-radius: 15px !important; }
    .mc-exos-category { padding: 12px 13px; }
    .mc-exos-progress-track { height: 14px; }
}
@media (prefers-reduced-motion: reduce) {
    .mc-exos-progress-fill { transition: none; }
}

/* ===== MathiCap : page exercices, disposition harmonisée ===== */
@media (min-width: 768px) {
    .st-key-mathicap_reglages_exercices { max-width: 820px !important; }
}
.st-key-mathicap_reglages_exercices [data-testid="stSelectbox"] {
    width: min(600px, 100%) !important;
    max-width: 100% !important;
}
.st-key-mathicap_reglages_exercices [data-testid="stProgress"] {
    max-width: 600px !important;
}
/* Exception au style global « boutons en texte » : action de génération. */
.st-key-mathicap_action_defi {
    width: min(100%, 600px) !important;
    margin: 2px 0 4px !important;
}
.st-key-mathicap_defi_niveau,
.st-key-mathicap_defi_niveau [data-testid="stButton"] { width: 100% !important; }
.st-key-mathicap_defi_niveau [data-testid="stButton"] button {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 100% !important;
    min-height: 52px !important;
    padding: 12px 18px !important;
    border: 2px solid #D99416 !important;
    border-radius: 12px !important;
    background: #FFF3D9 !important;
    color: #7A4E00 !important;
    text-decoration: none !important;
}
.st-key-mathicap_defi_niveau [data-testid="stButton"] button p {
    color: #7A4E00 !important;
    font-size: 1.05rem !important;
    font-weight: 750 !important;
    text-decoration: none !important;
}
.st-key-mathicap_defi_niveau [data-testid="stButton"] button:hover {
    background: #FFE7B3 !important;
}
.st-key-mathicap_action_generer {
    width: min(100%, 600px) !important;
    margin: 5px 0 8px !important;
}
.st-key-mathicap_action_generer [data-testid="stButton"] button {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 100% !important;
    min-height: 52px !important;
    padding: 12px 18px !important;
    border: 1px solid #1456b8 !important;
    border-radius: 12px !important;
    background: #1456b8 !important;
    color: #fff !important;
    box-shadow: 0 2px 6px rgba(20, 86, 184, .15) !important;
    font-size: 1.05rem !important;
    font-weight: 750 !important;
    text-align: center !important;
    text-decoration: none !important;
}
.st-key-mathicap_action_generer [data-testid="stButton"] button p {
    color: #fff !important;
    font-size: 1.05rem !important;
    font-weight: 750 !important;
    text-align: center !important;
    text-decoration: none !important;
    margin: 0 !important;
}
.st-key-mathicap_action_generer [data-testid="stButton"] button:hover {
    background: #0b3d91 !important;
    border-color: #0b3d91 !important;
    color: #fff !important;
    text-decoration: none !important;
}
.st-key-mathicap_action_generer [data-testid="stButton"] button:hover p {
    color: #fff !important;
    text-decoration: none !important;
}
.st-key-mathicap_action_generer [data-testid="stButton"] button:focus-visible {
    outline: 3px solid #82b6ff !important;
    outline-offset: 2px !important;
}
@media (max-width: 640px) {
    .st-key-mathicap_action_generer {
        width: 100% !important;
        max-width: 100% !important;
    }
    .st-key-mathicap_action_generer [data-testid="stButton"] button {
        min-height: 56px !important;
    }
}
/* Exercices : aucune hauteur fixe et aucun défilement propre aux questions.
   Garder la disposition native de Streamlit pour les rangées courtes. */
.st-key-mathicap_zone_exercices_affichage [data-testid="stHorizontalBlock"]:has([class*="st-key-banque_"]),
.st-key-mathicap_zone_exercices_affichage [data-testid="stHorizontalBlock"]:has([class*="st-key-reponse_"]) {
    max-width: min(100%, 640px) !important;
    width: 100% !important;
    align-items: flex-start !important;
    height: auto !important;
    min-height: 0 !important;
    overflow: visible !important;
    margin-bottom: 12px !important;
}
.st-key-mathicap_zone_exercices_affichage [data-testid="stHorizontalBlock"]:has([class*="st-key-banque_"]) > [data-testid="stColumn"],
.st-key-mathicap_zone_exercices_affichage [data-testid="stHorizontalBlock"]:has([class*="st-key-reponse_"]) > [data-testid="stColumn"] {
    min-width: 0 !important;
    height: auto !important;
    min-height: 0 !important;
    overflow: visible !important;
}
.st-key-mathicap_zone_exercices_affichage [data-testid="stHorizontalBlock"]:has([class*="st-key-banque_"]) > [data-testid="stColumn"] [data-testid="stVerticalBlock"],
.st-key-mathicap_zone_exercices_affichage [data-testid="stHorizontalBlock"]:has([class*="st-key-reponse_"]) > [data-testid="stColumn"] [data-testid="stVerticalBlock"] {
    height: auto !important;
    min-height: 0 !important;
    overflow: visible !important;
}
.st-key-mathicap_zone_exercices_affichage [data-testid="stMarkdownContainer"] p {
    white-space: normal !important;
    overflow-wrap: anywhere !important;
    height: auto !important;
    max-height: none !important;
    line-height: 1.45 !important;
}
/* Les énoncés gardent une largeur de lecture raisonnable sur grand écran. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mathicap_enonce_"],
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mathicap_question_"] {
    max-width: min(100%, 880px) !important;
    width: 100% !important;
    height: auto !important;
    overflow: visible !important;
}
/* Intitulés et réponses se suivent dans le flux normal de la page. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mathicap_champ_reponse_"] {
    width: min(100%, 280px) !important;
    max-width: 100% !important;
    margin: 2px 0 12px !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mathicap_reponse_texte_"] {
    width: min(100%, 580px) !important;
    max-width: 100% !important;
    margin: 2px 0 12px !important;
}
.st-key-mathicap_zone_exercices_affichage [data-testid="stExpander"] {
    max-width: min(100%, 880px) !important;
}
.st-key-mathicap_zone_exercices_affichage [data-testid="stNumberInput"] input,
.st-key-mathicap_zone_exercices_affichage [data-testid="stTextInput"] input,
.st-key-mathicap_zone_exercices_affichage [data-testid="stSelectbox"] {
    width: 100% !important;
    min-width: 0 !important;
    box-sizing: border-box !important;
}
/* Sur smartphone, conserver la visibilité des nombres saisis. */
@media (max-width: 620px) {
    .st-key-mathicap_zone_exercices_affichage [data-testid="stNumberInput"] button {
        display: none !important;
    }
    .st-key-mathicap_zone_exercices_affichage [data-testid="stNumberInput"] input,
    .st-key-mathicap_zone_exercices_affichage [data-testid="stTextInput"] input {
        padding-inline: 8px !important;
    }
}


/* MathiCap : titres déroulants cliquables, sans encadrement.
   La balise native details/summary garde le fonctionnement au clavier. */
[data-testid="stExpander"],
[data-testid="stExpander"] details {
    border: 0 !important;
    border-radius: 0 !important;
    box-shadow: none !important;
    background: transparent !important;
}
[data-testid="stExpander"] summary {
    padding: 6px 0 !important;
    border: 0 !important;
    border-radius: 0 !important;
    background: transparent !important;
    cursor: pointer !important;
}
[data-testid="stExpander"] summary:hover {
    text-decoration: underline !important;
    text-underline-offset: 3px !important;
}
[data-testid="stExpander"] summary:focus-visible {
    outline: 2px solid #2563eb !important;
    outline-offset: 3px !important;
}
[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
    border: 0 !important;
    padding: 8px 0 12px !important;
    background: transparent !important;
}
/* Navigation : uniquement du texte cliquable. Ne pas toucher aux boutons
   qui enregistrent, suppriment ou vérifient une réponse. */
:is(.st-key-mathicap_retour_accueil,
    .st-key-mathicap_notifications_retour,
    .st-key-mathicap_profil_mes_series,
    .st-key-mathicap_exercices_mes_series,
    .st-key-mathicap_retour_connexion_mdp) button {
    width: auto !important;
    min-width: 0 !important;
    min-height: 0 !important;
    height: auto !important;
    padding: 5px 0 !important;
    background: transparent !important;
    border: 0 !important;
    border-radius: 0 !important;
    box-shadow: none !important;
    color: #0b3d91 !important;
    font-weight: 600 !important;
    cursor: pointer !important;
}
:is(.st-key-mathicap_retour_accueil,
    .st-key-mathicap_notifications_retour,
    .st-key-mathicap_profil_mes_series,
    .st-key-mathicap_exercices_mes_series,
    .st-key-mathicap_retour_connexion_mdp) button:hover {
    text-decoration: underline !important;
    text-underline-offset: 3px !important;
    background: transparent !important;
}
:is(.st-key-mathicap_retour_accueil,
    .st-key-mathicap_notifications_retour,
    .st-key-mathicap_profil_mes_series,
    .st-key-mathicap_exercices_mes_series,
    .st-key-mathicap_retour_connexion_mdp) button:focus-visible {
    outline: 2px solid #2563eb !important;
    outline-offset: 3px !important;
}


/* MathiCap — fiches Mes séries, sans impact sur les autres pages. */
.st-key-mathicap_series_bilan,
[class*="st-key-mathicap_series_carte_"] {
    max-width: 900px !important;
}
[class*="st-key-mathicap_series_actions_"] button {
    min-height: 40px !important;
    padding-inline: 14px !important;
}
@media (max-width: 640px) {
    [class*="st-key-mathicap_series_actions_"] button {
        min-height: 44px !important;
        padding-inline: 12px !important;
    }
}

/* MathiCap — liens de déplacement : cibles tactiles sur PC et smartphone.
   Ne s'applique ni au bouton de génération ni aux actions sur les réponses. */
:is(.st-key-mathicap_exercices_retour_accueil,
    .st-key-mathicap_exercices_mes_series,
    .st-key-mathicap_series_retour_exercices,
    .st-key-mathicap_series_retour_profil,
    .st-key-mathicap_series_retour_accueil) button {
    min-height: 40px !important;
    height: auto !important;
    padding: 7px 10px !important;
    border-radius: 8px !important;
    color: #0b3d91 !important;
    background: transparent !important;
    white-space: normal !important;
    text-decoration: none !important;
}
:is(.st-key-mathicap_exercices_retour_accueil,
    .st-key-mathicap_exercices_mes_series,
    .st-key-mathicap_series_retour_exercices,
    .st-key-mathicap_series_retour_profil,
    .st-key-mathicap_series_retour_accueil) button:hover {
    background: #edf4ff !important;
    text-decoration: underline !important;
}
@media (max-width: 640px) {
    :is(.st-key-mathicap_exercices_retour_accueil,
        .st-key-mathicap_exercices_mes_series,
        .st-key-mathicap_series_retour_exercices,
        .st-key-mathicap_series_retour_profil,
        .st-key-mathicap_series_retour_accueil) button {
        min-height: 44px !important;
        padding: 8px 6px !important;
        font-size: 0.88rem !important;
    }
}

/* =========================================================
   MATHICAP — PRÉSENTATION COMMUNE : TITRES ET ACTIONS SANS CADRE
   Les contrôles gardent leur sémantique native (clavier, état, clic).
   Les sélecteurs sont volontairement de faible spécificité pour
   préserver les commandes spéciales : classe, recherche, logo, avatar.
   ========================================================= */

/* Titres de sections déroulantes : aucun rectangle, flèche conservée. */
:where([data-testid="stExpander"], [data-testid="stExpander"] details) {
    border: 0 !important;
    border-radius: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
}
:where([data-testid="stExpander"] summary) {
    border: none !important;
    border-radius: 0 !important;
    background: transparent !important;
    padding: 8px 0 !important;
    cursor: pointer !important;
}
:where([data-testid="stExpander"] summary:hover) {
    text-decoration: underline !important;
    text-underline-offset: 3px !important;
}
:where([data-testid="stExpander"] summary:focus-visible) {
    outline: 2px solid #2563eb !important;
    outline-offset: 3px !important;
}
:where([data-testid="stExpander"] [data-testid="stExpanderDetails"]) {
    border: 0 !important;
    background: transparent !important;
    padding: 8px 0 12px !important;
}

/* Boutons, actions de formulaires et déclencheurs de fenêtres contextuelles :
   du texte cliquable, sans rectangle. Les formulaires de saisie conservent
   les bordures nécessaires autour des champs e-mail, mot de passe, réponse. */
:where([data-testid="stButton"] button,
       [data-testid="stFormSubmitButton"] button,
       [data-testid="stPopover"] button,
       [data-testid="stPopoverButton"] button) {
    border: 0 !important;
    border-radius: 3px !important;
    box-shadow: none !important;
    background: transparent !important;
    color: #0b3d91 !important;
    font-weight: 600 !important;
    text-align: left !important;
    width: fit-content !important;
    max-width: 100% !important;
    min-width: 0 !important;
    min-height: 0 !important;
    height: auto !important;
    padding: 6px 3px !important;
    cursor: pointer !important;
    white-space: normal !important;
    overflow-wrap: anywhere !important;
}
:where([data-testid="stButton"] button:hover,
       [data-testid="stFormSubmitButton"] button:hover,
       [data-testid="stPopover"] button:hover,
       [data-testid="stPopoverButton"] button:hover) {
    border-color: transparent !important;
    background: transparent !important;
    text-decoration: underline !important;
    text-underline-offset: 3px !important;
}
:where([data-testid="stButton"] button:focus-visible,
       [data-testid="stFormSubmitButton"] button:focus-visible,
       [data-testid="stPopover"] button:focus-visible,
       [data-testid="stPopoverButton"] button:focus-visible) {
    outline: 2px solid #2563eb !important;
    outline-offset: 3px !important;
}
:where([data-testid="stButton"] button:disabled,
       [data-testid="stFormSubmitButton"] button:disabled) {
    opacity: 0.50 !important;
    cursor: not-allowed !important;
    text-decoration: none !important;
}

/* Suppression : rouge même sans fond ou bordure. */
.st-key-mathicap_supprimer_series_cochees button,
.st-key-confirmer_suppression_series button {
    color: #b42318 !important;
    font-weight: 750 !important;
}

/* Exception au style « texte cliquable » : « Vérifier mes réponses » est
   l'action principale de chaque exercice (initial et similaires). Elle doit
   se distinguer de « Voir la correction » et rester facile à toucher. */
[class*="st-key-verifier_banque_"] button,
.st-key-mc_qcm_suivante button,
.st-key-mc_qcm_revoir button,
.st-key-mc_micro_activite [data-testid="stFormSubmitButton"] button,
[class*="st-key-mc_eval_principal_"] button,
.st-key-mc_cours_vers_qcm button,
.st-key-mathicap_commencer button,
[class*="st-key-mc_parcours_bouton_"] button,
[class*="st-key-mc_sim_verification_"] button {
    background: #0b3d91 !important;
    color: #ffffff !important;
    border: 1px solid #0b3d91 !important;
    border-radius: 10px !important;
    min-height: 42px !important;
    padding: 8px 20px !important;
    justify-content: center !important;
    text-align: center !important;
    text-decoration: none !important;
    font-weight: 650 !important;
}
[class*="st-key-verifier_banque_"] button:hover,
.st-key-mc_qcm_suivante button:hover,
.st-key-mc_qcm_revoir button:hover,
.st-key-mc_micro_activite [data-testid="stFormSubmitButton"] button:hover,
[class*="st-key-mc_eval_principal_"] button:hover,
.st-key-mc_cours_vers_qcm button:hover,
.st-key-mathicap_commencer button:hover,
[class*="st-key-mc_parcours_bouton_"] button:hover,
[class*="st-key-mc_sim_verification_"] button:hover {
    background: #082f70 !important;
    border-color: #082f70 !important;
    text-decoration: none !important;
}
[class*="st-key-verifier_banque_"] button p,
.st-key-mc_qcm_suivante button p,
.st-key-mc_qcm_revoir button p,
.st-key-mc_micro_activite [data-testid="stFormSubmitButton"] button p,
[class*="st-key-mc_eval_principal_"] button p,
.st-key-mc_cours_vers_qcm button p,
.st-key-mathicap_commencer button p,
[class*="st-key-mc_parcours_bouton_"] button p,
[class*="st-key-mc_sim_verification_"] button p {
    color: #ffffff !important;
}
/* « Notion suivante » (cours) et « Reprendre » (accueil) : boutons à contour. */
.st-key-mathicap_reprendre button,
[class*="st-key-mc_eval_second_"] button,
.st-key-mathicap_voir_parcours button,
.st-key-mc_cours_suivante button {
    background: #ffffff !important;
    border: 1px solid #0b3d91 !important;
    border-radius: 10px !important;
    min-height: 42px !important;
    padding: 8px 20px !important;
    text-align: center !important;
    justify-content: center !important;
}
/* Accueil : les deux boutons remplissent leur colonne. */
.st-key-mathicap_commencer button,
.st-key-mathicap_reprendre button {
    width: 100% !important;
    min-height: 48px !important;
}
.st-key-mathicap_reprendre button:hover,
[class*="st-key-mc_eval_second_"] button:hover,
.st-key-mathicap_voir_parcours button:hover,
.st-key-mc_cours_suivante button:hover {
    background: #eef4ff !important;
    text-decoration: none !important;
}
@media (max-width: 640px) {
    .st-key-mc_micro_activite [data-testid="stFormSubmitButton"],
    .st-key-mc_micro_activite [data-testid="stFormSubmitButton"] button,
    .st-key-mc_cours_vers_qcm, .st-key-mc_cours_vers_qcm [data-testid="stButton"],
    .st-key-mc_cours_vers_qcm button,
    .st-key-mc_cours_suivante, .st-key-mc_cours_suivante [data-testid="stButton"],
    .st-key-mc_cours_suivante button,
    [class*="st-key-verifier_banque_"],
    [class*="st-key-verifier_banque_"] [data-testid="stButton"],
    [class*="st-key-mc_sim_verification_"] [data-testid="stButton"],
    [class*="st-key-verifier_banque_"] button,
    .st-key-mc_qcm_suivante, .st-key-mc_qcm_suivante [data-testid="stButton"],
    .st-key-mc_qcm_revoir, .st-key-mc_qcm_revoir [data-testid="stButton"],
    [class*="st-key-mc_sim_verification_"] button {
        width: 100% !important;
        min-height: 46px !important;
    }
}

/* Mes séries : les trois indicateurs du bilan restent côte à côte sur téléphone. */
@media (max-width: 640px) {
    .st-key-mc_bilan_indicateurs [data-testid="stHorizontalBlock"] {
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        gap: 8px !important;
    }
    .st-key-mc_bilan_indicateurs [data-testid="stColumn"] {
        min-width: 0 !important;
        width: auto !important;
        flex: 1 1 0% !important;
    }
    .st-key-mc_bilan_indicateurs [data-testid="stMetricValue"] {
        font-size: 1.5rem !important;
    }
    .st-key-mc_bilan_indicateurs [data-testid="stMetricLabel"] p {
        font-size: .78rem !important;
        white-space: normal !important;
    }
    .st-key-mc_bilan_indicateurs [data-testid="stCaptionContainer"] p {
        font-size: .74rem !important;
        line-height: 1.35 !important;
    }
}

/* Problèmes N6 à N9 : chaque question est suivie de sa case (15/12/2026).
   Un peu d'air avant chaque question ; la case seule garde une largeur
   raisonnable sur PC et prend toute la largeur sur smartphone. */
[class*="st-key-mc_question_en_ligne_"] {
    margin-top: 14px !important;
    padding-bottom: 6px !important;
}
/* Hauteur réelle du texte (sinon la case remonte sur la dernière ligne). */
[class*="st-key-mc_question_en_ligne_"] [data-testid="stMarkdownContainer"],
[class*="st-key-mc_question_en_ligne_"] p {
    margin-bottom: 0 !important;
}
[class*="st-key-mc_reponse_seule_"] {
    max-width: 340px !important;
}
@media (max-width: 640px) {
    [class*="st-key-mc_reponse_seule_"] {
        max-width: 100% !important;
    }
}

/* Popovers : déclencheur sans cadre ; la fenêtre ouverte reste distincte. */
:where([data-testid="stPopover"] > button,
       [data-testid="stPopoverButton"] > button) {
    border: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
}

/* Cadres de formulaires et de blocs décoratifs : pas de cadre externe.
   Les champs de saisie, les sélecteurs et les confirmations restent visibles. */
:where([data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"]) {
    border: 0 !important;
    border-radius: 0 !important;
    box-shadow: none !important;
    background: transparent !important;
}

/* Tous les messages : texte et icône natifs, sans bandeau ni bordure.
   Les couleurs et symboles de succès, information, alerte et erreur
   restent ceux de Streamlit. */
:where([data-testid="stAlert"],
       [data-testid="stAlert"] [data-baseweb="notification"]) {
    width: min(100%, 500px) !important;
    max-width: min(100%, 500px) !important;
    border: 0 !important;
    border-radius: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
}
:where([data-testid="stAlert"] [data-baseweb="notification"]) {
    padding: 7px 0 !important;
}

/* Exceptions de lisibilité : sélecteur de classe 6e/5e/4e/3e.
   Ce sont des choix de valeur, pas des titres à ouvrir :
   on conserve leur couleur et leur état visuel. */
.st-key-mathicap_ligne_classes button,
[class*="st-key-mathicap_bouton_"] button {
    width: 100% !important;
    min-height: 48px !important;
    text-align: center !important;
    justify-content: center !important;
}

/* Six cartes d'activité : restaurer une séparation visuelle.
   Exception volontaire au style général « texte sans cadre » :
   chaque carte entière reste cliquable (3 colonnes PC / 2 mobile). */
.st-key-mathicap_cartes button {
    width: 100% !important;
    min-height: 155px !important;
    height: 100% !important;
    padding: 16px !important;
    text-align: left !important;
    align-items: flex-start !important;
    justify-content: flex-start !important;
    color: #092c63 !important;
    border: 1px solid #d5e2f2 !important;
    border-radius: 14px !important;
    background: #ffffff !important;
    box-shadow: 0 2px 5px rgba(0, 0, 0, .04) !important;
    text-decoration: none !important;
    overflow-wrap: normal !important;
}
.st-key-mathicap_cartes button:hover {
    background: #eef6ff !important;
    border-color: #3182ed !important;
    box-shadow: 0 3px 9px rgba(9, 44, 99, .09) !important;
    text-decoration: none !important;
}
.st-key-mathicap_cartes button p,
.st-key-mathicap_cartes button:hover p {
    text-decoration: none !important;
}
.st-key-mathicap_cartes button:focus-visible {
    outline: 3px solid #3182ed !important;
    outline-offset: 2px !important;
}
@media (max-width: 640px) {
    .st-key-mathicap_cartes button {
        min-height: 165px !important;
        padding: 12px !important;
    }
}


/* Menu de gauche : des liens, la page ouverte est surlignée. */
.st-key-mathicap_menu button {
    width: 100% !important;
    justify-content: flex-start !important;
    padding: 9px 12px !important;
    border-radius: 10px !important;
    color: #173e79 !important;
}
.st-key-mathicap_menu button > div { justify-content: flex-start !important; }
.st-key-mathicap_menu button:hover { background: #dfeafb !important; text-decoration: none !important; }
.st-key-mathicap_menu button[kind="primary"] { background: #0b3d91 !important; }
.st-key-mathicap_menu button[kind="primary"] p { color: #ffffff !important; font-weight: 700 !important; }

/* Parcours conseillé : en-tête et étapes en couleurs. */
.mc-parcours-tete {
    max-width: 900px; box-sizing: border-box; padding: 22px 24px;
    border: 1px solid #bddcf6; border-radius: 20px;
    background: linear-gradient(118deg, #dceeff 0%, #eef7ff 48%, #fff0d5 100%);
}
.mc-parcours-tete h1 { margin: 0 0 8px; padding: 0; color: #092c63; font-size: clamp(1.5rem, 3.4vw, 2.1rem); }
.mc-parcours-tete p { margin: 0; color: #35557f; font-size: 1.05rem; }
[class*="st-key-mc_parcours_etape_"] {
    --mc-c: #2d7be8; --mc-f: #eaf4ff;
    max-width: 900px !important; box-sizing: border-box !important;
    padding: 16px 20px !important; gap: 10px !important;
    border-left: 6px solid var(--mc-c) !important; border-radius: 16px !important;
    background: var(--mc-f) !important;
}
.st-key-mc_parcours_etape_2 { --mc-c: #21a46a; --mc-f: #ebfaef; }
.st-key-mc_parcours_etape_3 { --mc-c: #e39a24; --mc-f: #fff4e3; }
.st-key-mc_parcours_etape_4 { --mc-c: #8752d6; --mc-f: #f1eafa; }
.st-key-mc_parcours_etape_5 { --mc-c: #1b9aa0; --mc-f: #e7faf9; }
.mc-parcours-etape { display: flex; gap: 14px; align-items: flex-start; }
.mc-parcours-etape h2 { margin: 0 0 4px; padding: 0; color: #12325f; font-size: 1.15rem; line-height: 1.35; }
.mc-parcours-etape p { margin: 0; color: #35506f; line-height: 1.5; }
.mc-parcours-numero {
    flex: 0 0 36px; height: 36px; border-radius: 50%; background: #ffffff;
    border: 2px solid var(--mc-c); color: #12325f;
    display: flex; align-items: center; justify-content: center; font-weight: 800;
}
[class*="st-key-mc_parcours_etape_"] [data-testid="stButton"],
[class*="st-key-mc_parcours_etape_"] [data-testid="stMarkdown"] { margin-left: 50px; }

/* QCM — exceptions explicites aux boutons sans cadre de MathiCap.
   Uniquement les clés du questionnaire : ne change ni l'en-tête ni les exercices. */
[class*="st-key-mc_qcm_demarrer"] button {
    display: flex !important;
    justify-content: center !important;
    align-items: center !important;
    width: 100% !important;
    min-height: 54px !important;
    height: auto !important;
    padding: 12px 18px !important;
    border: 2px solid #3b78d2 !important;
    border-radius: 14px !important;
    background: #dcecff !important;
    background-color: #dcecff !important;
    color: #153a70 !important;
    font-size: 1.16rem !important;
    font-weight: 800 !important;
    text-align: center !important;
    text-decoration: none !important;
    box-shadow: 0 3px 9px rgba(26, 78, 154, .12) !important;
}
[class*="st-key-mc_qcm_demarrer"] button p {
    font-size: 1.16rem !important;
    font-weight: 800 !important;
    color: #153a70 !important;
    text-align: center !important;
    text-decoration: none !important;
}
[class*="st-key-mc_qcm_demarrer"] button:hover {
    background: #c8e0ff !important;
    border-color: #245daa !important;
    text-decoration: none !important;
}
[class*="st-key-mc_qcm_reprise_zone"] [data-testid="stExpander"] summary {
    min-height: 48px !important;
    padding: 10px 15px !important;
    border: 1px solid #b0ccef !important;
    border-radius: 12px !important;
    background: #eff6ff !important;
    text-decoration: none !important;
}
[class*="st-key-mc_qcm_reprise_zone"] [data-testid="stExpander"] summary p {
    font-size: 1.04rem !important;
    font-weight: 750 !important;
    color: #153a70 !important;
}
[class*="st-key-mc_qcm_reprise_zone"] button {
    min-height: 43px !important;
    padding: 10px 13px !important;
    border: 1px solid #c4d8f4 !important;
    border-radius: 10px !important;
    background: #f7fbff !important;
    color: #154680 !important;
    text-align: left !important;
    text-decoration: none !important;
}
[class*="st-key-mc_qcm_reprise_zone"] button p {
    font-size: 1rem !important;
    font-weight: 700 !important;
    color: #154680 !important;
    text-decoration: none !important;
}
@media (max-width: 640px) {
    [class*="st-key-mc_qcm_demarrer"] button,
    [class*="st-key-mc_qcm_demarrer"] button p {
        font-size: 1.04rem !important;
    }
}

/* MathiCap : logo cliquable sans soulignement, même au survol. */
.st-key-mathicap_logo_clic button,
.st-key-mathicap_logo_clic button:hover,
.st-key-mathicap_logo_clic button:focus,
.st-key-mathicap_logo_clic button::before,
.st-key-mathicap_logo_clic button::after,
.st-key-mathicap_logo_clic button:hover::after,
.st-key-mathicap_logo_clic button * {
    text-decoration: none !important;
    text-decoration-line: none !important;
}

/* Notifications Streamlit : supprimer le fond, le contour et les marges
   internes des boîtes tout en conservant la couleur et l'icône natives. */
[data-testid="stAlert"],
[data-testid="stAlert"] > div,
[data-testid="stAlert"] [data-baseweb="notification"],
[data-testid="stAlert"] [data-baseweb="notification"] > div {
    background: transparent !important;
    background-color: transparent !important;
    background-image: none !important;
    border: 0 !important;
    border-left: 0 !important;
    border-radius: 0 !important;
    box-shadow: none !important;
}
[data-testid="stAlert"] {
    width: min(100%, 500px) !important;
    max-width: 500px !important;
    padding: 0 !important;
}
[data-testid="stAlert"] [data-baseweb="notification"] {
    padding: 5px 0 !important;
}


/* ==============================================================
   MathiCap – correctif smartphone : loupe dans l'en-tête.
   Seule la présentation change ; formulaire, validation et fermeture
   au clic extérieur restent inchangés.
   ============================================================== */
@media (max-width: 620px) {
    /* Logo | loupe | cloche et avatar : une ligne unique. */
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic) {
        display: grid !important;
        grid-template-columns: minmax(0, 1fr) 36px auto !important;
        grid-template-rows: auto !important;
        column-gap: var(--mc-header-icon-gap) !important;
        row-gap: 8px !important;
        align-items: start !important;
        position: relative !important;
        overflow: visible !important;
    }
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic)
    > [data-testid="stColumn"]:first-child {
        grid-row: 1 !important;
        grid-column: 1 !important;
        min-width: 0 !important;
    }
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic)
    > [data-testid="stColumn"]:nth-child(2) {
        grid-row: 1 !important;
        grid-column: 2 !important;
        align-self: start !important;
        justify-self: center !important;
        width: 36px !important;
        min-width: 36px !important;
        max-width: 36px !important;
        margin: 0 !important;
        position: static !important;
        overflow: visible !important;
    }
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic)
    > [data-testid="stColumn"]:nth-child(3) {
        grid-row: 1 !important;
        grid-column: 3 !important;
        justify-self: end !important;
    }
    .st-key-mathicap_barre_recherche {
        --mc-recherche-h: 36px;
        --mc-recherche-bouton-w: 36px;
        width: 36px !important;
        max-width: 36px !important;
        /* Centre la loupe 36px sur l'avatar 40px (ou 38px). */
        margin: 2px 0 0 !important;
        padding: 0 !important;
        position: static !important;
        overflow: visible !important;
    }
    /* Les conteneurs ne doivent pas retenir le champ sous la loupe. */
    .st-key-mathicap_barre_recherche form,
    .st-key-mathicap_barre_recherche [data-testid="stForm"],
    .st-key-mathicap_barre_recherche [data-testid="stVerticalBlock"],
    .st-key-mathicap_barre_recherche [data-testid="stHorizontalBlock"],
    .st-key-mathicap_barre_recherche [data-testid="stElementContainer"] {
        position: static !important;
        overflow: visible !important;
    }
    .st-key-mathicap_barre_recherche [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-direction: row !important;
        align-items: flex-start !important;
        justify-content: flex-end !important;
        width: 36px !important;
        min-width: 36px !important;
        max-width: 36px !important;
        gap: 0 !important;
    }
    .st-key-mathicap_barre_recherche [data-testid="stHorizontalBlock"]
    > [data-testid="stColumn"]:last-child {
        flex: 0 0 36px !important;
        width: 36px !important;
        min-width: 36px !important;
        max-width: 36px !important;
    }
    /* Champ dévoilé sous le bloc logo/profil, dans le flux visuel de la page.
       Il ne recouvre ni le slogan ni les boutons du compte. */
    .st-key-mathicap_barre_recherche.mc-recherche-ouverte
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child {
        display: block !important;
        position: absolute !important;
        top: calc(100% + 10px) !important;
        left: 0 !important;
        right: auto !important;
        width: min(230px, 100%) !important;
        min-width: 0 !important;
        max-width: 230px !important;
        height: auto !important;
        z-index: 5 !important;
    }
    /* Réserver la place pour le champ uniquement lorsqu'il est ouvert. */
    [data-testid="stHorizontalBlock"]:has(.st-key-mathicap_logo_clic):has(.mc-recherche-ouverte) {
        margin-bottom: 50px !important;
    }
}


/* Mes séries : panneau de filtres coloré, isolé des autres formulaires. */
.st-key-mathicap_series_filtres {
    width: min(100%, 900px) !important;
    box-sizing: border-box !important;
    padding: 16px 18px 14px !important;
    margin: 12px 0 14px !important;
    background: linear-gradient(115deg, #edf5ff 0%, #f5f0ff 55%, #edf9f6 100%) !important;
    border: 1px solid #d2e2f6 !important;
    border-radius: 16px !important;
    box-shadow: 0 3px 12px rgba(29, 78, 137, 0.055) !important;
}
.st-key-mathicap_series_filtres .mc-series-filtres-titre {
    color: #173e79 !important;
    font-size: 1rem !important;
    font-weight: 750 !important;
    margin: 0 0 10px !important;
    line-height: 1.3 !important;
}
.st-key-mathicap_series_filtres [data-testid="stSelectbox"] label p {
    color: #264363 !important;
    font-size: .92rem !important;
    font-weight: 700 !important;
}
.st-key-mathicap_series_filtres [data-baseweb="select"] > div {
    background: #fff !important;
    min-height: 43px !important;
    border: 1px solid #cbdcf4 !important;
    border-radius: 10px !important;
    box-shadow: 0 1px 3px rgba(35, 67, 110, .04) !important;
}
.st-key-mathicap_series_filtre_chapitre_couleur [data-baseweb="select"] > div {
    border-left: 4px solid #2b74d9 !important;
}
.st-key-mathicap_series_filtre_niveau_couleur [data-baseweb="select"] > div {
    border-left: 4px solid #8256c9 !important;
}
.st-key-mathicap_series_filtre_etat_couleur [data-baseweb="select"] > div {
    border-left: 4px solid #158567 !important;
}
.st-key-mathicap_series_filtres [data-baseweb="select"] > div:focus-within {
    outline: 2px solid rgba(59, 130, 246, .40) !important;
    outline-offset: 2px !important;
}
@media (max-width: 640px) {
    .st-key-mathicap_series_filtres {
        padding: 14px 12px 12px !important;
        border-radius: 13px !important;
    }
    .st-key-mathicap_series_filtres [data-baseweb="select"] > div {
        min-height: 46px !important;
    }
}
/* Mes séries : trois filtres sur une ligne sur PC, même en demi-écran à 100 %.
   Rester en une seule colonne sur smartphone. Aucun changement pour les autres pages. */
.st-key-mathicap_series_filtres {
    width: min(100%, 900px) !important;
    max-width: 100% !important;
    min-width: 0 !important;
}
.st-key-mathicap_series_filtres .mc-series-filtres-titre {
    margin: 0 0 12px !important;
    color: #173e79 !important;
    font-size: 1rem !important;
    font-weight: 750 !important;
    line-height: 1.3 !important;
}
.st-key-mathicap_series_ligne_filtres,
.st-key-mathicap_series_ligne_filtres [data-testid="stColumn"] {
    min-width: 0 !important;
    max-width: 100% !important;
}
@media (min-width: 600px) {
    .st-key-mathicap_series_ligne_filtres
    [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]) {
        display: grid !important;
        grid-template-columns: minmax(0, 2fr) minmax(0, 1.1fr) minmax(0, 1.3fr) !important;
        align-items: start !important;
        gap: 12px !important;
        width: 100% !important;
        min-width: 0 !important;
    }
    .st-key-mathicap_series_ligne_filtres
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        flex: none !important;
        width: 100% !important;
        min-width: 0 !important;
        max-width: 100% !important;
    }
}
@media (max-width: 599px) {
    .st-key-mathicap_series_ligne_filtres
    [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]) {
        display: grid !important;
        grid-template-columns: minmax(0, 1fr) !important;
        gap: 8px !important;
        width: 100% !important;
    }
    .st-key-mathicap_series_ligne_filtres
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        flex: none !important;
        width: 100% !important;
        min-width: 0 !important;
        max-width: 100% !important;
    }
}
/* Choix du nombre de séries en bas à droite, sans cadre englobant.
   Il reste hors de la barre de navigation Précédent / Suivant. */
.st-key-mathicap_series_taille_bas {
    box-sizing: border-box !important;
    width: min(100%, 900px) !important;
    max-width: 100% !important;
    min-width: 0 !important;
    margin: 8px 0 0 !important;
    padding: 0 !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}
/* Alignement fiable : libellé et sélecteur regroupés à droite,
   sans dépendre de la largeur implicite de st.html (qui étirait le libellé). */
.st-key-mathicap_series_taille_bas [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]) {
    display: grid !important;
    grid-template-columns: max-content 80px !important;
    align-items: center !important;
    column-gap: 7px !important;
    width: 100% !important;
    min-width: 0 !important;
}
.st-key-mathicap_series_taille_bas [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    flex: none !important;
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
}
.st-key-mathicap_series_taille_bas .mc-series-taille-label {
    display: block !important;
    text-align: right !important;
    color: #264363 !important;
    font-size: .82rem !important;
    font-weight: 650 !important;
    white-space: nowrap !important;
}
.st-key-mathicap_series_taille_bas [data-testid="stSelectbox"] {
    width: 80px !important;
    min-width: 80px !important;
    max-width: 80px !important;
}
.st-key-mathicap_series_taille_bas [data-baseweb="select"] > div {
    min-height: 40px !important;
    border-radius: 8px !important;
    border: 1px solid #dce7f7 !important;
    background: #f5f9ff !important;
    padding-left: 4px !important;
    padding-right: 2px !important;
}
/* Mes séries : pagination sans débordement, même à 320px CSS.
   Trois zones flexibles : bouton gauche, numéro centré, bouton droit.
   Ne jamais imposer max-content aux boutons, sinon « Suivant » dépasse. */
.st-key-mathicap_series_pagination_bas {
    box-sizing: border-box !important;
    width: min(100%, 900px) !important;
    max-width: 100% !important;
    min-width: 0 !important;
    padding: 4px 10px !important;
    margin: 6px 0 8px 0 !important;
    border-radius: 12px !important;
    border: 1px solid #dce7f7 !important;
    background: #f5f9ff !important;
}
.st-key-mathicap_series_pagination_bas [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]) {
    display: grid !important;
    grid-template-columns: minmax(0, 1fr) max-content minmax(0, 1fr) !important;
    align-items: center !important;
    min-height: 44px !important;
    gap: 6px !important;
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
}
.st-key-mathicap_series_pagination_bas [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    box-sizing: border-box !important;
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
    flex: none !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
    min-height: 44px !important;
}
.st-key-mathicap_series_pagination_bas [data-testid="stColumn"]:first-child {
    justify-self: start !important;
}
.st-key-mathicap_series_pagination_bas [data-testid="stColumn"]:nth-child(2) {
    justify-self: center !important;
    text-align: center !important;
}
.st-key-mathicap_series_pagination_bas [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3) {
    justify-self: stretch !important;
    text-align: right !important;
}
/* Le widget Suivant et son wrapper doivent aller jusqu'à la droite de la 3e colonne.
   Les règles générales des boutons Streamlit ne garantissent pas cet ancrage. */
.st-key-mathicap_series_pagination_bas [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3) [data-testid="stButton"] {
    display: flex !important;
    justify-content: flex-end !important;
    width: 100% !important;
    max-width: 100% !important;
}
.st-key-mathicap_series_pagination_bas .st-key-mathicap_series_page_suivante {
    width: fit-content !important;
    max-width: 100% !important;
    margin-left: auto !important;
}
.st-key-mathicap_series_pagination_bas [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3) button {
    width: auto !important;
    max-width: 100% !important;
    margin-left: auto !important;
}
/* Etiquette au centre sans les marges verticales automatiques de st.caption. */
.st-key-mathicap_series_pagination_bas .mc-series-numero-page {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    min-height: 44px !important;
    margin: 0 !important;
    padding: 0 !important;
    white-space: nowrap !important;
    text-align: center !important;
    font-size: .86rem !important;
    line-height: 1 !important;
    color: #7b8391 !important;
}
/* Contrairement à l'ancienne règle max-content, la largeur des boutons reste
   à l'intérieur de leur colonne, sans texte tronqué ni décalage latéral. */
.st-key-mathicap_series_pagination_bas [data-testid="stButton"] {
    box-sizing: border-box !important;
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
}
.st-key-mathicap_series_pagination_bas button {
    box-sizing: border-box !important;
    display: flex !important;
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
    min-height: 44px !important;
    height: 44px !important;
    padding: 0 2px !important;
    text-align: left !important;
    justify-content: flex-start !important;
    align-items: center !important;
}
.st-key-mathicap_series_pagination_bas [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3) button {
    text-align: right !important;
    justify-content: flex-end !important;
}
.st-key-mathicap_series_pagination_bas button p {
    font-size: .86rem !important;
    white-space: nowrap !important;
    overflow: visible !important;
    text-overflow: clip !important;
}
.st-key-mathicap_series_pagination_bas button [data-testid="stMarkdownContainer"] {
    min-width: 0 !important;
    overflow: visible !important;
    text-overflow: clip !important;
}
@media (max-width: 599px) {
    .st-key-mathicap_series_pagination_bas {
        padding: 3px 8px !important;
    }
    .st-key-mathicap_series_pagination_bas [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]) {
        grid-template-columns: minmax(0, 1fr) max-content minmax(0, 1fr) !important;
        gap: 3px !important;
    }
    .st-key-mathicap_series_pagination_bas [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3) {
        min-width: 0 !important;
    }
    .st-key-mathicap_series_pagination_bas button p,
    .st-key-mathicap_series_pagination_bas .mc-series-numero-page {
        font-size: clamp(.78rem, 3.3vw, .88rem) !important;
    }
}
/* Titre accessible, réduit sur mobile et complet sur PC. */
.mc-series-page-heading {
    margin: 1.25rem 0 .85rem !important;
    color: inherit !important;
    font-weight: 750 !important;
    font-size: 2rem !important;
    line-height: 1.22 !important;
}
@media (max-width: 599px) {
    .mc-series-page-heading {
        margin: .75rem 0 .65rem !important;
        font-size: clamp(1.8rem, 8vw, 2rem) !important;
        line-height: 1.18 !important;
    }
    .mc-series-page-heading-extra {
        display: none !important;
    }
}

/* Mes séries / smartphone : intitulé du filtre à gauche et liste à droite.
   La grille grandit librement en hauteur si un intitulé ou une valeur
   sélectionnée est long. Aucune largeur fixe, aucune coupure artificielle. */
@media (max-width: 599px) {
    .st-key-mathicap_series_filtres [data-testid="stSelectbox"] {
        display: grid !important;
        grid-template-columns: minmax(0, 36%) minmax(0, 1fr) !important;
        column-gap: 10px !important;
        align-items: stretch !important;
        width: 100% !important;
        min-width: 0 !important;
        max-width: 100% !important;
        height: auto !important;
    }
    .st-key-mathicap_series_filtres [data-testid="stSelectbox"] > label {
        box-sizing: border-box !important;
        display: flex !important;
        align-items: center !important;
        width: 100% !important;
        min-width: 0 !important;
        max-width: 100% !important;
        height: auto !important;
        margin: 0 !important;
        white-space: normal !important;
    }
    .st-key-mathicap_series_filtres [data-testid="stSelectbox"] > label p {
        white-space: normal !important;
        overflow-wrap: anywhere !important;
        word-break: normal !important;
        line-height: 1.3 !important;
        margin: 0 !important;
    }
    .st-key-mathicap_series_filtres [data-testid="stSelectbox"] > [data-baseweb="select"] {
        box-sizing: border-box !important;
        min-width: 0 !important;
        width: 100% !important;
        height: 100% !important;
        align-self: stretch !important;
    }
    .st-key-mathicap_series_filtres [data-testid="stSelectbox"] > [data-baseweb="select"] > div {
        box-sizing: border-box !important;
        min-width: 0 !important;
        width: 100% !important;
        min-height: 46px !important;
        height: 100% !important;
        padding-block: 7px !important;
        align-items: center !important;
    }
    /* Une valeur longue (ex. titre de chapitre) peut occuper plusieurs lignes.
       La flèche du sélecteur reste à droite. */
    .st-key-mathicap_series_filtres [data-testid="stSelectbox"] > [data-baseweb="select"]
    > div > div:first-child {
        min-width: 0 !important;
        height: auto !important;
        overflow: visible !important;
    }
    .st-key-mathicap_series_filtres [data-testid="stSelectbox"] > [data-baseweb="select"]
    > div > div:first-child > div {
        max-width: 100% !important;
        min-width: 0 !important;
        white-space: normal !important;
        overflow-wrap: anywhere !important;
        line-height: 1.25 !important;
    }
    /* Le libellé sélectionné ne doit pas être réduit à une ligne avec des points de suspension. */
    .st-key-mathicap_series_filtre_chapitre_couleur [data-baseweb="select"]
    [role="combobox"] > div:first-child,
    .st-key-mathicap_series_filtre_chapitre_couleur [data-baseweb="select"]
    [role="combobox"] > div:first-child * {
        white-space: normal !important;
        text-overflow: clip !important;
        overflow-wrap: anywhere !important;
        max-height: none !important;
        height: auto !important;
    }
}

/* Mes séries — adaptation réelle des fiches sur petit écran.
   Cible uniquement les fiches de la page Mes séries : pas l'en-tête,
   pas les exercices, pas les autres pages. */
@media (max-width: 640px) {
    [class*="st-key-mathicap_series_carte_"] {
        box-sizing: border-box !important;
        width: 100% !important;
        min-width: 0 !important;
        max-width: 100% !important;
    }
    /* Case de sélection étroite + détail flexible, au lieu des colonnes
       Streamlit pouvant conserver une largeur minimale trop grande. */
    [class*="st-key-mathicap_series_carte_"]
    [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [data-testid="stCheckbox"]) {
        display: grid !important;
        grid-template-columns: 28px minmax(0, 1fr) !important;
        gap: 8px !important;
        align-items: start !important;
        width: 100% !important;
        min-width: 0 !important;
        max-width: 100% !important;
    }
    [class*="st-key-mathicap_series_carte_"]
    [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [data-testid="stCheckbox"])
    > [data-testid="stColumn"] {
        width: 100% !important;
        min-width: 0 !important;
        max-width: 100% !important;
        flex: none !important;
    }
    [class*="st-key-mathicap_series_carte_"] [data-testid="stColumn"],
    [class*="st-key-mathicap_series_carte_"] [data-testid="stVerticalBlock"],
    [class*="st-key-mathicap_series_carte_"] [data-testid="stElementContainer"],
    [class*="st-key-mathicap_series_carte_"] [data-testid="stProgress"] {
        min-width: 0 !important;
        max-width: 100% !important;
    }
    /* Libellés longs : retour à la ligne sans agrandir la page. */
    [class*="st-key-mathicap_series_carte_"] [data-testid="stMarkdownContainer"],
    [class*="st-key-mathicap_series_carte_"] [data-testid="stMarkdownContainer"] p,
    [class*="st-key-mathicap_series_carte_"] [data-testid="stCaptionContainer"] p {
        white-space: normal !important;
        overflow-wrap: anywhere !important;
    }
    [class*="st-key-mathicap_series_carte_"] [data-testid="stProgress"] > div {
        box-sizing: border-box !important;
        width: 100% !important;
        max-width: 100% !important;
        min-width: 0 !important;
    }
    [class*="st-key-mathicap_series_actions_"] {
        width: 100% !important;
        min-width: 0 !important;
        max-width: 100% !important;
    }
    [class*="st-key-mathicap_series_actions_"] [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        max-width: 100% !important;
        min-width: 0 !important;
    }
    .st-key-mathicap_series_filtres,
    .st-key-mathicap_series_pagination_bas {
        box-sizing: border-box !important;
        min-width: 0 !important;
        max-width: 100% !important;
    }
}


/* LOT RESPONSIVE MES SÉRIES — correctifs complémentaires, exclusivement mobile.
   Le titre, l'avatar et la pagination ont été ajustés dans les blocs antérieurs.
   Ces règles ferment les trois écarts restants : navigation, espacement, filtres. */
@media (max-width: 599px) {
    /* 4. Réduire l'espace entre l'en-tête et les liens de cette page seulement.
       Le décalage reste limité pour ne pas chevaucher les commandes du compte. */
    .st-key-mathicap_series_navigation {
        margin-top: -34px !important;
        margin-bottom: -20px !important;
        max-width: 100% !important;
        min-width: 0 !important;
    }
    /* 5. Titre proche des liens, sans modifier les autres pages. */
    .mc-series-page-heading {
        margin-top: .35rem !important;
        margin-bottom: .55rem !important;
    }
    /* 6. Resserrement des trois lignes de filtres, sans sacrifier la cible tactile. */
    .st-key-mathicap_series_filtres {
        padding: 12px 12px 10px !important;
    }
    .st-key-mathicap_series_filtres .mc-series-filtres-titre {
        margin-bottom: 8px !important;
    }
    .st-key-mathicap_series_ligne_filtres
    [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]) {
        row-gap: 4px !important;
    }
    .st-key-mathicap_series_filtres [data-baseweb="select"] > div {
        min-height: 44px !important;
    }
}
/* 7. Un ensemble compact, ancré à droite, et non un libellé étiré sur la ligne. */
.st-key-mathicap_series_taille_bas
[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]) {
    grid-template-columns: max-content 80px !important;
    justify-content: end !important;
    column-gap: 6px !important;
}


/* Les trois icônes sont alignées par la grille et le même axe vertical.
   Aucun translateX/translateY lié au zoom n'est nécessaire. */

/* Chapitre et Sous-chapitre : deux colonnes seulement lorsqu'il y a un choix
   de sous-chapitre. Portée limitée à cette ligne de la page Exercices. */
.st-key-mathicap_ligne_chapitres [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    min-width: 0 !important;
}
.st-key-mathicap_ligne_chapitres [data-testid="stSelectbox"] {
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
}
@media (max-width: 767px) {
    .st-key-mathicap_ligne_chapitres [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]) {
        display: flex !important;
        flex-direction: column !important;
        flex-wrap: nowrap !important;
        align-items: stretch !important;
        gap: 8px !important;
    }
    .st-key-mathicap_ligne_chapitres [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        flex: 0 0 auto !important;
        width: 100% !important;
        min-width: 0 !important;
        max-width: 100% !important;
    }
}

/* Ajustements ergonomiques limités aux Exercices : PC et smartphone. */
.st-key-mathicap_reglages_exercices [data-testid="stVerticalBlock"] {
    gap: .82rem !important;
}
:is(.st-key-mathicap_exercices_retour_accueil,
    .st-key-mathicap_exercices_mes_series) button {
    color: #1553a0 !important;
    font-weight: 700 !important;
    font-size: .94rem !important;
    text-underline-offset: 3px;
}
:is(.st-key-mathicap_exercices_retour_accueil,
    .st-key-mathicap_exercices_mes_series) button:hover {
    color: #0a3772 !important;
    background: #eef5ff !important;
}
.mc-exos-serie-meta {
    max-width: 820px;
    margin: 14px 0 8px;
    border: 1px solid #dbe7f6;
    border-radius: 12px;
    background: #f6f9ff;
    padding: 10px 14px;
    box-sizing: border-box;
}
.mc-exos-serie-meta strong {
    display: block;
    color: #174776;
    font-size: .9rem;
    margin-bottom: 6px;
}
.mc-exos-serie-meta-items {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px 9px;
}
.mc-exos-serie-meta-items span {
    display: inline-block;
    background: #fff;
    color: #355473;
    border: 1px solid #dde8f6;
    border-radius: 999px;
    padding: 4px 9px;
    font-size: .84rem;
    line-height: 1.35;
    overflow-wrap: anywhere;
}
@media (max-width: 640px) {
    .st-key-mathicap_reglages_exercices [data-testid="stVerticalBlock"] {
        gap: .72rem !important;
    }
    .mc-exos-serie-meta { margin: 10px 0 6px; padding: 10px 11px; }
}

/* Série affichée — le sélecteur remplace la pastille Série, sans second bandeau. */
.st-key-mc_exos_serie_entete_interactif {
    max-width: 820px;
    margin: 14px 0 8px;
    padding: 10px 14px;
    background: #f6f9ff;
    border: 1px solid #dbe7f6;
    border-radius: 12px;
    box-sizing: border-box;
}
.st-key-mc_exos_serie_entete_interactif .mc-exos-serie-entete-titre {
    display: block;
    color: #174776;
    font-size: .9rem;
    font-weight: 700;
    margin-bottom: 6px;
}
.st-key-mc_exos_serie_entete_interactif .st-key-mc_exos_serie_entete_ligne {
    align-items: center !important;
    flex-wrap: wrap !important;
    gap: 6px 9px !important;
}
.st-key-mc_exos_serie_entete_interactif [data-testid="stSelectbox"] {
    min-width: 133px !important;
    max-width: 133px !important;
}
.st-key-mc_exos_serie_entete_interactif [data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background: #fff;
    border: 1px solid #dde8f6;
    border-radius: 999px;
    min-height: 29px;
    height: 29px;
    box-shadow: none;
}
.st-key-mc_exos_serie_entete_interactif [data-testid="stSelectbox"] [data-baseweb="select"] * {
    color: #355473;
    font-size: .84rem;
}
@media (max-width: 640px) {
    .st-key-mc_exos_serie_entete_interactif {
        margin: 10px 0 6px;
        padding: 10px 11px;
    }
}

/* MathiCap — une hiérarchie de trois espacements, plutôt qu'un gap
   identique sur tous les éléments imbriqués de Streamlit.
   Tous ces sélecteurs restent confinés à une famille d'exercices. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] {
    --mc-gap-detail: 7px;
    --mc-gap-section: 12px;
    --mc-gap-variante: 16px;
    max-width: 920px;
    min-width: 0;
    border-color: #d8e5f4 !important;
    border-radius: 14px !important;
    padding: 15px 16px !important;
}
/* Énoncé, réponse, vérification, bilan et correction : même rythme entre
   les sections de premier niveau, sans comprimer le contenu des colonnes. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stVerticalBlock"] {
    gap: var(--mc-gap-section) !important;
    row-gap: var(--mc-gap-section) !important;
}
/* Regroupement sémantique des deux lignes d'introduction des variantes. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_sim_entete_"] [data-testid="stVerticalBlock"] {
    gap: var(--mc-gap-detail) !important;
    row-gap: var(--mc-gap-detail) !important;
}
/* Les colonnes forment UNE seule rangée. Le libellé et le champ doivent
   rester alignés et ne pas hériter de la séparation entre sections. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stColumn"] [data-testid="stVerticalBlock"] {
    gap: var(--mc-gap-detail) !important;
    row-gap: var(--mc-gap-detail) !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stHorizontalBlock"] {
    gap: var(--mc-gap-section) !important;
    row-gap: var(--mc-gap-section) !important;
    align-items: flex-start !important;
}
/* Évite que des marges par défaut ajoutent des écarts imprévisibles. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stElementContainer"],
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stMarkdownContainer"] p {
    margin-block: 0 !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stMarkdownContainer"] p {
    line-height: 1.48 !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stMarkdownContainer"] p + p {
    margin-top: var(--mc-gap-detail) !important;
}
/* Conserver la largeur et les deux colonnes des réponses déjà validées.
   Supprimer les anciennes marges de 12px qui s'ajoutaient sous les rangées. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stHorizontalBlock"]:has([class*="st-key-banque_"]),
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stHorizontalBlock"]:has([class*="st-key-reponse_"]),
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stHorizontalBlock"]:has([class*="st-key-mc_sim_"]) {
    width: 100% !important;
    max-width: min(100%, 640px) !important;
    margin-block: 0 !important;
    overflow: visible !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [class*="st-key-mathicap_champ_reponse_"],
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [class*="st-key-mathicap_reponse_texte_"] {
    margin-block: 0 !important;
}
/* Une famille = un seul cadre ; chaque variante est une nouvelle section
   légèrement espacée, mais jamais un deuxième cadre ni un séparateur. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mathicap_similaire_carte_"] {
    border: 0 !important;
    box-shadow: none !important;
    padding: 0 !important;
    margin: 0 !important;
    background: transparent !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mathicap_similaire_carte_"] [data-testid="stVerticalBlock"],
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mathicap_similaires_bloc_"] [data-testid="stVerticalBlock"] {
    gap: var(--mc-gap-section) !important;
    row-gap: var(--mc-gap-section) !important;
}
/* Mise au point des variantes : hiérarchie visuelle sans cadres supplémentaires.
   Le titre est une seule ligne de HTML, sans la marge imposée aux paragraphes.
   Une variante = titre, énoncé, saisie, vérification, correction.
   Les anciennes variantes ouvertes n'ont pas de titre dupliqué. */
.st-key-mathicap_zone_exercices_affichage .mc-sim-heading {
    display: block;
    margin: 8px 0 5px !important;
    padding: 0 !important;
    line-height: 1.4 !important;
    color: #213a58 !important;
    font-size: .92rem !important;
    overflow-wrap: anywhere;
}
.st-key-mathicap_zone_exercices_affichage .mc-sim-heading strong {
    font-weight: 720 !important;
}
.st-key-mathicap_zone_exercices_affichage .mc-sim-heading span {
    font-weight: 400 !important;
    color: #536479 !important;
}
/* Petite respiration entre un ancien essai repliable et la variante active.
   Ne toucher ni à la grille des réponses, ni aux autres composants. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mathicap_similaire_carte_"] {
    padding-top: 3px !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_sim_entete_"] {
    padding-bottom: 2px !important;
}
@media (max-width: 640px) {
    .st-key-mathicap_zone_exercices_affichage .mc-sim-heading {
        margin-top: 7px !important;
        margin-bottom: 5px !important;
        font-size: .94rem !important;
    }
}
/* Priorité à l'espacement réduit au sein de l'intitulé/énoncé. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_sim_entete_"] [data-testid="stVerticalBlock"] {
    gap: var(--mc-gap-detail) !important;
    row-gap: var(--mc-gap-detail) !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mathicap_similaires_bloc_"] {
    margin: 0 !important;
    padding: 0 !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stButton"],
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stAlert"],
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stExpander"] {
    margin-block: 0 !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stButton"] button[kind="tertiary"] {
    min-height: 34px !important;
    height: auto !important;
    padding-block: 4px !important;
    margin-block: 0 !important;
    justify-content: flex-start !important;
}
/* Correctifs ciblés : rapprocher les commandes sans comprimer les
   énoncés ou les champs. Concerne les familles d'exercices seulement. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [class*="st-key-mc_correction_bouton_"] {
    margin-top: -7px !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [class*="st-key-mc_sim_"][class*="_historique_commande"] {
    margin-top: -8px !important;
}
/* Les corrections de problèmes peuvent tenir sur de nombreuses lignes.
   Laisser une respiration AVANT l'invitation d'entraînement suivante,
   et seulement lorsque la correction est ouverte. Aucune marge globale. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_correction_texte_origine_"],
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_correction_texte_sim_"] {
    padding-bottom: 14px !important;
}
/* L'historique est maintenant un bouton natif à état explicite ; il reste
   compact et consultable au clavier, sans bordure supplémentaire. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [class*="_historique_commande"] button {
    min-height: 31px !important;
    padding: 3px 2px !important;
    line-height: 1.3 !important;
    justify-content: flex-start !important;
    text-align: left !important;
}
@media (max-width: 640px) {
    .st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] {
        --mc-gap-detail: 6px;
        --mc-gap-section: 11px;
        --mc-gap-variante: 14px;
        padding: 12px 12px !important;
    }
}

/* Bilan des problèmes : sans trait ni grand vide entre la vérification
   et le résultat ; même rythme pour l'exercice initial et les variantes. */
.st-key-mathicap_zone_exercices_affichage
[class*="st-key-mc_exercice_famille_"]
[class*="st-key-mc_sim_verification_"] {
    margin-bottom: -5px !important;
}
.st-key-mathicap_zone_exercices_affichage
[class*="st-key-mc_exercice_famille_"]
[class*="st-key-mc_sim_verification_"] + [data-testid="stElementContainer"] {
    margin-top: 0 !important;
}
/* Pas de ligne horizontale dans les bilans de vérification de problèmes. */
.st-key-mathicap_zone_exercices_affichage
[class*="st-key-mc_exercice_famille_"] [data-testid="stDivider"] {
    display: none !important;
}

/* Vérification des exercices : espacement par bloc. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_original_controle_"],
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_sim_controle_"] {
    margin-top: -3px !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_original_controle_"] [data-testid="stVerticalBlock"],
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_sim_controle_"] [data-testid="stVerticalBlock"] {
    gap: 5px !important;
    row-gap: 5px !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_sim_details_"] [data-testid="stVerticalBlock"] {
    gap: 3px !important;
    row-gap: 3px !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_original_controle_"] [data-testid="stMarkdownContainer"] p,
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_sim_controle_"] [data-testid="stMarkdownContainer"] p {
    margin: 0 !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] hr,
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_exercice_famille_"] [data-testid="stDivider"] {
    display: none !important;
}

/* Retours pédagogiques des exercices initiaux et des variantes :
   légers, lisibles, non gras, un espacement modéré entre les huit lignes. */
.st-key-mathicap_zone_exercices_affichage .mc-retour-question {
    display: block;
    font-size: .92rem;
    font-weight: 400 !important;
    line-height: 1.45;
    margin: 0 0 5px !important;
    padding: 0 !important;
    overflow-wrap: anywhere;
    color: inherit;
}
.st-key-mathicap_zone_exercices_affichage .mc-retour-question span {
    font-weight: 400 !important;
}
.st-key-mathicap_zone_exercices_affichage .mc-retour-juste { color: #16803b; }
.st-key-mathicap_zone_exercices_affichage .mc-retour-faux { color: #c33c3c; }
.st-key-mathicap_zone_exercices_affichage .mc-retour-manquant,
.st-key-mathicap_zone_exercices_affichage .mc-retour-partiel { color: #a86708; }
.st-key-mathicap_zone_exercices_affichage .mc-retour-symbole {
    display: inline-block;
    min-width: 1em;
}
@media (max-width: 640px) {
    .st-key-mathicap_zone_exercices_affichage .mc-retour-question {
        font-size: .9rem;
        line-height: 1.48;
        margin-bottom: 6px !important;
    }
}

/* Finitions PC/mobile : largeur unique des réglages, bandeau et exercices. */
@media (min-width: 768px) {
    .mc-exos-hero,
    .st-key-mathicap_reglages_exercices,
    .st-key-mathicap_zone_exercices_affichage {
        width: 100% !important;
        max-width: 820px !important;
        margin-left: auto !important;
        margin-right: auto !important;
        box-sizing: border-box !important;
    }
}
@media (max-width: 767px) {
    .mc-exos-hero,
    .st-key-mathicap_reglages_exercices,
    .st-key-mathicap_zone_exercices_affichage {
        max-width: 100% !important;
        width: 100% !important;
    }
}
/* Les sous-réponses sont regroupées par numéro de question, sans modifier les widgets. */
.st-key-mathicap_zone_exercices_affichage .mc-sous-question-titre {
    color: #244a76;
    font-size: .96rem;
    font-weight: 700;
    line-height: 1.35;
    margin: 12px 0 3px !important;
    padding: 0;
}
@media (max-width: 640px) {
    .st-key-mathicap_zone_exercices_affichage .mc-sous-question-titre {
        margin-top: 11px !important;
        font-size: .94rem;
    }
}

/* Réponses courtes : même grille pour l'exercice principal et ses variantes.
   Chaque colonne occupe la hauteur de la rangée, avec contenu centré
   verticalement, y compris lorsque l'intitulé revient sur deux lignes. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_reponse_ligne_"] {
    width: 100% !important;
    max-width: min(100%, 620px) !important;
    padding: 0 !important;
    margin: 0 !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_reponse_ligne_"] [data-testid="stHorizontalBlock"] {
    display: grid !important;
    grid-template-columns: minmax(0, 1.55fr) minmax(0, 1fr) !important;
    column-gap: 12px !important;
    row-gap: 0 !important;
    align-items: stretch !important;
    width: 100% !important;
    max-width: 100% !important;
    margin: 0 !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_reponse_ligne_"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
    align-self: stretch !important;
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
    flex: none !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_reponse_ligne_"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] > [data-testid="stVerticalBlock"] {
    width: 100% !important;
    gap: 0 !important;
    row-gap: 0 !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_reponse_ligne_"] [data-testid="stTextInput"],
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_reponse_ligne_"] [data-testid="stSelectbox"] {
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_reponse_ligne_"] [data-testid="stMarkdownContainer"] p {
    overflow-wrap: anywhere !important;
    line-height: 1.4 !important;
    margin: 0 !important;
}
@media (max-width: 767px) {
    .st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_reponse_ligne_"] [data-testid="stHorizontalBlock"] {
        grid-template-columns: minmax(0, 1fr) minmax(106px, 43%) !important;
        column-gap: 8px !important;
    }
}
/* La commande de suppression concerne seulement la dernière variante.
   Sur mobile, garder une étiquette courte sans débordement horizontal. */
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_sim_titre_actions_"] [data-testid="stHorizontalBlock"] {
    display: grid !important;
    grid-template-columns: minmax(0, 1fr) max-content !important;
    align-items: center !important;
    gap: 6px !important;
    width: 100% !important;
    max-width: 100% !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_sim_titre_actions_"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    min-width: 0 !important;
    width: 100% !important;
    max-width: 100% !important;
}
.st-key-mathicap_zone_exercices_affichage [class*="st-key-mc_sim_titre_actions_"] button {
    font-size: .8rem !important;
    padding: 3px 5px !important;
    white-space: nowrap !important;
}

/* Hauteurs validées : PC 34/32px, smartphone 40/38px.
   Le texte et le conteneur interne ont deux valeurs distinctes. L'élément
   stTextInputRootElement est confirmé par l'inspecteur Streamlit 1.66. */
.st-key-mathicap_zone_exercices_affichage
[class*="st-key-mc_exercice_famille_"] [data-testid="stTextInputRootElement"],
.st-key-mathicap_zone_exercices_affichage
[class*="st-key-mc_exercice_famille_"] [data-testid="stSelectbox"] [data-baseweb="select"] > div {
    min-height: 34px !important;
    height: 34px !important;
    box-sizing: border-box !important;
}
.st-key-mathicap_zone_exercices_affichage
[class*="st-key-mc_exercice_famille_"] [data-testid="stTextInput"] input {
    min-height: 0 !important;
    height: 32px !important;
    padding-top: 3px !important;
    padding-bottom: 3px !important;
    box-sizing: border-box !important;
}
/* Espacement contrôlé uniquement entre les rangées courtes, sans réduire
   les paragraphes, les libellés de sections ou les réponses rédigées. */
.st-key-mathicap_zone_exercices_affichage
[class*="st-key-mc_exercice_famille_"] [class*="st-key-mc_reponse_ligne_"] {
    margin-top: -5px !important;
    margin-bottom: -5px !important;
}
@media (max-width: 767px) {
    .st-key-mathicap_zone_exercices_affichage
    [class*="st-key-mc_exercice_famille_"] [data-testid="stTextInputRootElement"],
    .st-key-mathicap_zone_exercices_affichage
    [class*="st-key-mc_exercice_famille_"] [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        min-height: 40px !important;
        height: 40px !important;
    }
    .st-key-mathicap_zone_exercices_affichage
    [class*="st-key-mc_exercice_famille_"] [data-testid="stTextInput"] input {
        height: 38px !important;
    }
    .st-key-mathicap_zone_exercices_affichage
    [class*="st-key-mc_exercice_famille_"] [class*="st-key-mc_reponse_ligne_"] {
        margin-top: -4px !important;
        margin-bottom: -4px !important;
    }
}
</style>
""", unsafe_allow_html=True)

# Interactions légères et isolées à la seule barre de recherche.
# Pas d'iframe/popover, pas de nouveau composant ni de modification Supabase.
# st.html autorise ce script statique sous Streamlit 1.66.0.
st.html(
    """<script>
    (() => {
      const rootSelector = '.st-key-mathicap_barre_recherche';
      const buttonSelector = '[data-testid="stFormSubmitButton"] button';
      const listenerKey = '__mathicap_recherche_inline_20261104';
      const getRoot = () => document.querySelector(rootSelector);
      // Après une recherche ou un changement de page, l'en-tête est replié.
      getRoot()?.classList.remove('mc-recherche-ouverte');
      if (window[listenerKey]) return;
      window[listenerKey] = true;

      document.addEventListener('click', (event) => {
        const root = getRoot();
        if (!root || !(event.target instanceof Element)) return;
        const button = event.target.closest(buttonSelector);
        if (button && root.contains(button)) {
          if (!root.classList.contains('mc-recherche-ouverte')) {
            // Ce premier clic sert à ouvrir le champ, pas à envoyer le formulaire.
            event.preventDefault();
            event.stopPropagation();
            event.stopImmediatePropagation();
            root.classList.add('mc-recherche-ouverte');
            requestAnimationFrame(() => root.querySelector('input')?.focus());
          }
          return;
        }
        if (!root.contains(event.target)) {
          root.classList.remove('mc-recherche-ouverte');
        }
      }, true);

      document.addEventListener('keydown', (event) => {
        if (event.key !== 'Escape') return;
        const root = getRoot();
        if (!root?.classList.contains('mc-recherche-ouverte')) return;
        root.classList.remove('mc-recherche-ouverte');
        if (root.contains(document.activeElement)) document.activeElement.blur();
      }, true);
    })();
    </script>""",
    unsafe_allow_javascript=True,
)

def _image_en_data_uri(nom_fichier: str) -> str:
    """Charge une image PNG du dépôt, si elle existe."""
    import base64

    chemin = Path(__file__).with_name(nom_fichier)
    if not chemin.is_file():
        return ""
    return "data:image/png;base64," + base64.b64encode(
        chemin.read_bytes()
    ).decode("ascii")
# Choix de la galerie enregistré dans Supabase Auth ; photos dans un bucket privé.
# Aucune photo volumineuse n'est insérée dans les métadonnées d'authentification.
BUCKET_AVATARS_MATHICAP = "mathicap-avatars"
AVATARS_MATHICAP = {
    "renard": ("🦊", "Renard", "#ffe5c2"),
    "panda": ("🐼", "Panda", "#e4edf5"),
    "chat": ("🐱", "Chat", "#ffe2e0"),
    "lapin": ("🐰", "Lapin", "#f0e3ff"),
    "grenouille": ("🐸", "Grenouille", "#dcf7d7"),
    "lion": ("🦁", "Lion", "#ffe9a8"),
    "pingouin": ("🐧", "Pingouin", "#dceeff"),
    "licorne": ("🦄", "Licorne", "#fce0f4"),
}


def _mathicap_chemin_avatar_valide(identifiant, chemin):
    """Empêcher la lecture des photos appartenant à un autre compte."""
    return bool(
        isinstance(identifiant, str)
        and isinstance(chemin, str)
        and re.fullmatch(r"[0-9a-fA-F-]{36}/[0-9a-f]{32}\.jpg", chemin)
        and chemin.startswith(identifiant + "/")
    )


def _mathicap_preparer_photo(fichier):
    """Photo carrée, miniature JPEG sans métadonnées EXIF (20 Ko maximum)."""
    brut = fichier.getvalue()
    if not brut or len(brut) > 3 * 1024 * 1024:
        raise ValueError("Choisis une image de 3 Mo maximum.")

    try:
        with Image.open(BytesIO(brut)) as image:
            if image.format not in {"JPEG", "PNG", "WEBP"}:
                raise ValueError("Format non reconnu : utilise JPG, PNG ou WEBP.")
            largeur, hauteur = image.size
            if largeur * hauteur > 20_000_000:
                raise ValueError("Image trop grande : utilise une photo plus petite.")
            image.load()
            image = ImageOps.exif_transpose(image)
            image = Image.alpha_composite(
                Image.new("RGBA", image.size, (255, 255, 255, 255)),
                image.convert("RGBA"),
            ).convert("RGB")
            for cote, qualite in ((160, 78), (144, 70), (128, 62), (112, 55)):
                carre = ImageOps.fit(
                    image, (cote, cote), method=Image.Resampling.LANCZOS,
                    centering=(0.5, 0.5)
                )
                sortie = BytesIO()
                carre.save(sortie, format="JPEG", quality=qualite, optimize=True)
                miniature = sortie.getvalue()
                if len(miniature) <= 20_000:
                    return miniature
    except (OSError, UnidentifiedImageError) as exc:
        raise ValueError("L'image ne peut pas être lue.") from exc

    raise ValueError("Image trop complexe : essaie une autre photo.")


def _mathicap_verifier_stockage_prive():
    """Créer le bucket à la première importation, jamais en mode public."""
    stockage = supabase_privee.storage
    try:
        bucket = stockage.get_bucket(BUCKET_AVATARS_MATHICAP)
    except Exception:
        try:
            stockage.create_bucket(
                BUCKET_AVATARS_MATHICAP,
                options={
                    "public": False,
                    "allowed_mime_types": ["image/jpeg"],
                    "file_size_limit": 200_000,
                },
            )
        except Exception:
            # En cas de création simultanée, vérifier s'il existe à présent.
            pass
        try:
            bucket = stockage.get_bucket(BUCKET_AVATARS_MATHICAP)
        except Exception as exc:
            raise ValueError(
                "Stockage des avatars indisponible dans Supabase."
            ) from exc

    est_public = (
        bucket.get("public", False)
        if isinstance(bucket, dict)
        else getattr(bucket, "public", False)
    )
    if est_public:
        raise ValueError(
            "Le bucket des avatars est public : passe-le en privé dans Supabase."
        )


@st.cache_data(ttl=300, show_spinner=False)
def _mathicap_lire_avatar_prive(identifiant, chemin):
    """Transmettre uniquement la petite photo du compte connecté."""
    if not _mathicap_chemin_avatar_valide(identifiant, chemin):
        return ""
    try:
        miniature = supabase_privee.storage.from_(BUCKET_AVATARS_MATHICAP).download(
            chemin
        )
        if not isinstance(miniature, bytes) or not (
            0 < len(miniature) <= 30_000 and miniature.startswith(b"\xff\xd8")
        ):
            return ""
        return "data:image/jpeg;base64," + base64.b64encode(
            miniature
        ).decode("ascii")
    except Exception:
        return ""


def _mathicap_enregistrer_avatar(identifiant, mode, choix="", chemin=""):
    """Conserver le pseudo et la classe et supprimer l'ancienne photo si besoin."""
    if mode not in ("defaut", "galerie", "photo"):
        raise ValueError("Type d'avatar non valide")
    if mode == "galerie" and choix not in AVATARS_MATHICAP:
        raise ValueError("Avatar non valide")
    if mode == "photo" and not _mathicap_chemin_avatar_valide(
        identifiant, chemin
    ):
        raise ValueError("Photo non valide")

    compte = supabase_privee.auth.admin.get_user_by_id(identifiant)
    if not compte.user:
        raise ValueError("Compte introuvable")
    infos = dict(compte.user.user_metadata or {})
    ancienne_photo = infos.get("mathicap_avatar_fichier", "")
    infos["mathicap_avatar_type"] = mode
    infos["mathicap_avatar_choix"] = choix if mode == "galerie" else ""
    infos["mathicap_avatar_fichier"] = chemin if mode == "photo" else ""
    supabase_privee.auth.admin.update_user_by_id(
        identifiant, {"user_metadata": infos}
    )
    st.session_state["mathicap_avatar_type"] = mode
    st.session_state["mathicap_avatar_choix"] = infos["mathicap_avatar_choix"]
    st.session_state["mathicap_avatar_fichier"] = infos["mathicap_avatar_fichier"]
    st.session_state["mathicap_avatar_sauve"] = True

    # L'échec d'un nettoyage ne doit pas annuler l'enregistrement réussi.
    if (
        ancienne_photo != infos["mathicap_avatar_fichier"]
        and _mathicap_chemin_avatar_valide(identifiant, ancienne_photo)
    ):
        try:
            supabase_privee.storage.from_(BUCKET_AVATARS_MATHICAP).remove(
                [ancienne_photo]
            )
        except Exception:
            pass


def _mathicap_importer_avatar(identifiant, photo_jpeg):
    """Sauver la photo privée, puis la référencer dans le compte élève."""
    _mathicap_verifier_stockage_prive()
    chemin = f"{identifiant}/{uuid4().hex}.jpg"
    stockage = supabase_privee.storage.from_(BUCKET_AVATARS_MATHICAP)
    stockage.upload(
        chemin,
        photo_jpeg,
        file_options={"content-type": "image/jpeg", "upsert": "false"},
    )
    try:
        _mathicap_enregistrer_avatar(identifiant, "photo", chemin=chemin)
    except Exception:
        try:
            stockage.remove([chemin])
        except Exception:
            pass
        raise


# Catalogue commun aux exercices et à la recherche, sans duplication.
# Chapitres dont les exercices existent (fiches de mathicap_chapitres) ; les autres sont annoncés « Bientôt ».
CHAPITRES_DISPONIBLES = _mc_chapitres.chapitres_ouverts(st.context.url)
CHAPITRES_MATHICAP = {
    "1. Opérations": [
        "Addition, soustraction et multiplication de nombres décimaux",
        "Division euclidienne, multiples et diviseurs",
        "Division par un nombre décimal",
        "Priorités opératoires",
        "Distributivité simple"
    ],
    "2. Nombres relatifs": [
        "Les nombres relatifs",
        "Repérage sur une droite graduée",
        "Repérage dans un repère orthogonal du plan",
        "Comparaison de nombres relatifs"
    ],
    "3. Addition, soustraction de nombres relatifs": [
        "Simplification d'écriture",
        "Addition de nombres relatifs",
        "Soustraction de deux nombres relatifs",
        "Enchaînement d'additions et de soustractions"
    ],
    "4. Nombres rationnels": [
        "Comparaison de fractions",
        "Comparaison de proportions",
        "Addition et soustraction de fractions",
        "Résolution de problèmes avec des fractions"
    ],
    "5. Puissances": [
        "Carré et cube d'un nombre",
        "Carrés des entiers de 0 à 12",
        "Enchaînement de calculs avec des puissances simples",
        "Valeur d'une expression contenant une puissance"
    ],
    "6. Calcul littéral": [
        "Produire des expressions littérales",
        "Calcul de la valeur d'une expression littérale",
        "Reconnaître une somme, un produit",
        "Utilisation de la distributivité simple",
        "Test d'une égalité",
        "Résolution d'une équation du 1er degré"
    ],
    "7. Représentation de l'espace": [
        "Perspective cavalière et patrons",
        "Unités de volume et de capacité",
        "Volumes du pavé droit et du prisme droit",
        "Aire du disque",
        "Volume du cylindre de révolution"
    ],
    "8. Transformations, angles": [
        "Demi-tour ou symétrie centrale",
        "Propriétés conservées",
        "Centre de symétrie, axe de symétrie",
        "Symétrie centrale et figures usuelles",
        "Nouveau vocabulaire des angles",
        "Angles alternes-internes et angles correspondants"
    ],
    "9. Triangles": [
        "Somme des angles d'un triangle",
        "Construction de triangles",
        "Médiatrices d'un triangle (rappels)",
        "Médiatrices d'un triangle rectangle",
        "Aire d'un triangle et hauteurs",
        "Médianes d'un triangle"
    ],
    "10. Parallélogrammes": [
        "Connaître le parallélogramme",
        "Reconnaître un parallélogramme",
        "Rectangles",
        "Losanges",
        "Carrés",
        "Aire du parallélogramme",
        "Unités de longueur et d'aire"
    ],
    "11. Statistiques": [
        "Effectif, fréquence",
        "Moyenne d'une série de données",
        "Représentations graphiques"
    ],
    "12. Probabilités": [
        "Expérience aléatoire et événement",
        "Attribuer une probabilité à une issue",
        "Déterminer la probabilité d'un événement"
    ],
    "13. Proportionnalité": [
        "Pourcentages",
        "Proportions",
        "Situations relevant ou non de la proportionnalité",
        "Linéarité et retour à l'unité",
        "Coefficient de proportionnalité",
        "Caractérisation graphique d'une situation de proportionnalité",
        "Produire une formule"
    ],
    "14. Fonctions": [
        "Expression d'une grandeur en fonction d'une autre",
        "Interprétation d'un tableau de valeurs ou d'un graphique",
        "Passage d'une formule à un tableau",
        "Produire une formule"
    ]
}

# Retour à l'accueil depuis toutes les pages, sans effacer la série en cours.
def _mathicap_retour_accueil_logo():
    st.session_state.pop("mathicap_recherche_active", None)
    st.session_state["mathicap_recherche_popover"] = False
    st.session_state["mathicap_page"] = "Accueil"
    st.session_state["afficher_series"] = False
    st.query_params["vue"] = "accueil"


def _mathicap_ouvrir_profil_rapide():
    """La navigation est préparée avant le rendu, sans double exécution."""
    st.session_state["mathicap_recherche_popover"] = False
    st.query_params["vue"] = "profil"


def _mathicap_profil_ouvrir_series():
    """Le bouton « Mes séries » du profil est une navigation, pas une sauvegarde."""
    st.session_state["mathicap_recherche_popover"] = False
    st.session_state["mathicap_page"] = "Mes séries"
    st.session_state["afficher_series"] = True
    st.query_params["vue"] = "series"


def _mathicap_reprendre_series_depuis_exercices():
    """Ouvrir la liste enregistrée sans perdre la série courante."""
    st.session_state["mathicap_recherche_popover"] = False
    st.session_state["mathicap_page"] = "Mes séries"
    st.session_state["afficher_series"] = True
    st.query_params["vue"] = "series"


def _mathicap_ouvrir_icone(vue):
    """Ouvre une rubrique sans effacer la série en cours ni la connexion."""
    st.session_state["mathicap_recherche_popover"] = False
    st.query_params["vue"] = vue


def _mathicap_ouvrir_chapitre_recherche(chapitre):
    """Depuis la recherche, ouvre le chapitre réellement disponible."""
    st.session_state["mathicap_recherche_popover"] = False
    st.session_state.pop("mathicap_recherche_active", None)
    st.session_state["_mathicap_chapitre_a_ouvrir"] = chapitre
    st.session_state["mathicap_page"] = "Exercices"
    st.session_state["afficher_series"] = False
    st.query_params["vue"] = "exercices"


def _mathicap_texte_recherche(texte):
    """Normalise une recherche sans distinguer les accents ou la casse."""
    import unicodedata
    return "".join(
        lettre for lettre in unicodedata.normalize("NFD", str(texte).casefold())
        if unicodedata.category(lettre) != "Mn"
    )


def _mathicap_valider_recherche_entete():
    """Recherche par Entrée ou loupe ; ferme la fenêtre après validation."""
    terme = st.session_state.get("mathicap_mot_cle_entete", "").strip()
    if terme:
        st.session_state["mathicap_recherche_active"] = terme
    # st.popover(on_change="rerun") peut être fermé depuis un callback.
    st.session_state["mathicap_recherche_popover"] = False


def _mathicap_fermer_recherche_entete():
    """Ferme les résultats et remet la recherche à zéro."""
    st.session_state.pop("mathicap_recherche_active", None)
    st.session_state["mathicap_recherche_popover"] = False
    st.session_state["mathicap_mot_cle_entete"] = ""


# Lorsqu'on navigue vers une autre page, le popover se referme également.
# Un clic en dehors est géré automatiquement par Streamlit lui-même.
_mathicap_recherche_page_courante = (
    str(st.query_params.get("vue", "accueil")),
    str(st.session_state.get("mathicap_page", "Accueil")),
)
if st.session_state.get("_mathicap_recherche_page_precedente") != _mathicap_recherche_page_courante:
    st.session_state["mathicap_recherche_popover"] = False
    st.session_state["_mathicap_recherche_page_precedente"] = _mathicap_recherche_page_courante
    st.session_state.pop("mathicap_recherche_active", None)


# En-tête unifié : logo à gauche, recherche centrale, compte à droite.
# La disposition est pilotée par CSS pour le PC et le smartphone.
col_logo, col_recherche, col_profil = st.columns(
    [3, 2, 1],
    vertical_alignment="top",
    gap="small",
    wrap=False,
)

with col_logo:
    import base64

    logo_principal = Path(__file__).with_name("mathicap_logo.png")

    logo_base64 = base64.b64encode(
        logo_principal.read_bytes()
    ).decode("ascii")

    # Dimensions natives : pas d'étirement du logo quel que soit l'écran.
    with Image.open(logo_principal) as image_logo:
        largeur_logo, hauteur_logo = image_logo.size

    # st.html avec uniquement du CSS ne crée pas de décalage vertical.
    # Le PNG est affiché comme image de fond du véritable bouton cliquable.
    st.html(
        f"""<style>
        .st-key-mathicap_logo_clic button::before {{
            aspect-ratio: {largeur_logo} / {hauteur_logo} !important;
            background-image: url('data:image/png;base64,{logo_base64}') !important;
        }}
        </style>"""
    )
    st.button(
        "MathiCap Collège — Retour à l'accueil",
        key="mathicap_logo_clic",
        on_click=_mathicap_retour_accueil_logo,
    )

with col_recherche:
    # Recherche dans le flux de la page : loupe seule au repos.
    # Au premier clic : le champ devient visible, à gauche sur PC
    # et en dessous sur smartphone. Un clic extérieur le replie.
    # Une fois ouvert, Entrée ou la loupe valident la recherche.
    with st.container(key="mathicap_barre_recherche"):
        with st.form(
            "mathicap_recherche_formulaire",
            border=False,
            clear_on_submit=False,
            enter_to_submit=True,
        ):
            col_saisie, col_loupe = st.columns(
                [8, 1], gap=None, vertical_alignment="center", wrap=False
            )
            with col_saisie:
                st.text_input(
                    "Mot-clé à rechercher",
                    placeholder="Chercher un chapitre…",
                    label_visibility="collapsed",
                    key="mathicap_mot_cle_entete",
                )
            with col_loupe:
                st.form_submit_button(
                    "🔍",
                    key="mathicap_recherche_valider",
                    on_click=_mathicap_valider_recherche_entete,
                    help="Ouvrir la recherche / lancer la recherche",
                    use_container_width=True,
                )

with col_profil:
    with st.container(key="mathicap_zone_profil"):
        _avatar_mode = st.session_state.get("mathicap_avatar_type", "defaut")
        _avatar_choix = st.session_state.get("mathicap_avatar_choix", "")
        _fichier_avatar = st.session_state.get("mathicap_avatar_fichier", "")
        _avatar_initiale = _mathicap_initiale_pseudo(
            st.session_state.get("mathicap_avatar_pseudo", "")
        )
        if _avatar_mode == "photo":
            _avatar_uri = _mathicap_lire_avatar_prive(
                st.session_state.get("eleve_id", ""), _fichier_avatar
            ) or _image_en_data_uri("mathicap_avatar.png")
        elif _avatar_mode == "galerie" and _avatar_choix in AVATARS_MATHICAP:
            _avatar_uri = ""  # Galerie : avatar dessiné par CSS.
        elif _avatar_mode == "defaut" and _avatar_initiale:
            _avatar_uri = ""  # Sans avatar choisi : initiale du pseudo.
        else:
            _avatar_uri = _image_en_data_uri("mathicap_avatar.png")

        if _avatar_uri:
            _avatar_html = f'<img src="{_avatar_uri}" alt="">'
        else:
            _avatar_html = (
                '<svg viewBox="0 0 24 24" fill="currentColor" '
                'aria-hidden="true"><circle cx="12" cy="9" r="4"/>'
                '<path d="M4.5 21c0-4 3.4-6.5 7.5-6.5s7.5 2.5 7.5 6.5z"/>'
                '</svg>'
            )

        # SVG conservés : mêmes pictogrammes, mais boutons natifs cliquables.
        import base64
        _icone_svg_debut = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
            'fill="none" stroke="#12315f" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round">'
        )
        _svg_notifications = (
            _icone_svg_debut
            + '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.5 2h-15z"/>'
            + '<path d="M10 20.5a2 2 0 0 0 4 0"/></svg>'
        )
        _notifications_b64 = base64.b64encode(_svg_notifications.encode()).decode()
        # Image de fond directement sur le vrai bouton : meme approche
        # que le bouton-avatar, deja valide sur PC et smartphone.
        st.html(
            f"""<style>
            .st-key-mathicap_zone_profil
            .st-key-mathicap_notifications_clic button {{
                background-image: url("data:image/svg+xml;base64,{_notifications_b64}") !important;
            }}
            </style>""",
        )
        if _avatar_uri:
            st.html(
                f"""
                <style>
                .st-key-mathicap_zone_profil
                .st-key-mathicap_avatar_clic button {{
                    background-image: url("{_avatar_uri}") !important;
                    background-size: cover !important;
                    background-position: center !important;
                    background-repeat: no-repeat !important;
                }}
                </style>
                """,
            )
        elif _avatar_mode == "galerie" and _avatar_choix in AVATARS_MATHICAP:
            _emoji, _, _couleur_fond = AVATARS_MATHICAP[_avatar_choix]
            # Emoji et couleur issus de la liste interne, non de texte libre.
            st.html(
                f"""
                <style>
                .st-key-mathicap_zone_profil
                .st-key-mathicap_avatar_clic button {{
                    background: {_couleur_fond} !important;
                    position: relative !important;
                }}
                .st-key-mathicap_zone_profil
                .st-key-mathicap_avatar_clic button::after {{
                    content: "{_emoji}";
                    position: absolute;
                    inset: 0;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: calc(var(--mc-avatar) * 0.59);
                    line-height: 1;
                    color: initial !important;
                    -webkit-text-fill-color: initial !important;
                    pointer-events: none;
                }}
                </style>
                """,
            )
        elif _avatar_mode == "defaut" and _avatar_initiale:
            st.html(
                f"""
                <style>
                .st-key-mathicap_zone_profil
                .st-key-mathicap_avatar_clic button {{
                    background: #dceafe !important;
                    position: relative !important;
                }}
                .st-key-mathicap_zone_profil
                .st-key-mathicap_avatar_clic button::after {{
                    content: "{_avatar_initiale}";
                    position: absolute;
                    inset: 0;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: calc(var(--mc-avatar) * 0.54);
                    line-height: 1;
                    font-weight: 700;
                    color: #2056a5 !important;
                    -webkit-text-fill-color: #2056a5 !important;
                    pointer-events: none;
                }}
                </style>
                """,
            )
        # Deux véritables boutons voisins, dans le flux du document.
        # Résout la disparition de la cloche sur les écrans étroits.
        with st.container(
            horizontal=True,
            wrap=False,
            horizontal_alignment="right",
            vertical_alignment="center",
            gap=None,
            key="mathicap_icones_actions",
        ):
            st.button(
                "Notifications",
                key="mathicap_notifications_clic",
                help="Accéder aux notifications",
                on_click=_mathicap_ouvrir_icone,
                args=("notifications",),
            )
            st.button(
                "Ouvrir mon profil",
                key="mathicap_avatar_clic",
                disabled=not est_connecte,
                on_click=_mathicap_ouvrir_profil_rapide,
            )
        if est_connecte:
            st.markdown(
                '<div class="mathicap-connecte">● Connecté</div>',
                unsafe_allow_html=True
            )
            if _mc_clic.bouton("Déconnexion", key="mathicap_deconnexion_entete"):
                jeton = st.session_state.pop("jeton_persistant", None)
                if jeton:
                    try:
                        supprimer_session(supabase_privee, jeton)
                    except Exception:
                        pass

                # Le jeton doit aussi être retiré du navigateur ; sinon
                # le compte risquerait d'être restauré à la prochaine visite.
                effacer_jeton_navigateur()

                try:
                    supabase.auth.sign_out()
                except Exception:
                    pass

                for cle in (
                    "supabase_client",
                    "eleve_id",
                    "session_eleve",
                    "exercices_actuels",
                    "code_actuel",
                    "jeton_persistant",
                    "mathicap_avatar_type",
                    "mathicap_avatar_choix",
                    "mathicap_avatar_fichier",
                    "mathicap_avatar_pseudo",
                    "mathicap_avatar_sauve",
                ):
                    st.session_state.pop(cle, None)

                st.session_state["vider_champs_connexion"] = True
                st.rerun()
        else:
            st.markdown(
                '<div class="mathicap-connecte mathicap-deconnecte">'
                '● Déconnecté</div>',
                unsafe_allow_html=True,
            )

def _mathicap_reponse_renseignee(valeur):
    """Une réponse vide ou le choix par défaut ne compte pas."""
    if valeur is None:
        return False
    if isinstance(valeur, str):
        return valeur.strip() not in ("", "Choisir...")
    return isinstance(valeur, (int, float)) and not isinstance(valeur, bool)


def _mathicap_statistiques_progression(series):
    """Bilan fondé uniquement sur les exercices et réponses sauvegardés."""
    statistiques = {
        "exercices_total": 0,
        "exercices_avec_reponse": 0,
        "reponses_renseignees": 0,
        "bonnes_verifiees": 0,
        "questions_verifiees": 0,
        "par_chapitre": {},
        "par_niveau": {},
        "par_chapitre_niveau": {},
        "non_classes": 0,
    }

    for serie in series:
        exercices = serie.get("exercices") or []
        reponses = serie.get("reponses") or {}
        if not isinstance(exercices, list):
            continue
        if not isinstance(reponses, dict):
            reponses = {}

        for numero, exercice in enumerate(exercices, start=1):
            if not isinstance(exercice, dict):
                continue
            statistiques["exercices_total"] += 1
            reponse = reponses.get(str(numero))
            compte_reponses = 0

            if isinstance(reponse, dict) and reponse.get("type") == "banque":
                champs_saisis = reponse.get("champs") or {}
                if isinstance(champs_saisis, dict):
                    champs_attendus = exercice.get("champs_reponse") or []
                    if isinstance(champs_attendus, list) and champs_attendus:
                        identifiants = [
                            champ.get("id") for champ in champs_attendus
                            if isinstance(champ, dict) and champ.get("id")
                        ]
                    else:
                        identifiants = list(champs_saisis)
                    # Une question = une réponse : les deux cases jumelles de
                    # la division euclidienne comptent une seule fois
                    # (demande d'Amor du 20/12/2026).
                    if isinstance(champs_attendus, list) and champs_attendus:
                        valides = [c for c in champs_attendus
                                   if isinstance(c, dict) and c.get("id")]
                        groupes = _mc_groupes_questions(valides) + [
                            [c] for c in valides if c.get("type") == "texte_libre"]
                    else:
                        groupes = [[{"id": i}] for i in identifiants]
                    compte_reponses = sum(
                        1 for groupe in groupes
                        if any(_mathicap_reponse_renseignee(
                            champs_saisis.get(c.get("id"))) for c in groupe)
                    )

                bilan = reponse.get("bilan")
                if isinstance(bilan, dict):
                    bonnes = bilan.get("bonnes")
                    total = bilan.get("total")
                    if (
                        type(bonnes) is int and type(total) is int
                        and 0 <= bonnes <= total and total > 0
                    ):
                        statistiques["bonnes_verifiees"] += bonnes
                        statistiques["questions_verifiees"] += total

            elif isinstance(reponse, dict) and reponse.get("type") == "simple":
                compte_reponses = int(_mathicap_reponse_renseignee(reponse.get("valeur")))
                bilan_simple = reponse.get("bilan")
                if isinstance(bilan_simple, dict):
                    bonnes = bilan_simple.get("bonnes")
                    total = bilan_simple.get("total")
                    if type(bonnes) is int and type(total) is int and 0 <= bonnes <= total and total > 0:
                        statistiques["bonnes_verifiees"] += bonnes
                        statistiques["questions_verifiees"] += total
            elif _mathicap_reponse_renseignee(reponse):
                compte_reponses = 1

            statistiques["reponses_renseignees"] += compte_reponses
            a_repondu = compte_reponses > 0
            if a_repondu:
                statistiques["exercices_avec_reponse"] += 1

            chapitre = exercice.get("mathicap_chapitre")
            niveau = exercice.get("mathicap_niveau")
            chapitre_valide = isinstance(chapitre, str) and bool(chapitre.strip())
            niveau_valide = type(niveau) is int and 1 <= niveau <= 9

            # Nature de l'exercice (maquette validée par Amor le 23/12/2026).
            if _mc_defi.est_defi(exercice):
                genre = "defi"
            elif exercice.get(_mc_defi.MARQUEUR_ENTRAINEMENT):
                genre = "apres_defi"
            elif exercice.get("mathicap_entrainement_cible_v1"):
                genre = "cible"
            else:
                genre = "serie"

            if chapitre_valide:
                compteurs = statistiques["par_chapitre"].setdefault(
                    chapitre, {"total": 0, "avec_reponse": 0}
                )
                compteurs["total"] += 1
                compteurs["avec_reponse"] += int(a_repondu)
                compteurs[genre] = compteurs.get(genre, 0) + 1

            if niveau_valide:
                compteurs = statistiques["par_niveau"].setdefault(
                    niveau, {"total": 0, "avec_reponse": 0}
                )
                compteurs["total"] += 1
                compteurs["avec_reponse"] += int(a_repondu)

            if chapitre_valide and niveau_valide:
                compteurs = statistiques["par_chapitre_niveau"].setdefault(
                    (chapitre, niveau), {"total": 0, "avec_reponse": 0}
                )
                compteurs["total"] += 1
                compteurs["avec_reponse"] += int(a_repondu)
                compteurs[genre] = compteurs.get(genre, 0) + 1
            else:
                statistiques["non_classes"] += 1

    return statistiques


# Les résultats s'affichent sous l'en-tête, sans changer de page.
recherche_active = st.session_state.get("mathicap_recherche_active", "")
if recherche_active:
    terme = _mathicap_texte_recherche(recherche_active)
    trouves = [
        (nom, [n for n in notions if terme in _mathicap_texte_recherche(n)])
        for nom, notions in CHAPITRES_MATHICAP.items()
        if terme in _mathicap_texte_recherche(nom)
        or any(terme in _mathicap_texte_recherche(n) for n in notions)
    ]
    with st.container(border=True):
        st.markdown(f"**Résultats pour : {escape(recherche_active)}**")
        if trouves:
            st.caption(f"{len(trouves)} chapitre(s) trouvé(s).")
            for indice, (nom, notions) in enumerate(trouves):
                col_detail, col_ouvrir = st.columns(
                    [3, 1], vertical_alignment="center"
                )
                with col_detail:
                    st.markdown(f"**{nom}**")
                    if notions:
                        st.caption("Notions correspondantes : " + ", ".join(notions))
                with col_ouvrir:
                    if nom in CHAPITRES_DISPONIBLES:
                        st.button(
                            "Ouvrir", key=f"mathicap_recherche_resultat_{indice}",
                            on_click=_mathicap_ouvrir_chapitre_recherche, args=(nom,),
                        )
                    else:
                        st.markdown("🕒 **Bientôt**")
        else:
            st.info("Aucun chapitre ou notion ne correspond à ce mot-clé.", width=500)
        st.button(
            "Fermer les résultats",
            key="mathicap_fermer_recherche",
            on_click=_mathicap_fermer_recherche_entete,
        )

_mc_nav_entete_ms = round((time.perf_counter() - _mc_nav_debut) * 1000)

# Avant toute page : la dernière case d'une évaluation peut avoir été quittée
# en cliquant dans le menu, sans que son enregistrement ait eu le temps de finir.
if est_connecte:
    _mc_rattraper_evaluation()

if est_connecte and st.query_params.get("vue") == "profil":

    st.html("""<style>
    .mc-profile-shell {max-width:1120px;width:100%;margin:4px 0 18px;min-width:0;color:#153060}
    .mc-profile-title {font-size:clamp(1.7rem,3.2vw,2.1rem);margin:6px 0 15px;color:#122958;font-weight:850}
    .mc-profile-hero {position:relative;isolation:isolate;overflow:hidden;
       background:linear-gradient(112deg,#dcecff 0%,#e5f9ff 58%,#fff0cd 100%);
       border:1px solid #b4d5fc;border-radius:23px;min-height:156px;
       padding:22px 28px;display:flex;gap:20px;align-items:center;
       box-shadow:0 7px 20px rgba(42,87,150,.07)}
    .mc-profile-hero::after {content:'π   +   x²   ÷';position:absolute;right:14px;top:10px;
       color:rgba(30,108,201,.18);font-weight:900;font-size:clamp(18px,2vw,32px);letter-spacing:9px;z-index:-1}
    .mc-profile-portrait {height:99px;width:99px;border-radius:50%;display:flex;flex-shrink:0;
       align-items:center;justify-content:center;background:#f0f7ff;color:#1454a6;
       border:5px solid #fff;box-shadow:0 2px 12px #1b4f9820;font-size:38px;font-weight:850}
    .mc-profile-greeting {font-weight:850;font-size:clamp(1.25rem,2.5vw,1.9rem);
       line-height:1.25;color:#103672;margin:0 0 8px}
    .mc-profile-class {display:inline-block;border-radius:99px;background:#1f63cf;color:white;
       font-size:.83rem;padding:5px 12px;font-weight:750}
    .mc-profile-gentle {margin-top:10px;color:#2d5d92;line-height:1.5;font-size:.91rem}
    .mc-profile-section-title {font-size:clamp(1.1rem,2.1vw,1.4rem);font-weight:800;
       margin:21px 0 10px;color:#183b73}
    .mc-profile-infos {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:11px;max-width:1120px;width:100%}
    .mc-profile-info {border-radius:14px;border:1px solid #e0eaf8;background:#f5f9ff;
       padding:14px 16px;min-width:0}
    .mc-profile-info:nth-child(2){background:#f4f6ff}
    .mc-profile-info:nth-child(3){background:#f0fbf5}
    .mc-profile-info:nth-child(4){background:#fff8eb}
    .mc-profile-label {font-size:.77rem;font-weight:750;color:#436182;margin-bottom:5px}
    .mc-profile-value {font-size:1rem;font-weight:700;color:#17315d;overflow-wrap:anywhere}
    .mc-profile-stats {width:100%;max-width:1120px;display:grid;
       grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:9px 0}
    .mc-profile-stat {min-width:0;border-radius:17px;padding:16px 12px 14px;
       background:linear-gradient(145deg,#eaf5ff,#d4eaff);border:1px solid #bfddfd;
       transition:transform .16s ease,box-shadow .16s ease}
    .mc-profile-stat:nth-child(2){background:linear-gradient(145deg,#fff8e7,#ffe4b7);border-color:#f7ddaf}
    .mc-profile-stat:nth-child(3){background:linear-gradient(145deg,#eafff0,#c8efd6);border-color:#b7e5c5}
    .mc-profile-stat:nth-child(4){background:linear-gradient(145deg,#f8f0ff,#e6d6ff);border-color:#dfc9fb}
    .mc-profile-stat .mc-profile-emoji{font-size:1.35rem;display:block;margin-bottom:5px}
    .mc-profile-stat .mc-profile-number{font-size:clamp(1.2rem,2.4vw,1.85rem);
       font-weight:850;color:#173365;line-height:1.3;font-variant-numeric:tabular-nums}
    .mc-profile-stat .mc-profile-desc{font-size:.82rem;line-height:1.35;font-weight:750;
       color:#355677;margin-top:4px}
    .mc-profile-avatar-heading {font-size:1.3rem;color:#174379;margin:15px 0 10px;font-weight:800}
    /* Ma progression : activité et autonomie utilisent le même filtre,
       deux barres bleues distinctes, sans tableau horizontal. */
    .mc-prog-metric {max-width:820px;min-width:0;border:1px solid #e1e9f6;
        border-radius:14px;padding:13px 16px;margin:10px 0;background:#f8fbff}
    .mc-prog-metric--autonome {background:#f6f8ff}
    .mc-prog-question {font-weight:800;font-size:1rem;color:#153a70;margin:0 0 5px}
    .mc-prog-row {display:flex;align-items:baseline;justify-content:space-between;
        flex-wrap:wrap;gap:5px 12px;margin-bottom:8px}
    .mc-prog-label {color:#455e80;font-size:.91rem;font-weight:650}
    .mc-prog-value {color:#18355f;font-weight:800;font-variant-numeric:tabular-nums}
    .mc-prog-track {height:12px;border-radius:99px;overflow:hidden;background:#e2ebf6}
    .mc-prog-fill {height:100%;border-radius:99px;min-width:0}
    .mc-prog-fill--travail {background:linear-gradient(90deg,#9cd4ff,#69b6f6)}
    .mc-prog-fill--autonome {background:linear-gradient(90deg,#3c85df,#1864c4)}
    .mc-prog-note {font-size:.8rem;color:#66788e;margin-top:7px;line-height:1.4}
    @media(max-width:520px){
        .mc-prog-metric{padding:10px 12px;margin:8px 0}
        .mc-prog-question{font-size:.96rem}
        .mc-prog-label{font-size:.86rem}
    }
    .st-key-mc_diag_filtre_ligne [data-testid="stHorizontalBlock"] {
        display:flex!important;flex-direction:row!important;flex-wrap:nowrap!important;
        align-items:end!important;gap:10px!important;max-width:820px!important;
    }
    .st-key-mc_diag_filtre_ligne [data-testid="stColumn"] {
        flex:1.75 1 0%!important;min-width:0!important;width:auto!important;
    }
    .st-key-mc_diag_filtre_ligne [data-testid="stColumn"]:last-child {
        flex:1 1 0%!important;
    }
    .st-key-mc_diag_filtre_ligne [data-testid="stSelectbox"] {
        min-width:0!important;width:100%!important;
    }
    @media(max-width:520px){
        .mc-diag-summary strong{font-size:1.4rem}
        .mc-diag-summary span{font-size:.9rem}
        .st-key-mc_diag_filtre_ligne [data-testid="stHorizontalBlock"]{
            gap:7px!important;
        }
        .st-key-mc_diag_filtre_ligne [data-testid="stColumn"]{
            flex:1.55 1 0%!important;
        }
        .st-key-mc_diag_filtre_ligne [data-testid="stColumn"]:last-child{
            flex:1 1 0%!important;
        }
    }
    /* MathiCap — Profil : titres interactifs colorés sans cadres. */
    [data-testid="stMainBlockContainer"]:has(.mc-profile-hero) [data-testid="stExpander"] summary,
    [data-testid="stMainBlockContainer"]:has(.mc-profile-hero) [data-testid="stExpander"] summary * {
       font-size:clamp(1rem,1.15vw,1.1rem)!important;
       font-weight:780!important;
       color:#2159a2!important;
       text-decoration:none!important;
    }
    [data-testid="stMainBlockContainer"]:has(.mc-profile-hero) [data-testid="stExpander"] summary {
       padding:11px 2px!important;
       transition:color .16s ease, transform .16s ease;
    }
    [data-testid="stMainBlockContainer"]:has(.mc-profile-hero) [data-testid="stExpander"] summary:hover,
    [data-testid="stMainBlockContainer"]:has(.mc-profile-hero) [data-testid="stExpander"] summary:hover * {
       color:#0d4089!important;text-decoration:none!important;
    }
    /* Ciblage individuel des trois commandes, sans changer leur fonction. */
    [data-testid="stMainBlockContainer"]:has(.mc-profile-hero) .st-key-mathicap_mdp_profil_ouvert summary,
    [data-testid="stMainBlockContainer"]:has(.mc-profile-hero) .st-key-mathicap_mdp_profil_ouvert summary * {
       color:#7144b2!important;
    }
    [data-testid="stMainBlockContainer"]:has(.mc-profile-hero) .st-key-mc_profile_pseudo summary,
    [data-testid="stMainBlockContainer"]:has(.mc-profile-hero) .st-key-mc_profile_pseudo summary * {
       color:#1d68b4!important;
    }
    .mc-profile-qcm-heading {
       color:#264680;font-weight:850;
       font-size:clamp(1.15rem,2vw,1.5rem);
       background:linear-gradient(100deg,#e9f0ff 0%,#f5edff 66%,#e6f9f1 100%);
       border-left:4px solid #8061db;
       padding:12px 16px;border-radius:0 14px 14px 0;
       margin:20px 0 13px;max-width:650px;
    }
    @media(prefers-reduced-motion:reduce){
       [data-testid="stMainBlockContainer"]:has(.mc-profile-hero) [data-testid="stExpander"] summary {
           transition:none!important;
       }
    }
    [data-testid='stMainBlockContainer']:has(.mc-profile-hero) [data-testid='stExpander'] {
       max-width:min(100%,520px)!important}
    [data-testid='stMainBlockContainer']:has(.mc-profile-hero) [data-testid='stTextInput']{
       max-width:100%!important}
    @media(hover:hover){.mc-profile-stat:hover{transform:translateY(-2px);
       box-shadow:0 5px 16px rgba(26,83,158,.10)}}
    @media(max-width:850px){
       .mc-profile-stats {grid-template-columns:repeat(2,minmax(0,1fr))}
       .mc-profile-hero{min-height:140px;padding:17px 20px}
    }
    @media(max-width:520px){
       .mc-profile-infos {grid-template-columns:1fr;gap:8px}
       .mc-profile-stat {padding:13px 10px}
       .mc-profile-stats{gap:9px}
       .mc-profile-hero{padding:15px 13px;border-radius:18px;gap:12px;min-height:0}
       .mc-profile-portrait{width:62px;height:62px;font-size:27px;border-width:3px}
       .mc-profile-hero::after{font-size:17px;letter-spacing:3px;top:4px;right:4px}
       .mc-profile-greeting{font-size:1.25rem}
       .mc-profile-class{font-size:.76rem}
       .mc-profile-gentle{font-size:.78rem;margin-top:6px}
    }
    @media(max-width:320px){.mc-profile-stats{grid-template-columns:1fr 1fr}
       .mc-profile-stat .mc-profile-number{font-size:1.2rem}}
    @media(prefers-reduced-motion:reduce){.mc-profile-stat{transition:none!important}}
    </style>""")


    identifiant_eleve = st.session_state["eleve_id"]
    email_eleve = None
    pseudo_eleve = ""
    date_inscription = None
    profil_charge = False

    # Récupérer les informations du compte existant
    _mc_nav_profil_debut = time.perf_counter()
    try:
        resultat_profil = supabase_privee.auth.admin.get_user_by_id(
            identifiant_eleve
        )
        utilisateur_profil = resultat_profil.user

        if utilisateur_profil is None:
            raise ValueError("Compte introuvable")

        email_eleve = utilisateur_profil.email
        pseudo_eleve = (
            (utilisateur_profil.user_metadata or {}).get("pseudo") or ""
        )
        st.session_state["mathicap_avatar_pseudo"] = pseudo_eleve
        date_inscription = utilisateur_profil.created_at
        donnees_avatar = utilisateur_profil.user_metadata or {}
        st.session_state["mathicap_avatar_type"] = donnees_avatar.get(
            "mathicap_avatar_type", "defaut"
        )
        st.session_state["mathicap_avatar_choix"] = donnees_avatar.get(
            "mathicap_avatar_choix", ""
        )
        st.session_state["mathicap_avatar_fichier"] = donnees_avatar.get(
            "mathicap_avatar_fichier", ""
        )
        profil_charge = True

    except Exception:
        st.warning("Informations du compte momentanément indisponibles.")
    _mc_nav_profil_ms = round((time.perf_counter() - _mc_nav_profil_debut) * 1000)

    # Classe et date d'inscription
    classe_eleve = st.session_state.get("mathicap_classe")

    if date_inscription:
        date_affichee = date_inscription.strftime("%d/%m/%Y")
    else:
        date_affichee = "Information non disponible"

    # Profil lisible, cartes s'adaptant à la largeur réelle du navigateur.
    classe_etiquette = escape(classe_eleve or "Non définie")
    nom_affiche = escape(pseudo_eleve.strip() or "élève")
    st.html(
        '<div class="mc-profile-shell">'
        '<div class="mc-profile-title">Mon profil</div>'
        '<div class="mc-profile-hero">'
        '<div><div class="mc-profile-greeting">Bonjour, ' + nom_affiche + ' !</div>'
        f'<span class="mc-profile-class">Classe : {classe_etiquette}</span>'
        '<div class="mc-profile-gentle">Ton espace pour progresser à ton rythme.</div>'
        '</div></div>'
        '<div class="mc-profile-section-title">Mes informations</div>'
        '<div class="mc-profile-infos">'
        '<div class="mc-profile-info"><div class="mc-profile-label">Pseudo</div>'
        f'<div class="mc-profile-value">{nom_affiche}</div></div>'
        '<div class="mc-profile-info"><div class="mc-profile-label">Adresse e-mail</div>'
        f'<div class="mc-profile-value">{escape(email_eleve or "Information indisponible")}</div></div>'
        '<div class="mc-profile-info"><div class="mc-profile-label">Ma classe</div>'
        f'<div class="mc-profile-value">{classe_etiquette}</div></div>'
        '<div class="mc-profile-info"><div class="mc-profile-label">Inscription</div>'
        f'<div class="mc-profile-value">{escape(date_affichee)}</div></div>'
        '</div></div>'
    )

    # Personnalisation de l'avatar, propre au compte de chaque élève.
    st.html('<div class="mc-profile-avatar-heading">Mon avatar</div>')
    if st.session_state.pop("mathicap_avatar_sauve", False):
        st.toast("Avatar enregistré. Il sera retrouvé sur tes appareils.", icon="✅", duration=3)

    avatar_type = st.session_state.get("mathicap_avatar_type", "defaut")
    avatar_choix = st.session_state.get("mathicap_avatar_choix", "")
    avatar_fichier = st.session_state.get("mathicap_avatar_fichier", "")
    if avatar_type == "galerie" and avatar_choix in AVATARS_MATHICAP:
        emoji_apercu, nom_apercu, fond_apercu = AVATARS_MATHICAP[avatar_choix]
        st.html(
            f'<div role="img" aria-label="Avatar {escape(nom_apercu)}" '
            'style="width:104px;height:104px;border-radius:50%;'
            f'background:{fond_apercu};display:flex;align-items:center;'
            'justify-content:center;font-size:48px;">'
            f'{emoji_apercu}</div>'
        )
    else:
        if avatar_type == "photo":
            photo_apercu = _mathicap_lire_avatar_prive(
                identifiant_eleve, avatar_fichier
            )
        elif avatar_type == "defaut" and _mathicap_initiale_pseudo(pseudo_eleve):
            initiale = _mathicap_initiale_pseudo(pseudo_eleve)
            st.html(
                '<div role="img" aria-label="Initiale du pseudo" '
                'style="width:104px;height:104px;border-radius:50%;'
                'background:#dceafe;color:#2056a5;display:flex;'
                'align-items:center;justify-content:center;font-size:43px;'
                'font-weight:700;">'
                f'{escape(initiale)}</div>'
            )
            photo_apercu = ""
        else:
            photo_apercu = _image_en_data_uri("mathicap_avatar.png")
        if photo_apercu:
            st.html(
                '<img alt="Mon avatar actuel" '
                'style="width:104px;height:104px;border-radius:50%;'
                'object-fit:cover;object-position:center center;display:block;" '
                f'src="{photo_apercu}">'
            )

    st.caption(
        "Sans avatar choisi, la première lettre du pseudo s'affiche. "
        "Sans pseudo, l'avatar MathiCap apparaît."
    )

    if profil_charge:
        # Les options occupent une seule ligne ; la galerie est cachée tant
        # que l'élève ne clique pas pour l'ouvrir.
        with st.container(horizontal=True, horizontal_alignment="left", gap="small"):
            with st.popover("Galerie d’avatars"):
                st.caption("Sélectionne un avatar.")
                avatars_items = list(AVATARS_MATHICAP.items())
                for index in range(0, len(avatars_items), 4):
                    colonnes = st.columns(4, gap="small")
                    for colonne, (identifiant_avatar, (emoji, nom, _)) in zip(
                        colonnes, avatars_items[index:index + 4]
                    ):
                        with colonne:
                            if st.button(
                                emoji,
                                key=f"mathicap_avatar_galerie_{identifiant_avatar}",
                                help=f"Choisir {nom}",
                            ):
                                try:
                                    _mathicap_enregistrer_avatar(
                                        identifiant_eleve, "galerie", identifiant_avatar
                                    )
                                    st.rerun()
                                except Exception:
                                    st.error("Impossible d'enregistrer cet avatar.")

            with st.popover("Importer une photo"):
                fichier_avatar = st.file_uploader(
                    "Choisir une photo (JPG, PNG ou WEBP, 3 Mo maximum)",
                    type=["jpg", "jpeg", "png", "webp"],
                    accept_multiple_files=False,
                    key="mathicap_fichier_avatar",
                )
                st.caption(
                    "La photo est recadrée au centre du cercle "
                    "et enregistrée dans un espace privé."
                )
                if st.button(
                    "Utiliser cette photo",
                    disabled=fichier_avatar is None,
                    key="mathicap_avatar_valider_photo",
                ):
                    try:
                        photo_prete = _mathicap_preparer_photo(fichier_avatar)
                        _mathicap_importer_avatar(identifiant_eleve, photo_prete)
                        st.rerun()
                    except ValueError as erreur:
                        st.warning(str(erreur))
                    except Exception:
                        st.error("Impossible d'enregistrer cette photo.")

        if avatar_type != "defaut" and st.button(
            "Revenir à l'avatar par défaut",
            key="mathicap_avatar_defaut",
        ):
            try:
                _mathicap_enregistrer_avatar(identifiant_eleve, "defaut")
                st.rerun()
            except Exception:
                st.error("Impossible de rétablir l'avatar par défaut.")
    else:
        st.info("Connecte-toi à ton profil pour personnaliser l'avatar.", width=500)

    # Confirmation après enregistrement
    if st.session_state.pop("mathicap_pseudo_sauve", False):
        st.toast("Pseudo enregistré avec succès.", icon="✅", duration=3)

    # Modifier le pseudo sans toucher aux autres informations
    if profil_charge:
        with st.expander("Modifier mon pseudo", width=500, key="mc_profile_pseudo"):
            with st.form("mathicap_formulaire_pseudo", border=False):
                nouveau_pseudo = st.text_input(
                    "Nouveau pseudo",
                    value=pseudo_eleve,
                    max_chars=30,
                    width=420,
                    help="Facultatif. Laisse vide pour retirer ton pseudo."
                )

                enregistrer_pseudo = st.form_submit_button("Enregistrer")

            if enregistrer_pseudo:
                nouveau_pseudo = nouveau_pseudo.strip()

                if nouveau_pseudo == pseudo_eleve.strip():
                    st.info("Aucune modification à enregistrer.", width=500)

                else:
                    try:
                        compte_actuel = supabase_privee.auth.admin.get_user_by_id(
                            identifiant_eleve
                        )

                        if compte_actuel.user is None:
                            raise ValueError("Compte introuvable")

                        infos = dict(
                            compte_actuel.user.user_metadata or {}
                        )

                        infos["pseudo"] = nouveau_pseudo

                        supabase_privee.auth.admin.update_user_by_id(
                            identifiant_eleve,
                            {"user_metadata": infos}
                        )

                        st.session_state["mathicap_avatar_pseudo"] = nouveau_pseudo
                        st.session_state["mathicap_pseudo_sauve"] = True
                        st.rerun()

                    except Exception:
                        st.error("Impossible d'enregistrer le pseudo.")
                        
    if profil_charge:
        _mathicap_formulaire_changement_mdp(email_eleve, identifiant_eleve)

    # Statistiques existantes, affichées en cartes adaptées à chaque largeur.
    series_profil = None
    _mc_nav_stat_debut = time.perf_counter()

    try:
        resultat_series = (
            supabase_privee.table("series_exercices")
            # Les memes colonnes que la liste « Mes series » : un seul chargement.
            .select("id, code_reprise, exercices, reponses, progression, created_at")
            .eq("eleve_id", identifiant_eleve)
            .is_(_MC_SANS_EVALUATION, "null")
            .order("created_at", desc=True)
            .execute()
        )

        series_profil = resultat_series.data or []
        # Reutilisation courte pour le passage immediat Profil -> Mes series.
        # Le cache sera consomme UNE FOIS ; il n'est jamais partage entre eleves.
        st.session_state["_mathicap_nav_series_profil_v7"] = {
            "eleve_id": identifiant_eleve,
            "jeton": st.session_state.get("jeton_persistant"),
            "charge_le": time.monotonic(),
            "series": series_profil,
        }

        total_series = len(series_profil)
        series_avec_reponses = sum(
            1 for serie in series_profil
            if serie.get("reponses")
        )


    except Exception:
        st.info("Impossible de charger les statistiques pour le moment.", width=500)
    _mc_nav_stat_ms = round((time.perf_counter() - _mc_nav_stat_debut) * 1000)

    # Deux mesures réunies sous le même filtre chapitre/niveau :
    # activité des exercices enregistrés ET réussite des premières vérifications.
    # Aucun calcul pédagogique historique n'est réinterprété.
    st.html('<div class="mc-profile-section-title">Ma progression</div>')

    statistiques = (
        _mathicap_statistiques_progression(series_profil)
        if series_profil is not None else None
    )
    # Source pédagogique unique : mêmes premières vérifications, mêmes séries
    # toujours enregistrées, même regroupement de questions que « Mes séries ».
    # Les événements orphelins (séries supprimées) ne sont jamais comptabilisés.
    try:
        from mathicap_tableau_bilan import charger_evenements, calculer_bilan
        from mathicap_adaptatif import (analyser_bilan, resumer_questions,
                                        conseil_argumente)
        if series_profil is None:
            raise RuntimeError("Séries non chargées")
        _diag_evenements = charger_evenements(supabase_privee, identifiant_eleve)
        _diag_bilan = calculer_bilan(
            [{"serie": serie, "numero": None} for serie in series_profil],
            _diag_evenements,
        )
    except Exception:
        _diag_bilan = None

    st.caption(
        "Le travail effectué et la réussite sans consultation de la correction "
        "sont suivis séparément."
    )

    # Source unique des 14 chapitres : catalogue MathiCap existant.
    _diag_options_chapitres = list(CHAPITRES_MATHICAP)
    _diag_options_niveaux = ["Tous les niveaux"] + [
        f"Niveau {n}" for n in range(1, 10)
    ]
    _diag_cle_chapitre = "mc_diag_filtre_chapitre"
    _diag_cle_niveau = "mc_diag_filtre_niveau"
    _diag_compte_cle = "_mc_diag_filtre_compte"

    # Les filtres sont des préférences d'affichage, isolées par compte et
    # restaurées après actualisation sans identifiant d'élève dans l'URL.
    if st.session_state.get(_diag_compte_cle) != identifiant_eleve:
        st.session_state[_diag_compte_cle] = identifiant_eleve
        _diag_chapitre_url = st.query_params.get("dg_ch", "")
        _diag_niveau_url = st.query_params.get("dg_niv", "")
        st.session_state[_diag_cle_chapitre] = (
            _diag_chapitre_url if _diag_chapitre_url in _diag_options_chapitres
            else _diag_options_chapitres[0]
        )
        st.session_state[_diag_cle_niveau] = (
            _diag_niveau_url if _diag_niveau_url in _diag_options_niveaux
            else "Tous les niveaux"
        )
    if st.session_state.get(_diag_cle_chapitre) not in _diag_options_chapitres:
        st.session_state[_diag_cle_chapitre] = _diag_options_chapitres[0]
    if st.session_state.get(_diag_cle_niveau) not in _diag_options_niveaux:
        st.session_state[_diag_cle_niveau] = "Tous les niveaux"

    # Deux commandes côte à côte, y compris sur mobile (CSS existant).
    with st.container(key="mc_diag_filtre_ligne"):
        _diag_col_chapitre, _diag_col_niveau = st.columns(
            [1.75, 1], gap="small", vertical_alignment="bottom"
        )
        with _diag_col_chapitre:
            _diag_chapitre = st.selectbox(
                "Chapitre", _diag_options_chapitres, key=_diag_cle_chapitre
            )
        with _diag_col_niveau:
            _diag_niveau = st.selectbox(
                "Niveau", _diag_options_niveaux, key=_diag_cle_niveau
            )
    # Le choix par défaut n'est pas écrit dans l'adresse : chaque écriture
    # ajoutait une étape au bouton « retour » du navigateur (28/12/2026).
    for _diag_nom, _diag_choix, _diag_defaut in (
        ("dg_ch", _diag_chapitre, _diag_options_chapitres[0]),
        ("dg_niv", _diag_niveau, _diag_options_niveaux[0]),
    ):
        if st.query_params.get(_diag_nom, _diag_defaut) != _diag_choix:
            st.query_params[_diag_nom] = _diag_choix

    _niveau_filtre = (
        None if _diag_niveau == "Tous les niveaux"
        else int(_diag_niveau.split()[-1])
    )

    # Activité : un exercice compte dès la première réponse enregistrée.
    if statistiques is None:
        st.warning("Impossible de charger les exercices travaillés pour le moment.")
    else:
        if _niveau_filtre is None:
            _activite = statistiques["par_chapitre"].get(_diag_chapitre)
        else:
            _activite = statistiques["par_chapitre_niveau"].get(
                (_diag_chapitre, _niveau_filtre)
            )
        _act_total = _activite["total"] if _activite else 0
        _act_faits = _activite["avec_reponse"] if _activite else 0
        _act_pct = _pourcentage(_act_faits, _act_total) if _act_total else None
        _act_valeur = (
            f"{_act_faits} exercice{'s' if _act_faits > 1 else ''} sur {_act_total} · {_act_pct} %"
            if _act_pct is not None else "Aucun exercice"
        )
        _act_note = (
            _mc_detail_genres(_activite)
            + "Un exercice compte dès qu'une réponse est saisie. "
            "Cela ne mesure pas la maîtrise."
            if _act_total else "Aucun exercice enregistré pour cette sélection."
        )
        st.html(
            '<div class="mc-prog-metric">'
            '<div class="mc-prog-question">Combien ai-je travaillé ?</div>'
            '<div class="mc-prog-row">'
            '<span class="mc-prog-label">Exercices travaillés</span>'
            f'<strong class="mc-prog-value">{_act_valeur}</strong>'
            '</div>'
            '<div class="mc-prog-track" role="progressbar"'
            f' aria-label="Exercices ayant une réponse" aria-valuemin="0"'
            f' aria-valuemax="100" aria-valuenow="{_act_pct or 0}">'
            f'<div class="mc-prog-fill mc-prog-fill--travail"'
            f' style="width:{_act_pct or 0}%"></div></div>'
            f'<div class="mc-prog-note">{_act_note}</div>'
            '</div>'
        )

    # Autonomie : reprendre exactement le moteur du tableau « Mes séries ».
    # Les lignes de questions pédagogiques sont regroupées de façon identique,
    # et seules les séries encore présentes sont éligibles.
    if _diag_bilan is None:
        st.warning("Le diagnostic autonome est momentanément indisponible.")
    else:
        _points_profil = [
            p for p in _diag_bilan["points"]
            if p["chapitre"] == _diag_chapitre
            and (_niveau_filtre is None or p["niveau"] == _niveau_filtre)
        ]
        _resume_profil = resumer_questions(_points_profil)
        _groupes_profil = analyser_bilan(
            _points_profil, _diag_bilan["a_terminer"])
        _bonnes_autonomes = _resume_profil["questions_bonnes"]
        _questions_autonomes = _resume_profil["questions"]
        _exos_autonomes = len(_points_profil)
        _pct_autonome = (
            _pourcentage(_bonnes_autonomes, _questions_autonomes)
            if _questions_autonomes else None
        )
        _autonome_valeur = (
            f"{_bonnes_autonomes} question{'s' if _bonnes_autonomes > 1 else ''} sur "
            f"{_questions_autonomes} · {_pct_autonome} %"
            if _pct_autonome is not None else "Pas encore évaluée"
        )
        _autonome_note = (
            _mc_origine_questions(_points_profil, _questions_autonomes)
            + " On compte ta première réponse à chaque question, avant la correction."
            if _questions_autonomes else
            "Aucune première réponse évaluée pour cette sélection."
        )
        st.html(
            '<div class="mc-prog-metric mc-prog-metric--autonome">'
            '<div class="mc-prog-question">Qu’ai-je réussi sans consulter la correction ?</div>'
            '<div class="mc-prog-row">'
            '<span class="mc-prog-label">Réussite autonome</span>'
            f'<strong class="mc-prog-value">{_autonome_valeur}</strong>'
            '</div>'
            '<div class="mc-prog-track" role="progressbar"'
            f' aria-label="Taux de réussite autonome" aria-valuemin="0"'
            f' aria-valuemax="100" aria-valuenow="{_pct_autonome or 0}">'
            f'<div class="mc-prog-fill mc-prog-fill--autonome"'
            f' style="width:{_pct_autonome or 0}%"></div></div>'
            f'<div class="mc-prog-note">{_autonome_note}</div>'
            '</div>'
        )
        # Le même conseil que dans « Mes séries », seulement lorsqu'un
        # chapitre et un niveau uniques sont sélectionnés.
        if _niveau_filtre is not None and len(_groupes_profil) == 1:
            _constat_profil, _interpretation_profil, _conseil_profil = (
                conseil_argumente(_groupes_profil[0])
            )
            try:
                # Même règle « notion ratée à deux Défis » que Mes séries.
                _mc_suivi_profil = _mc_defi.suivi_par_chapitre(
                    _mc_historiques_defis()).get(_diag_chapitre, {})
                _conseil_profil = _mc_defi.proposition_avec_obligations(
                    _groupes_profil[0], _conseil_profil,
                    _mc_suivi_profil.get("obligations"))
                # Défi rattrapé et 2e échec (23/12/2026), comme Mes séries.
                _mc_etats_profil = _mc_suivi_profil.get("etats")
                _conseil_profil = _mc_defi.proposition_niveau(
                    _groupes_profil[0], _conseil_profil, _mc_etats_profil)
                _interpretation_profil = _mc_defi.interpretation_niveau(
                    _groupes_profil[0], _interpretation_profil, _mc_etats_profil)
            except Exception:
                pass
            with st.container(border=True):
                st.markdown("**Mon conseil pour progresser**")
                st.write(_conseil_profil)
                st.caption(_interpretation_profil)
                if "3 exercices ciblés" in _conseil_profil:
                    st.caption("Les exercices ciblés se lancent dans « Mes séries », "
                               "avec ce niveau dans le filtre.")
        elif _niveau_filtre is None and _groupes_profil:
            st.caption(
                "Choisis un niveau précis pour obtenir un conseil de progression "
                "adapté à ce niveau."
            )

    # Statistiques historiques conservées et accessibles, mais repliées.
    if statistiques is not None:
        with st.expander("Statistiques générales (tous chapitres et niveaux)", expanded=False, key="mc_profile_statistiques_detail"):
            nb_total = statistiques["exercices_total"]
            nb_renseignes = statistiques["exercices_avec_reponse"]
            nb_bonnes = statistiques["bonnes_verifiees"]
            nb_verifiees = statistiques["questions_verifiees"]
            st.html(
                '<div class="mc-profile-stats">'
                '<div class="mc-profile-stat"><span class="mc-profile-emoji">📚</span>'
                f'<div class="mc-profile-number">{total_series}</div>'
                '<div class="mc-profile-desc">Séries enregistrées</div></div>'
                '<div class="mc-profile-stat"><span class="mc-profile-emoji">✏️</span>'
                f'<div class="mc-profile-number">{nb_renseignes} / {nb_total}</div>'
                '<div class="mc-profile-desc">Exercices avec réponse</div></div>'
                '<div class="mc-profile-stat"><span class="mc-profile-emoji">✅</span>'
                f'<div class="mc-profile-number">{nb_bonnes} / {nb_verifiees}</div>'
                '<div class="mc-profile-desc">Bonnes réponses vérifiées</div></div>'
                '<div class="mc-profile-stat"><span class="mc-profile-emoji">📝</span>'
                f'<div class="mc-profile-number">{statistiques["reponses_renseignees"]}</div>'
                '<div class="mc-profile-desc">Réponses renseignées</div></div>'
                '</div>'
            )
            st.caption(
                f"Séries avec au moins une réponse : {series_avec_reponses} "
                f"sur {total_series}."
            )
            if statistiques["non_classes"]:
                st.caption(
                    f"{statistiques['non_classes']} exercice(s) historique(s) sans "
                    "chapitre ou niveau enregistré(s) peuvent manquer des filtres."
                )
            st.caption(
                "Ces statistiques historiques comptent les réponses et les bilans "
                "enregistrés ; elles ne mesurent pas la réussite autonome."
            )

    # Résultats QCM, indépendants des statistiques des séries d'exercices.
    from mathicap_qcm_resultats import afficher_progression_qcm
    _mc_nav_qcm_debut = time.perf_counter()
    afficher_progression_qcm()
    from mathicap_evaluation_page import afficher_evaluations_profil
    afficher_evaluations_profil()
    _mc_nav_qcm_ms = round((time.perf_counter() - _mc_nav_qcm_debut) * 1000)

    if _mc_nav_mesure:
        st.caption(
            "Mesure navigation — préparation/en-tête : "
            f"{_mc_nav_entete_ms} ms (dont session : {_mc_nav_auth_ms} ms) ; "
            f"profil : {_mc_nav_profil_ms} ms ; "
            f"statistiques : {_mc_nav_stat_ms} ms ; "
            f"résultats QCM : {_mc_nav_qcm_ms} ms ; "
            f"total serveur : {round((time.perf_counter()-_mc_nav_debut)*1000)} ms."
        )

    st.button(
        "Voir mes séries enregistrées",
        key="mathicap_profil_mes_series",
        on_click=_mathicap_profil_ouvrir_series,
    )
    st.button(
        "Retour à l'accueil",
        key="mathicap_retour_accueil",
        on_click=_mathicap_retour_accueil_logo,
    )


# Avant connexion seulement : formulaire compact, sous l'en-tête.
if not est_connecte:
    # Effacer les données sensibles AVANT que Streamlit instancie les widgets.
    _mathicap_recup_succes = st.session_state.pop(
        "mathicap_recup_succes_email", None
    )
    if _mathicap_recup_succes:
        _mathicap_effacer_champs_mdp(_CHAMPS_MDP_RECUP)
        st.session_state["email_connexion"] = _mathicap_recup_succes
        st.session_state["mdp_connexion"] = ""
    elif st.session_state.pop("mathicap_recup_recommencer", False):
        _mathicap_effacer_champs_mdp(_CHAMPS_MDP_RECUP)
    zone_compte, _ = st.columns([7, 3])
    with zone_compte:
        st.markdown(
            '<div style="padding-top: 12px; font-weight: 600;">Mon compte élève</div>',
            unsafe_allow_html=True
        )
        with st.container(border=True):
            with st.form("formulaire_connexion"):
                col_email, col_mdp, col_action = st.columns(
                    [3, 3, 2], vertical_alignment="bottom"
                )
                with col_email:
                    email_connexion = st.text_input(
                        "Adresse e-mail",
                        placeholder="Adresse e-mail",
                        label_visibility="collapsed",
                        key="email_connexion",
                    )
                with col_mdp:
                    mdp_connexion = st.text_input(
                        "Mot de passe",
                        placeholder="Mot de passe",
                        type="password",
                        label_visibility="collapsed",
                        key="mdp_connexion",
                    )
                with col_action:
                    connexion = st.form_submit_button(
                        "Se connecter", use_container_width=True
                    )

            if _mathicap_recup_succes:
                st.success(
                    "Mot de passe réinitialisé. Tu peux te connecter avec "
                    "ton nouveau mot de passe.",
                    width=500,
                )

            if st.button("Mot de passe oublié ?", key="mathicap_mdp_oublie"):
                st.session_state["mathicap_afficher_recuperation"] = True
                st.rerun()
            if st.session_state.get("mathicap_afficher_recuperation"):
                _mathicap_formulaire_recuperation()

            with st.popover("Créer un compte"):
                with st.form("formulaire_inscription"):
                    email = st.text_input("Adresse e-mail")
                    pseudo = st.text_input("Pseudonyme (facultatif)")
                    mot_de_passe = st.text_input(
                        "Mot de passe", type="password"
                    )
                    confirmer_mdp = st.text_input(
                        "Confirmer le mot de passe", type="password"
                    )
                    inscrire = st.form_submit_button("Créer mon compte")

                if inscrire:
                    if not email.strip() or not mot_de_passe:
                        st.warning("Renseigne ton e-mail et ton mot de passe.")
                    elif mot_de_passe != confirmer_mdp:
                        st.error("Les mots de passe sont différents.")
                    elif len(mot_de_passe) < 8:
                        st.warning("Utilise au moins 8 caractères.")
                    else:
                        try:
                            client_inscription = create_client(
                                st.secrets["SUPABASE_URL"],
                                st.secrets["SUPABASE_KEY"],
                            )
                            client_inscription.auth.sign_up({
                                "email": email.strip(),
                                "password": mot_de_passe,
                                "options": {"data": {"pseudo": pseudo.strip()}},
                            })
                            st.success(
                                "Inscription demandée. Consulte ton e-mail "
                                "pour confirmer ton compte.",
                                width=500,
                            )
                        except Exception:
                            st.error(
                                "Inscription impossible. Vérifie les informations "
                                "ou réessaie plus tard."
                            )

        if connexion:
            if not email_connexion.strip() or not mdp_connexion:
                st.warning("Renseigne ton e-mail et ton mot de passe.")
            else:
                try:
                    resultat = supabase.auth.sign_in_with_password({
                        "email": email_connexion.strip(),
                        "password": mdp_connexion,
                    })
                    if resultat.user and resultat.session:
                        st.session_state["eleve_id"] = resultat.user.id
                        st.session_state["session_eleve"] = resultat.session
                        jeton_persistant = enregistrer_session(
                            supabase_privee, resultat.user.id
                        )
                        st.session_state["jeton_persistant"] = jeton_persistant
                        # L'écriture locale est appliquée au rerun suivant par
                        # le pont natif Streamlit. Aucun composant externe à charger.
                        enregistrer_jeton_navigateur(jeton_persistant)
                        st.session_state["vider_champs_connexion"] = True
                        st.rerun()  
                    else:
                        st.error("Connexion impossible.")
                except Exception:
                    st.error("Une erreur est survenue lors de la connexion.")
# Rubriques accessibles depuis les icônes de l'en-tête.
# La page active est gardée dans l'URL : une actualisation y revient.
vue_icone = st.query_params.get("vue")
if vue_icone == "recherche":
    # Compatibilité des anciens liens : la recherche se fait désormais dans l'en-tête.
    st.query_params["vue"] = "accueil"

if vue_icone == "notifications":
    st.subheader("Notifications")
    if est_connecte:
        st.info("Aucune notification pour le moment.", width=500)
        st.caption("Les notifications seront disponibles lorsqu'un service de notification sera activé dans MathiCap.")
    else:
        st.info("Connecte-toi pour accéder à tes notifications.", width=500)
    st.button(
        "← Accueil",
        key="mathicap_notifications_retour",
        on_click=_mathicap_retour_accueil_logo,
    )
    st.stop()

# Navigation : l'URL est la source de vérité pour les deux rubriques persistantes.
# Les actions du menu et des boutons mettent déjà à jour ?vue=... AVANT le rerun.
# Ne jamais réécrire l'URL depuis une ancienne valeur de session_state :
# c'était la source des retours aléatoires à l'accueil et de la page désynchronisée.
_vue_mathicap = st.query_params.get("vue")
_page_depuis_url = {
    "series": "Mes séries", "exercices": "Exercices", "cours": "Cours", "qcm": "QCM",
    "fiches": "Fiches de révision", "evaluations": "Évaluations",
    "accueil": "Accueil", "parcours": "Parcours conseillé", "prof": "Mon Prof IA",
}.get(_vue_mathicap or "accueil")  # Adresse nue : retour arrière jusqu'au départ.
if _page_depuis_url:
    st.session_state["mathicap_page"] = _page_depuis_url
    st.session_state["afficher_series"] = (_page_depuis_url == "Mes séries")

# Streamlit retire ses valeurs de widgets quand une rubrique ne les rend plus.
# Garder un témoin de sortie, même si « Mon profil » arrête le script ci-dessous.
# Il est lié à la session du navigateur, pas aux données pédagogiques Supabase.
if _vue_mathicap != "exercices":
    st.session_state["_mc_rehydrater_champs_apres_navigation"] = True

if est_connecte and st.query_params.get("vue") == "profil":
    # Le menu reste disponible sur « Mon profil » (27/12/2026).
    st.session_state["mathicap_page"] = "Mon profil"
    afficher_menu()
    st.stop()
if _vue_mathicap != "profil" and st.session_state.get("mathicap_page") == "Mon profil":
    # Retour arrière du navigateur depuis le profil.
    st.session_state["mathicap_page"] = "Accueil"

# Une série ouverte depuis « Mes séries » reste désormais dans cette rubrique.
# L'ancien drapeau ne doit plus déplacer automatiquement l'élève.
st.session_state.pop("_mathicap_ouvrir_serie", None)

# Bouton « M'entraîner sur ces notions » d'un Défi ouvert dans Mes séries
# (test d'Amor du 23/12) : la série d'entraînement se crée sur la page
# Exercices ; sans ce renvoi, le clic restait sans effet.
if (_vue_mathicap != "exercices"
        and isinstance(st.session_state.get("_mc_defi_entrainement_v1"), dict)):
    st.session_state["afficher_series"] = False
    st.query_params["vue"] = "exercices"
    st.query_params.pop("serie_id", None)
    st.query_params.pop("ms_hote", None)
    st.rerun()

# Tableau de bord : lecture du compte connecté, jamais d'un autre élève.
# Seules les séries sauvegardées sont comptées ; aucune note inventée.
@st.cache_data(ttl=30, show_spinner=False)
def _mathicap_donnees_tableau_bord(identifiant):
    reponse = (
        supabase_privee.table("series_exercices")
        .select("id, exercices, reponses")
        .eq("eleve_id", identifiant)
        .is_(_MC_SANS_EVALUATION, "null")
        .execute()
    )
    series = reponse.data or []
    statistiques = _mathicap_statistiques_progression(series)
    return {
        "disponible": True,
        "nb_series": len(series),
        "bonnes": statistiques["bonnes_verifiees"],
        "questions_verifiees": statistiques["questions_verifiees"],
        "exercices_repondus": statistiques["exercices_avec_reponse"],
        "exercices_total": statistiques["exercices_total"],
    }

if est_connecte and st.session_state.get("mathicap_page", "Accueil") == "Accueil":
    try:
        st.session_state["_mathicap_dashboard_donnees"] = (
            _mathicap_donnees_tableau_bord(st.session_state["eleve_id"])
        )
    except Exception:
        # Ne pas bloquer le reste de MathiCap si les statistiques sont indisponibles.
        st.session_state["_mathicap_dashboard_donnees"] = {"disponible": False}
else:
    st.session_state.pop("_mathicap_dashboard_donnees", None)

if _mc_nav_mesure and st.query_params.get("vue") != "profil":
    st.caption(
        "Mesure navigation (avant affichage de la rubrique) : "
        f"{round((time.perf_counter()-_mc_nav_debut)*1000)} ms "
        f"(dont session : {_mc_nav_auth_ms} ms)."
    )

page_mathicap = afficher_interface_mathicap()

# Préférences d'affichage des Exercices : l'URL les conserve lors d'un
# rechargement complet (nouvelle session Streamlit) sur PC et smartphone.
# Aucune réponse d'élève, information personnelle ou donnée d'authentification
# n'est enregistrée dans l'URL.
def _mathicap_retablir_reglage_exercices(cle, parametre, options, defaut):
    if cle not in st.session_state:
        depuis_url = st.query_params.get(parametre)
        choix = {str(option): option for option in options}
        st.session_state[cle] = choix.get(str(depuis_url), defaut)
    elif st.session_state[cle] not in options:
        st.session_state[cle] = defaut


def _mathicap_sauver_reglage_exercices(cle, parametre):
    # Exécuté par on_change avant le rendu des widgets.
    st.query_params[parametre] = str(st.session_state[cle])
    st.query_params["vue"] = "exercices"


def _mathicap_migrer_reglage_vers_url(cle, ancien_parametre, options):
    """Migration des anciennes préférences vers le widget lié à l'URL.

    Streamlit sauvegarde ensuite la valeur à chaque changement, même après
    une actualisation complète du navigateur. Aucune donnée d'élève n'est exposée.
    """
    if cle not in st.session_state and cle not in st.query_params:
        ancien = st.query_params.get(ancien_parametre)
        valeurs = {str(option): option for option in options}
        if ancien is not None and str(ancien) in valeurs:
            st.session_state[cle] = valeurs[str(ancien)]
    # Ne pas laisser un ancien ex_* concurrencer la nouvelle source de vérité.
    if ancien_parametre in st.query_params:
        st.query_params.pop(ancien_parametre)


def _mc_proposer_dernier_niveau(categories, chapitre):
    """Niveau 1 pour un nouvel élève, puis celui de sa dernière série (Amor, 28/12/2026).

    Chaque chapitre a son niveau (Amor, 29/12/2026) : changer de chapitre
    propose le niveau 1, ou celui de la dernière série de ce chapitre. Une
    lecture par connexion et par changement de chapitre. Un niveau déjà choisi (page ou adresse)
    est gardé, sauf s'il vient d'un autre élève connecté dans la même session.
    """
    eleve = st.session_state.get("eleve_id")
    ancien = st.session_state.get("_mc_niveau_propose_pour")
    pour = (eleve, chapitre)
    if not eleve or pour == ancien or chapitre not in CHAPITRES_DISPONIBLES:
        return
    st.session_state["_mc_niveau_propose_pour"] = pour
    choisi = any(
        (st.session_state.get(cle) or st.query_params.get(cle) or depart) != depart
        for cle, depart in (("categorie_exercice", categories[0]),
                            ("mathicap_difficulte_exercice", 1))
    )
    if choisi and not ancien:
        return
    try:
        lignes = (
            supabase_privee.table("series_exercices").select("exercices")
            .eq("eleve_id", eleve).is_(_MC_SANS_EVALUATION, "null")
            .order("created_at", desc=True)
            .limit(5 if len(CHAPITRES_DISPONIBLES) == 1 else 60).execute()
        ).data
    except Exception:
        lignes = []  # Le niveau 1 reste proposé ; rien n'est bloqué.
    rang = (dernier_niveau(lignes, chapitre) or 1) - 1
    st.session_state["categorie_exercice"] = categories[rang // 3]
    st.session_state["mathicap_difficulte_exercice"] = rang % 3 + 1


def _mathicap_changement_chapitre_exercices():
    _mathicap_sauver_reglage_exercices("mathicap_choix_chapitre", "ex_chapitre")
    # Le sous-chapitre d'un autre chapitre ne doit pas rester sélectionné.
    st.session_state.pop("mathicap_choix_sous_chapitre", None)
    st.query_params.pop("ex_partie", None)


# Hors de la rubrique Exercices, aucun clic de génération n'est possible.
demande_generation = False
demande_defi = False
zone_message_defi = None
if page_mathicap == "Exercices":
    with st.container(key="mathicap_reglages_exercices"):
        # Deux raccourcis utiles, sans perdre la série en cours ni refaire de requête.
        # La navigation s'adapte automatiquement à la largeur smartphone.
        with st.container(horizontal=True, horizontal_alignment="left", gap="small"):
            st.button(
                "← Accueil",
                key="mathicap_exercices_retour_accueil",
                on_click=_mathicap_retour_accueil_logo,
            )
            st.button(
                "Mes séries enregistrées →",
                key="mathicap_exercices_mes_series",
                on_click=_mathicap_reprendre_series_depuis_exercices,
            )
        # Une fois la série affichée, les réglages se replient : sur smartphone,
        # les exercices arrivent ainsi dès le premier écran. Le contenu reste
        # toujours calculé (pas de chargement différé) : la génération et les
        # liens d'URL fonctionnent à l'identique, ouvert ou fermé.
        # Chaque clic sur « Générer » renouvelle la clé : le bloc se replie
        # même si l'élève l'avait rouvert pour changer de niveau.
        _mc_generer_clique = (
            st.session_state.get("mathicap_generer_exercices")
            or _mc_clic.clic_en_attente("mathicap_generer_exercices")
        )
        if _mc_generer_clique:
            st.session_state["_mc_reglages_pli"] = (
                st.session_state.get("_mc_reglages_pli", 0) + 1
            )
        _mc_reglages_replies = bool(
            st.session_state.get("exercices_actuels")
            or _mc_generer_clique
        )
        with st.expander(
            "Changer de chapitre, de type d'exercice ou de niveau",
            expanded=not _mc_reglages_replies,
            key=f"mathicap_reglages_pli_{st.session_state.get('_mc_reglages_pli', 0)}",
        ):
            # Réserver les sélecteurs et la génération à la rubrique Exercices.
            chapitres = CHAPITRES_MATHICAP

            # Lorsqu'on vient de la loupe, le bon chapitre est présélectionné.
            # Le choix reste modifiable normalement dans la page Exercices.
            _mathicap_retablir_reglage_exercices(
                "mathicap_choix_chapitre", "ex_chapitre",
                list(chapitres), next(iter(chapitres)),
            )
            chapitre_recherche = st.session_state.pop("_mathicap_chapitre_a_ouvrir", None)
            if chapitre_recherche in chapitres:
                st.session_state["mathicap_choix_chapitre"] = chapitre_recherche
                _mathicap_changement_chapitre_exercices()
            # PC : les deux choix partagent une ligne quand un sous-chapitre
            # existe. Smartphone : CSS dédié les empile pour éviter les coupures.
            # Un chapitre ouvert reste seul (exercices mélangés sur toutes ses parties).
            with st.container(key="mathicap_ligne_chapitres"):
                if st.session_state["mathicap_choix_chapitre"] in CHAPITRES_DISPONIBLES:
                    zone_chapitre = st.container()
                    zone_sous_chapitre = None
                else:
                    zone_chapitre, zone_sous_chapitre = st.columns(
                        [1, 1], gap="small", vertical_alignment="bottom"
                    )

                with zone_chapitre:
                    chapitre = st.selectbox(
                        "Chapitre",
                        list(chapitres.keys()),
                        key="mathicap_choix_chapitre",
                        format_func=lambda nom: nom + (
                            "" if nom in CHAPITRES_DISPONIBLES else " · Bientôt"),
                        on_change=_mathicap_changement_chapitre_exercices,
                    )

                if chapitre in CHAPITRES_DISPONIBLES:
                    partie = chapitres[chapitre][0]
                else:
                    with zone_sous_chapitre:
                        _mathicap_retablir_reglage_exercices(
                            "mathicap_choix_sous_chapitre", "ex_partie",
                            chapitres[chapitre], chapitres[chapitre][0],
                        )
                        partie = st.selectbox(
                            "Sous-chapitre",
                            chapitres[chapitre],
                            key="mathicap_choix_sous_chapitre",
                            on_change=_mathicap_sauver_reglage_exercices,
                            args=("mathicap_choix_sous_chapitre", "ex_partie"),
                        )

            st.write("**Type d'exercice**")

            categories = [
                "Mes automatismes",
                "Je m'entraîne",
                "Je résous des problèmes"
            ]

            _mathicap_migrer_reglage_vers_url(
                "categorie_exercice", "ex_type", categories,
            )
            _mc_proposer_dernier_niveau(categories, chapitre)
            type_exercice = st.radio(
                "Choisis une catégorie",
                categories,
                horizontal=True,
                label_visibility="collapsed",
                key="categorie_exercice",
                bind="query-params",
                on_change=_mc_clic.noter_clic,
            )

            couleurs_categories = {
                "Mes automatismes": ("#E8F3FF", "#2478D4"),
                "Je m'entraîne": ("#FFF3D9", "#D99416"),
                "Je résous des problèmes": ("#F0E7FF", "#8956D8")
            }

            descriptions = {
                "Mes automatismes": "Bases et réflexes — niveaux 1 à 3",
                "Je m'entraîne": "Calculs composés et problèmes simples — niveaux 4 à 6",
                "Je résous des problèmes": "Raisonnement — niveaux 7 à 9"
            }

            fond, couleur = couleurs_categories[type_exercice]

            # Bandeau de catégorie à couleur variable ; aucune incidence sur les exercices.
            st.html(
                f'<div class="mc-exos-category" '
                f'style="--mc-fond:{fond};--mc-accent:{couleur}">'
                f'<strong>{type_exercice}</strong>'
                f'<span>{descriptions[type_exercice]}</span>'
                '</div>'
            )

            col2 = st.container()
            with col2:
                _mathicap_migrer_reglage_vers_url(
                    "mathicap_difficulte_exercice", "ex_difficulte", [1, 2, 3],
                )
                difficulte = st.radio(
                    "Difficulté",
                    [1, 2, 3],
                    index=0,
                    key="mathicap_difficulte_exercice",
                    bind="query-params",
                    on_change=_mc_clic.noter_clic,
                    horizontal=True,
                    format_func=lambda x: {
                        1: "1 - Facile",
                        2: "2 - Moyen",
                        3: "3 - Difficile"
                    }[x]
                )

            debut_niveau = {
                "Mes automatismes": 0,
                "Je m'entraîne": 3,
                "Je résous des problèmes": 6
            }

            niveau_reel = debut_niveau[type_exercice] + difficulte

            # Gradient continu sur toute l'échelle : les couleurs ne se réinitialisent
            # pas au changement de catégorie. Le pourcentage suit le niveau 1 à 9.
            pourcentage_parcours = 100 * niveau_reel / 9
            st.html(
                '<div class="mc-exos-progress-heading">'
                '<span>Progression du parcours</span>'
                f'<strong>Niveau {niveau_reel} / 9</strong>'
                '</div>'
                '<div class="mc-exos-progress-track" role="progressbar" '
                'aria-label="Progression du parcours de 1 à 9" '
                f'aria-valuemin="0" aria-valuemax="9" aria-valuenow="{niveau_reel}">'
                f'<div class="mc-exos-progress-fill" style="--mc-progress:{pourcentage_parcours:.4f}%"></div>'
                '</div>'
            )
            _mathicap_migrer_reglage_vers_url(
                "mathicap_nombre_exercices", "ex_nombre", [1, 2, 3, 4, 5],
            )
            nombre = st.selectbox(
                "Nombre d'exercices",
                [1, 2, 3, 4, 5],
                index=2,
                key="mathicap_nombre_exercices",
                bind="query-params",
            )

            # Une seule action pour les niveaux 1 à 9 : aucun générateur n'est déplacé.
            # Le clic est récupéré plus bas, après les fonctions de sauvegarde.
            chapitre_disponible = chapitre in CHAPITRES_DISPONIBLES
            if chapitre_disponible and (
                    niveau_reel not in _mc_chapitres.CHAPITRES[chapitre].niveaux):
                chapitre_disponible = False
                st.info("Ce niveau arrive bientôt pour ce chapitre. "
                        "Choisis un autre niveau.", width=850)
            elif not chapitre_disponible:
                st.info("Ce chapitre arrive bientôt. Pour l'instant, entraîne-toi "
                        "avec le chapitre 1, « Opérations ».", width=850)
            with st.container(key="mathicap_action_generer"):
                demande_generation = _mc_clic.bouton(
                    "Générer mes exercices" if chapitre_disponible
                    else "Bientôt disponible",
                    key="mathicap_generer_exercices",
                    type="primary",
                    width="stretch",
                    disabled=not chapitre_disponible,
                ) and chapitre_disponible
            # N6-N9 (24/12/2026) : pas de Défi, la règle est expliquée ici.
            if chapitre_disponible and _mc_problemes.explication_page(niveau_reel, chapitre):
                st.caption(_mc_problemes.explication_page(niveau_reel, chapitre).replace(" %", "\u00a0%"))
            # Défi de passage (Amor, 22/12/2026) : N1 à N5.
            if chapitre_disponible and niveau_reel in _mc_defi.NIVEAUX:
                with st.container(key="mathicap_action_defi"):
                    # Audit du 23/12 : le style général rendait ce bouton
                    # comme un simple lien ; encadré visible et explication
                    # des deux chemins (séries ou Défi).
                    _mc_defi_total, _mc_defi_mini = _mc_defi.questions_du_defi(
                        niveau_reel, chapitre)
                    st.caption(
                        "**Deux façons de passer au niveau suivant.** "
                        "1) Fais des séries : quand chaque notion du niveau est "
                        "travaillée et que tu réussis 80\u00a0% des questions, «\u00a0Mon conseil "
                        "pour progresser\u00a0» te propose le niveau suivant. "
                        "2) Tu penses déjà maîtriser ce niveau ? Passe le Défi : "
                        f"{_mc_defi_total} questions, une par notion ; "
                        f"{_mc_defi_mini} bonnes réponses ou plus et tu "
                        "peux passer au niveau suivant. Un Défi par jour.")
                    try:
                        _mc_etat_bouton = _mc_etat_defi(chapitre, niveau_reel)
                    except Exception:
                        _mc_etat_bouton = None
                    if _mc_etat_bouton and _mc_etat_bouton["a_reussir"]:
                        # 2e échec de suite (choix 3a du 23/12/2026) : le
                        # Défi revient après un entraînement réussi.
                        _mc_noms_3a = ", ".join(
                            f"« {n} »" for n in _mc_etat_bouton["a_reussir"])
                        st.markdown(f"**🎯 Défi niveau {niveau_reel} : réussis d'abord "
                                    f"un exercice sur {_mc_noms_3a}.**")
                        if _mc_clic.bouton(f"M'entraîner sur {_mc_noms_3a}",
                                     key="mathicap_defi_avant", type="secondary",
                                     width="stretch"):
                            _mc_d = _mc_etat_bouton["dernier"]
                            st.session_state["_mc_defi_entrainement_v1"] = {
                                "eleve_id": st.session_state.get("eleve_id"),
                                "chapitre": chapitre, "niveau": niveau_reel,
                                "notions": list(_mc_etat_bouton["a_reussir"]),
                                "defi_reussi": False,
                                "score": [_mc_d.get("bonnes"), _mc_d.get("total")],
                            }
                            st.query_params["vue"] = "exercices"
                            st.rerun()
                    else:
                        demande_defi = _mc_clic.bouton(
                            f"🎯 Passer le Défi niveau {niveau_reel}",
                            key="mathicap_defi_niveau",
                            type="secondary",
                            width="stretch",
                        )
                    # Messages du Défi (déjà passé, connexion…) sous le bouton,
                    # dans le cadre des réglages (capture d'Amor du 23/12).
                    zone_message_defi = st.empty()

import secrets
import string

def recuperer_exercices_eleve(eleve_id):
    if not eleve_id:
        return []

    resultat = (
        supabase_privee.table("series_exercices")
        .select("id, code_reprise, exercices, reponses, progression, created_at")
        .eq("eleve_id", eleve_id)
        .is_(_MC_SANS_EVALUATION, "null")
        .order("created_at", desc=True)
        .execute()
    )

    return resultat.data or []
def _mathicap_retablir_serie(serie, *, nouvelle_version=False):
    """Réhydrate tous les widgets depuis Supabase AVANT leur création Streamlit."""
    if not isinstance(serie, dict) or not isinstance(serie.get("exercices"), list):
        return False
    exercices = serie["exercices"]
    reponses = serie.get("reponses") or {}
    if not isinstance(reponses, dict):
        reponses = {}

    version = st.session_state.get("serie_version", 0) + (1 if nouvelle_version else 0)
    st.session_state["serie_version"] = version
    st.session_state["exercices_actuels"] = exercices
    st.session_state["code_actuel"] = serie.get("code_reprise")
    cle_cache = (st.session_state.get("eleve_id"), str(serie.get("code_reprise", "")).upper())
    st.session_state.setdefault("_mathicap_reponses_cache", {})[cle_cache] = dict(reponses)
    st.session_state["serie_ouverte_depuis_liste"] = True
    if serie.get("id") is not None:
        st.session_state["serie_id_actuel"] = serie["id"]

    for numero, exercice in enumerate(exercices, start=1):
        if not isinstance(exercice, dict):
            continue
        valeur = reponses.get(str(numero))
        cle_bilan_banque = f"bilan_banque_{version}_{numero}"
        cle_bilan_simple = f"bilan_simple_{version}_{numero}"
        st.session_state.pop(cle_bilan_banque, None)
        st.session_state.pop(cle_bilan_simple, None)

        if exercice.get("champs_reponse"):
            # Une série peut contenir des exercices entièrement vierges :
            # leurs anciens widgets doivent aussi être remis à zéro.
            champs_sauvegardes = (
                valeur.get("champs") or {}
                if isinstance(valeur, dict) and valeur.get("type") == "banque"
                else {}
            )
            if not isinstance(champs_sauvegardes, dict):
                champs_sauvegardes = {}
            for champ in exercice.get("champs_reponse", []):
                if not isinstance(champ, dict) or not champ.get("id"):
                    continue
                # Restaurer aussi les champs qui n'ont PAS de valeur sauvegardée :
                # sinon une ancienne valeur de widget pourrait être réutilisée.
                saisie = champs_sauvegardes.get(champ["id"], "")
                if champ.get("type") == "choix" and saisie not in champ.get("options", []):
                    saisie = "Choisir..."
                st.session_state[f"banque_{version}_{numero}_{champ['id']}"] = saisie
            if isinstance(valeur, dict) and isinstance(valeur.get("bilan"), dict):
                st.session_state[cle_bilan_banque] = valeur["bilan"]
        elif exercice.get("reponse_attendue") is not None:
            if isinstance(valeur, dict) and valeur.get("type") == "simple":
                saisie = valeur.get("valeur")
                if isinstance(valeur.get("bilan"), dict):
                    st.session_state[cle_bilan_simple] = valeur["bilan"]
            else:
                saisie = valeur
            if isinstance(saisie, (int, float)) and not isinstance(saisie, bool):
                st.session_state[f"reponse_{version}_{numero}"] = saisie
        elif not exercice.get("champs_reponse"):
            if isinstance(valeur, str):
                st.session_state[f"reponse_texte_{version}_{numero}"] = valeur
    return True


# Une actualisation complète peut restaurer la connexion en plusieurs passages :
# "exercices_actuels" peut donc déjà exister, mais valoir []. Vérifier son
# CONTENU et l'identifiant demandé, pas seulement la présence de la clé.
# Une série ouverte par son URL est relue exactement pour l'élève connecté.
def _mc_champs_a_restaurer_au_retour():
    """Vrai si Streamlit a nettoyé TOUS les widgets d'une série encore en mémoire.

    Ne tester que les réponses, jamais les clés de bilan : celles-ci peuvent
    survivre à une navigation alors que les champs de saisie ont disparu.
    Ne pas réinitialiser les widgets pendant qu'une saisie est en cours.
    """
    exercices = st.session_state.get("exercices_actuels") or []
    version = st.session_state.get("serie_version", 0)
    cles = []
    for numero, exercice in enumerate(exercices, 1):
        if not isinstance(exercice, dict):
            continue
        champs = exercice.get("champs_reponse") or []
        if champs:
            cles.extend(
                f"banque_{version}_{numero}_{champ['id']}"
                for champ in champs
                if isinstance(champ, dict) and champ.get("id")
            )
        elif exercice.get("reponse_attendue") is not None:
            cles.append(f"reponse_{version}_{numero}")
        else:
            cles.append(f"reponse_texte_{version}_{numero}")
    return bool(cles) and all(cle not in st.session_state for cle in cles)


_id_serie_url = st.query_params.get("serie_id")
_mc_retour_exercices = bool(st.session_state.get("_mc_rehydrater_champs_apres_navigation"))
_mc_widgets_supprimes = _mc_champs_a_restaurer_au_retour()
_reprise_a_effectuer = (
    not st.session_state.get("exercices_actuels")
    or (_id_serie_url is not None
        and str(st.session_state.get("serie_id_actuel")) != str(_id_serie_url))
    or _mc_retour_exercices
    or _mc_widgets_supprimes
)
if (page_mathicap == "Exercices" and st.session_state.get("eleve_id")
        and _reprise_a_effectuer):
    try:
        cible = None
        # Au retour sans « serie_id » dans l'URL, reprendre d'abord la série
        # effectivement ouverte, pas une autre simplement plus récente.
        id_a_relire = _id_serie_url
        if (id_a_relire is None and st.session_state.get("exercices_actuels")
                and (_mc_retour_exercices or _mc_widgets_supprimes)):
            id_a_relire = st.session_state.get("serie_id_actuel")
        if id_a_relire is not None:
            identifiant = str(id_a_relire)
            # IDs de la table series_exercices : BIGINT ; toujours filtrer
            # par l'élève connecté pour préserver l'isolation des comptes.
            if identifiant.isascii() and identifiant.isdigit() and 1 <= len(identifiant) <= 19:
                resultat = (
                    supabase_privee.table("series_exercices")
                    .select("id, code_reprise, exercices, reponses, progression")
                    .eq("eleve_id", st.session_state["eleve_id"])
                    .is_(_MC_SANS_EVALUATION, "null")
                    .eq("id", int(identifiant))
                    .limit(1).execute()
                )
                cible = (resultat.data or [None])[0]
        else:
            # Premier accès sans série active : reprendre la plus récente.
            lignes = recuperer_exercices_eleve(st.session_state["eleve_id"])
            cible = lignes[0] if lignes else None
        if cible is not None:
            if _mathicap_retablir_serie(cible):
                st.session_state.pop("_mc_rehydrater_champs_apres_navigation", None)
            else:
                st.session_state["erreur_reprise_series"] = True
        elif id_a_relire is not None:
            # Ne jamais ouvrir une autre série si l'ID demandé est absent.
            st.session_state["erreur_reprise_series"] = True
        else:
            st.session_state.pop("_mc_rehydrater_champs_apres_navigation", None)
    except Exception:
        st.session_state["erreur_reprise_series"] = True

# Ne garder les séries en cache que pendant la consultation de cette rubrique.
# Une visite sur les Exercices supprimera la copie, pour relire les réponses
# modifiées lors du prochain retour sur la liste.
if page_mathicap != "Mes séries":
    st.session_state.pop("_mathicap_series_pagination_cache", None)
    # Au retour après une nouvelle vérification, actualiser le bilan autonome.
    st.session_state.pop("_mc_heat_cache", None)
    st.session_state.pop("_mc_defi_historique_v1", None)

# Un seul emplacement pour rendre la série active dans sa carte, à la fin
# du script (quand les fonctions de vérification/sauvegarde sont définies).
_mc_emplacement_serie_inline = None
_mc_fiche_serie_inline = None
_mc_carte_hote_inline = None
_mc_choix_serie_inline = None

if page_mathicap == "Mes séries" and st.session_state.get("eleve_id"):
    # La rubrique « Mes séries » ouvre directement la liste enregistrée.
    try:
        _mc_nav_series_debut = time.perf_counter()
        cache_page = st.session_state.get("_mathicap_series_pagination_cache")
        valide_page = (
            isinstance(cache_page, dict)
            and cache_page.get("eleve_id") == st.session_state["eleve_id"]
            and cache_page.get("jeton") == st.session_state.get("jeton_persistant")
            and isinstance(cache_page.get("series"), list)
            and isinstance(cache_page.get("charge_le"), (int, float))
            and 0 <= time.monotonic() - cache_page["charge_le"] <= 60
        )
        cache_profil = st.session_state.pop("_mathicap_nav_series_profil_v7", None)
        valide_depuis_profil = (
            isinstance(cache_profil, dict)
            and cache_profil.get("eleve_id") == st.session_state["eleve_id"]
            and cache_profil.get("jeton") == st.session_state.get("jeton_persistant")
            and isinstance(cache_profil.get("series"), list)
            and isinstance(cache_profil.get("charge_le"), (int, float))
            and 0 <= time.monotonic() - cache_profil["charge_le"] <= 20
        )
        if valide_page:
            # Les boutons et filtres ne déclenchent pas une nouvelle lecture.
            series = cache_page["series"]
            _mc_nav_series_source = "cache de la liste"
        elif valide_depuis_profil:
            # Evite une seconde requete quand on vient directement du profil.
            series = cache_profil["series"]
            _mc_nav_series_source = "reutilisees depuis le profil"
        else:
            series = recuperer_exercices_eleve(st.session_state["eleve_id"])
            _mc_nav_series_source = "lecture Supabase"
        if not valide_page:
            # Cache réservé à cette session Streamlit et au jeton de cet élève.
            st.session_state["_mathicap_series_pagination_cache"] = {
                "eleve_id": st.session_state["eleve_id"],
                "jeton": st.session_state.get("jeton_persistant"),
                "charge_le": time.monotonic(),
                "series": series,
            }
        _mc_nav_series_ms = round((time.perf_counter() - _mc_nav_series_debut) * 1000)
        if _mc_nav_mesure:
            st.caption(
                "Mesure navigation — préparation/en-tête : "
                f"{_mc_nav_entete_ms} ms (dont session : {_mc_nav_auth_ms} ms) ; "
                f"séries ({_mc_nav_series_source}) : {_mc_nav_series_ms} ms ; "
                f"total avant affichage : {round((time.perf_counter()-_mc_nav_debut)*1000)} ms."
            )

        if not series:
            st.info("Aucune série enregistrée pour ce compte.", width=500)
        else:
            st.caption(_pluriel(len(series), "série enregistrée", "séries enregistrées")
                       + (" · la plus récente en premier." if len(series) > 1 else "."))
            ids_series = [s["id"] for s in series]

            # Préparer une fois les informations déjà sauvegardées, sans appel
            # Supabase supplémentaire. La numérotation utilise la liste complète
            # (pas la liste filtrée) : elle reste stable pendant un filtrage.
            compteurs_chapitres = {}
            fiches_series = []
            for serie in series:
                bilan_serie = _mathicap_statistiques_progression([serie])
                total = bilan_serie["exercices_total"]
                renseignes = bilan_serie["exercices_avec_reponse"]
                pourcentage = _pourcentage(renseignes, total)

                exercices_serie = serie.get("exercices") or []
                chapitres_serie = sorted({
                    exercice["mathicap_chapitre"].strip()
                    for exercice in exercices_serie
                    if isinstance(exercice, dict)
                    and isinstance(exercice.get("mathicap_chapitre"), str)
                    and exercice["mathicap_chapitre"].strip()
                }) if isinstance(exercices_serie, list) else []
                niveaux_serie = sorted({
                    exercice["mathicap_niveau"]
                    for exercice in exercices_serie
                    if isinstance(exercice, dict)
                    and type(exercice.get("mathicap_niveau")) is int
                    and 1 <= exercice["mathicap_niveau"] <= 9
                }) if isinstance(exercices_serie, list) else []

                titre_chapitre = (
                    chapitres_serie[0] if len(chapitres_serie) == 1
                    else "Plusieurs chapitres" if chapitres_serie else "Chapitre non précisé"
                )
                titres_niveaux = (
                    "Niveau " + str(niveaux_serie[0]) if len(niveaux_serie) == 1
                    else "Niveaux " + ", ".join(map(str, niveaux_serie))
                    if niveaux_serie else "Niveau non précisé"
                )
                numero_serie = compteurs_chapitres.get(titre_chapitre, 0) + 1
                compteurs_chapitres[titre_chapitre] = numero_serie

                etat_serie = (
                    "À commencer" if renseignes == 0
                    else "Tous renseignés" if total and renseignes == total
                    else "En cours"
                )
                fiches_series.append({
                    "serie": serie,
                    "chapitres": chapitres_serie,
                    "niveaux": niveaux_serie,
                    "titre_chapitre": titre_chapitre,
                    "titres_niveaux": titres_niveaux,
                    "numero": numero_serie,
                    "total": total,
                    "renseignes": renseignes,
                    "pourcentage": pourcentage,
                    "etat": etat_serie,
                    "genre": _mc_genre_serie(exercices_serie),
                })

            # Les séries sont chargées de la plus récente à la plus ancienne.
            # Les compteurs ci-dessus attribuent provisoirement S1 à la plus
            # récente. Inverser les numéros DANS CHAQUE CHAPITRE uniquement :
            # l'ancienne série devient S1, la nouvelle reçoit le numéro suivant.
            # L'ordre d'affichage reste récent -> ancien, et le bilan reçoit
            # exactement ce même numéro depuis fiche["numero"]. Après une
            # suppression, les numéros restants sont recalculés comme avant.
            for fiche in fiches_series:
                fiche["numero"] = (
                    compteurs_chapitres[fiche["titre_chapitre"]]
                    - fiche["numero"] + 1
                )

            chapitres_disponibles = sorted({
                chap for fiche in fiches_series for chap in fiche["chapitres"]
            }, key=str.casefold)
            if any(not fiche["chapitres"] for fiche in fiches_series):
                chapitres_disponibles.append("Chapitre non précisé")
            # Toujours montrer le parcours complet de 1 à 9 ; un niveau sans
            # série affichera simplement un résultat vide (aucune requête en plus).
            options_chapitres = ["Tous les chapitres", *chapitres_disponibles]
            options_niveaux = ["Tous les niveaux", *[f"Niveau {n}" for n in range(1, 10)]]
            if any(not fiche["niveaux"] for fiche in fiches_series):
                options_niveaux.append("Niveau non précisé")
            options_etats = ["Tous les avancements", "À commencer", "En cours", "Tous renseignés"]

            eleve_courant = st.session_state["eleve_id"]
            cle_tout = f"tout_selectionner_{eleve_courant}"
            cle_chapitre = f"mathicap_series_filtre_chapitre_{eleve_courant}"
            cle_niveau = f"mathicap_series_filtre_niveau_{eleve_courant}"
            cle_etat = f"mathicap_series_filtre_etat_{eleve_courant}"
            cle_taille_page = f"mathicap_series_taille_page_{eleve_courant}"
            cle_page = f"mathicap_series_page_{eleve_courant}"
            # L'emplacement (la carte ouverte) et la série réellement affichée
            # sont indépendants : changer de série ne doit pas déplacer l'écran.
            cle_serie_depliee = f"_mc_serie_depliee_{eleve_courant}"
            cle_serie_active = f"_mc_serie_active_{eleve_courant}"
            fiches_par_id = {str(f["serie"]["id"]): f for f in fiches_series}
            if st.query_params.get("vue") == "series":
                id_url = str(st.query_params.get("serie_id", ""))
                hote_url = str(st.query_params.get("ms_hote", ""))
                if id_url in fiches_par_id:
                    if not st.session_state.get(cle_serie_depliee):
                        st.session_state[cle_serie_depliee] = (
                            hote_url if hote_url in fiches_par_id else id_url
                        )
                    if not st.session_state.get(cle_serie_active):
                        st.session_state[cle_serie_active] = id_url
            id_serie_depliee = str(st.session_state.get(cle_serie_depliee, ""))
            if id_serie_depliee not in fiches_par_id:
                id_serie_depliee = ""
                st.session_state.pop(cle_serie_depliee, None)
                st.session_state.pop(cle_serie_active, None)
            id_serie_active = str(st.session_state.get(cle_serie_active, ""))
            if id_serie_depliee and id_serie_active not in fiches_par_id:
                id_serie_active = id_serie_depliee
                st.session_state[cle_serie_active] = id_serie_active

            def _mc_fermer_serie_depliee():
                # Replier masque seulement les exercices ; les réponses restent en base.
                st.session_state.pop(cle_serie_depliee, None)
                st.session_state.pop(cle_serie_active, None)
                st.query_params.pop("serie_id", None)
                st.query_params.pop("ms_hote", None)
                st.query_params["vue"] = "series"
                # Actualiser les barres de progression après les réponses saisies.
                st.session_state.pop("_mathicap_series_pagination_cache", None)

            def _mc_ouvrir_serie_depliee(fiche_cible, *, conserver_emplacement=False):
                """Relit la série enregistrée, sans réutiliser une copie périmée.

                Cette lecture par élève protège la sauvegarde et la reprise des
                nouvelles réponses, même après 60 s sur la page Mes séries.
                """
                id_cible = str(fiche_cible["serie"]["id"])
                try:
                    if not (id_cible.isascii() and id_cible.isdigit()):
                        raise ValueError("Identifiant de série invalide")
                    resultat = (supabase_privee.table("series_exercices")
                        .select("id, code_reprise, exercices, reponses, progression")
                        .eq("eleve_id", eleve_courant)
                        .is_(_MC_SANS_EVALUATION, "null")
                        .eq("id", int(id_cible))
                        .limit(1).execute())
                    enregistree = (resultat.data or [None])[0]
                    if not enregistree or not _mathicap_retablir_serie(
                            enregistree, nouvelle_version=True):
                        raise ValueError("Série indisponible")
                except Exception:
                    st.session_state["_mc_erreur_ouvrir_inline"] = (
                        "Impossible d'ouvrir cette série. Tes réponses sont conservées."
                    )
                    return False
                # Lors d'une ouverture initiale, la carte cible devient l'ancre.
                # Depuis la liste déroulante, ne déplacer ni l'ancre, ni la page.
                if (not conserver_emplacement
                        or str(st.session_state.get(cle_serie_depliee, ""))
                        not in fiches_par_id):
                    st.session_state.pop(
                        f"_mc_choix_autre_serie_{eleve_courant}_{id_cible}", None
                    )
                    st.session_state[cle_serie_depliee] = id_cible
                st.session_state[cle_serie_active] = id_cible
                st.session_state["_mc_numero_serie_cache"] = {
                    "eleve_id": eleve_courant, "id": id_cible,
                    "numero": fiche_cible["numero"],
                }
                st.session_state["afficher_series"] = True
                st.query_params["vue"] = "series"
                st.query_params["serie_id"] = id_cible
                st.query_params["ms_hote"] = str(st.session_state[cle_serie_depliee])
                return True

            def _mc_changer_serie_depliee(cle_selecteur):
                """Callback du fragment : une seule lecture, sans rerun global.

                Les filtres, la page et la carte hôte restent inchangés.
                """
                choix = str(st.session_state.get(cle_selecteur, ""))
                if choix == str(st.session_state.get(cle_serie_active, "")):
                    return
                fiche_cible = fiches_par_id.get(choix)
                if not fiche_cible or not _mc_ouvrir_serie_depliee(
                        fiche_cible, conserver_emplacement=True):
                    # Ne pas afficher une fausse sélection en cas d'échec réseau.
                    st.session_state[cle_selecteur] = str(
                        st.session_state.get(cle_serie_active, "")
                    )

            if st.session_state.pop("_mc_erreur_ouvrir_inline", None):
                st.warning("Impossible d'ouvrir cette série. Tes réponses sont conservées.")

            # Les widgets Streamlit sont recréés lors d'une actualisation complète.
            # Ne conserver dans l'URL que les préférences d'affichage ; jamais
            # d'identifiants de connexion, réponses ou données personnelles.
            parametres_series = (
                (cle_chapitre, "ms_chapitre", options_chapitres),
                (cle_niveau, "ms_niveau", options_niveaux),
                (cle_etat, "ms_avancement", options_etats),
            )
            for cle, parametre, valeurs_possibles in parametres_series:
                if cle not in st.session_state:
                    candidat = st.query_params.get(parametre)
                    st.session_state[cle] = (
                        candidat if candidat in valeurs_possibles else valeurs_possibles[0]
                    )

            if cle_taille_page not in st.session_state:
                try:
                    _taille_url = int(st.query_params.get("ms_taille", "5"))
                except (ValueError, TypeError):
                    _taille_url = 5
                st.session_state[cle_taille_page] = (
                    _taille_url if _taille_url in (5, 10, 20) else 5
                )
            if cle_page not in st.session_state:
                try:
                    st.session_state[cle_page] = max(1, int(st.query_params.get("ms_page", "1")))
                except (ValueError, TypeError):
                    st.session_state[cle_page] = 1

            def memoriser_filtres_dans_url():
                for cle, parametre, _ in parametres_series:
                    st.query_params[parametre] = st.session_state[cle]

            def effacer_selection_series():
                # Ne jamais conserver une sélection cachée sur une autre page.
                st.session_state[cle_tout] = False
                for identifiant in ids_series:
                    st.session_state.pop(f"cocher_serie_{identifiant}", None)
                st.session_state.pop("suppression_en_attente", None)

            def reinitialiser_selection_apres_filtre():
                _mc_fermer_serie_depliee()
                effacer_selection_series()
                st.session_state[cle_page] = 1
                memoriser_filtres_dans_url()
                st.query_params["ms_page"] = "1"
                st.query_params["vue"] = "series"

            def changer_taille_page():
                _mc_fermer_serie_depliee()
                effacer_selection_series()
                st.session_state[cle_page] = 1
                st.query_params["ms_taille"] = str(st.session_state[cle_taille_page])
                st.query_params["ms_page"] = "1"
                st.query_params["vue"] = "series"

            def naviguer_page(decalage):
                # Callback : exécuté avant la création du sélecteur de page.
                _mc_fermer_serie_depliee()
                st.session_state[cle_page] += decalage
                st.query_params["ms_page"] = str(st.session_state[cle_page])
                st.query_params["vue"] = "series"
                effacer_selection_series()

            for cle, choix_possibles in (
                (cle_chapitre, options_chapitres),
                (cle_niveau, options_niveaux),
                (cle_etat, options_etats),
            ):
                if st.session_state.get(cle) not in choix_possibles:
                    st.session_state[cle] = choix_possibles[0]

            # Garder le choix 5/10/20, sans l'afficher au-dessus des filtres.
            if st.session_state.get(cle_taille_page) not in (5, 10, 20):
                st.session_state[cle_taille_page] = 5

            with st.container(key="mathicap_series_filtres"):
                st.markdown(
                    '<div class="mc-series-filtres-titre">Filtrer mes séries</div>',
                    unsafe_allow_html=True,
                )
                # Un rang de 3 filtres à partir de 600 px, vertical sur smartphone.
                with st.container(key="mathicap_series_ligne_filtres"):
                    col_chapitre, col_niveau, col_etat = st.columns(
                        [2, 1.1, 1.3], gap="small"
                    )
                    with col_chapitre:
                        with st.container(key="mathicap_series_filtre_chapitre_couleur"):
                            filtre_chapitre = st.selectbox(
                                "Chapitre", options_chapitres, key=cle_chapitre,
                                on_change=reinitialiser_selection_apres_filtre,
                            )
                    with col_niveau:
                        with st.container(key="mathicap_series_filtre_niveau_couleur"):
                            filtre_niveau = st.selectbox(
                                "Niveau", options_niveaux, key=cle_niveau,
                                on_change=reinitialiser_selection_apres_filtre,
                            )
                    with col_etat:
                        with st.container(key="mathicap_series_filtre_etat_couleur"):
                            filtre_etat = st.selectbox(
                                "Avancement", options_etats, key=cle_etat,
                                on_change=reinitialiser_selection_apres_filtre,
                            )

            fiches_visibles = [
                fiche for fiche in fiches_series
                if (filtre_chapitre == "Tous les chapitres"
                    or (filtre_chapitre == "Chapitre non précisé" and not fiche["chapitres"])
                    or filtre_chapitre in fiche["chapitres"])
                and (filtre_niveau == "Tous les niveaux"
                     or (filtre_niveau == "Niveau non précisé" and not fiche["niveaux"])
                     or (filtre_niveau.startswith("Niveau ")
                         and filtre_niveau[7:].isdigit()
                         and int(filtre_niveau[7:]) in fiche["niveaux"]))
            ]
            # Le bilan et le conseil portent sur TOUTES les séries du chapitre et
            # du niveau, comme dans Ma progression (audit du 25/12/2026) : le
            # filtre « Avancement » ne trie que la liste. Avant, il retirait des
            # problèmes du calcul et pouvait conseiller à tort le niveau suivant.
            fiches_bilan = fiches_visibles
            fiches_visibles = [
                fiche for fiche in fiches_visibles
                if filtre_etat in ("Tous les avancements", fiche["etat"])
            ]
            # Projet 2 — Bilan visuel automatique en lecture seule.
            # Il respecte les filtres chapitre et niveau, AVANT la pagination.
            # Aucun score ni réponse de série n'est modifié ici.
            from mathicap_tableau_bilan import afficher_tableau_series
            try:
                # Toutes les séries (pas seulement les filtres) : la règle
                # « notion ratée à deux Défis » compare plusieurs niveaux.
                _mc_suivi_defis = _mc_defi.suivi_par_chapitre(_mc_historiques_defis())
            except Exception:
                _mc_suivi_defis = {}
            # Même largeur que les cartes de séries sur ordinateur (27/12/2026).
            with st.container(key="mathicap_series_bilan"):
                demande_ciblee = afficher_tableau_series(
                    st, supabase_privee, st.session_state["eleve_id"], fiches_bilan,
                    suivi_defis=_mc_suivi_defis,
                )
            if isinstance(demande_ciblee, dict) and demande_ciblee.get("defi_obligation"):
                st.session_state["_mc_defi_entrainement_v1"] = {
                    "eleve_id": st.session_state["eleve_id"],
                    "chapitre": demande_ciblee["chapitre"],
                    "niveau": demande_ciblee["niveau"],
                    "notions": demande_ciblee["notions"],
                    "defi_reussi": demande_ciblee.get("defi_reussi", True),
                    "obligatoires": (demande_ciblee["notions"]
                                     if demande_ciblee.get("defi_reussi", True) else []),
                    "score": demande_ciblee.get("score"),
                }
                st.session_state["afficher_series"] = False
                st.session_state["_mathicap_ouvrir_serie"] = True
                st.query_params["vue"] = "exercices"
                st.query_params.pop("serie_id", None)
                st.rerun()
            if demande_ciblee:
                # Ne pas générer sur la page Mes séries : les générateurs et
                # la sauvegarde ne sont accessibles que sur la page Exercices.
                # La série source sera relue et vérifiée après navigation.
                st.session_state["_mc_diag_entrainement_demande_v1"] = {
                    "eleve_id": st.session_state["eleve_id"],
                    **demande_ciblee,
                }
                st.session_state["afficher_series"] = False
                st.session_state["_mathicap_ouvrir_serie"] = True
                st.query_params["vue"] = "exercices"
                st.query_params.pop("serie_id", None)
                st.rerun()

            # Les filtres portent sur la liste complète. La pagination porte
            # uniquement sur l'affichage ; numéros et données restent inchangés.
            nombre_filtre = len(fiches_visibles)
            taille_page = st.session_state[cle_taille_page]
            nombre_pages = max(1, (nombre_filtre + taille_page - 1) // taille_page)
            if (type(st.session_state.get(cle_page)) is not int
                    or not 1 <= st.session_state[cle_page] <= nombre_pages):
                st.session_state[cle_page] = 1
                st.query_params["ms_page"] = "1"

            # Recalcul après les éventuels callbacks Streamlit.
            taille_page = st.session_state[cle_taille_page]
            page_actuelle = st.session_state[cle_page]
            debut_page = (page_actuelle - 1) * taille_page
            fin_page = min(debut_page + taille_page, nombre_filtre)
            fiches_visibles = fiches_visibles[debut_page:fin_page]
            ids_visibles = [fiche["serie"]["id"] for fiche in fiches_visibles]

            def cocher_toutes_series():
                _mc_clic.noter_clic()
                etat = st.session_state[cle_tout]
                for identifiant in ids_visibles:
                    st.session_state[f"cocher_serie_{identifiant}"] = etat

            def synchroniser_selection():
                _mc_clic.noter_clic()
                st.session_state[cle_tout] = bool(ids_visibles) and all(
                    st.session_state.get(f"cocher_serie_{identifiant}", False)
                    for identifiant in ids_visibles
                )

            st.checkbox(
                "Tout sélectionner les séries de cette page",
                key=cle_tout,
                on_change=cocher_toutes_series,
                disabled=not ids_visibles,
            )

            selection = [
                identifiant for identifiant in ids_visibles
                if st.session_state.get(f"cocher_serie_{identifiant}", False)
            ]

            # La commande destructive n'apparaît qu'après une sélection explicite.
            if selection:
                if _mc_clic.bouton(
                    f"Supprimer la sélection ({len(selection)})",
                    key="mathicap_supprimer_series_cochees",
                ):
                    st.session_state["suppression_en_attente"] = {
                        "mode": "selection",
                        "ids": list(selection),
                        "eleve_id": st.session_state["eleve_id"]
                    }

            demande = st.session_state.get("suppression_en_attente")

            if (
                demande
                and demande["eleve_id"] == st.session_state["eleve_id"]
            ):
                # Test d'Amor du 24/12 : la confirmation s'affichait en haut de la
                # page, invisible pour une série du milieu ou du bas. Fenêtre au
                # centre de l'écran ; la fermer annule la suppression.
                def _mc_annuler_suppression():
                    st.session_state.pop("suppression_en_attente", None)

                @st.dialog("Supprimer", on_dismiss=_mc_annuler_suppression)
                def _mc_dialogue_suppression():
                    mode = demande["mode"]

                    ids_valides = [
                        identifiant
                        for identifiant in demande["ids"]
                        if identifiant in ids_series
                    ]

                    if mode == "toutes":
                        st.warning(
                            "Attention : toutes tes séries, leurs réponses et leurs "
                            "résultats de progression seront définitivement supprimés."
                        )
                    elif ids_valides:
                        st.warning(
                            "Attention : " + ("cette série, ses réponses et ses résultats de progression seront "
                             "définitivement supprimés." if len(ids_valides) == 1 else
                             f"{len(ids_valides)} séries, leurs réponses et leurs résultats "
                             "de progression seront définitivement supprimés.")
                        )

                    if mode == "toutes" or ids_valides:
                        col_c1, col_c2 = st.columns(2)

                        with col_c1:
                            confirmer = st.button(
                                "Oui, supprimer définitivement",
                                key="confirmer_suppression_series"
                            )

                        with col_c2:
                            annuler = st.button(
                                "Annuler",
                                key="annuler_suppression_series"
                            )

                        if annuler:
                            st.session_state.pop(
                                "suppression_en_attente", None
                            )
                            st.rerun()

                        if confirmer:
                            try:
                                requete = (
                                    supabase_privee
                                    .table("series_exercices")
                                    .delete()
                                    .eq(
                                        "eleve_id",
                                        st.session_state["eleve_id"]
                                    )
                                    # « Toutes les séries » garde les évaluations.
                                    .is_(_MC_SANS_EVALUATION, "null")
                                )

                                if mode == "selection":
                                    requete = requete.in_(
                                        "id", ids_valides
                                    )

                                resultat = requete.select("id").execute()

                                ids_supprimes = {
                                    ligne["id"]
                                    for ligne in (resultat.data or [])
                                }

                                if (
                                    mode == "selection"
                                    and ids_supprimes != set(ids_valides)
                                ):
                                    st.error(
                                        "La suppression n'a pas été confirmée "
                                        "pour toutes les séries. "
                                        "Actualise la liste avant de réessayer."
                                    )
                                else:
                                    codes_supprimes = {
                                        s["code_reprise"]
                                        for s in series
                                        if s["id"] in ids_supprimes
                                    }

                                    if (mode == "toutes" or
                                            str(st.session_state.get(cle_serie_depliee, ""))
                                            in {str(i) for i in ids_supprimes}):
                                        _mc_fermer_serie_depliee()
                                    if (
                                        mode == "toutes"
                                        or st.session_state.get("code_actuel")
                                        in codes_supprimes
                                    ):
                                        st.session_state["exercices_actuels"] = []
                                        st.session_state.pop("code_actuel", None)
                                        st.session_state.pop("serie_id_actuel", None)
                                        st.query_params.pop("serie_id", None)
                                        st.session_state["serie_version"] = (
                                            st.session_state.get(
                                                "serie_version", 0
                                            ) + 1
                                        )

                                    st.session_state.pop(
                                        "suppression_en_attente", None
                                    )
                                    # Une suppression confirmée invalide la copie locale.
                                    for _cache_bilan in (
                                        "_mathicap_series_pagination_cache",
                                        "_mathicap_nav_series_profil_v7",
                                        "_mc_heat_cache",
                                    ):
                                        st.session_state.pop(_cache_bilan, None)
                                    st.session_state["afficher_series"] = True
                                    st.rerun()

                            except Exception:
                                st.error(
                                    "Impossible de supprimer les séries. "
                                    "Aucune nouvelle tentative automatique "
                                    "ne sera effectuée."
                                )

                if demande["mode"] == "toutes" or any(
                        i in ids_series for i in demande["ids"]):
                    _mc_dialogue_suppression()

            if not fiches_visibles:
                st.info("Aucune série ne correspond aux filtres choisis.", width=500)

            # Repli depuis le bas d'une série : retrouver la carte à la même
            # hauteur qu'au moment de l'ouverture (composant de hauteur nulle).
            monter_defilement_series()

            # Date et résultat de chaque série (Amor, 27/12/2026) : mêmes questions
            # comptées que dans le bilan.
            from mathicap_tableau_bilan import resultats_series_affichees
            _mc_resultats_series = resultats_series_affichees(
                st, st.session_state["eleve_id"], fiches_visibles)

            # Les numéros ont été calculés sur toutes les séries du chapitre.
            # Les filtres ne renumérotent jamais les séries affichées.
            for fiche in fiches_visibles:
                serie = fiche["serie"]
                numero_serie = fiche["numero"]
                titre_chapitre = fiche["titre_chapitre"]
                titres_niveaux = fiche["titres_niveaux"]
                total = fiche["total"]
                renseignes = fiche["renseignes"]
                pourcentage = fiche["pourcentage"]

                with st.container(border=True, key=f"mathicap_series_carte_{serie['id']}"):
                    colonne_selection, colonne_detail = st.columns(
                        [1, 9], gap="small", vertical_alignment="top"
                    )
                    with colonne_selection:
                        st.checkbox(
                            f"Sélectionner la série {numero_serie}",
                            key=f"cocher_serie_{serie['id']}",
                            label_visibility="collapsed",
                            on_change=synchroniser_selection,
                        )
                    with colonne_detail:
                        _mc_jour = _mc_defi._jour_paris(serie.get("created_at"))
                        _mc_date = (f" · {_mc_jour[8:10]}/{_mc_jour[5:7]}/{_mc_jour[:4]}"
                                    if len(_mc_jour) == 10 else "")
                        st.markdown(f"**Série {numero_serie}** · {titre_chapitre}{_mc_date}")
                        st.caption(" · ".join(filter(None, (
                            titres_niveaux, fiche.get("genre"),
                            _pluriel(total, "exercice"), fiche["etat"],
                        ))))
                        st.progress(
                            pourcentage,
                            text=(f"{renseignes}/{total} exercices avec réponse "
                                  f"({pourcentage} %)")
                        )
                        _mc_resultat = _mc_resultats_series.get(serie["id"])
                        if _mc_resultat:
                            st.markdown(
                                f"**Réussite :** {_pluriel(_mc_resultat[0], 'question')} "
                                f"sur {_mc_resultat[1]} "
                                f"({_pourcentage(*_mc_resultat)} %)")
                        with st.container(
                            horizontal=True,
                            horizontal_alignment="left",
                            gap="small",
                            key=f"mathicap_series_actions_{serie['id']}",
                        ):
                            serie_est_depliee = (str(serie["id"]) == id_serie_depliee)
                            if not serie_est_depliee and _mc_clic.bouton(
                                "Ouvrir",
                                key=f"reprendre_serie_{serie['id']}",
                                type="primary",
                            ):
                                if _mc_ouvrir_serie_depliee(fiche):
                                    st.rerun()
                            if serie_est_depliee:
                                st.button(
                                    "Replier la série",
                                    key=f"mathicap_replier_carte_{serie['id']}",
                                    on_click=_mc_fermer_serie_depliee,
                                )

                            if _mc_clic.bouton(
                                "Supprimer",
                                key=f"supprimer_serie_{serie['id']}",
                                type="secondary",
                            ):
                                # Réutiliser le même dialogue de confirmation
                                # et le même traitement Supabase que la sélection multiple.
                                st.session_state["suppression_en_attente"] = {
                                    "mode": "selection",
                                    "ids": [serie["id"]],
                                    "eleve_id": st.session_state["eleve_id"],
                                }
                                st.rerun()

                    # Sous l'en-tête de la fiche : un seul contenu de série à la fois.
                    if str(serie["id"]) == id_serie_depliee:
                        # La carte courante reste l'emplacement des exercices,
                        # même lorsque le sélecteur affiche une autre série.
                        fiche_affichee = fiches_par_id[id_serie_active]
                        st.session_state["_mc_numero_serie_cache"] = {
                            "eleve_id": eleve_courant,
                            "id": id_serie_active,
                            "numero": fiche_affichee["numero"],
                        }
                        autres = sorted(
                            (f for f in fiches_series
                             if f["niveaux"] == fiche_affichee["niveaux"]),
                            key=lambda f: (f["titre_chapitre"], f["numero"]),
                        )
                        _mc_choix_serie_inline = None
                        if len(autres) > 1:
                            # La clé appartient à la carte d'origine et ne change
                            # jamais pendant les sélections dans le fragment.
                            selecteur = (f"_mc_choix_autre_serie_"
                                         f"{eleve_courant}_{serie['id']}")
                            _mc_choix_serie_inline = {
                                "options": [str(f["serie"]["id"]) for f in autres],
                                "libelles": {
                                    str(f["serie"]["id"]): f"Série {f['numero']}"
                                    for f in autres
                                },
                                "cle": selecteur,
                                "cle_active": cle_serie_active,
                                "id_actuel": id_serie_active,
                                "changer": _mc_changer_serie_depliee,
                            }
                        _mc_fiche_serie_inline = fiche_affichee
                        _mc_carte_hote_inline = str(serie["id"])
                        _mc_emplacement_serie_inline = st.empty()

            # Taille de page hors du cadre de filtres et hors de la barre de navigation.
            # Le sélecteur reste utilisable avec les mêmes clés/callbacks, sans
            # ajouter de requête Supabase ni changer la sélection de séries.
            with st.container(key="mathicap_series_taille_bas"):
                # Deux colonnes ciblées par le CSS : elles tiennent le libellé
                # immédiatement à gauche du sélecteur, à l'extrémité droite.
                col_taille_libelle, col_taille_choix = st.columns(
                    [1, 1], gap="small", vertical_alignment="center"
                )
                with col_taille_libelle:
                    st.html('<span class="mc-series-taille-label">Séries par page</span>')
                with col_taille_choix:
                    st.selectbox(
                        "Séries par page", (5, 10, 20),
                        key=cle_taille_page, on_change=changer_taille_page,
                        label_visibility="collapsed", width=80,
                    )

            # Barre de navigation pleine largeur, avec page centrée entre les boutons.
            # Aucun accès Supabase : seul l'index de la page change.
            if nombre_pages > 1:
                with st.container(key="mathicap_series_pagination_bas"):
                    nav_precedent, nav_numero, nav_suivant = st.columns(
                        [1, 1, 1], gap="small", vertical_alignment="center"
                    )
                    with nav_precedent:
                        st.button(
                            "← Précédent", key="mathicap_series_page_precedente",
                            disabled=page_actuelle <= 1,
                            on_click=naviguer_page, args=(-1,),
                        )
                    with nav_numero:
                        st.html(
                            f'<span class="mc-series-numero-page">'
                            f'Page {page_actuelle} / {nombre_pages}</span>'
                        )
                    with nav_suivant:
                        st.button(
                            "Suivant →", key="mathicap_series_page_suivante",
                            disabled=page_actuelle >= nombre_pages,
                            on_click=naviguer_page, args=(1,),
                        )

    except Exception:
        st.error("Impossible de récupérer tes exercices.")

# Sur « Mes séries », les générateurs restent inactifs (demande_generation=False).
# Ne pas arrêter le script : les fonctions de sauvegarde et le composant
# d'affichage sont définis plus bas et servent à la série dépliée.


def generer_code_reprise():
    caracteres = string.ascii_uppercase + string.digits
    return "".join(
        secrets.choice(caracteres) for _ in range(16)
    )
    
def sauvegarder_serie(exercices):
    if not st.session_state.get("eleve_id"):
        raise ValueError("Connecte-toi pour sauvegarder tes exercices.")
         
    code = generer_code_reprise()
    # N6-N9 : nouvelle règle des premières réponses, nouvelles séries seulement.
    _mc_problemes.marquer_exercices(exercices)
    try:
        resultat = supabase_privee.table("series_exercices").insert({
            "eleve_id": st.session_state.get("eleve_id"),
            "code_reprise": code,
            "exercices": exercices,
            "reponses": {_MC_DIAG_MARQUEUR: True},
            "progression": 0
        }).execute()
        donnees = resultat.data or []
        if not donnees:
            raise RuntimeError("La création de la série n'a pas été confirmée.")
        st.session_state["serie_id_actuel"] = donnees[0].get("id")
        # Test d'Amor du 24/12 : Mes séries gardait la carte ouverte lors
        # d'une visite précédente et rouvrait cette ancienne série, qui
        # remplaçait la nouvelle série ou le nouveau Défi de la page Exercices.
        st.session_state.pop(f"_mc_serie_depliee_{st.session_state['eleve_id']}", None)
        st.session_state.pop(f"_mc_serie_active_{st.session_state['eleve_id']}", None)
        st.session_state.setdefault("_mathicap_reponses_cache", {})[(
            st.session_state["eleve_id"], code.upper()
        )] = {_MC_DIAG_MARQUEUR: True}
        return code
    except Exception as e:
        raise RuntimeError(
            f"Erreur Supabase : {type(e).__name__}"
        ) from None

def recuperer_serie(code):
    eleve_id = st.session_state.get("eleve_id")

    if not eleve_id:
        return None

    resultat = (
        supabase_privee.table("series_exercices")
        .select("code_reprise, exercices, reponses, progression")
        .eq("code_reprise", code.strip().upper())
        .eq("eleve_id", eleve_id)
        .is_(_MC_SANS_EVALUATION, "null")
        .limit(1)
        .execute()
    )

    if resultat.data:
        return resultat.data[0]

    return None

# Révision de sauvegarde stockée dans le JSON de la série : évite les écritures
# concurrentes entre onglets ou sessions, sans modifier la structure Supabase.
_MC_REVISION_SAUVEGARDE = "__mc_revision_sauvegarde_v1"


def sauvegarder_reponse(code, numero, reponse, *, champ_id=None):
    """Écriture optimiste sans écraser une version plus récente de la série.

    Chaque écriture conserve toutes les autres réponses. Le callback d'un champ
    de banque ne modifie QUE ce champ : il ne reconstitue jamais les autres
    champs depuis les widgets Streamlit (potentiellement absents du navigateur).

    Le contrôle de révision dans la clause WHERE est atomique dans Postgres :
    deux onglets ne peuvent pas écraser mutuellement leur JSON complet. Si un
    autre onglet a écrit, on relit la dernière version avant de réessayer.
    """
    eleve_id = st.session_state.get("eleve_id")
    if not eleve_id or not isinstance(code, str) or not code.strip():
        return False
    code_normalise = code.strip().upper()
    cle = (eleve_id, code_normalise)
    cache = st.session_state.setdefault("_mathicap_reponses_cache", {})
    if cle not in cache:
        serie = recuperer_serie(code_normalise)
        if not serie or not isinstance(serie.get("reponses"), dict):
            return False
        cache[cle] = deepcopy(serie["reponses"])

    if not isinstance(cache[cle], dict):
        return False
    numero_cle = str(numero)
    reponse_origine = deepcopy(cache[cle].get(numero_cle))

    for tentative in range(4):
        if tentative == 0:
            base = deepcopy(cache[cle])
        else:
            serie = recuperer_serie(code_normalise)
            if not serie or not isinstance(serie.get("reponses"), dict):
                return False
            base = deepcopy(serie["reponses"])

        actuel = base.get(numero_cle)
        if champ_id is not None:
            if not isinstance(numero, int) or numero < 1 or not isinstance(champ_id, str):
                return False
            # Ne pas modifier le même champ si un autre onglet l'a changé depuis
            # l'ouverture de cette version (la mise à jour ne serait pas fiable).
            avant = (reponse_origine or {}).get("champs", {}) if isinstance(reponse_origine, dict) else {}
            maintenant = (actuel or {}).get("champs", {}) if isinstance(actuel, dict) else {}
            if not isinstance(avant, dict) or not isinstance(maintenant, dict):
                return False
            if maintenant.get(champ_id, "") != avant.get(champ_id, "") and maintenant.get(champ_id, "") != reponse:
                return False
            if actuel is not None and (not isinstance(actuel, dict) or actuel.get("type") != "banque"):
                return False
            valeur = deepcopy(actuel) if isinstance(actuel, dict) else {"type": "banque", "champs": {}}
            champs = deepcopy(valeur.get("champs") or {})
            if not isinstance(champs, dict):
                return False
            champs[champ_id] = reponse
            valeur["champs"] = champs
            valeur.pop("bilan", None)  # Re-vérification nécessaire après modification.
        else:
            # Pour un contrôle complet ou une variante, on refuse d'écraser
            # une version du MÊME exercice modifiée depuis son chargement.
            if actuel != reponse_origine and actuel != reponse:
                return False
            if (isinstance(reponse, dict) and reponse.get("type") == "banque"
                    and isinstance(actuel, dict) and actuel.get("type") == "banque"):
                champs_avant = actuel.get("champs") or {}
                champs_nouveaux = reponse.get("champs") or {}
                if not isinstance(champs_avant, dict) or not isinstance(champs_nouveaux, dict):
                    return False
                # Défense complémentaire : un rerun n'a pas le droit de
                # remplacer silencieusement une valeur saisie par un vide.
                if any(
                    str(val).strip() not in ("", "Choisir...")
                    and str(champs_nouveaux.get(cid, "")).strip() in ("", "Choisir...")
                    for cid, val in champs_avant.items()
                ):
                    return False
            valeur = deepcopy(reponse)

        nouvelles = deepcopy(base)
        nouvelles[numero_cle] = valeur
        revision_avant = base.get(_MC_REVISION_SAUVEGARDE)
        nouvelles[_MC_REVISION_SAUVEGARDE] = uuid4().hex
        requete = (
            supabase_privee.table("series_exercices")
            .update({"reponses": nouvelles})
            .eq("code_reprise", code_normalise)
            .eq("eleve_id", eleve_id)
        )
        if isinstance(revision_avant, str) and revision_avant:
            requete = requete.eq("reponses->>__mc_revision_sauvegarde_v1", revision_avant)
        else:
            requete = requete.is_("reponses->>__mc_revision_sauvegarde_v1", "null")
        resultat = requete.select("reponses").execute()
        lignes = resultat.data or []
        if lignes:
            reponses_confirmees = lignes[0].get("reponses")
            if not isinstance(reponses_confirmees, dict):
                return False
            cache[cle] = deepcopy(reponses_confirmees)
            return True
        # Aucune ligne : une écriture concurrente a pu prendre la priorité.
        # Réessayer depuis le serveur, jamais avec l'ancien JSON.
    return False
    
# Projet pédagogique 1 : entraînement supplémentaire lié à l'exercice initial.
# Stockage sous une clé réservée du JSON « reponses » de la série : aucune
# nouvelle table Supabase, et aucune modification des scores initiaux.
_MC_SIM_CLE = "__mathicap_similaires_v1"
_MC_SIM_MODELES = {
    'P7-01': 'generer_modele_p7_fete',
    'P7-02': 'generer_modele_p7_cartes',
    'P7-03': 'generer_modele_p7_badminton',
    'P7-04': 'generer_modele_p7_jeu_video',
    'P7-05': 'generer_modele_p7_dessin',
    'P7-M01': 'generer_modele_p7_sciences',
    'P7-M02': 'generer_modele_p7_patisserie',
    'P7-M03': 'generer_modele_p7_enigmes',
    'P7-M04': 'generer_modele_p7_photos',
    'P7-M05': 'generer_modele_p7_velo',
    'P7-M06': 'generer_modele_p7_fete',
    'P7-M07': 'generer_modele_p7_cartes',
    'P7-M08': 'generer_modele_p7_badminton',
    'P7-M09': 'generer_modele_p7_jeu_video',
    'P7-M10': 'generer_modele_p7_dessin',
    'P7-M11': 'generer_modele_p7_tables_dessin',
    'P7-M12': 'generer_modele_p7_planetarium',
    'P7-M13': 'generer_modele_p7_robotique',
    'P7-M14': 'generer_modele_p7_collecte_solidaire',
    'P7-M15': 'generer_modele_p7_repetitions',
    'P7-M16': 'generer_modele_p7_plantations',
    'P7-M17': 'generer_modele_p7_echecs',
    'P7-M18': 'generer_modele_p7_fresque',
    'P7-M19': 'generer_modele_p7_carnets_transport',
    'P7-M20': 'generer_modele_p7_course_solidaire',
    'P7-M21': 'generer_modele_p7_refuge',
    'P7-M22': 'generer_modele_p7_defi_lecture',
    'P7-M23': 'generer_modele_p7_couture',
    'P7-M24': 'generer_modele_p7_casiers',
    'P7-M25': 'generer_modele_p7_carte_orientation',
    'P7-M26': 'generer_modele_p7_aquarium',
    'P8-01': 'generer_modele_p8_clubs',
    'P8-02': 'generer_modele_p8_manga',
    'P8-03': 'generer_modele_p8_jeu_video',
    'P8-04': 'generer_modele_p8_robotique',
    'P8-05': 'generer_modele_p8_jeu_piste',
    'P8-M01': 'generer_modele_p8_clubs',
    'P8-M02': 'generer_modele_p8_manga',
    'P8-M03': 'generer_modele_p8_jeu_video',
    'P8-M04': 'generer_modele_p8_robotique',
    'P8-M05': 'generer_modele_p8_jeu_piste',
    'P8-M06': 'generer_modele_p8_kits',
    'P8-M07': 'generer_modele_p8_eau',
    'P8-M08': 'generer_modele_p8_parcours',
    'P8-M09': 'generer_modele_p8_boissons',
    'P8-M10': 'generer_modele_p8_transport',
    'P8-M11': 'generer_modele_p8_m11',
    'P8-M12': 'generer_modele_p8_m12',
    'P8-M13': 'generer_modele_p8_m13',
    'P8-M14': 'generer_modele_p8_m14',
    'P8-M15': 'generer_modele_p8_m15',
    'P8-M16': 'generer_modele_p8_m16',
    'P8-M17': 'generer_modele_p8_m17',
    'P8-M18': 'generer_modele_p8_m18',
    'P8-M19': 'generer_modele_p8_m19',
    'P8-M20': 'generer_modele_p8_m20',
    'P8-M22': 'generer_modele_p8_m22',
    'P8-M23': 'generer_modele_p8_m23',
    'P8-M24': 'generer_modele_p8_m24',
    'P8-M25': 'generer_modele_p8_m25',
    'P8-M26': 'generer_modele_p8_m26_portails',
    'P9-01': 'generer_modele_p9_potager',
    'P9-02': 'generer_modele_p9_tournoi',
    'P9-03': 'generer_modele_p9_festival',
    'P9-04': 'generer_modele_p9_cristaux',
    'P9-05': 'generer_modele_p9_bibliotheque',
    'P9-M01': 'generer_modele_p9_potager',
    'P9-M02': 'generer_modele_p9_tournoi',
    'P9-M03': 'generer_modele_p9_festival',
    'P9-M04': 'generer_modele_p9_cristaux',
    'P9-M05': 'generer_modele_p9_bibliotheque',
    'P9-M06': 'generer_modele_p9_spectacle',
    'P9-M07': 'generer_modele_p9_recyclage',
    'P9-M08': 'generer_modele_p9_salles',
    'P9-M09': 'generer_modele_p9_drones',
    'P9-M10': 'generer_modele_p9_mosaique',
    'P9-M11': 'generer_modele_p9_m11',
    'P9-M12': 'generer_modele_p9_m12',
    'P9-M13': 'generer_modele_p9_m13',
    'P9-M14': 'generer_modele_p9_m14',
    'P9-M15': 'generer_modele_p9_m15',
    'P9-M16': 'generer_modele_p9_m16',
    'P9-M17': 'generer_modele_p9_m17',
    'P9-M18': 'generer_modele_p9_m18',
    'P9-M19': 'generer_modele_p9_m19',
    'P9-M20': 'generer_modele_p9_m20',
    'P9-M21': 'generer_modele_p9_m21',
    'P9-M22': 'generer_modele_p9_m22',
    'P9-M23': 'generer_modele_p9_m23',
    'P9-M24': 'generer_modele_p9_m24',
    'P9-M25': 'generer_modele_p9_m25',
    # 25/12/2026 : problèmes N9 variés (banque_n9_varies).
    **{f'P9-M{i}': f'generer_modele_p9_m{i}' for i in range(26, 39)},
}


def _mc_sim_limite(exercice):
    """Limite par exercice initial, fondée sur son niveau ENREGISTRÉ.

    Indépendante des réglages du formulaire qui préparent la prochaine série.
    Une métadonnée absente ou invalide n'autorise aucune nouvelle variante.
    """
    niveau = exercice.get("mathicap_niveau") if isinstance(exercice, dict) else None
    if type(niveau) is not int or not 1 <= niveau <= 9:
        return 0
    return 4 if niveau <= 6 else 2


def _mc_sim_suffixe(indice):
    """0 → a, 25 → z, 26 → aa ; les limites sont contrôlées à la génération."""
    if type(indice) is not int or indice < 0:
        raise ValueError("Indice de variante invalide")
    lettres = ""
    indice += 1
    while indice:
        indice, reste = divmod(indice - 1, 26)
        lettres = chr(ord("a") + reste) + lettres
    return lettres


def _mc_sim_cache_reponses():
    """Cache déjà chargé lors de l'ouverture de la série ; lecture de secours unique."""
    code = st.session_state.get("code_actuel")
    eleve_id = st.session_state.get("eleve_id")
    if not eleve_id or not isinstance(code, str) or not code.strip():
        return None
    cache = st.session_state.setdefault("_mathicap_reponses_cache", {})
    cle = (eleve_id, code.strip().upper())
    if cle not in cache:
        try:
            serie = recuperer_serie(code)
            if not serie:
                return None
            cache[cle] = dict(serie.get("reponses") or {})
        except Exception:
            return None
    return cache[cle]


def _mc_diag_enregistrer(numero, evenement, exercice, reponses=None):
    """Première action avant toute aide ; échec fermé pour les nouvelles séries.

    Ne modifie JAMAIS le dernier bilan, les réponses ou les scores de MathiCap.
    Les séries historiques ne sont pas requalifiées rétroactivement.
    """
    cache = _mc_sim_cache_reponses()
    if cache is None and st.session_state.get("eleve_id") and st.session_state.get("code_actuel"):
        st.session_state["mc_diag_erreur_premier_evenement"] = True
        return False  # Impossible de savoir si la série est suivie : échec fermé.
    if not isinstance(cache, dict) or cache.get(_MC_DIAG_MARQUEUR) is not True:
        return True
    try:
        resultat = enregistrer_premier_evenement(
            supabase_privee,
            st.session_state.get("eleve_id"),
            st.session_state.get("code_actuel"),
            numero, evenement, exercice, reponses,
        )
        from mathicap_tableau_bilan import avant_correction_admis
        if avant_correction_admis(exercice):
            # Premières réponses comptées case par case (N1-N5, puis N6-N9) :
            # les messages « ne sera pas comptée » seraient faux.
            # À chaque vérification incomplète, pas seulement la première, tant
            # que la correction n'est pas ouverte (audit du 25/12/2026).
            fiches = cache.get("__mc_premieres_reponses_v1")
            fiche = fiches.get(str(numero)) if isinstance(fiches, dict) else None
            ferme = isinstance(fiche, dict) and fiche.get("correction") is True
            bilan = (premier_bilan(exercice, reponses or {})
                     if evenement == "verification" else None)
            if (bilan and not bilan["complet"] and not ferme
                    and exercice.get("mathicap_niveau") >= 6):
                st.session_state["mc_diag_message_dernier"] = (
                    "Problème à terminer : il comptera quand toutes les cases "
                    "seront remplies et vérifiées.")
        elif isinstance(resultat, dict) and resultat.get("nouveau"):
            if resultat.get("autonome"):
                st.session_state["mc_diag_message_dernier"] = (
                    "Premier résultat autonome conservé pour le futur diagnostic."
                )
            elif resultat.get("statut") == "correction":
                st.session_state["mc_diag_message_dernier"] = (
                    "Correction consultée : cette tentative ne sera pas comptée "
                    "comme autonome."
                )
            else:
                st.session_state["mc_diag_message_dernier"] = (
                    "Vérification partielle : cette tentative ne sera pas "
                    "comptée comme autonome."
                )
        if evenement == "verification":
            # Tout de suite, sous le bon problème : le début de la page est déjà
            # affiché, le message sortait sinon au clic suivant (audit du
            # 25/12/2026). La correction passe par un rappel : lue ensuite.
            message = st.session_state.pop("mc_diag_message_dernier", None)
            if message:
                st.toast(message, duration=6)
        return True
    except Exception:
        st.session_state["mc_diag_erreur_premier_evenement"] = True
        return False


def _mc_diag_bascule_correction(cle, identifiant):
    """N'ouvre pas une correction neuve si sa consultation ne peut être tracée."""
    if not st.session_state.get(cle, False) and identifiant.startswith("origine_"):
        try:
            numero = int(identifiant.split("_", 1)[1])
            exercice = st.session_state.get("exercices_actuels", [])[numero - 1]
        except (ValueError, IndexError, TypeError):
            st.session_state["mc_diag_erreur_premier_evenement"] = True
            return
        _mc_noter_premieres_reponses(numero, exercice, correction=True)
        if not _mc_diag_enregistrer(numero, "correction", exercice):
            return
    _mc_correction_basculer(cle)


def _mc_noter_premieres_reponses(numero, exercice, saisies=None, *, correction=False):
    """N1-N5 (décisions d'Amor du 20/12/2026) : première réponse de chaque case.

    À chaque vérification, une case remplie pour la première fois est notée
    (une réponse déjà notée n'est jamais remplacée). Au premier clic sur
    « Voir la correction », les cases encore absentes sont notées telles
    quelles (vide ou illisible) et la fiche est fermée : plus rien ne change.
    Un échec d'écriture n'empêche ni la vérification ni la correction.
    """
    from mathicap_tableau_bilan import (CLE_PREMIERES_REPONSES,
                                        noter_premieres_reponses)
    sauvegardes = _mc_sim_cache_reponses()
    if not isinstance(sauvegardes, dict) or sauvegardes.get(_MC_DIAG_MARQUEUR) is not True:
        return
    if saisies is None:
        reponse = sauvegardes.get(str(numero))
        saisies = reponse.get("champs") if isinstance(reponse, dict) else None
    toutes = noter_premieres_reponses(
        sauvegardes.get(CLE_PREMIERES_REPONSES), numero, exercice, saisies,
        correction=correction)
    if toutes is None:
        return
    try:
        sauvegarder_reponse(st.session_state.get("code_actuel"),
                            CLE_PREMIERES_REPONSES, toutes)
    except Exception:
        pass


def _mc_sim_variantes():
    sauvegardes = _mc_sim_cache_reponses()
    if not isinstance(sauvegardes, dict):
        return {}
    variantes = sauvegardes.get(_MC_SIM_CLE)
    return variantes if isinstance(variantes, dict) else {}


def _mc_sim_ecrire_variantes(variantes):
    code = st.session_state.get("code_actuel")
    if not isinstance(variantes, dict) or not code:
        return False
    try:
        ok = sauvegarder_reponse(code, _MC_SIM_CLE, variantes)
    except Exception:
        ok = False
    if not ok:
        st.session_state["erreur_sauvegarde"] = True
    return ok


def _mc_sac_tirage():
    """Sac de tirage en rotation de l'élève (N1 et N2 par compétence), gardé
    dans sa session : chaque compétence et chaque modèle sortent à tour de
    rôle (test d'Amor du 16/12/2026 : tirage déséquilibré)."""
    try:
        return st.session_state.setdefault("mathicap_sac_tirage", {})
    except Exception:
        return None


def _mc_questions_vues(chapitre, niveau):
    """Questions déjà posées à l'élève à ce niveau du chapitre (N1-N5).

    Lues dans ses séries enregistrées ; ensemble vide si la lecture échoue.
    """
    eleve_id = st.session_state.get("eleve_id")
    if not eleve_id or not 1 <= niveau <= 5:
        return set()
    try:
        resultat = (
            supabase_privee.table("series_exercices")
            .select("exercices")
            .eq("eleve_id", eleve_id)
            .is_(_MC_SANS_EVALUATION, "null")
            .order("created_at", desc=True)
            .limit(300)
            .execute()
        )
    except Exception:
        return set()
    vues = set()
    for ligne in resultat.data or []:
        exercices = ligne.get("exercices") if isinstance(ligne, dict) else None
        for ex in exercices if isinstance(exercices, list) else []:
            if (isinstance(ex, dict)
                    and ex.get("mathicap_chapitre") == chapitre
                    and ex.get("mathicap_niveau") == niveau):
                vues |= _mc_banque_n1_n6.questions_de(ex)
    return vues


def _mc_comptes_tirage(chapitre, niveau):
    """{compétence (N1-N2) ou sous-chapitre (N3-N5): exercices déjà tirés}.

    Lu dans les séries enregistrées de l'élève, pour un tirage à tour de rôle
    qui survit aux reconnexions (test d'Amor du 21/12/2026). None si la
    lecture échoue : le tirage reprend alors le sac de la session.
    """
    eleve_id = st.session_state.get("eleve_id")
    if not eleve_id:
        return None
    try:
        resultat = (
            supabase_privee.table("series_exercices")
            .select("exercices")
            .eq("eleve_id", eleve_id)
            .is_(_MC_SANS_EVALUATION, "null")
            .order("created_at", desc=True)
            .limit(300)
            .execute()
        )
    except Exception:
        return None
    comptes = {}
    for ligne in resultat.data or []:
        exercices = ligne.get("exercices") if isinstance(ligne, dict) else None
        for ex in exercices if isinstance(exercices, list) else []:
            if (not isinstance(ex, dict)
                    or ex.get("mathicap_chapitre") != chapitre
                    or ex.get("mathicap_niveau") != niveau):
                continue
            cle = ex.get("mathicap_competence") if niveau <= 2 else ex.get("mathicap_partie")
            if isinstance(cle, str) and cle:
                comptes[cle] = comptes.get(cle, 0) + 1
    return comptes


def _mc_series_recentes():
    """Séries de l'élève, de la plus récente à la plus ancienne ([] si échec)."""
    eleve_id = st.session_state.get("eleve_id")
    if not eleve_id:
        return []
    try:
        return (supabase_privee.table("series_exercices")
                .select("exercices, reponses").eq("eleve_id", eleve_id)
                .is_(_MC_SANS_EVALUATION, "null")
                .order("created_at", desc=True).limit(300).execute().data or [])
    except Exception:
        return []


def _mc_comptes_notions(chapitre, niveau):
    """{notion: questions déjà tirées} au niveau, d'après l'historique (exercices
    mélangés du 23/12/2026 : tour de rôle question par question)."""
    eleve_id = st.session_state.get("eleve_id")
    if not eleve_id:
        return None
    try:
        resultat = (
            supabase_privee.table("series_exercices")
            .select("exercices, reponses")
            .eq("eleve_id", eleve_id)
            .is_(_MC_SANS_EVALUATION, "null")
            .order("created_at", desc=True)
            .limit(300)
            .execute()
        )
    except Exception:
        return None
    from mathicap_tableau_bilan import CLE_PREMIERES_REPONSES
    exercices = []
    for ligne in resultat.data or []:
        if not isinstance(ligne, dict):
            continue
        reponses = ligne.get("reponses") if isinstance(ligne.get("reponses"), dict) else {}
        premieres = reponses.get(CLE_PREMIERES_REPONSES)
        premieres = premieres if isinstance(premieres, dict) else {}
        for rang, ex in enumerate(ligne.get("exercices") or [], 1):
            # Test d'Amor du 23/12 : seules les notions vraiment travaillées
            # (exercice vérifié) comptent ; un exercice tiré mais pas fait ne
            # repousse pas sa notion à la fin du tour.
            if (isinstance(ex, dict) and ex.get("mathicap_chapitre") == chapitre
                    and str(rang) in premieres):
                exercices.append(ex)
    return _mc_melange.compter_notions(exercices, niveau, chapitre)


def _mc_sim_modele_supporte(exercice):
    """Pas d'inférence hasardeuse pour les séries sans métadonnées de notion."""
    if not isinstance(exercice, dict):
        return False
    chapitre = exercice.get("mathicap_chapitre")
    niveau = exercice.get("mathicap_niveau")
    if not isinstance(chapitre, str) or type(niveau) is not int or not 1 <= niveau <= 9:
        return False
    # Chapitres qui ont une fiche : leurs modèles sont vérifiés.
    if chapitre not in _mc_chapitres.CHAPITRES:
        return False
    if niveau >= 7:
        return exercice.get("id") in _MC_SIM_MODELES
    if _mc_melange.est_melange(exercice):
        return True
    partie = exercice.get("mathicap_partie")
    return bool(
        isinstance(partie, str)
        and partie in CHAPITRES_MATHICAP.get(chapitre, ())
    )


def _mc_sim_generer_meme_notion(exercice, enonces_a_eviter):
    """Même chapitre, sous-notion et niveau, sans IA ni résultat non vérifiable."""
    if not _mc_sim_modele_supporte(exercice):
        return None
    chapitre = exercice["mathicap_chapitre"]
    niveau = exercice["mathicap_niveau"]
    niveau_local = (niveau - 1) % 3 + 1
    categorie = (
        "Mes automatismes" if niveau <= 3 else
        "Je m'entraîne" if niveau <= 6 else "Je résous des problèmes"
    )
    for _ in range(10):
        try:
            if _mc_melange.est_melange(exercice):
                # Exercice mélangé : le similaire reprend les mêmes 4 notions.
                partie = _mc_melange.PARTIE_MELANGE
                nouvelle = _mc_melange.exercice_sur(
                    niveau, exercice[_mc_melange.MARQUEUR].get("notions") or [],
                    _mc_sac_tirage(), chapitre=chapitre)
                if isinstance(nouvelle, dict):
                    nouvelle.pop("mathicap_partie", None)
            elif niveau == 1 and exercice.get("mathicap_competence") in _mc_banque_n1_competences.COMPETENCES_N1:
                # N1 : l'exercice similaire garde la même compétence.
                partie = exercice["mathicap_partie"]
                nouvelle = _mc_banque_n1_competences.generer_competence(
                    exercice["mathicap_competence"], _mc_sac_tirage())
            elif niveau == 2 and exercice.get("mathicap_competence") in _mc_banque_n2_competences.COMPETENCES_N2:
                # N2 (16/12/2026) : l'exercice similaire garde la même compétence.
                partie = exercice["mathicap_partie"]
                nouvelle = _mc_banque_n2_competences.generer_competence(
                    exercice["mathicap_competence"], _mc_sac_tirage())
            elif niveau <= 6:
                partie = exercice["mathicap_partie"]
                nouvelle = generer_exercice(chapitre, partie, niveau_local, categorie)
            else:
                nom_modele = _MC_SIM_MODELES[exercice["id"]]
                nouvelle = getattr(_mc_banque_priorites, nom_modele)()
                partie = exercice.get("mathicap_partie", "Priorités opératoires")
            if not isinstance(nouvelle, dict):
                continue
            enonce = nouvelle.get("enonce")
            correction = nouvelle.get("correction")
            champs = nouvelle.get("champs_reponse") or []
            if not isinstance(enonce, str) or not enonce.strip():
                continue
            if not isinstance(correction, str) or not correction.strip():
                continue
            if "Exercices à développer" in enonce or "Correction non disponible" in correction:
                continue
            if nouvelle.get("reponse_attendue") is None and not champs:
                # Certains problèmes ouverts sont valides : correction manuelle.
                if niveau <= 6:
                    continue
            if enonce.strip() in enonces_a_eviter:
                continue
            nouvelle["mathicap_chapitre"] = chapitre
            nouvelle["mathicap_partie"] = partie
            nouvelle["mathicap_niveau"] = niveau
            return nouvelle
        except (ValueError, TypeError, KeyError, AttributeError):
            continue
    return None


def _mc_sim_cle_widget(identifiant, fin=""):
    """Identité de la série ET de la variante : éviter les collisions entre élèves."""
    code = st.session_state.get("code_actuel") or "sans_serie"
    version = st.session_state.get("serie_version", 0)
    return f"mc_sim_{code}_{version}_{identifiant}_{fin}"


def _mc_sim_saisies(identifiant, exercice):
    if exercice.get("reponse_attendue") is not None:
        return {"type": "simple", "valeur": st.session_state.get(_mc_sim_cle_widget(identifiant, "nombre"))}
    champs = exercice.get("champs_reponse") or []
    if champs:
        return {
            "type": "banque",
            "champs": {
                champ["id"]: st.session_state.get(_mc_sim_cle_widget(identifiant, champ["id"]), "")
                for champ in champs if isinstance(champ, dict) and champ.get("id")
            },
        }
    return {"type": "texte", "valeur": st.session_state.get(_mc_sim_cle_widget(identifiant, "texte"), "")}


def _mc_sim_mettre_a_jour_reponse(numero, identifiant, bilan=None):
    variantes = deepcopy(_mc_sim_variantes())
    groupe = variantes.get(str(numero), [])
    if not isinstance(groupe, list):
        return False
    ligne = next((v for v in groupe if isinstance(v, dict) and v.get("identifiant") == identifiant), None)
    if ligne is None:
        return False
    reponse = _mc_sim_saisies(identifiant, ligne["exercice"])
    ligne["reponse"] = reponse
    if bilan is not None:
        ligne["bilan"] = bilan
        if not isinstance(ligne.get("premiere_verification"), dict):
            ligne["premiere_verification"] = deepcopy(bilan)
    else:
        # Modifier la saisie invalide la DERNIÈRE vérification, mais pas la première.
        ligne["bilan"] = None
        st.session_state[_mc_sim_cle_widget(identifiant, "resultats_visibles")] = False
    return _mc_sim_ecrire_variantes(variantes)


def _mc_sim_evaluer(exercice, reponse):
    """Score d'une variante : même règle que l'exercice principal (mathicap_saisie)."""
    attendu = exercice.get("reponse_attendue")
    if attendu is not None:
        valeur = reponse.get("valeur") if isinstance(reponse, dict) else None
        statut, nombre = lire_nombre(valeur)
        if statut != "valide":
            return None
        return {"bonnes": int(abs(nombre - float(attendu)) < 1e-6), "total": 1}
    champs = exercice.get("champs_reponse") or []
    if not champs or not isinstance(reponse, dict):
        return None
    saisies = reponse.get("champs") or {}
    if not isinstance(saisies, dict):
        return None
    bilan = bilan_champs(champs, saisies)
    if not bilan or bilan["invalides"]:
        # Une saisie illisible n'est jamais comptée : l'élève la corrige d'abord.
        return None
    return {"bonnes": bilan["bonnes"], "total": bilan["total"]}


def _mc_sim_statuts_par_question(exercice, reponse):
    """Détail visuel des questions évaluables, sans changer le calcul du score.

    Restitue la vérification à partir des réponses sauvegardées, y compris
    après actualisation. Les réponses rédigées sont volontairement exclues.
    Règle commune aux exercices principaux et similaires (mathicap_saisie).
    """
    champs = exercice.get("champs_reponse") or []
    saisies = reponse.get("champs") if isinstance(reponse, dict) else None
    if not isinstance(saisies, dict):
        return []
    return _mc_retours_par_question(champs, saisies)


def _mc_retours_par_question(champs, saisies):
    """[(libellé, statut, précision)] : UNE ligne par question.

    Deux cases jumelles (quotient, reste) donnent une seule ligne, juste
    seulement si les deux cases sont justes ; si une seule est fausse, la
    précision la nomme (demande d'Amor du 3/12/2026).
    """
    par_id = {id(c): s for c, s in statuts_champs(champs, saisies)}
    retours = []
    for groupe in _mc_groupes_questions(champs):
        if not all(id(c) in par_id for c in groupe):
            continue
        statuts = [par_id[id(c)] for c in groupe]
        if len(groupe) == 1:
            retours.append((groupe[0].get("libelle", "Question"), statuts[0], ""))
            continue
        numero = groupe[0].get("question", "")
        libelles = [str(c.get("libelle", "")) for c in groupe]
        if all(l.endswith(f"du calcul {numero}") for l in libelles):
            libelle = f"Calcul {numero} (quotient et reste)"
        else:
            suite = " et ".join(l[:1].lower() + l[1:] for l in libelles[1:])
            libelle = f"Question {numero} ({libelles[0][:1].lower() + libelles[0][1:]} et {suite})"
        statut = statut_groupe(statuts)
        precision = ""
        faux = [l for l, s in zip(libelles, statuts) if s is False]
        if statut is False and len(faux) < len(groupe):
            nom = faux[0].split(" du calcul")[0]
            precision = f"La case « {nom} » est fausse."
        retours.append((libelle, statut, precision))
    return retours


def _mc_typographie(texte):
    """Affichage seulement : espace insécable avant « ? ! ; : ».

    Le point d'interrogation ne tombe plus seul en début de ligne. Le texte
    enregistré de l'exercice (banque, séries sauvegardées) reste inchangé.
    """
    return re.sub(r" ([?!;:])", "\u00a0\\1", str(texte))


def _mc_afficher_saisies_invalides(champs_invalides):
    """Saisie illisible : rien n'est vérifié ni enregistré, l'élève corrige."""
    lignes = "\n".join(
        f"- **{champ.get('libelle', 'Réponse')}** : {message_saisie_invalide(champ, motif)}"
        for champ, motif in champs_invalides
    )
    st.warning("Rien n'a été compté :\n\n" + lignes)


def _mc_afficher_retour_question(libelle, statut, precision=""):
    """Une ligne aérée, cohérente pour l'exercice initial et ses variantes.

    Le retour orange conserve la règle de correction existante : bon choix
    d'offre mais calculs justificatifs incorrects. Aucun score n'est modifié.
    """
    rendus = {
        True: ("✓", "Bonne réponse !", "juste"),
        False: ("✗", "Essaie encore.", "faux"),
        None: ("–", "Réponse manquante.", "manquant"),
        "choix_justification": (
            "⚠", "Bon choix, mais certains calculs sont faux ou incomplets. Vérifie-les.",
            "partiel",
        ),
        INVALIDE: ("!", MESSAGE_FORMAT, "manquant"),
    }
    symbole, message, css = rendus[statut]
    st.markdown(
        f'<div class="mc-retour-question">'
        f'<span class="mc-retour-symbole">{symbole}</span> '
        f'{escape(str(libelle))} : '
        f'<span class="mc-retour-{css}">{escape(message)}</span>'
        + (f' {escape(precision)}' if precision else '')
        + '</div>',
        unsafe_allow_html=True,
    )



def _mc_afficher_bilan_uniforme(bilan, *, reponse_redigee=False):
    """Affichage unique du bilan, pour exercice initial et variantes.

    Ne recalcule ni ne modifie les réponses, le score ou leur sauvegarde.
    """
    if not isinstance(bilan, dict):
        return
    try:
        bonnes = int(bilan.get("bonnes", 0))
        total = int(bilan.get("total", 0))
    except (TypeError, ValueError):
        return
    if total <= 0:
        return
    accord = "bonne réponse" if bonnes == 1 else "bonnes réponses"
    message = f"Résultat : {bonnes} {accord} sur {total}."
    couleur = "#16803c" if bonnes == total else "#17609c"
    st.markdown(
        f'<span style="color:{couleur};font-weight:500">{message}</span>',
        unsafe_allow_html=True,
    )
    if reponse_redigee:
        st.caption("La réponse rédigée n'est pas évaluée automatiquement.")

def _mc_sim_premier_bilan_original(numero):
    """Adaptation du message sans altérer le score initial."""
    version = st.session_state.get("serie_version", 0)
    bilan = st.session_state.get(f"bilan_simple_{version}_{numero}")
    if not isinstance(bilan, dict):
        bilan = st.session_state.get(f"bilan_banque_{version}_{numero}")
    if not isinstance(bilan, dict):
        cache = _mc_sim_cache_reponses() or {}
        reponse = cache.get(str(numero)) if isinstance(cache, dict) else None
        if isinstance(reponse, dict):
            bilan = reponse.get("bilan")
    return bilan if isinstance(bilan, dict) else None


# Bouton commun aux exercices initiaux et aux variantes : même comportement
# « Voir / Masquer la correction » dans tout MathiCap. Le simple affichage d'une
# ancienne variante ne doit JAMAIS dévoiler sa correction automatiquement.
def _mc_statuts_defi(numero, exercice):
    """Résultat compté du Défi : premières réponses (règle N1-N5 du 20/12)."""
    from mathicap_tableau_bilan import CLE_PREMIERES_REPONSES, repartition_avant_correction
    cache = _mc_sim_cache_reponses()
    toutes = cache.get(CLE_PREMIERES_REPONSES) if isinstance(cache, dict) else None
    fiche = toutes.get(str(numero)) if isinstance(toutes, dict) else None
    champs = fiche.get("champs") if isinstance(fiche, dict) else None
    if not isinstance(champs, dict):
        return None
    repartition = repartition_avant_correction(exercice, champs)
    return [bool(r) for r in repartition] if repartition else None


def _mc_afficher_fin_entrainement_defi(numero):
    """Entraînement qui suit un Défi : message quand tous les exercices sont
    évalués (réussi si chacun a 3/4 au moins, sinon notions à revoir).
    Notification courte une fois, puis message sous le dernier exercice."""
    exercices = st.session_state.get("exercices_actuels") or []
    statuts = [_mc_statuts_defi(i, ex) for i, ex in enumerate(exercices, 1)]
    fin = _mc_defi.fin_entrainement(exercices, statuts)
    if not fin:
        return
    if "disponible demain." in fin["message"]:
        # Le Défi n'est « pour demain » que s'il a déjà été passé aujourd'hui
        # (même phrase que Mes séries : mathicap_defi.phrase_nouveau_defi).
        try:
            info = exercices[0].get(_mc_defi.MARQUEUR_ENTRAINEMENT) or {}
            if not _mc_defi_deja_fait_aujourdhui(
                    exercices[0].get("mathicap_chapitre"), info.get("niveau")):
                fin = _mc_defi.fin_entrainement(exercices, statuts, defi_aujourdhui=False)
        except Exception:
            pass
    message = fin["message"]
    try:
        info = exercices[0].get(_mc_defi.MARQUEUR_ENTRAINEMENT) or {}
        if "Pour valider le niveau, réussis un nouveau Défi" in message and (
                _mc_series_suffisent(
                    exercices[0].get("mathicap_chapitre"), info.get("niveau"))):
            # Même décision que Mes séries : les séries suffisent déjà.
            debut = message.split("Pour valider le niveau, réussis un nouveau Défi")[0]
            message = debut.split("Ton Défi (")[0] + _mc_defi.phrase_series_suffisent(
                info.get("niveau"))
    except Exception:
        pass
    icone = "🎉" if fin["reussi"] else "💪"
    cle = f"mc_defi_fin_notifiee_{st.session_state.get('code_actuel')}"
    if not st.session_state.get(cle):
        st.session_state[cle] = True
        st.toast(message, icon=icone, duration=5)
    if numero == len(exercices):
        if fin["reussi"]:
            st.success(message, icon=icone)
        else:
            st.info(message, icon=icone)
        # Test d'Amor du 24/12 : toujours un bouton pour continuer après un
        # entraînement en partie raté.
        if (fin.get("obligatoires") or fin["a_revoir"]) and st.button(
            "Refaire un entraînement sur " + (
                "cette notion" if len(fin.get("obligatoires") or fin["a_revoir"]) == 1
                else "ces notions"),
            key=f"mc_defi_refaire_{st.session_state.get('serie_version', 0)}",
        ):
            info = exercices[0].get(_mc_defi.MARQUEUR_ENTRAINEMENT) or {}
            if fin.get("obligatoires"):
                commande = {"notions": list(fin["obligatoires"]), "defi_reussi": True,
                            "obligatoires": list(fin["obligatoires"])}
            else:
                # Défi rattrapable : on garde son score pour valider le niveau.
                commande = {"notions": [n for n in fin["a_revoir"] if n != "cette notion"]
                            or list(info.get("notions") or []),
                            "defi_reussi": bool(info.get("defi_reussi")),
                            "score": ([info.get("defi_bonnes"), info.get("defi_total")]
                                      if info.get("defi_bonnes") is not None else None)}
            st.session_state["_mc_defi_entrainement_v1"] = dict(
                commande, eleve_id=st.session_state.get("eleve_id"),
                chapitre=exercices[0].get("mathicap_chapitre"),
                niveau=info.get("niveau"))
            st.rerun()


def _mc_afficher_resultat_defi(numero, exercice):
    statuts = _mc_statuts_defi(numero, exercice)
    if statuts is None:
        return
    r = _mc_defi.resultat(exercice, statuts)
    niveau = exercice.get("mathicap_niveau")
    chapitre = exercice.get("mathicap_chapitre")
    oblig = (_mc_obligations_defi(chapitre, niveau, r["ratees"]) if r["reussi"]
             else {"deux_fois": [], "restantes": []})
    restantes = oblig["restantes"]
    if r["reussi"] and restantes:
        message = (f"Défi réussi : {r['bonnes']}/{r['total']}. "
                   + _mc_defi.message_deux_fois(niveau, restantes))
        autres = [n for n in r["ratees"] if n not in restantes]
        if autres:
            message += " À surveiller : " + ", ".join(f"« {n} »" for n in autres) + "."
        st.warning(message)
    elif r["reussi"]:
        message = f"Défi réussi : {r['bonnes']}/{r['total']}. Tu peux passer au niveau {niveau + 1}."
        if oblig["deux_fois"]:
            message += (" " + ", ".join(f"« {n} »" for n in oblig["deux_fois"])
                        + " : ratée à deux Défis, puis réussie à l'entraînement. Bravo !")
        autres = [n for n in r["ratees"] if n not in oblig["deux_fois"]]
        if autres:
            message += " À surveiller : " + ", ".join(f"« {n} »" for n in autres) + "."
        st.success(message)
    else:
        try:
            etat = _mc_etat_defi(chapitre, niveau, r)
        except Exception:
            etat = None
        noms = ", ".join(f"« {n} »" for n in r["ratees"])
        if _mc_defi.rattrapable(r["bonnes"], r["total"]):
            # Défi rattrapé (validé par Amor le 23/12/2026).
            st.info(
                f"Pas encore : {r['bonnes']}/{r['total']}. Tu es tout près ! "
                f"Entraîne-toi sur {noms} : si tu réussis chaque notion "
                "(3 bonnes réponses sur 4 au moins), ton niveau "
                f"{niveau} sera validé.")
        elif etat and etat["a_reussir"]:
            # 2e échec de suite au même niveau (choix 3a du 23/12/2026).
            st.info(f"Pas encore : {r['bonnes']}/{r['total']}. "
                    + _mc_defi.message_trop_tot(etat["a_reussir"]))
        else:
            st.info(
                f"Pas encore : {r['bonnes']}/{r['total']}. Pas d'inquiétude : le Défi "
                f"te montre ce qu'il reste à travailler. Entraîne-toi sur {noms}. "
                + (_mc_defi.phrase_series_suffisent(niveau)
                   if _mc_series_suffisent(chapitre, niveau)
                   else _mc_defi.phrase_nouveau_defi(niveau, True)))
    if r["ratees"] and st.button(
        "M'entraîner sur ces notions (facultatif)" if r["reussi"] and not restantes
        else "M'entraîner sur ces notions",
        key=f"mc_defi_entrainement_{st.session_state.get('serie_version', 0)}_{numero}",
    ):
        st.session_state["_mc_defi_entrainement_v1"] = {
            "eleve_id": st.session_state.get("eleve_id"),
            "chapitre": chapitre, "niveau": niveau, "notions": list(r["ratees"]),
            "defi_reussi": bool(r["reussi"]), "obligatoires": list(restantes),
            "score": [r["bonnes"], r["total"]],
        }
        st.rerun()  # Toute la page : la série est créée hors du fragment.


def _mc_correction_basculer(cle):
    st.session_state[cle] = not bool(st.session_state.get(cle, False))


def _mc_correction_deployable(identifiant):
    code = st.session_state.get("code_actuel") or "sans_serie"
    version = st.session_state.get("serie_version", 0)
    cle = f"mc_correction_visible_{code}_{version}_{identifiant}"
    visible = bool(st.session_state.get(cle, False))
    etiquette = "▾ Masquer la correction" if visible else "▸ Voir la correction"
    st.button(
        etiquette,
        key=f"mc_correction_bouton_{code}_{version}_{identifiant}",
        type="tertiary",
        on_click=_mc_diag_bascule_correction,
        args=(cle, identifiant),
    )
    return visible


MESSAGE_CASES_JUMELLES = (
    "Ces 2 cases comptent pour une seule réponse : "
    "la question est juste si les deux sont justes."
)


def _mc_note_jumelles(champs, champ, colonnes_jumelles):
    """Courte note sous le PREMIER couple de cases jumelles de l'exercice
    (une seule fois), quand ses deux cases sont affichées."""
    premiere = next((c.get("jumelle") for c in champs
                     if isinstance(c, dict) and c.get("jumelle")), None)
    if champ.get("jumelle") == premiere and not colonnes_jumelles.get(premiere):
        st.caption(MESSAGE_CASES_JUMELLES)


def _mc_case_jumelle_probleme(champs, champ, cle, colonnes_jumelles, on_change, args):
    """Problème : quotient et reste sur une même ligne, libellé au-dessus de
    chaque case (lisible sur petit écran), sous le titre « Question n »."""
    if champ["jumelle"] not in colonnes_jumelles:
        colonnes_jumelles[champ["jumelle"]] = list(
            st.columns(2, gap="small", vertical_alignment="bottom", wrap=False)
        )
    with colonnes_jumelles[champ["jumelle"]].pop(0):
        st.text_input(
            str(champ.get("libelle", "Réponse")), placeholder="Réponse",
            key=cle, on_change=on_change, args=args,
        )
    _mc_note_jumelles(champs, champ, colonnes_jumelles)


def _mc_plan_en_ligne(exercice, est_distributivite):
    """Plan « une question, puis sa case », ou None pour l'affichage habituel."""
    if est_distributivite or exercice.get("reponse_attendue") is not None:
        return None
    champs = exercice.get("champs_reponse")
    if (isinstance(champs, list) and len(champs) == 2
            and all(isinstance(c, dict) and c.get("type") == "nombre" for c in champs)
            and {str(c.get("libelle", "")).strip().lower() for c in champs}
            == {"quotient", "reste"}):
        return None  # Division euclidienne : deux cases côte à côte, inchangé.
    return plan_questions_en_ligne(exercice.get("enonce"), champs)


def _mc_afficher_entete_en_ligne(plan):
    """Introduction puis consigne de brouillon, avant la première question."""
    texte = plan["introduction"]
    if plan["consigne"]:
        # Un seul bloc : l'espacement habituel entre paragraphes est conservé.
        texte = f'{texte}\n\n{plan["consigne"]}'
    st.write(_mc_typographie(texte))


def _mc_sequence_champs(champs, plan):
    """(index, champ, None) pour chaque case ; (None, None, étape) pour un texte.

    Sans plan, l'ordre et le rendu restent exactement ceux d'avant.
    """
    if not plan:
        for index, champ in enumerate(champs):
            yield index, champ, None
        return
    for etape in plan["etapes"]:
        if etape[0] == "texte":
            yield None, None, etape
        else:
            yield None, None, etape[:3]
            for index in etape[3]:
                yield index, champs[index], None


def _mc_afficher_etape_en_ligne(etape, rappel):
    if etape[0] == "texte":
        st.write(_mc_typographie(etape[1]))
    else:
        _, numero_question, texte = etape
        with st.container(key=f"mc_question_en_ligne_{rappel}_{numero_question}"):
            st.markdown(f"**{numero_question}.** {_mc_typographie(texte)}")


def _mc_reponse_courte_sur_ligne(etiquette, cle, rappel, on_change, args,
                                   type_champ="nombre", options=None, seule=False):
    """Une seule rangée label/réponse, responsive, sans changer la clé du widget.

    seule=True : la question est déjà écrite juste au-dessus ; la case est
    affichée seule (l'étiquette reste lue par les lecteurs d'écran).
    """
    if seule:
        with st.container(key=f"mc_reponse_seule_{rappel}"):
            if type_champ == "choix":
                st.selectbox(
                    etiquette, ["Choisir..."] + list(options or []),
                    label_visibility="collapsed", key=cle,
                    on_change=on_change, args=args,
                )
            else:
                st.text_input(
                    etiquette, label_visibility="collapsed", placeholder="Réponse",
                    key=cle, on_change=on_change, args=args,
                )
        return
    with st.container(key=f"mc_reponse_ligne_{rappel}"):
        col_question, col_reponse = st.columns(
            [1.8, 1], gap="small", vertical_alignment="center", wrap=False
        )
        with col_question:
            st.write(etiquette)
        with col_reponse:
            if type_champ == "choix":
                st.selectbox(
                    etiquette, ["Choisir..."] + list(options or []),
                    label_visibility="collapsed", key=cle,
                    on_change=on_change, args=args,
                )
            else:
                st.text_input(
                    etiquette, label_visibility="collapsed", placeholder="Réponse",
                    key=cle, on_change=on_change, args=args,
                )


def _mc_sim_commande_supprimer_en_haut(numero, identifiant):
    """Suppression de la dernière variante seulement, avec confirmation et sauvegarde."""
    cle_confirmation = _mc_sim_cle_widget(f"origine_{numero}", "confirmation_suppression")
    if st.button(
        f"Supprimer {identifiant}",
        key=_mc_sim_cle_widget(identifiant, "demander_suppression"),
        type="tertiary",
        help=f"Supprimer l'exercice supplémentaire {identifiant}",
    ):
        st.session_state[cle_confirmation] = identifiant
        st.rerun(scope="fragment")


def _mc_sim_confirmation_supprimer(numero, identifiant):
    """Formulaire de confirmation sur pleine largeur, sous la ligne de titre."""
    cle_confirmation = _mc_sim_cle_widget(f"origine_{numero}", "confirmation_suppression")
    if st.session_state.get(cle_confirmation) == identifiant:
        st.caption(
            f"Supprimer définitivement l'exercice {identifiant} et ses réponses ? "
            "Les exercices précédents seront conservés."
        )
        col_oui, col_non = st.columns([1, 1], gap="small")
        with col_oui:
            confirmer = st.button(
                "Oui, supprimer",
                key=_mc_sim_cle_widget(identifiant, "confirmer_suppression"),
            )
        with col_non:
            annuler = st.button(
                "Annuler",
                key=_mc_sim_cle_widget(identifiant, "annuler_suppression"),
            )
        if annuler:
            st.session_state.pop(cle_confirmation, None)
            st.rerun(scope="fragment")
        if confirmer:
            if _mc_sim_supprimer_derniere(numero, identifiant):
                st.session_state.pop(cle_confirmation, None)
                st.session_state["_mc_sim_widget_a_nettoyer"] = _mc_sim_cle_widget(identifiant)
                st.toast(f"Exercice {identifiant} supprimé.", duration=3)
                st.rerun(scope="fragment")
            else:
                st.error("Suppression non enregistrée. Rien n'a été retiré.")


def _mc_calculs_en_ligne(exercice):
    """Exercice de calculs en ligne (distributivité, banque N1-N6) : chaque
    calcul s'affiche à côté de sa case. Renvoie (consigne, lignes) ou None.

    Reconnu à sa forme : champs `calcul_1`…`calcul_n` et énoncé fait d'une
    consigne suivie d'exactement un calcul par champ (séparés par une ligne vide).
    """
    champs = exercice.get("champs_reponse") if isinstance(exercice, dict) else None
    if not champs or not all(
        isinstance(c, dict) and str(c.get("id", "")).startswith("calcul_") for c in champs
    ):
        return None
    morceaux = str(exercice.get("enonce", "")).split("\n\n")
    # Deux cases jumelles (quotient, reste) partagent la même ligne de calcul.
    if len(morceaux) != len(_mc_groupes_questions(champs)) + 1:
        return None
    return morceaux[0], morceaux[1:]


def _mc_ligne_calcul(lignes_calcul, champ, index):
    """Ligne affichée à côté d'une case : celle de sa question."""
    numero = champ.get("question")
    if type(numero) is int and 1 <= numero <= len(lignes_calcul):
        return lignes_calcul[numero - 1]
    return lignes_calcul[index] if index < len(lignes_calcul) else ""


def _mc_sim_afficher_variante(numero, variante, afficher_titre=True, derniere=False):
    identifiant = variante["identifiant"]
    exercice = variante["exercice"]
    reponse = variante.get("reponse") if isinstance(variante.get("reponse"), dict) else {}
    with st.container(border=False, key=f"mathicap_similaire_carte_{numero}_{identifiant}"):
        calculs_en_ligne = _mc_calculs_en_ligne(exercice)
        est_distributivite = calculs_en_ligne is not None
        # Titre et consigne forment une unité visuelle à espacement maîtrisé.
        # Les champs et actions restent en dehors : aucune clé Streamlit modifiée.
        with st.container(border=False, key=f"mc_sim_entete_{identifiant}"):
            # Ne répéter aucun titre lorsque l'expander affiche déjà
            # « Exercice 1a — résultat · Appuyer pour revoir ».
            if afficher_titre:
                if derniere:
                    with st.container(key=f"mc_sim_titre_actions_{identifiant}"):
                        col_titre, col_action = st.columns(
                            [3, 1], gap="small", vertical_alignment="center", wrap=False
                        )
                        with col_titre:
                            st.markdown(
                                '<div class="mc-sim-heading">'
                                f'<strong>Exercice {escape(str(identifiant))}</strong>'
                                '<span> · Entraînement supplémentaire</span>'
                                '</div>',
                                unsafe_allow_html=True,
                            )
                        with col_action:
                            _mc_sim_commande_supprimer_en_haut(numero, identifiant)
                        # Confirmation toujours hors de la colonne étroite du bouton.
                        _mc_sim_confirmation_supprimer(numero, identifiant)
                else:
                    st.markdown(
                        '<div class="mc-sim-heading">'
                        f'<strong>Exercice {escape(str(identifiant))}</strong>'
                        '<span> · Entraînement supplémentaire</span>'
                        '</div>',
                        unsafe_allow_html=True,
                    )
            plan_en_ligne = _mc_plan_en_ligne(exercice, est_distributivite)
            if est_distributivite:
                consigne_calculs, lignes_calcul = calculs_en_ligne
                st.write(consigne_calculs)
            elif plan_en_ligne:
                _mc_afficher_entete_en_ligne(plan_en_ligne)
            else:
                st.write(_mc_typographie(exercice.get("enonce", "")))
        if exercice.get("reponse_attendue") is not None:
            cle = _mc_sim_cle_widget(identifiant, "nombre")
            if cle not in st.session_state:
                valeur = reponse.get("valeur") if reponse.get("type") == "simple" else None
                st.session_state[cle] = valeur if type(valeur) in (int, float) else None
            col_texte, col_saisie = st.columns(
                [1.4, 1], gap="small", vertical_alignment="top", wrap=False
            )
            with col_texte:
                st.write("Ta réponse :")
            with col_saisie:
                st.number_input(
                    "Ta réponse :", label_visibility="collapsed", value=None,
                    step=0.01 if isinstance(exercice["reponse_attendue"], float) else 1,
                    key=cle, on_change=_mc_sim_mettre_a_jour_reponse,
                    args=(numero, identifiant),
                )
        elif exercice.get("champs_reponse"):
            champs = exercice["champs_reponse"]
            valeurs = reponse.get("champs") if reponse.get("type") == "banque" else {}
            if not isinstance(valeurs, dict):
                valeurs = {}
            division_euclidienne = (
                len(champs) == 2
                and all(c.get("type") == "nombre" for c in champs)
                and {str(c.get("libelle", "")).strip().lower() for c in champs}
                == {"quotient", "reste"}
            )
            if division_euclidienne:
                colonnes_division = st.columns([1.0, 1.0], gap="small", wrap=False)

            # Regrouper visuellement les sous-réponses d'une même question
            # sans changer leur clé ni leur mode d'enregistrement.
            comptes_questions = {}
            for element in champs:
                numero_question = str(element.get("question", ""))
                comptes_questions[numero_question] = comptes_questions.get(numero_question, 0) + 1
            questions_groupees = {
                q for q, n in comptes_questions.items() if n > 1 and q
            }
            colonnes_jumelles = {}
            for index, champ, etape in _mc_sequence_champs(champs, plan_en_ligne):
                if etape is not None:
                    _mc_afficher_etape_en_ligne(etape, f"variante_{identifiant}")
                    continue
                cle = _mc_sim_cle_widget(identifiant, champ["id"])
                if cle not in st.session_state:
                    valeur = valeurs.get(champ["id"], "")
                    if champ.get("type") == "choix" and valeur not in (
                        ["Choisir..."] + champ.get("options", [])
                    ):
                        valeur = "Choisir..."
                    st.session_state[cle] = valeur
                numero_question = str(champ.get("question", ""))
                if not est_distributivite and not division_euclidienne and numero_question in questions_groupees:
                    if not plan_en_ligne and (
                        index == 0 or str(champs[index - 1].get("question", "")) != numero_question
                    ):
                        st.markdown(
                            f'<div class="mc-sous-question-titre">Question {escape(numero_question)}</div>',
                            unsafe_allow_html=True,
                        )
                    etiquette = str(champ.get("libelle", "Réponse"))
                else:
                    etiquette = f"Question {champ.get('question', '')} — {champ.get('libelle', 'Réponse')}"
                callback = _mc_sim_mettre_a_jour_reponse
                arguments = (numero, identifiant)
                if champ.get("type") == "nombre":
                    if est_distributivite and champ.get("jumelle"):
                        # Division euclidienne : quotient et reste côte à côte,
                        # sur la ligne de leur calcul (une seule question).
                        if champ["jumelle"] not in colonnes_jumelles:
                            col_calcul, col_q, col_r = st.columns(
                                [1.2, 0.6, 0.6], gap="small", vertical_alignment="top", wrap=False
                            )
                            with col_calcul:
                                st.write(_mc_ligne_calcul(lignes_calcul, champ, index))
                            colonnes_jumelles[champ["jumelle"]] = [col_q, col_r]
                        with colonnes_jumelles[champ["jumelle"]].pop(0):
                            st.text_input(
                                etiquette, label_visibility="collapsed",
                                placeholder=str(champ.get("libelle", "Réponse")).split(" ")[0],
                                key=cle, on_change=callback, args=arguments,
                            )
                        _mc_note_jumelles(champs, champ, colonnes_jumelles)
                    elif champ.get("jumelle"):
                        _mc_case_jumelle_probleme(champs, champ, cle, colonnes_jumelles,
                                                  callback, arguments)
                    elif est_distributivite and index < len(champs):
                        col_calcul, col_reponse = st.columns(
                            [1.4, 1], gap="small", vertical_alignment="top", wrap=False
                        )
                        with col_calcul:
                            st.write(_mc_ligne_calcul(lignes_calcul, champ, index))
                        with col_reponse:
                            st.text_input(
                                etiquette, label_visibility="collapsed", placeholder="Réponse",
                                key=cle, on_change=callback, args=arguments,
                            )
                    elif division_euclidienne:
                        with colonnes_division[index]:
                            st.text_input(
                                champ["libelle"], placeholder="Réponse",
                                key=cle, on_change=callback, args=arguments,
                            )
                    else:
                        _mc_reponse_courte_sur_ligne(
                            etiquette, cle, f"variante_{identifiant}_{index}",
                            callback, arguments,
                            seule=bool(plan_en_ligne) and numero_question not in questions_groupees,
                        )
                elif champ.get("type") == "choix":
                    _mc_reponse_courte_sur_ligne(
                        etiquette, cle, f"variante_{identifiant}_{index}",
                        callback, arguments, type_champ="choix",
                        options=champ.get("options", []),
                        seule=bool(plan_en_ligne) and numero_question not in questions_groupees,
                    )
                elif champ.get("type") == "texte_libre":
                    with st.container(key=f"mathicap_reponse_texte_{identifiant}_{index}"):
                        st.text_area(
                            etiquette, height=90, key=cle,
                            placeholder="Réponse rédigée · non notée automatiquement",
                            on_change=callback, args=arguments,
                        )
        else:
            cle = _mc_sim_cle_widget(identifiant, "texte")
            if cle not in st.session_state:
                st.session_state[cle] = reponse.get("valeur", "") if reponse.get("type") == "texte" else ""
            st.text_area(
                "Ta réponse", key=cle, height=130,
                on_change=_mc_sim_mettre_a_jour_reponse,
                args=(numero, identifiant),
            )

        # L'étiquette du bouton suit le nombre de questions évaluables.
        attendu_unique = exercice.get("reponse_attendue") is not None
        questions_evaluables = sum(
            1 for champ in (exercice.get("champs_reponse") or [])
            if isinstance(champ, dict) and champ.get("type") != "texte_libre"
        )
        une_seule_reponse = attendu_unique or questions_evaluables == 1
        with st.container(key=f"mc_sim_controle_{identifiant}"):
            cle_btn = _mc_sim_cle_widget(identifiant, "verifier")
            cle_resultats = _mc_sim_cle_widget(identifiant, "resultats_visibles")
            if cle_resultats not in st.session_state:
                # Les vérifications sauvegardées restent consultables après actualisation.
                st.session_state[cle_resultats] = isinstance(variante.get("bilan"), dict)
            with st.container(key=f"mc_sim_verification_{identifiant}"):
                verifier_clique = st.button(
                    "Vérifier ma réponse" if une_seule_reponse else "Vérifier mes réponses",
                    key=cle_btn,
                )
            masquer_resultats = bool(
                verifier_clique
                and st.session_state[cle_resultats]
                and isinstance(variante.get("bilan"), dict)
            )
            if masquer_resultats:
                # Deuxième clic : masquer uniquement l'affichage. Ne rien réévaluer,
                # ne supprimer ni la réponse ni le bilan déjà enregistré.
                st.session_state[cle_resultats] = False
            if verifier_clique and not masquer_resultats:
                donnees = _mc_sim_saisies(identifiant, exercice)
                valeurs = ([donnees.get("valeur")]
                          if donnees.get("type") != "banque" else
                          list((donnees.get("champs") or {}).values()))
                invalides = (saisies_invalides(exercice.get("champs_reponse"), donnees.get("champs"))
                             if donnees.get("type") == "banque" else [])
                if not any(v is not None and str(v).strip() not in ("", "Choisir...") for v in valeurs):
                    st.warning("Saisis d'abord au moins une réponse.")
                elif invalides:
                    # Même règle que l'exercice principal : rien n'est compté.
                    st.session_state[cle_resultats] = False
                    _mc_afficher_saisies_invalides(invalides)
                else:
                    nouveau_bilan = _mc_sim_evaluer(exercice, donnees)
                    if nouveau_bilan is None:
                        # Réponse rédigée, corrigée manuellement : conserver la saisie.
                        if _mc_sim_mettre_a_jour_reponse(numero, identifiant):
                            # Le bouton de variante suivante est rendu AVANT cette vérification.
                            # Relancer seulement le fragment pour réévaluer son état dès la
                            # sauvegarde, sans réinitialiser la page ni ses réponses.
                            st.rerun(scope="fragment")
                        else:
                            st.error("Réponse non sauvegardée.")
                    elif _mc_sim_mettre_a_jour_reponse(numero, identifiant, nouveau_bilan):
                        # Le premier clic affiche le bilan ; le suivant le masquera.
                        st.session_state[cle_resultats] = True
                        st.toast("Réponses vérifiées et bilan enregistré.", duration=3)
                        st.rerun(scope="fragment")
                    else:
                        st.error("Vérification non sauvegardée. Réessaie.")

            # Le résultat reste visible après rerun et après actualisation.
            bilan = variante.get("bilan")
            if (st.session_state.get(cle_resultats, False)
                    and isinstance(bilan, dict) and bilan.get("total", 0) > 0):
                total = bilan["total"]
                bonnes = bilan.get("bonnes", 0)
                if total > 1:
                    with st.container(key=f"mc_sim_details_{identifiant}"):
                        for libelle, correcte, precision in _mc_sim_statuts_par_question(exercice, reponse):
                            _mc_afficher_retour_question(libelle, correcte, precision)
                _mc_afficher_bilan_uniforme(
                    bilan,
                    reponse_redigee=any(
                        isinstance(c, dict) and c.get("type") == "texte_libre"
                        for c in (exercice.get("champs_reponse") or [])
                    ),
                )
        # Une correction reste masquée, y compris quand la variante devient
        # un exercice antérieur replié après la création de 2b/3b…
        if _mc_correction_deployable(identifiant):
            with st.container(key=f"mc_correction_texte_sim_{identifiant}"):
                st.markdown(str(exercice.get("correction", "")).replace("\n", "  \n"))


def _mc_sim_supprimer_derniere(numero, identifiant):
    """Supprime uniquement la dernière variante après confirmation utilisateur.

    Ne modifie pas les exercices principaux, leurs réponses ou leur score.
    Si Supabase échoue, les données sauvegardées et le cache restent inchangés.
    """
    variantes = deepcopy(_mc_sim_variantes())
    groupe = variantes.get(str(numero))
    if (not isinstance(groupe, list) or not groupe
            or not isinstance(groupe[-1], dict)
            or groupe[-1].get("identifiant") != identifiant):
        return False
    groupe.pop()
    if not groupe:
        variantes.pop(str(numero), None)
    return _mc_sim_ecrire_variantes(variantes)


def _mc_sim_valeur_renseignee(valeur):
    """Une réponse numérique 0 est valide ; un choix non effectué ne l'est pas."""
    return (valeur is not None
            and str(valeur).strip() not in ("", "Choisir...", "Choisir…"))


def _mc_sim_original_termine(numero, exercice):
    """Autoriser 1a uniquement après saisie COMPLÈTE et vérification de 1.

    La rédaction libre n'entre pas dans les questions corrigées automatiquement.
    Le résultat peut être faux : l'entraînement similaire sert aussi à progresser.
    """
    if not isinstance(exercice, dict):
        return False
    version = st.session_state.get("serie_version", 0)
    champs = exercice.get("champs_reponse") or []
    evaluables = [
        champ for champ in champs
        if isinstance(champ, dict) and champ.get("type") != "texte_libre"
    ]
    if exercice.get("reponse_attendue") is not None:
        rempli = _mc_sim_valeur_renseignee(
            st.session_state.get(f"reponse_{version}_{numero}")
        )
        questions_attendues = 1
    elif evaluables:
        rempli = all(
            _mc_sim_valeur_renseignee(st.session_state.get(
                f"banque_{version}_{numero}_{champ['id']}"
            ))
            for champ in evaluables
        )
        # Cases jumelles (division euclidienne) : 2 cases = 1 question notée
        # (audit du 23/12 : sinon l'exercice similaire n'était jamais proposé).
        questions_attendues = len(_mc_groupes_questions(evaluables))
    else:
        # Aucun champ évaluable : une rédaction libre ne peut pas être vérifiée
        # automatiquement. Ne pas la faire passer pour une réponse corrigée.
        return False

    bilan = _mc_sim_premier_bilan_original(numero)
    return bool(rempli and isinstance(bilan, dict)
                and bilan.get("total") == questions_attendues)


def _mc_sim_termine(variante):
    """Ne propose pas 2b tant que 2a n'a pas reçu ses réponses et sa vérification."""
    if not isinstance(variante, dict):
        return False
    reponse = variante.get("reponse")
    if not isinstance(reponse, dict):
        return False
    if reponse.get("type") in ("simple", "texte"):
        valeur = reponse.get("valeur")
        rempli = _mc_sim_valeur_renseignee(valeur)
    elif reponse.get("type") == "banque":
        champs = variante.get("exercice", {}).get("champs_reponse") or []
        valeurs = reponse.get("champs") or {}
        # Sur les problèmes mixtes, la rédaction libre est conseillée mais
        # non notée. Seules les questions évaluables conditionnent la suite.
        evaluables = [
            c for c in champs if isinstance(c, dict)
            and c.get("type") != "texte_libre"
        ]
        controles = evaluables or [c for c in champs if isinstance(c, dict)]
        rempli = bool(controles) and all(
            _mc_sim_valeur_renseignee(valeurs.get(c.get("id")))
            for c in controles
        )
    else:
        return False
    return bool(rempli and (
        isinstance(variante.get("bilan"), dict)
        or (reponse.get("type") == "texte")
        or (reponse.get("type") == "banque"
            and not any(c.get("type") != "texte_libre"
                        for c in variante.get("exercice", {}).get("champs_reponse", [])
                        if isinstance(c, dict)))
    ))


def _mc_sim_bloc(numero, exercice):
    """Exercices similaires et invitation unique après le dernier exercice.

    Sans variante, l'invitation suit l'exercice principal. Dès que 1a/2a existe,
    elle se déplace sous la variante la plus récente, sans doublon.
    """
    if not st.session_state.get("eleve_id") or not st.session_state.get("code_actuel"):
        return
    a_nettoyer = st.session_state.pop("_mc_sim_widget_a_nettoyer", None)
    if isinstance(a_nettoyer, str) and a_nettoyer.startswith("mc_sim_"):
        for cle in list(st.session_state):
            if isinstance(cle, str) and cle.startswith(a_nettoyer):
                del st.session_state[cle]
    # Défi et entraînement après un Défi : pas d'exercice similaire (Amor, 22/12).
    disponibles = (_mc_sim_modele_supporte(exercice)
                   and not exercice.get(_mc_defi.MARQUEUR_ENTRAINEMENT))
    variantes = _mc_sim_variantes()
    existantes = variantes.get(str(numero), [])
    if not isinstance(existantes, list):
        existantes = []
    with st.container(key=f"mathicap_similaires_bloc_{numero}"):
        # Toujours conserver les variantes déjà créées ; leur affichage précède
        # l'invitation suivante, même après un rechargement de la page.
        for indice, variante in enumerate(existantes):
            if not isinstance(variante, dict) or not isinstance(variante.get("exercice"), dict):
                continue
            if indice < len(existantes) - 1:
                # Garder les anciennes variantes consultables sans allonger
                # exagérément la page mobile : elles sont repliées par défaut.
                ancien_bilan = variante.get("bilan")
                etat = "À consulter"
                if isinstance(ancien_bilan, dict) and ancien_bilan.get("total", 0) > 0:
                    n_total = ancien_bilan["total"]
                    n_bonnes = ancien_bilan.get("bonnes", 0)
                    if n_bonnes == n_total:
                        etat = "Réussi"
                    elif n_total == 1:
                        etat = "À retravailler"
                    else:
                        etat = f"{n_bonnes}/{n_total} bonnes réponses"
                # Bouton à état explicite : contrairement à st.expander,
                # le libellé reflète l'ouverture réelle après chaque clic.
                # L'état est propre à la série et à la variante, sans
                # incidence sur la sauvegarde ni le score de l'exercice.
                cle_ouvert = _mc_sim_cle_widget(variante["identifiant"], "historique_ouvert")
                ouvert = bool(st.session_state.get(cle_ouvert, False))
                action = "Appuyer pour masquer" if ouvert else "Appuyer pour revoir"
                fleche = "▾" if ouvert else "▸"
                st.button(
                    f"{fleche} Exercice {variante.get('identifiant', '')} — {etat} · {action}",
                    key=_mc_sim_cle_widget(variante["identifiant"], "historique_commande"),
                    type="tertiary",
                    on_click=_mc_correction_basculer,
                    args=(cle_ouvert,),
                )
                if ouvert:
                    _mc_sim_afficher_variante(numero, variante, afficher_titre=False)
            else:
                _mc_sim_afficher_variante(numero, variante, derniere=True)

        if not disponibles:
            if not (_mc_defi.est_defi(exercice)
                    or exercice.get(_mc_defi.MARQUEUR_ENTRAINEMENT)):
                st.caption("Exercices similaires disponibles pour les modèles vérifiés du chapitre 1. Les séries anciennes sans notion identifiée restent inchangées.")
            return

        limite = _mc_sim_limite(exercice)
        if len(existantes) >= limite:
            # Ne pas masquer ni supprimer les variantes historiques dépassant
            # éventuellement la nouvelle limite : elles restent consultables.
            st.caption(
                f"Limite atteinte : {limite} exercices similaires maximum "
                "pour cet exercice. Tu peux passer à la suite ou supprimer "
                "la dernière variante pour en essayer une autre."
            )
            return

        dernier_termine = (
            _mc_sim_termine(existantes[-1])
            if existantes else _mc_sim_original_termine(numero, exercice)
        )
        if not existantes and not dernier_termine:
            # La mention des réponses rédigées n'apparaît que si l'exercice
            # contient vraiment une case de texte libre.
            message = (
                "Renseigne toutes les réponses et vérifie cet exercice "
                "avant de demander un exercice similaire."
            )
            if any(
                isinstance(c, dict) and c.get("type") == "texte_libre"
                for c in ((exercice.get("champs_reponse") if isinstance(exercice, dict) else None) or [])
            ):
                message += " Les réponses rédigées ne sont pas obligatoires pour le moment."
            st.caption(message)
            return
        if existantes and not dernier_termine:
            # Le texte libre reste facultatif ; la vérification de toutes les
            # réponses évaluables détermine seule le déblocage de la suite.
            st.caption(
                "Renseigne toutes les réponses évaluables et vérifie cet "
                "exercice similaire avant d'en demander un autre."
            )
            return

        # Message adapté au dernier travail vérifié : exercice principal s'il
        # n'existe aucune variante, sinon la dernière variante (1a, 1b...).
        bilan = (
            existantes[-1].get("bilan")
            if existantes else _mc_sim_premier_bilan_original(numero)
        )
        if (isinstance(bilan, dict)
                and bilan.get("total", 0) > bilan.get("bonnes", 0)):
            st.caption("Tu as rencontré une difficulté ? Essaie un autre exercice du même type et du même niveau.")
        elif existantes:
            st.caption("Tu veux encore t'entraîner ? Essaie un autre exercice du même niveau.")
        else:
            st.caption("Tu veux t'entraîner davantage ? Essaie un nouvel exercice utilisant la même méthode.")

        etiquette_bouton = (
            "↻ Essayer un autre exercice similaire"
            if existantes else "↻ Essayer un exercice similaire"
        )
        if st.button(
            etiquette_bouton,
            key=_mc_sim_cle_widget(f"origine_{numero}", "generer"),
            type="secondary",
        ):
            # Recontrôler juste avant l'écriture : aucun exercice similaire ne
            # peut être créé si la dernière étape n'est pas réellement finie.
            variantes_actuelles = _mc_sim_variantes()
            groupe_actuel = variantes_actuelles.get(str(numero), [])
            if not isinstance(groupe_actuel, list):
                st.error("Historique des exercices similaires invalide : aucune création.")
            elif len(groupe_actuel) >= _mc_sim_limite(exercice):
                st.info("Limite d'exercices similaires atteinte pour ce niveau.")
            elif not (_mc_sim_termine(existantes[-1]) if existantes
                      else _mc_sim_original_termine(numero, exercice)):
                st.warning("Termine et vérifie toutes les réponses évaluables d'abord.")
            elif _mc_sim_cache_reponses() is None:
                st.error("Connexion à la série indisponible. Actualise la page.")
            else:
                enonces = {str(exercice.get("enonce", "")).strip()}
                enonces.update(
                    str(v.get("exercice", {}).get("enonce", "")).strip()
                    for v in existantes if isinstance(v, dict)
                )
                nouvel = _mc_sim_generer_meme_notion(exercice, enonces)
                if nouvel is None:
                    st.info("Impossible de produire une variante suffisamment différente pour le moment.")
                else:
                    identifiant = f"{numero}{_mc_sim_suffixe(len(existantes))}"
                    copie = deepcopy(variantes_actuelles)
                    copie.setdefault(str(numero), []).append({
                        "identifiant": identifiant,
                        "exercice": nouvel,
                        "reponse": None,
                        "bilan": None,
                        "premiere_verification": None,
                    })
                    if _mc_sim_ecrire_variantes(copie):
                        st.toast(f"Exercice {identifiant} ajouté et sauvegardé.", duration=3)
                        st.rerun(scope="fragment")
                    else:
                        st.error("La variante n'a pas pu être enregistrée : aucune création non sauvegardée.")

def enregistrer_reponse_auto(numero):
    code = st.session_state.get("code_actuel")
    version = st.session_state.get("serie_version", 0)
    reponse = st.session_state.get(f"reponse_{version}_{numero}")
    st.session_state.pop(f"bilan_simple_{version}_{numero}", None)

    if code and reponse is not None:
        try:
            if not sauvegarder_reponse(code, numero, reponse):
                st.session_state["erreur_sauvegarde"] = True
        except Exception:
            st.session_state["erreur_sauvegarde"] = True
def enregistrer_reponse_texte_auto(numero):
    """Conserve les réponses rédigées, qui n'étaient pas sauvegardées avant."""
    code = st.session_state.get("code_actuel")
    cle = f"reponse_texte_{st.session_state.get('serie_version', 0)}_{numero}"
    if code and st.session_state.get("eleve_id"):
        try:
            if not sauvegarder_reponse(code, numero, st.session_state.get(cle, "")):
                st.session_state["erreur_sauvegarde"] = True
        except Exception:
            st.session_state["erreur_sauvegarde"] = True


def enregistrer_reponses_banque_auto(numero, champ_id):
    """Écrit uniquement le champ touché, sans vider ses voisins."""
    version = st.session_state.get("serie_version", 0)
    code = st.session_state.get("code_actuel")
    if not code or not st.session_state.get("eleve_id"):
        return
    exercices = st.session_state.get("exercices_actuels", [])
    if not isinstance(numero, int) or not 1 <= numero <= len(exercices):
        return
    champs = exercices[numero - 1].get("champs_reponse") or []
    if not any(isinstance(c, dict) and c.get("id") == champ_id for c in champs):
        return

    cle = f"banque_{version}_{numero}_{champ_id}"
    valeur = st.session_state.get(cle, "")
    # Protection validée le 20/12/2026 : un vidage n'est jamais écrit tout de
    # suite. Il est mis en attente et traité au début de l'affichage suivant
    # (_mc_traiter_vidages_en_attente) : un seul vidage = geste de l'élève,
    # plusieurs vidages au même moment = effacement involontaire, annulé.
    cache = _mc_sim_cache_reponses()
    enregistre = cache.get(str(numero)) if isinstance(cache, dict) else None
    champs_enregistres = (
        enregistre.get("champs") if isinstance(enregistre, dict) else None
    )
    valeur_enregistree = (
        champs_enregistres.get(champ_id, "")
        if isinstance(champs_enregistres, dict) else ""
    )
    if vidage_a_proteger(valeur, valeur_enregistree):
        st.session_state.setdefault("_mc_vidages_en_attente", []).append({
            "code": code, "version": version, "numero": numero,
            "champ_id": champ_id, "cle": cle, "enregistree": valeur_enregistree,
        })
        return
    _mc_ecrire_champ_banque(code, version, numero, champ_id, valeur)


def _mc_ecrire_champ_banque(code, version, numero, champ_id, valeur):
    try:
        confirme = sauvegarder_reponse(code, numero, valeur, champ_id=champ_id)
        if not confirme:
            st.session_state["erreur_sauvegarde"] = True
            return
        # Le résultat précédent n'est invalidé qu'APRÈS sauvegarde confirmée.
        st.session_state.pop(f"bilan_banque_{version}_{numero}", None)
        st.session_state[f"mc_original_resultats_visibles_{version}_{numero}"] = False
    except Exception:
        st.session_state["erreur_sauvegarde"] = True


def _mc_traiter_vidages_en_attente():
    """À appeler avant l'affichage des cases (aucun widget encore créé)."""
    en_attente = st.session_state.pop("_mc_vidages_en_attente", None)
    if not en_attente:
        return
    code = st.session_state.get("code_actuel")
    version = st.session_state.get("serie_version", 0)
    a_enregistrer, a_annuler = trier_vidages(en_attente)
    for vidage in a_enregistrer:
        if vidage.get("code") != code or vidage.get("version") != version:
            continue  # Série changée entre-temps : on ne touche à rien.
        valeur = st.session_state.get(vidage["cle"], "")
        if not est_vide(valeur):
            continue  # Case déjà remplie à nouveau (et sauvegardée).
        _mc_ecrire_champ_banque(
            code, version, vidage["numero"], vidage["champ_id"], valeur
        )
    restaurees = 0
    for vidage in a_annuler:
        if vidage.get("code") != code or vidage.get("version") != version:
            continue
        st.session_state[vidage["cle"]] = vidage["enregistree"]
        restaurees += 1
    if restaurees:
        st.session_state["mc_vidages_annules"] = restaurees
import random
def generer_exercice_groq(chapitre, partie, difficulte, type_exercice, nombre=1):
    import json

    client = Groq(api_key=st.secrets["GROQ_API_KEY"])

    consigne = f"""
    Tu es professeur de mathématiques en classe de 5e en France.

    Chapitre : {chapitre}
    Sous-chapitre : {partie}
    Catégorie : {type_exercice}
    Difficulté : {difficulte} sur 3

    Génère exactement {nombre} problèmes différents.

    Consignes pédagogiques :

    1. Respect du programme :
    - Respecte le programme français de mathématiques de 5e.
    - Traite uniquement le chapitre et le sous-chapitre demandés.
    - Choisis des situations concrètes, réalistes et variées.
    - Évite les notions mathématiques hors du sujet étudié.

    2. Progression des difficultés :

    Difficulté 1 (niveau réel 7) :
    - Crée un problème court nécessitant plusieurs calculs liés.
    - Respecte strictement les priorités opératoires.
    - La solution doit pouvoir s'écrire sous la forme
      d'une seule expression numérique avec des parenthèses.
    - Cette expression doit comporter au moins
      4 opérations utiles, dont une multiplication ou division.
    - Propose 2 ou 3 questions progressives maximum.
    - Les questions doivent contribuer au même raisonnement.
    - Évite les questions indépendantes ou inutiles.
    - Ne donne pas directement à l'élève l'ordre des calculs.
    - Dans la correction, montre l'expression complète
      puis explique son calcul étape par étape.
    - Conserve un énoncé court et facile à comprendre.

    Difficulté 2 (niveau réel 8) :
    - Propose un problème nécessitant plusieurs décisions.
    - L'élève doit organiser les données et choisir ses calculs.
    - Guide moins l'élève qu'au niveau 7.

    Difficulté 3 (niveau réel 9) :
    - Propose un problème nécessitant une stratégie.
    - Introduis des contraintes ou des calculs interdépendants.
    - L'élève doit organiser et vérifier sa démarche.

    3. Clarté et présentation :
    - Rédige des énoncés courts avec des phrases simples.
    - Utilise un vocabulaire compréhensible par un élève de 5e.
    - Limite chaque problème à 3 questions maximum.
    - Sépare les questions par des retours à la ligne.
    - Évite les informations inutiles et les histoires compliquées.
    - Augmente la difficulté par le raisonnement, pas par la longueur.
    - Varie les contextes et les méthodes dans une même série.

    4. Fiabilité mathématique :
    - Utilise uniquement des données cohérentes et réalistes.
    - Distingue clairement les quantités achetées, vendues,
      données, utilisées et restantes.
    - Pour les objets indivisibles, choisis des calculs
      donnant des quantités entières.
    - Évite les arrondis arbitraires.
    - Vérifie chaque résultat et sa cohérence avec l'énoncé.
    - Ne crée pas d'étapes artificielles ou inutiles.

    5. Correction :
    - Explique le raisonnement avec des mots simples.
    - Présente chaque étape importante sur une ligne distincte.
    - Montre les opérations et leurs résultats.
    - Termine par une réponse finale avec son unité.
    - Utilise les symboles mathématiques habituels, sans LaTeX.
    
    Réponds uniquement avec un objet JSON valide contenant
    une clé "exercices" dont la valeur est un tableau JSON.
    Chaque élément doit contenir :
    "enonce" : texte complet du problème
    "correction" : correction détaillée

    Le tableau doit contenir exactement {nombre} éléments.
    """

    reponse = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "user", "content": consigne}
        ],
        temperature=0.5,
        max_completion_tokens=8192,
        reasoning_effort="low",
        response_format={"type": "json_object"}
    )

    contenu = reponse.choices[0].message.content

    if not contenu:
        raise ValueError("Réponse Groq vide")

    donnees = json.loads(contenu)

    exercices = donnees["exercices"]

    if not isinstance(exercices, list) or len(exercices) != nombre:
        raise ValueError("Nombre d'exercices Groq incorrect")

    return [
        {
            "enonce": exercice["enonce"],
            "correction": exercice["correction"],
            "reponse_attendue": None
        }
        for exercice in exercices
    ]
def generer_exercice_ia(chapitre, partie, difficulte, type_exercice, nombre=1):
    import json
    import re

    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

    consigne = f"""
    Tu es professeur de mathématiques en classe de 5e en France.

    Chapitre : {chapitre}
    Sous-chapitre : {partie}
    Catégorie : {type_exercice}
    Difficulté : {difficulte} sur 3

    Génère exactement {nombre} problèmes différents.

    Consignes :
    - Respecte le programme français de 5e.
    - Adapte réellement la complexité à la difficulté demandée.
    - Varie fortement les contextes et les raisonnements.
    - Évite les répétitions de thèmes dans une même série.
    - Propose des problèmes nécessitant plusieurs étapes.
    - Fournis une correction mathématique détaillée.
    - Utilise le symbole € directement, sans LaTeX.
    - N'utilise pas de commandes LaTeX.
     Exigences pédagogiques :
    - Chaque problème doit présenter une situation réaliste et cohérente.
    - Utilise des contextes variés : sport, sciences, voyages,
      jeux, mesures, environnement, vie quotidienne.
    - Ne répète pas le même contexte dans une série.
    - Niveau 1 : problème guidé avec 2 à 3 étapes simples.
    - Niveau 2 : problème avec 3 à 4 étapes et plusieurs opérations.
    - Niveau 3 : problème plus complexe nécessitant une stratégie.
    - Les questions doivent être progressives.
    - Vérifie tous les calculs avant de rédiger la correction.
    - Présente chaque étape du calcul clairement.
    - Vérifie que la réponse finale correspond exactement à l'énoncé.
    - Évite les ambiguïtés et les données inutiles.
    Réponds uniquement avec un tableau JSON valide.
    Chaque élément doit contenir :
    "enonce" : texte complet du problème
    "correction" : correction détaillée

    Le tableau doit contenir exactement {nombre} éléments.
    """

    reponse = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=consigne,
        config={
            "response_mime_type": "application/json"
        }
    )

    contenu = reponse.text

    if not contenu:
        raise ValueError("Réponse IA vide")

    exercices = json.loads(contenu)

    if not isinstance(exercices, list) or len(exercices) != nombre:
        raise ValueError("Nombre d'exercices IA incorrect")

    resultat = []

    for exercice in exercices:
        enonce = exercice["enonce"]
        correction = exercice["correction"]

        enonce = re.sub(r"\\text\{?euro\}?", "€", enonce)
        correction = re.sub(r"\\text\{?euro\}?", "€", correction)

        resultat.append({
            "enonce": enonce,
            "correction": correction,
            "reponse_attendue": None
        })

    return resultat
def generer_exercice(chapitre, partie, difficulte, type_exercice):
    import random
    enonce = None
    correction = None
    reponse_attendue = None
    champs_reponse = []    

    # Référentiel N1-N9 (lots 1 à 3, 2-3/12/2026) : chaque chapitre passe par
    # le générateur de sa fiche (4 questions, conventions du guide § 11).
    if chapitre in _mc_chapitres.CHAPITRES and type_exercice in ("Mes automatismes", "Je m'entraîne"):
        niveau_referentiel = difficulte + (3 if type_exercice == "Je m'entraîne" else 0)
        exercice_referentiel = _mc_chapitres.CHAPITRES[chapitre].generer(
            partie, niveau_referentiel, _mc_sac_tirage())
        if exercice_referentiel is not None:
            return exercice_referentiel

    if enonce is None:
        enonce = f"Exercices à développer pour : {partie}"
        correction = "Correction non disponible."
    return {
        "enonce": enonce,
        "correction": correction,
        "reponse_attendue": reponse_attendue,
        "champs_reponse": champs_reponse
    }
   
def _mathicap_id_modele_priorites(ident, difficulte):
    """Rattache un ID au niveau réel du modèle (reclassements compris).

    Rattache aussi les cinq anciens IDs aux modèles actuels correspondants.
    Logique dans `mathicap_historique` pour pouvoir la tester sans Streamlit.
    """
    return id_modele_pour_niveau(ident, difficulte)


def _mathicap_cle_historique_priorites(eleve_id, difficulte):
    """Sépare les derniers tirages par élève et par niveau (7, 8 ou 9)."""
    return f"{eleve_id}::P{6 + difficulte}"


def _mathicap_memoriser_tirage_priorites(eleve_id, difficulte, exercices):
    """Retient immédiatement un tirage confirmé dans Supabase.

    Ce garde-fou de session complète l'historique distant, notamment si la
    lecture suivante de Supabase tarde à refléter une série récente.
    """
    if not eleve_id or difficulte not in (1, 2, 3):
        return
    prefixe = f"P{6 + difficulte}-M"
    ids = [
        _mathicap_id_modele_priorites(ex.get("id"), difficulte)
        for ex in exercices if isinstance(ex, dict)
    ]
    ids = [ident for ident in ids if ident is not None]
    if not ids:
        return
    cle = _mathicap_cle_historique_priorites(eleve_id, difficulte)
    cache = st.session_state.setdefault("_mc_historique_priorites_session", {})
    precedents = cache.get(cle, [])
    cache[cle] = (ids + precedents)[:60]


def _mathicap_historique_modeles_priorites(eleve_id, difficulte):
    """Agrège les tirages de la session et des séries sauvegardées.

    La session couvre les créations récentes ; Supabase couvre les retours
    après fermeture de page ou sur un autre appareil. Aucun historique des
    autres élèves ou des autres niveaux n'est utilisé.
    """
    if not eleve_id or difficulte not in (1, 2, 3):
        return []
    cle = _mathicap_cle_historique_priorites(eleve_id, difficulte)
    prefixe = f"P{6 + difficulte}-M"
    session = st.session_state.get("_mc_historique_priorites_session", {}).get(cle, [])
    session = [
        _mathicap_id_modele_priorites(ident, difficulte) for ident in session
    ]
    session = [ident for ident in session if ident is not None]
    try:
        resultat = (
            supabase_privee.table("series_exercices")
            .select("exercices")
            .eq("eleve_id", eleve_id)
            .is_(_MC_SANS_EVALUATION, "null")
            .order("created_at", desc=True)
            .limit(150)
            .execute()
        )
        historique_distant = []
        for ligne in resultat.data or []:
            exercices = ligne.get("exercices") if isinstance(ligne, dict) else None
            if not isinstance(exercices, list):
                continue
            for exercice in exercices:
                ident = (
                    _mathicap_id_modele_priorites(exercice.get("id"), difficulte)
                    if isinstance(exercice, dict) else None
                )
                if ident is not None:
                    historique_distant.append(ident)
    except Exception:
        if not session:
            raise
        st.warning(
            "Lecture de l'historique Supabase indisponible : les derniers "
            "tirages de cette session restent pris en compte."
        )
        historique_distant = []

    # Éliminer les doublons en gardant la dernière apparition (ordre récent
    # vers ancien). Le générateur peut alors prioriser les modèles les moins
    # récemment utilisés, sans pénaliser artificiellement un même identifiant.
    ids_uniques = []
    deja_vus = set()
    for ident in session + historique_distant:
        if ident not in deja_vus:
            ids_uniques.append(ident)
            deja_vus.add(ident)
    return ids_uniques


if "exercices_actuels" not in st.session_state:
    st.session_state.exercices_actuels = []
_mc_traiter_vidages_en_attente()
if demande_generation:
        if (
            chapitre == "1. Opérations"
            and type_exercice == "Je résous des problèmes"
        ):
            
            try:
                historique_modeles = _mathicap_historique_modeles_priorites(
                    st.session_state.get("eleve_id"), difficulte
                )
            except Exception:
                # Aucun blocage de la génération si l'historique est indisponible.
                # Le tirage historique reste alors purement aléatoire.
                historique_modeles = []
                st.warning(
                    "Historique des modèles indisponible : tirage aléatoire "
                    "pour cette série. Les séries précédentes restent intactes."
                )
            exercices = generer_exercices_priorites(
                difficulte, nombre, historique_modeles=historique_modeles
            )
                    
        elif type_exercice == "Je résous des problèmes":
                try:
                    exercices = generer_exercice_ia(
                        chapitre, partie, difficulte, type_exercice, nombre
                    )
                except Exception:
                    try:
                        exercices = generer_exercice_groq(
                            chapitre, partie, difficulte, type_exercice, nombre
                        )
                    except Exception:
                        st.info(
                            "Les IA sont temporairement indisponibles. "
                            "Des exercices alternatifs ont été générés.",
                            width=500,
                        )
                        exercices = [
                            generer_exercice(chapitre, partie, difficulte, type_exercice)
                            for _ in range(nombre)
                        ]
        else:
            import random

            exercices_melanges = []
            if (chapitre in CHAPITRES_DISPONIBLES and niveau_reel in _mc_melange.NIVEAUX
                    and type_exercice in ("Mes automatismes", "Je m'entraîne")):
                # Exercices mélangés N1-N5 (validé par Amor le 23/12/2026) :
                # 4 notions différentes par exercice, à tour de rôle.
                exercices_melanges = _mc_melange.generer_serie(
                    niveau_reel, nombre, _mc_sac_tirage(),
                    comptes=_mc_comptes_notions(chapitre, niveau_reel),
                    deja_vues=_mc_questions_vues(chapitre, niveau_reel),
                    chapitre=chapitre)
            if exercices_melanges:
                exercices = exercices_melanges
                notions = [_mc_melange.PARTIE_MELANGE] * len(exercices)
            elif (chapitre == "1. Opérations" and type_exercice == "Mes automatismes"
                    and difficulte == 1):
                # N1 (décisions d'Amor du 7/12/2026) : un exercice = une
                # compétence, toutes différentes dans la série ; pas de
                # Distributivité en N1.
                exercices = _mc_banque_n1_competences.generer_serie(
                    nombre, _mc_sac_tirage(), comptes=_mc_comptes_tirage(chapitre, 1),
                    deja_vues=_mc_questions_vues(chapitre, 1))
                notions = [e["mathicap_partie"] for e in exercices]
            elif (chapitre == "1. Opérations" and type_exercice == "Mes automatismes"
                    and difficulte == 2):
                # N2 (décision d'Amor du 16/12/2026) : une compétence par
                # exercice, comme en N1, toutes différentes dans la série.
                exercices = _mc_banque_n2_competences.generer_serie(
                    nombre, _mc_sac_tirage(), comptes=_mc_comptes_tirage(chapitre, 2),
                    deja_vues=_mc_questions_vues(chapitre, 2))
                notions = [e["mathicap_partie"] for e in exercices]
            elif chapitre in CHAPITRES_DISPONIBLES:
                notions_disponibles = chapitres[chapitre]
                comptes_parties = (_mc_comptes_tirage(chapitre, niveau_reel)
                                   if 3 <= niveau_reel <= 5 else None)
                if comptes_parties is not None:
                    # Sous-chapitres à tour de rôle d'après l'historique
                    # de l'élève (test d'Amor du 21/12/2026).
                    notions = _mc_banque_n1_n6.piocher_equilibre(
                        comptes_parties, notions_disponibles, nombre)
                elif niveau_reel == 6:
                    # Les 5 notions à tour de rôle (Amor, 24/12/2026).
                    notions = _mc_problemes.notions_a_tour_de_role(
                        _mc_series_recentes(), notions_disponibles, nombre,
                        random.shuffle, chapitre)
                else:
                    notions = notions_disponibles.copy()
                    random.shuffle(notions)

                while len(notions) < nombre:
                    notions += random.sample(
                        notions_disponibles,
                        min(nombre - len(notions), len(chapitres[chapitre]))
                    )

                if 3 <= niveau_reel <= 5:
                    # Pas de question déjà posée (test d'Amor du 21/12/2026).
                    questions_vues = _mc_questions_vues(chapitre, niveau_reel)
                    exercices = [
                        _mc_banque_n1_n6.sans_repetition(
                            lambda n=notions[i]: generer_exercice(
                                chapitre, n, difficulte, type_exercice),
                            questions_vues)
                        for i in range(nombre)
                    ]
                else:
                    exercices = [
                        generer_exercice(
                            chapitre, notions[i], difficulte, type_exercice
                        )
                        for i in range(nombre)
                    ]
            else:
                exercices = [
                    generer_exercice(
                        chapitre, partie, difficulte, type_exercice
                    )
                    for _ in range(nombre)
                ]
        # Métadonnées d'origine : nécessaires pour les variantes au MÊME niveau
        # et sous-chapitre, sans modifier les générateurs ni les anciennes séries.
        for indice_exercice, exercice in enumerate(exercices):
            if isinstance(exercice, dict):
                exercice.setdefault("mathicap_chapitre", chapitre)
                exercice.setdefault("mathicap_niveau", niveau_reel)
                partie_originale = (
                    notions[indice_exercice]
                    if (chapitre in CHAPITRES_DISPONIBLES and niveau_reel <= 6)
                    else partie
                )
                exercice.setdefault("mathicap_partie", partie_originale)

        st.session_state.exercices_actuels = exercices
        st.session_state["serie_ouverte_depuis_liste"] = False
        st.session_state["serie_version"] = st.session_state.get("serie_version", 0) + 1
        st.query_params["vue"] = "exercices"
        st.query_params.pop("serie_id", None)
    
        if st.session_state.get("eleve_id"):
            try:
                code = sauvegarder_serie(exercices)
                if code:
                    st.session_state.code_actuel = code
                    if chapitre == "1. Opérations" and type_exercice == "Je résous des problèmes":
                        _mathicap_memoriser_tirage_priorites(
                            st.session_state.get("eleve_id"), difficulte, exercices
                        )
                    if st.session_state.get("serie_id_actuel") is not None:
                        st.query_params["serie_id"] = str(st.session_state["serie_id_actuel"])
                    st.toast("Exercices générés et sauvegardés !", icon="✅", duration=3)
                else:
                    st.error("Sauvegarde impossible.")
            except Exception:
                st.error("Sauvegarde impossible.")
        else:
            st.session_state.code_actuel = None
            st.info("Connecte-toi pour sauvegarder tes exercices.", width=500)
def _mc_activer_serie(exercices, code):
    st.session_state.exercices_actuels = exercices
    st.session_state["code_actuel"] = code
    st.session_state["serie_ouverte_depuis_liste"] = False
    st.session_state["serie_version"] = st.session_state.get("serie_version", 0) + 1
    st.query_params["vue"] = "exercices"
    if st.session_state.get("serie_id_actuel") is not None:
        st.query_params["serie_id"] = str(st.session_state["serie_id_actuel"])


def _mc_series_suffisent(chapitre, niveau):
    """Les séries classiques suffisent-elles déjà pour passer (audit du 24/12) ?
    Même calcul que le conseil de Mes séries ; mémorisé 60 s."""
    eleve_id = st.session_state.get("eleve_id")
    if not eleve_id or niveau not in (1, 2, 3, 4, 5):
        return False
    memo = st.session_state.get("_mc_series_suffisent_v1") or {}
    cle = f"{eleve_id}:{chapitre}:{niveau}"
    if cle in memo and time.monotonic() - memo[cle][1] < 60:
        return memo[cle][0]
    reponse = False
    try:
        from mathicap_tableau_bilan import charger_evenements, calculer_bilan
        from mathicap_adaptatif import analyser_bilan
        series = (supabase_privee.table("series_exercices")
                  .select("id, code_reprise, exercices, reponses, progression, created_at")
                  .eq("eleve_id", eleve_id)
                  .is_(_MC_SANS_EVALUATION, "null").order("created_at", desc=True)
                  .execute().data or [])
        bilan = calculer_bilan([{"serie": s, "numero": None} for s in series],
                               charger_evenements(supabase_privee, eleve_id))
        points = [p for p in bilan["points"]
                  if p["chapitre"] == chapitre and p["niveau"] == niveau]
        groupes = analyser_bilan(points)
        reponse = bool(groupes) and groupes[0].get("statut") == "encourageant" and (
            _mc_defi.a_des_series_classiques(groupes[0]))
    except Exception:
        reponse = False
    memo[cle] = (reponse, time.monotonic())
    st.session_state["_mc_series_suffisent_v1"] = memo
    return reponse


def _mc_defi_deja_fait_aujourdhui(chapitre, niveau):
    """Un Défi par niveau du chapitre et par jour (heure française), choix 2a du 22/12/2026."""
    from datetime import datetime, time as heure, timezone
    from zoneinfo import ZoneInfo
    debut = datetime.combine(datetime.now(ZoneInfo("Europe/Paris")).date(), heure(0),
                             tzinfo=ZoneInfo("Europe/Paris")).astimezone(timezone.utc)
    resultat = (
        supabase_privee.table("series_exercices")
        .select("exercices")
        .eq("eleve_id", st.session_state.get("eleve_id"))
        .is_(_MC_SANS_EVALUATION, "null")
        .gte("created_at", debut.isoformat())
        .execute()
    )
    return any(
        _mc_defi.est_defi(ex) and ex.get("mathicap_niveau") == niveau
        and ex.get("mathicap_chapitre") == chapitre
        for ligne in resultat.data or []
        for ex in (ligne.get("exercices") or [])
    )


if page_mathicap == "Exercices" and demande_defi:
    if not st.session_state.get("eleve_id"):
        (zone_message_defi or st).info(
            "Connecte-toi pour passer le Défi : ton résultat doit être enregistré.")
    else:
        try:
            _mc_etat_garde = _mc_etat_defi(chapitre, niveau_reel)
            if _mc_etat_garde and _mc_etat_garde["a_reussir"]:
                (zone_message_defi or st).info(
                    _mc_defi.message_trop_tot(_mc_etat_garde["a_reussir"]))
            elif _mc_defi_deja_fait_aujourdhui(chapitre, niveau_reel):
                (zone_message_defi or st).info(
                    f"Tu as déjà passé le Défi niveau {niveau_reel} aujourd'hui. "
                    "Reviens demain, ou entraîne-toi d'ici là.", icon="📅")
            else:
                defi = _mc_defi.composer_defi(
                    niveau_reel, _mc_sac_tirage(),
                    _mc_questions_vues(chapitre, niveau_reel), chapitre)
                if defi is None:
                    raise RuntimeError("Défi impossible à préparer.")
                code_defi = sauvegarder_serie([defi])
                if not code_defi:
                    raise RuntimeError("Sauvegarde impossible.")
                _mc_activer_serie([defi], code_defi)
                st.toast(f"Défi niveau {niveau_reel} prêt. Bonne chance !", icon="🎯", duration=3)
        except Exception:
            (zone_message_defi or st).error("Impossible de préparer le Défi pour le moment.")

if page_mathicap == "Exercices":
    commande_defi = st.session_state.pop("_mc_defi_entrainement_v1", None)
    if isinstance(commande_defi, dict):
        try:
            if commande_defi.get("eleve_id") != st.session_state.get("eleve_id"):
                raise ValueError("Le compte a changé.")
            niveau_defi = commande_defi.get("niveau")
            chapitre_defi = commande_defi.get("chapitre")
            if chapitre_defi not in CHAPITRES_DISPONIBLES:
                raise ValueError("Ce chapitre n'est pas disponible.")
            nouveaux = _mc_defi.entrainement_sur(
                niveau_defi, commande_defi.get("notions") or [],
                _mc_sac_tirage(), _mc_questions_vues(chapitre_defi, niveau_defi),
                defi_reussi=bool(commande_defi.get("defi_reussi")),
                obligatoires=commande_defi.get("obligatoires") or (),
                score=commande_defi.get("score"), chapitre=chapitre_defi)
            if not nouveaux:
                raise ValueError("Aucune notion à retravailler.")
            code_entrainement = sauvegarder_serie(nouveaux)
            if not code_entrainement:
                raise RuntimeError("Sauvegarde impossible.")
            _mc_activer_serie(nouveaux, code_entrainement)
            st.toast("Série d'entraînement créée sur les notions du Défi à revoir.",
                     icon="✅", duration=3)
        except (ValueError, TypeError, RuntimeError) as exc:
            st.warning(str(exc))
        except Exception:
            st.warning("Impossible de préparer l'entraînement pour le moment.")

# Option C - entraînement ciblé indépendant des séries existantes.
# Une nouvelle série crée de nouvelles premières vérifications immuables ;
# les anciens scores et réponses ne changent jamais. Sans modèle vérifié,
# aucun exercice de remplacement plus difficile n'est improvisé.
if page_mathicap == "Exercices":
    commande_ciblee = st.session_state.pop("_mc_diag_entrainement_demande_v1", None)
    if isinstance(commande_ciblee, dict):
        try:
            if commande_ciblee.get("eleve_id") != st.session_state.get("eleve_id"):
                raise ValueError("Le compte a changé.")
            code_origine = commande_ciblee.get("code_reprise")
            numero_origine = commande_ciblee.get("numero_exercice")
            if (not isinstance(code_origine, str) or type(numero_origine) is not int
                    or numero_origine < 1):
                raise ValueError("Référence du problème invalide.")
            # Vérification de l'appartenance à l'élève connecté AVANT usage
            # de l'exercice et de ses réponses.
            source = recuperer_serie(code_origine)
            exercices_source = source.get("exercices") if source else None
            if (not isinstance(exercices_source, list)
                    or numero_origine > len(exercices_source)):
                raise ValueError("Le problème d'origine n'est plus disponible.")
            original = exercices_source[numero_origine - 1]
            if (not isinstance(original, dict)
                    or original.get("mathicap_chapitre") != commande_ciblee.get("chapitre")
                    or original.get("mathicap_niveau") != commande_ciblee.get("niveau")
                    or original.get("id") != commande_ciblee.get("exercice_id")
                    or not _mc_sim_modele_supporte(original)):
                raise ValueError("Aucun modèle validé pour cette difficulté.")
            deja = {str(original.get("enonce", "")).strip()}
            nouveaux = []
            notion_ciblee = None
            notions_ciblees = [n for n in (commande_ciblee.get("notions") or [])
                               if isinstance(n, str)][:10]
            if (notions_ciblees and original.get("mathicap_chapitre") in CHAPITRES_DISPONIBLES
                    and original.get("mathicap_niveau") in _mc_melange.NIVEAUX):
                # N1-N5 (demande d'Amor du 23/12/2026) : 3 exercices mélangés
                # sur les notions à retravailler, à tour de rôle.
                nouveaux = _mc_melange.exercices_cibles(
                    original["mathicap_niveau"], notions_ciblees, 3, _mc_sac_tirage(),
                    _mc_questions_vues(
                        original["mathicap_chapitre"], original["mathicap_niveau"]),
                    original["mathicap_chapitre"])
                for ex_cible in nouveaux:
                    ex_cible["mathicap_chapitre"] = original["mathicap_chapitre"]
                    ex_cible["mathicap_niveau"] = original["mathicap_niveau"]
                    ex_cible["mathicap_entrainement_cible_v1"] = {
                        "version": 1, "code_source": code_origine,
                        "numero_source": numero_origine,
                        "etape": str(commande_ciblee.get("etape", ""))[:100],
                        "notions": notions_ciblees,
                    }
                st.session_state["_mc_diag_notions_ciblees_v1"] = notions_ciblees
            elif _mc_melange.est_melange(original):
                # Exercices ciblés : une seule notion, même depuis un exercice
                # mélangé (validé par Amor le 23/12/2026).
                notion_ciblee = str(commande_ciblee.get("etape", "")).removeprefix("Notion : ")
            niveau_cible = original.get("mathicap_niveau")
            if niveau_cible in (7, 8, 9):
                # Trois problèmes différents, même raisonnement (Amor, 24/12/2026).
                difficulte_cible = niveau_cible - 6
                recents_cible = _mathicap_historique_modeles_priorites(
                    st.session_state.get("eleve_id"), difficulte_cible)
                nouveaux = _mc_problemes.modeles_cibles(
                    original, commande_ciblee.get("etape"),
                    generer_exercices_priorites(
                        difficulte_cible,
                        _mc_banque_priorites.CAPACITES[difficulte_cible]),
                    recents=recents_cible)
                for ex_cible in nouveaux:
                    ex_cible["mathicap_chapitre"] = original["mathicap_chapitre"]
                    ex_cible["mathicap_niveau"] = niveau_cible
                    ex_cible["mathicap_partie"] = original.get(
                        "mathicap_partie", "Priorités opératoires")
                    ex_cible["mathicap_entrainement_cible_v1"] = {
                        "version": 2, "code_source": code_origine,
                        "numero_source": numero_origine,
                        "etape": str(commande_ciblee.get("etape", ""))[:100],
                    }
            modeles_pris = {original.get("id")} if niveau_cible == 6 else set()
            for _indice in range(0 if nouveaux else 3):
                if notion_ciblee is not None:
                    ex_cible = _mc_melange.exercice_mono(
                        original["mathicap_niveau"], notion_ciblee, _mc_sac_tirage(),
                        deja, original["mathicap_chapitre"])
                    if isinstance(ex_cible, dict):
                        ex_cible["mathicap_chapitre"] = original["mathicap_chapitre"]
                        ex_cible["mathicap_niveau"] = original["mathicap_niveau"]
                        if str(ex_cible.get("enonce", "")).strip() in deja:
                            ex_cible = None
                else:
                    ex_cible = _mc_sim_generer_meme_notion(original, deja)
                    for _essai in range(40):
                        # N6 : trois problèmes différents sur la même notion.
                        if (niveau_cible != 6 or ex_cible is None
                                or ex_cible.get("id") not in modeles_pris):
                            break
                        ex_cible = _mc_sim_generer_meme_notion(original, deja)
                    if ex_cible is not None:
                        modeles_pris.add(ex_cible.get("id"))
                if ex_cible is None:
                    break
                deja.add(ex_cible["enonce"].strip())
                ex_cible["mathicap_entrainement_cible_v1"] = {
                    "version": 1,
                    "code_source": code_origine,
                    "numero_source": numero_origine,
                    "etape": str(commande_ciblee.get("etape", ""))[:100],
                }
                nouveaux.append(ex_cible)
            if len(nouveaux) != 3:
                raise ValueError("Impossible de générer trois exercices distincts au même niveau.")
            # Persister d'abord, n'activer la nouvelle série qu'après succès.
            code_nouveau = sauvegarder_serie(nouveaux)
            if not code_nouveau:
                raise RuntimeError("La sauvegarde de la série n'a pas été confirmée.")
            if niveau_cible in (7, 8, 9):
                # Une relance doit proposer d'autres modèles que ceux-ci.
                _mathicap_memoriser_tirage_priorites(
                    st.session_state.get("eleve_id"), niveau_cible - 6, nouveaux)
            st.session_state["exercices_actuels"] = nouveaux
            st.session_state["code_actuel"] = code_nouveau
            st.session_state["serie_ouverte_depuis_liste"] = False
            st.session_state["serie_version"] = st.session_state.get("serie_version", 0) + 1
            st.session_state["_mc_diag_entrainement_cree_v1"] = True
            st.session_state["_mc_diag_but_cible_v1"] = (
                _mc_problemes.but_des_cibles(commande_ciblee.get("etape")))
            st.query_params["vue"] = "exercices"
            st.query_params["serie_id"] = str(st.session_state["serie_id_actuel"])
        except (ValueError, TypeError, KeyError, RuntimeError) as exc:
            st.warning(str(exc))
        except Exception:
            st.warning("Impossible de préparer l'entraînement ciblé pour le moment.")

# Les saisies ne relancent plus toute l'application (en-tête, menus et statistiques).
# Le fragment garde le défilement plus stable lors de la sauvegarde automatique.
@st.fragment
def _mathicap_afficher_serie_et_reponses(choix_serie_inline=None):
    _mc_clic.relancer_si_clic_perdu()
    # Avant toute case : une relance limitée au fragment ne repasse pas par
    # l'appel placé en haut de page.
    _mc_traiter_vidages_en_attente()
    with st.container(key="mathicap_zone_exercices_affichage"):
        restaurees = st.session_state.pop("mc_vidages_annules", 0)
        if restaurees:
            st.warning(
                f"{restaurees} cases se sont vidées en même temps sans action "
                "de ta part. Tes réponses enregistrées ont été conservées."
            )
        if st.session_state.pop("_mc_diag_entrainement_cree_v1", False):
            notions_ciblees = st.session_state.pop("_mc_diag_notions_ciblees_v1", None)
            if notions_ciblees:
                st.info("Trois exercices ont été générés pour retravailler "
                        + ", ".join(f"« {n} »" for n in notions_ciblees)
                        + ". Les premières réponses vérifiées seront ajoutées à "
                        "ton bilan ; tes résultats précédents restent inchangés.")
            else:
                but = st.session_state.pop("_mc_diag_but_cible_v1", None) or "ta difficulté"
                st.info("Trois problèmes différents du même niveau ont été générés "
                        f"pour retravailler {but}. Les premières réponses "
                        "vérifiées seront ajoutées à ton bilan ; tes résultats "
                        "précédents restent inchangés.")
        if st.session_state.pop("mc_diag_erreur_premier_evenement", False):
            st.error(
                "Suivi pédagogique momentanément indisponible. "
                "Pour protéger le premier résultat autonome, la vérification "
                "ou l'ouverture de la correction n'a pas été effectuée. "
                "Vérifie d'abord que le script SQL du projet 2 est installé."
            )
        message_diagnostic = st.session_state.pop("mc_diag_message_dernier", None)
        if isinstance(message_diagnostic, str):
            st.toast(message_diagnostic, duration=3)
        if st.session_state.pop("erreur_sauvegarde", False):
            st.error("Une réponse n'a pas pu être enregistrée. Vérifie ta connexion avant de quitter cette page.")
        if st.session_state.pop("erreur_reprise_series", False):
            st.warning("Impossible de récupérer automatiquement la dernière série enregistrée.")
        # Le changement de série ne relance que ce fragment : afficher ici une
        # éventuelle erreur de lecture, sans attendre un rechargement global.
        if st.session_state.pop("_mc_erreur_ouvrir_inline", None):
            st.warning("Impossible d'ouvrir cette série. Tes réponses sont conservées.")
        if st.session_state.exercices_actuels:
            # Renseignements issus de la série visible, jamais des filtres
            # actuels (qui peuvent avoir changé depuis sa génération).
            exercices_ouverts = st.session_state.exercices_actuels
            chapitres_ouverts = sorted({
                ex["mathicap_chapitre"].strip()
                for ex in exercices_ouverts
                if isinstance(ex, dict)
                and isinstance(ex.get("mathicap_chapitre"), str)
                and ex["mathicap_chapitre"].strip()
            })
            niveaux_ouverts = sorted({
                ex["mathicap_niveau"]
                for ex in exercices_ouverts
                if isinstance(ex, dict)
                and type(ex.get("mathicap_niveau")) is int
                and 1 <= ex["mathicap_niveau"] <= 9
            })
            titre_chapitre_ouvert = (
                chapitres_ouverts[0] if len(chapitres_ouverts) == 1
                else "Plusieurs chapitres" if chapitres_ouverts
                else "Chapitre non précisé"
            )
            etiquette_niveau = (
                f"Niveau {niveaux_ouverts[0]}" if len(niveaux_ouverts) == 1
                else "Niveaux " + ", ".join(map(str, niveaux_ouverts))
                if niveaux_ouverts else "Niveau non précisé"
            )
            # Catégorie déduite du niveau seulement si tous les exercices
            # appartiennent au même groupe (sinon ne pas l'inventer).
            groupes = {
                ("Mes automatismes" if n <= 3
                 else "Je m'entraîne" if n <= 6
                 else "Je résous des problèmes")
                for n in niveaux_ouverts
            }
            categorie_ouverte = next(iter(groupes)) if len(groupes) == 1 else None
            numero_visible = None
            identifiant_visible = st.session_state.get("serie_id_actuel")
            compte_courant = st.session_state.get("eleve_id")
            if identifiant_visible is not None and compte_courant:
                numero_cache = st.session_state.get("_mc_numero_serie_cache")
                if (isinstance(numero_cache, dict)
                        and numero_cache.get("eleve_id") == compte_courant
                        and str(numero_cache.get("id")) == str(identifiant_visible)):
                    numero_visible = numero_cache.get("numero")
                elif page_mathicap == "Exercices":
                    # Une seule lecture à l'ouverture d'une série non présente
                    # dans Mes séries (ex. série nouvellement générée).
                    try:
                        lignes_num = recuperer_exercices_eleve(compte_courant)
                        compteur = 0
                        for ligne_num in reversed(lignes_num):
                            chapitres_num = {
                                ex.get("mathicap_chapitre", "").strip()
                                for ex in (ligne_num.get("exercices") or [])
                                if isinstance(ex, dict)
                                and isinstance(ex.get("mathicap_chapitre"), str)
                                and ex.get("mathicap_chapitre", "").strip()
                            }
                            titre_num = (
                                next(iter(chapitres_num)) if len(chapitres_num) == 1
                                else "Plusieurs chapitres" if chapitres_num
                                else "Chapitre non précisé"
                            )
                            if titre_num == titre_chapitre_ouvert:
                                compteur += 1
                                if str(ligne_num.get("id")) == str(identifiant_visible):
                                    numero_visible = compteur
                                    st.session_state["_mc_numero_serie_cache"] = {
                                        "eleve_id": compte_courant,
                                        "id": str(identifiant_visible),
                                        "numero": numero_visible,
                                    }
                                    break
                    except Exception:
                        pass
            afficher_menu = bool(choix_serie_inline and numero_visible is not None)
            etiquettes = ([] if afficher_menu else
                          ([f"Série {numero_visible}"] if numero_visible else []))
            etiquettes.extend([titre_chapitre_ouvert, etiquette_niveau])
            if categorie_ouverte:
                etiquettes.append(categorie_ouverte)
            genre_ouvert = _mc_genre_serie(exercices_ouverts)
            if genre_ouvert:
                etiquettes.append(genre_ouvert)
            if not (genre_ouvert or "").startswith("🎯"):
                etiquettes.append(_pluriel(len(exercices_ouverts), "exercice"))
            etiquettes_html = "".join(
                f"<span>{escape(etiquette)}</span>" for etiquette in etiquettes
            )
            if afficher_menu:
                # Streamlit n'autorise pas de widget interactif dans st.html.
                # Reconstruire le même bandeau avec un conteneur natif, et
                # placer le sélecteur exactement à la place de la pastille Série.
                with st.container(key="mc_exos_serie_entete_interactif"):
                    st.html('<strong class="mc-exos-serie-entete-titre">'
                            'Série affichée</strong>')
                    with st.container(
                        horizontal=True,
                        wrap=True,
                        vertical_alignment="center",
                        horizontal_alignment="left",
                        gap="small",
                        key="mc_exos_serie_entete_ligne",
                    ):
                        choix_ids = choix_serie_inline["options"]
                        # Recalcul indispensable : le fragment est relancé sans
                        # réexécuter le reste de la page (arguments initiaux figés).
                        choix_actuel = str(st.session_state.get(
                            choix_serie_inline["cle_active"],
                            choix_serie_inline["id_actuel"],
                        ))
                        if choix_actuel not in choix_ids:
                            choix_actuel = choix_serie_inline["id_actuel"]
                        st.selectbox(
                            "Passer à une autre série du même niveau",
                            options=choix_ids,
                            index=choix_ids.index(choix_actuel),
                            format_func=lambda id_: choix_serie_inline["libelles"].get(
                                str(id_), str(id_)
                            ),
                            key=choix_serie_inline["cle"],
                            on_change=choix_serie_inline["changer"],
                            args=(choix_serie_inline["cle"],),
                            label_visibility="collapsed",
                            width=133,
                        )
                        st.html(
                            f'<div class="mc-exos-serie-meta-items">'
                            f'{etiquettes_html}</div>'
                        )
                # Aucun st.rerun(scope="app") ici : le changement du widget
                # relance automatiquement ce fragment à l'emplacement initial.
            else:
                st.html(
                    '<section class="mc-exos-serie-meta" aria-label="Série affichée">'
                    '<strong>Série affichée</strong>'
                    f'<div class="mc-exos-serie-meta-items">{etiquettes_html}</div>'
                    '</section>'
                )
            for numero, exercice in enumerate(st.session_state.exercices_actuels, start=1):
                with st.container(border=True, key=f"mc_exercice_famille_{numero}"):
                    if _mc_defi.est_defi(exercice):
                        st.subheader(f"🎯 Défi niveau {exercice.get('mathicap_niveau')}")
                        st.caption("Réponds à toutes les questions avant de cliquer sur "
                                   "«\u00a0Vérifier mes réponses\u00a0» : une case vide compte "
                                   "comme une erreur, et tu n'as qu'un essai par jour.")
                    else:
                        st.subheader(f"Exercice {numero}")
                    calculs_en_ligne = _mc_calculs_en_ligne(exercice)
                    est_distributivite = calculs_en_ligne is not None

                    if est_distributivite:
                        consigne_calculs, lignes_calcul = calculs_en_ligne
                        st.write(consigne_calculs)
                    plan_en_ligne = _mc_plan_en_ligne(exercice, est_distributivite)
                    if not est_distributivite:
                        with st.container(key=f"mathicap_enonce_{numero}"):
                            if plan_en_ligne:
                                _mc_afficher_entete_en_ligne(plan_en_ligne)
                            else:
                                st.write(_mc_typographie(exercice["enonce"]))

    
                    if exercice.get("reponse_attendue") is not None:  
                        col_texte, col_saisie = st.columns(
                            [1.4, 1],
                            gap="small",
                            vertical_alignment="top",
                            wrap=False
                        )

                        with col_texte:
                            st.write("Ta réponse :")

                        with col_saisie:
                            reponse_eleve = st.number_input(
                                "Ta réponse :",
                                label_visibility="collapsed",
                                value=None,
                                step=0.01 if isinstance(
                                    exercice.get("reponse_attendue"), float
                                ) else 1,
                                key=f"reponse_{st.session_state.get('serie_version', 0)}_{numero}",
                                on_change=enregistrer_reponse_auto,
                                args=(numero,)
                            )    
                        cle_bilan_simple = (
                            f"bilan_simple_{st.session_state.get('serie_version', 0)}_{numero}"
                        )
                        if st.button("Vérifier ma réponse", key=f"verifier_{numero}"):
                            if reponse_eleve is None:
                                st.warning("Saisis d'abord ta réponse.")
                            else:
                                if not _mc_diag_enregistrer(
                                    numero, "verification", exercice,
                                    {"valeur": reponse_eleve},
                                ):
                                    st.error("Diagnostic indisponible : vérification reportée.")
                                    st.stop()
                                correcte = reponse_eleve == exercice["reponse_attendue"]
                                bilan_simple = {"bonnes": int(correcte), "total": 1}
                                st.session_state[cle_bilan_simple] = bilan_simple
                                code = st.session_state.get("code_actuel")
                                if code and st.session_state.get("eleve_id"):
                                    try:
                                        confirme = sauvegarder_reponse(code, numero, {
                                            "type": "simple",
                                            "valeur": reponse_eleve,
                                            "bilan": bilan_simple,
                                        })
                                        if not confirme:
                                            st.error("Le résultat n'a pas pu être enregistré.")
                                    except Exception:
                                        st.error("Le résultat n'a pas pu être enregistré.")
                                _mc_afficher_bilan_uniforme(bilan_simple)
                        elif isinstance(st.session_state.get(cle_bilan_simple), dict):
                            _mc_afficher_bilan_uniforme(st.session_state[cle_bilan_simple])
                    elif exercice.get("champs_reponse"):        
                        champs = exercice["champs_reponse"]
                        division_euclidienne = (
                            len(champs) == 2
                            and all(c["type"] == "nombre" for c in champs)
                            and {
                                c["libelle"].strip().lower()
                                for c in champs
                            } == {"quotient", "reste"}
                        )

                        if division_euclidienne:
                            colonnes_division = st.columns(
                                [1.0, 1.0],
                                gap="small",
                                wrap=False
                            )

                        comptes_questions = {}
                        for element in champs:
                            numero_question = str(element.get("question", ""))
                            comptes_questions[numero_question] = comptes_questions.get(numero_question, 0) + 1
                        questions_groupees = {
                            q for q, n in comptes_questions.items() if n > 1 and q
                        }
                        colonnes_jumelles = {}
                        for index, champ, etape in _mc_sequence_champs(champs, plan_en_ligne):
                            if etape is not None:
                                _mc_afficher_etape_en_ligne(etape, f"origine_{numero}")
                                continue
                            numero_question = str(champ.get("question", ""))
                            if not est_distributivite and not division_euclidienne and numero_question in questions_groupees:
                                if not plan_en_ligne and (
                                    index == 0 or str(champs[index - 1].get("question", "")) != numero_question
                                ):
                                    st.markdown(
                                        f'<div class="mc-sous-question-titre">Question {escape(numero_question)}</div>',
                                        unsafe_allow_html=True,
                                    )
                                etiquette = str(champ["libelle"])
                            else:
                                etiquette = f"Question {champ['question']} — {champ['libelle']}"
                            cle = (
                                f"banque_{st.session_state.get('serie_version', 0)}"
                                f"_{numero}_{champ['id']}"
                            )
                    
                            if champ["type"] == "nombre":
                                if est_distributivite and champ.get("jumelle"):
                                    # Division euclidienne : quotient et reste côte
                                    # à côte, sur la ligne de leur calcul.
                                    if champ["jumelle"] not in colonnes_jumelles:
                                        col_calcul, col_q, col_r = st.columns(
                                            [1.2, 0.6, 0.6], gap="small",
                                            vertical_alignment="top", wrap=False
                                        )
                                        with col_calcul:
                                            st.write(_mc_ligne_calcul(lignes_calcul, champ, index))
                                        colonnes_jumelles[champ["jumelle"]] = [col_q, col_r]
                                    with colonnes_jumelles[champ["jumelle"]].pop(0):
                                        st.text_input(
                                            etiquette,
                                            label_visibility="collapsed",
                                            placeholder=str(champ["libelle"]).split(" ")[0],
                                            key=cle,
                                            on_change=enregistrer_reponses_banque_auto,
                                            args=(numero, champ["id"])
                                        )
                                    _mc_note_jumelles(champs, champ, colonnes_jumelles)
                                elif champ.get("jumelle"):
                                    _mc_case_jumelle_probleme(
                                        champs, champ, cle, colonnes_jumelles,
                                        enregistrer_reponses_banque_auto, (numero, champ["id"]),
                                    )
                                elif est_distributivite:
                                    col_calcul, col_reponse = st.columns(
                                        [1.4, 1],
                                        gap="small",
                                        vertical_alignment="top",
                                        wrap=False
                                    )

                                    with col_calcul:
                                        st.write(_mc_ligne_calcul(lignes_calcul, champ, index))

                                    with col_reponse:
                                        st.text_input(
                                            etiquette,
                                            label_visibility="collapsed",
                                            placeholder="Réponse",
                                            key=cle,
                                            on_change=enregistrer_reponses_banque_auto,
                                            args=(numero, champ["id"])
                                        )

                                elif division_euclidienne:

                                    with colonnes_division[index]:
                                        st.text_input(
                                            champ["libelle"],
                                            placeholder="Réponse",
                                            key=cle,
                                            on_change=enregistrer_reponses_banque_auto,
                                            args=(numero, champ["id"])
                                        )
                                else:
                                    _mc_reponse_courte_sur_ligne(
                                        etiquette, cle, f"origine_{numero}_{index}",
                                        enregistrer_reponses_banque_auto, (numero, champ["id"]),
                                        seule=bool(plan_en_ligne) and numero_question not in questions_groupees,
                                    )

                            elif champ["type"] == "choix":
                                _mc_reponse_courte_sur_ligne(
                                    etiquette, cle, f"origine_{numero}_{index}",
                                    enregistrer_reponses_banque_auto, (numero, champ["id"]),
                                    type_champ="choix", options=champ["options"],
                                    seule=bool(plan_en_ligne) and numero_question not in questions_groupees,
                                )

                            elif champ["type"] == "texte_libre":
                                with st.container(
                                    key=f"mathicap_reponse_texte_{numero}_{index}"
                                ):
                                    st.text_area(
                                        etiquette,
                                        height=90,
                                        key=cle,
                                        placeholder="Réponse rédigée · non notée automatiquement",
                                        on_change=enregistrer_reponses_banque_auto,
                                        args=(numero, champ["id"])
                                    )

                        with st.container(key=f"mc_original_controle_{numero}"):
                            version_banque = st.session_state.get('serie_version', 0)
                            cle_bilan = f"bilan_banque_{version_banque}_{numero}"
                            cle_visible = f"mc_original_resultats_visibles_{version_banque}_{numero}"
                            if cle_visible not in st.session_state:
                                st.session_state[cle_visible] = isinstance(
                                    st.session_state.get(cle_bilan), dict
                                )
                            clic_verifier = st.button(
                                "Vérifier mes réponses",
                                key=f"verifier_banque_{version_banque}_{numero}"
                            )
                            masquer_resultats = bool(
                                clic_verifier and st.session_state[cle_visible]
                                and isinstance(st.session_state.get(cle_bilan), dict)
                            )
                            if masquer_resultats:
                                st.session_state[cle_visible] = False
                            verification_effectuee = clic_verifier and not masquer_resultats
                            if verification_effectuee:
                                # Saisie illisible : ni score, ni sauvegarde du bilan,
                                # ni premier résultat du diagnostic. L'élève corrige.
                                invalides = saisies_invalides(exercice["champs_reponse"], {
                                    champ["id"]: st.session_state.get(
                                        f"banque_{version_banque}_{numero}_{champ['id']}", ""
                                    )
                                    for champ in exercice["champs_reponse"]
                                    if isinstance(champ, dict) and champ.get("id")
                                })
                                if invalides:
                                    verification_effectuee = False
                                    st.session_state[cle_visible] = False
                                    _mc_afficher_saisies_invalides(invalides)
                            if verification_effectuee:
                                saisies_premier_clic = {
                                    champ["id"]: st.session_state.get(
                                        f"banque_{version_banque}_{numero}_{champ['id']}", ""
                                    )
                                    for champ in exercice["champs_reponse"]
                                    if isinstance(champ, dict) and champ.get("id")
                                }
                                # Garantir d'abord la sauvegarde des réponses dans
                                # series_exercices, AVANT le diagnostic immuable.
                                # Sinon l'historique compte une vérification dont les
                                # réponses peuvent rester absentes de « Mes séries ».
                                code_verification = st.session_state.get("code_actuel")
                                if not code_verification or not st.session_state.get("eleve_id"):
                                    st.error("Série non sauvegardée : vérification reportée.")
                                    st.stop()
                                try:
                                    saisies_confirmees = sauvegarder_reponse(
                                        code_verification,
                                        numero,
                                        {"type": "banque", "champs": saisies_premier_clic},
                                    )
                                except Exception:
                                    saisies_confirmees = False
                                if not saisies_confirmees:
                                    st.error(
                                        "Les réponses n'ont pas été confirmées dans Mes séries. "
                                        "La vérification est reportée pour éviter un bilan incohérent. "
                                        "Vérifie ta connexion, puis rouvre la série."
                                    )
                                    st.stop()
                                if not _mc_diag_enregistrer(
                                    numero, "verification", exercice,
                                    {"type": "banque", "champs": saisies_premier_clic},
                                ):
                                    st.error("Diagnostic indisponible : vérification reportée.")
                                    st.stop()
                                _mc_noter_premieres_reponses(
                                    numero, exercice, saisies_premier_clic)
                                st.session_state[cle_visible] = True
                                # Règle commune (mathicap_saisie) : identique aux
                                # exercices similaires et au diagnostic.
                                # Score par question : deux cases jumelles
                                # (quotient, reste) comptent pour une seule.
                                bilan_questions = bilan_champs(
                                    exercice["champs_reponse"], saisies_premier_clic
                                ) or {"bonnes": 0, "total": 0}
                                bonnes_reponses = bilan_questions["bonnes"]
                                total_reponses = bilan_questions["total"]
                                # Une ligne par question (cases jumelles regroupées).
                                for libelle, statut, precision in _mc_retours_par_question(
                                    exercice["champs_reponse"], saisies_premier_clic
                                ):
                                    _mc_afficher_retour_question(libelle, statut, precision)
                                code = st.session_state.get("code_actuel")
    
                                if code and st.session_state.get("eleve_id"):
                                    reponses_banque = {}
    
                                    for champ in exercice["champs_reponse"]:
                                        cle = (
                                            f"banque_{st.session_state.get('serie_version', 0)}"
                                            f"_{numero}_{champ['id']}"
                                        )
                                        reponses_banque[champ["id"]] = st.session_state.get(cle, "")
    
                                    bilan_verifie = {
                                        "bonnes": bonnes_reponses,
                                        "total": total_reponses,
                                    }
                                    try:
                                        confirme = sauvegarder_reponse(
                                            code,
                                            numero,
                                            {
                                                "type": "banque",
                                                "champs": reponses_banque,
                                                "bilan": bilan_verifie,
                                            }
                                        )
                                        if confirme:
                                            st.session_state[
                                                f"bilan_banque_{st.session_state.get('serie_version', 0)}_{numero}"
                                            ] = bilan_verifie
                                        else:
                                            # Les réponses restent sauvegardées par la première
                                            # écriture, mais le score détaillé est à synchroniser.
                                            st.error(
                                                "Réponses sauvegardées, mais résultat non confirmé "
                                                "dans Mes séries. Rouvre cette série avant de continuer."
                                            )
                                    except Exception:
                                        st.error(
                                            "Réponses sauvegardées, mais résultat non confirmé "
                                            "dans Mes séries. Rouvre cette série avant de continuer."
                                        )
                            cle_bilan = (
                                f"bilan_banque_{st.session_state.get('serie_version', 0)}"
                                f"_{numero}"
                            )
    
                            bilan = st.session_state.get(cle_bilan)
                            if verification_effectuee:
                                # Résultat visible même en cas d'échec de sauvegarde.
                                bilan = {"bonnes": bonnes_reponses, "total": total_reponses}

                            if (st.session_state.get(cle_visible, False)
                                    and isinstance(bilan, dict)):
                                if not verification_effectuee:
                                    # Après un rerun, retrouver les détails depuis les
                                    # champs saisis, sans recalculer ni modifier le score.
                                    reponses_visibles = {
                                        "type": "banque",
                                        "champs": {
                                            champ["id"]: st.session_state.get(
                                                f"banque_{version_banque}_{numero}_{champ['id']}", ""
                                            )
                                            for champ in exercice["champs_reponse"]
                                            if isinstance(champ, dict) and champ.get("id")
                                        },
                                    }
                                    for libelle, statut, precision in _mc_sim_statuts_par_question(
                                        exercice, reponses_visibles
                                    ):
                                        _mc_afficher_retour_question(libelle, statut, precision)
                                _mc_afficher_bilan_uniforme(
                                    bilan,
                                    reponse_redigee=any(
                                        isinstance(c, dict) and c.get("type") == "texte_libre"
                                        for c in exercice["champs_reponse"]
                                    ),
                                )
                            # Test d'Amor du 24/12 : résultat du Défi et bouton
                            # d'entraînement visibles même si les retours de la
                            # vérification sont repliés.
                            if _mc_defi.est_defi(exercice):
                                _mc_afficher_resultat_defi(numero, exercice)
                            if exercice.get(_mc_defi.MARQUEUR_ENTRAINEMENT):
                                _mc_afficher_fin_entrainement_defi(numero)
                    else:
                        with st.container(key=f"mathicap_reponse_texte_libre_{numero}"):
                            st.text_area(
                                "Ta réponse :",
                                placeholder="Écris ici tes réponses aux questions de l'exercice.",
                                height=150,
                                key=f"reponse_texte_{st.session_state.get('serie_version', 0)}_{numero}",
                                on_change=enregistrer_reponse_texte_auto,
                                args=(numero,),
                            )
                        if st.button(
                            "Enregistrer ma réponse",
                            key=f"enregistrer_texte_{st.session_state.get('serie_version', 0)}_{numero}",
                        ):
                            code = st.session_state.get("code_actuel")
                            cle_texte = f"reponse_texte_{st.session_state.get('serie_version', 0)}_{numero}"
                            if code and st.session_state.get("eleve_id"):
                                try:
                                    if sauvegarder_reponse(code, numero, st.session_state.get(cle_texte, "")):
                                        st.toast("Réponse enregistrée.", icon="✅", duration=3)
                                    else:
                                        st.error("Impossible d'enregistrer cette réponse.")
                                except Exception:
                                    st.error("Impossible d'enregistrer cette réponse.")
                            else:
                                st.warning("Connecte-toi pour sauvegarder ta réponse.")

                    # Défi (choix 3a) : correction seulement après vérification.
                    defi_non_verifie = _mc_defi.est_defi(exercice) and not isinstance(
                        st.session_state.get(
                            f"bilan_banque_{st.session_state.get('serie_version', 0)}_{numero}"),
                        dict)
                    if defi_non_verifie:
                        st.caption("Défi : la correction s'affichera après "
                                   "« Vérifier mes réponses ».")
                    if not defi_non_verifie and _mc_correction_deployable(f"origine_{numero}"):
                        texte_correction = exercice["correction"]
                        # Rendre explicites le quotient et le reste, y compris
                        # pour les séries créées avant cette mise à jour.
                        champs_division = exercice.get("champs_reponse") or []
                        if (
                            exercice.get("enonce", "").startswith(
                                "Effectue la division euclidienne de "
                            )
                            and {champ.get("id") for champ in champs_division}
                            == {"quotient", "reste"}
                        ):
                            donnees_division = {
                                champ["id"]: champ.get("attendu")
                                for champ in champs_division
                            }
                            match_division = re.search(
                                r"division euclidienne de (\d+) par (\d+)",
                                exercice.get("enonce", ""),
                                flags=re.IGNORECASE,
                            )
                            if (
                                match_division
                                and all(
                                    donnees_division.get(cle) is not None
                                    for cle in ("quotient", "reste")
                                )
                            ):
                                dividende, diviseur = map(int, match_division.groups())
                                quotient = int(donnees_division["quotient"])
                                reste = int(donnees_division["reste"])
                                texte_correction = _mathicap_correction_division_euclidienne(
                                    dividende, diviseur, quotient, reste
                                )
                        with st.container(key=f"mc_correction_texte_origine_{numero}"):
                            st.markdown(texte_correction.replace("\n", "  \n"))

                    # Variantes indépendantes : 2a, 2b…, conservées dans la même
                    # série Supabase sans gonfler les scores ni la pagination.
                    _mc_sim_bloc(numero, exercice)

_mc_clic.noter_page_affichee()
if page_mathicap == "Exercices":
    _mathicap_afficher_serie_et_reponses()
elif (page_mathicap == "Mes séries"
      and _mc_emplacement_serie_inline is not None
      and _mc_fiche_serie_inline is not None):
    fiche_courante = _mc_fiche_serie_inline
    serie_courante = fiche_courante["serie"]
    if (str(st.session_state.get("serie_id_actuel")) != str(serie_courante["id"])
            or not st.session_state.get("exercices_actuels")
            or _mc_champs_a_restaurer_au_retour()):
        # Réhydratation après F5 ou nettoyage des widgets : relire la série
        # sélectionnée sans déplacer le conteneur dans la carte d'origine.
        _mc_ouvrir_serie_depliee(fiche_courante, conserver_emplacement=True)
    if (st.session_state.get("exercices_actuels")
            and str(st.session_state.get("serie_id_actuel")) == str(serie_courante["id"])):
        with _mc_emplacement_serie_inline.container():
            _mathicap_afficher_serie_et_reponses(
                choix_serie_inline=_mc_choix_serie_inline,
            )
            def _mc_replier_depuis_le_bas(id_carte):
                _mc_fermer_serie_depliee()
                demander_retour_carte(id_carte)

            st.button(
                "↑ Replier la série et retrouver la liste",
                key=f"_mc_replier_bas_{serie_courante['id']}",
                on_click=_mc_replier_depuis_le_bas,
                args=(_mc_carte_hote_inline or serie_courante["id"],),
            )

