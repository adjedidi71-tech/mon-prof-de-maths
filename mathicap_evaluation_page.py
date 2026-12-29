"""Page « Évaluations » : minuteur, réponses, résultat et correction.

Règles : voir mathicap_evaluation.py. L'heure de fin est celle du serveur :
actualiser ou quitter la page n'arrête pas le temps. Chaque réponse est
enregistrée dès que l'élève quitte la case.
"""

from datetime import datetime, timezone
from html import escape
from zoneinfo import ZoneInfo

import streamlit as st

import banque_n1_n6 as banque
import mathicap_chapitres as chapitres
import mathicap_choix_chapitre as choix_chapitre
import mathicap_evaluation as ev
from mathicap_clic import noter_page_affichee, relancer_si_clic_perdu
from mathicap_qcm_resultats import _client_prive, _compte_valide
from mathicap_saisie import INVALIDE, JUSTE, MANQUANT, analyser_saisie, message_saisie_invalide

TABLE = "series_exercices"
_COLONNES = "id, exercices, reponses, created_at"
_EN_COURS = "_mc_evaluation_en_cours"
_OUVERTE = "_mc_evaluation_ouverte"
_CONFIRMER = "_mc_evaluation_confirmer"
_ERREUR = "_mc_evaluation_erreur"
_CASES = "_mc_evaluation_cases"
_SIGNALER = "_mc_evaluation_signaler"
_VISITE = "_mc_evaluation_visite"
_SUPPRIMER = "_mc_evaluation_a_supprimer"
_MESSAGE_RESEAU = "Enregistrement impossible pour le moment. Vérifie ta connexion, puis réessaie."

_CSS = """<style>
.mc-eval {max-width:850px;color:#163a70}
.mc-eval-tete {background:linear-gradient(115deg,#e3f0ff,#fff1d8);border-radius:20px;padding:20px 22px;margin:4px 0 12px}
.mc-eval-tete h2 {margin:0 0 8px;font-size:clamp(1.3rem,3.6vw,1.8rem);color:#163a70;padding:0}
.mc-eval-tete ul {margin:0;padding-left:20px;line-height:1.75}
.mc-eval-partie {font-weight:800;font-size:1.15rem;color:#163a70;margin:16px 0 2px}
.mc-eval-enonce {font-size:1.05rem;line-height:1.55;color:#1c2f4d}
.mc-eval-contexte {background:#eef5ff;border-radius:14px;padding:12px 16px;margin-bottom:10px;line-height:1.55;color:#1c2f4d}
.mc-eval-note {display:flex;flex-wrap:wrap;gap:8px 22px;align-items:baseline;background:#163a70;color:#fff;border-radius:20px;padding:18px 22px;margin:4px 0 14px}
.mc-eval-note strong {font-size:clamp(2.2rem,7vw,3.2rem);line-height:1;font-weight:850}
.mc-eval-ligne {display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 14px;padding:8px 0;border-bottom:1px solid #dfe8f5}
.mc-eval-ligne b {white-space:nowrap}
.mc-eval-jauge {grid-column:1/-1;height:8px;border-radius:9px;background:#e2ebf6;overflow:hidden}
.mc-eval-jauge i {display:block;height:100%;background:#0f7d57}
.mc-eval-corr {border-left:5px solid #0f7d57;background:#f2fbf6;border-radius:12px;padding:10px 14px;margin:8px 0;line-height:1.55;color:#1c2f4d;overflow-wrap:anywhere}
.mc-eval-corr.faux {border-color:#c2571a;background:#fff6ef}
.mc-eval-corr .q {font-weight:700}
.mc-eval-tableau {width:100%;max-width:620px;border-collapse:collapse;color:#1c2f4d}
.mc-eval-tableau th,.mc-eval-tableau td {text-align:left;padding:8px 10px;border-bottom:1px solid #dfe8f5}
[class*="st-key-mc_eval_question_"] {max-width:850px;background:#fff;border:1px solid #d5e3f5;border-radius:16px;padding:14px 16px}
[class*="st-key-mc_eval_question_"] [data-testid="stTextInput"],
[class*="st-key-mc_eval_question_"] [data-testid="stSelectbox"] {max-width:300px}
.mc-eval-manque {color:#b42318;font-weight:700;margin-top:6px}
[class*="st-key-mc_eval_supprimer_"] button,.st-key-mc_eval_supprimer_oui button {color:#b42318!important}
[data-testid="stLayoutWrapper"]:has(> .st-key-mc_eval_minuteur) {position:sticky;top:3.75rem;z-index:50}
</style>"""

_MINUTEUR_CSS = """
.t{display:flex;align-items:center;gap:12px;max-width:850px;box-sizing:border-box;background:#163a70;color:#fff;border-radius:14px;padding:9px 16px;font-family:inherit;box-shadow:0 4px 14px #163a7033}
.t b{font-size:22px;font-weight:800;font-variant-numeric:tabular-nums;min-width:62px}
.t span{flex:1;height:9px;border-radius:9px;background:#ffffff40;overflow:hidden}
.t i{display:block;height:100%;background:#8ed0ff}
.t.bientot{background:#a34510}.t.bientot i{background:#ffd9a8}
"""

_MINUTEUR_JS = r"""
export default function(component) {
  const { data, parentElement, setTriggerValue } = component;
  const boite = parentElement.querySelector('.t');
  // L'heure de fin vient du serveur ; l'horloge de l'appareil n'intervient pas.
  const fin = performance.now() + data.restant * 1000;
  let rendu = false;
  const battre = () => {
    const s = Math.max(0, Math.ceil((fin - performance.now()) / 1000));
    boite.querySelector('b').textContent =
      String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
    boite.querySelector('i').style.width = 100 * s / data.duree + '%';
    boite.classList.toggle('bientot', s <= 300);
    if (s > 0 || rendu) return;
    rendu = true;
    // Quitter la case en cours de saisie envoie sa valeur avant la remise.
    if (document.activeElement) document.activeElement.blur();
    setTimeout(() => setTriggerValue('termine', data.id), data.restant > 0 ? 1200 : 5000);
  };
  clearInterval(boite.horloge);
  battre();
  boite.horloge = setInterval(battre, 500);
  return () => clearInterval(boite.horloge);
}
"""

_MINUTEUR = st.components.v2.component(
    "mathicap_minuteur_v1", css=_MINUTEUR_CSS, js=_MINUTEUR_JS,
    html='<div class="t" role="timer" aria-label="Temps restant"><b></b><span><i></i></span></div>')


# --- Supabase ---------------------------------------------------------------
def _acces():
    """(client, élève) après vérification de la session côté serveur."""
    client = _client_prive()
    return client, _compte_valide(client)


def _lire(client, eleve, identifiant):
    lignes = (client.table(TABLE).select(_COLONNES).eq("eleve_id", eleve)
              .eq("id", identifiant).limit(1).execute().data or [])
    return lignes[0] if lignes and ev.est_evaluation(lignes[0].get("reponses")) else None


def _ecrire(client, eleve, ligne, reponses):
    """Une évaluation rendue n'est plus jamais modifiée."""
    return bool(client.table(TABLE).update({"reponses": reponses})
                .eq("id", ligne["id"]).eq("eleve_id", eleve)
                .is_(ev.NON_RENDUE, "null").select("id").execute().data)


def _rendre(client, eleve, ligne):
    """Note et fige l'évaluation ; relit la ligne si elle l'était déjà."""
    reponses = dict(ligne["reponses"])
    reponses[ev.RENDUE] = ev.bilan(ligne["exercices"], reponses)
    if _ecrire(client, eleve, ligne, reponses):
        return {**ligne, "reponses": reponses}
    return _lire(client, eleve, ligne["id"])


def _effacer(client, eleve, ligne):
    client.table(TABLE).delete().eq("id", ligne["id"]).eq("eleve_id", eleve).execute()


def charger_evaluations(limite=20):
    """(évaluations, erreur), la plus récente en premier, avec les traces des
    évaluations supprimées aujourd'hui (voir `_visibles`). Une évaluation dont
    le temps est écoulé est rendue ici avec les réponses déjà enregistrées."""
    try:
        client, eleve = _acces()
        if not eleve:
            return None, "Connecte-toi pour retrouver tes évaluations."
        lignes = (client.table(TABLE).select(_COLONNES).eq("eleve_id", eleve)
                  .not_.is_(ev.SANS_EVALUATION, "null")
                  .order("created_at", desc=True).limit(limite).execute().data or [])
        sortie = []
        for ligne in lignes:
            if (not ev.est_rendue(ligne["reponses"])
                    and ev.secondes_restantes(ligne["reponses"]) <= -ev.MARGE_SECONDES):
                ligne = _rendre(client, eleve, ligne) or ligne
            if ev.est_supprimee(ligne["reponses"]) and not ev.est_du_jour(ligne["reponses"]):
                _effacer(client, eleve, ligne)  # La trace n'est plus utile.
                continue
            sortie.append(ligne)
        return sortie, None
    except Exception:
        return None, "Impossible de lire tes évaluations pour le moment."


def _visibles(evaluations):
    return [e for e in evaluations
            if ev.est_rendue(e["reponses"]) and not ev.est_supprimee(e["reponses"])]


def _supprimer(ids):
    """Efface des évaluations rendues ; jamais celle en cours."""
    try:
        client, eleve = _acces()
        if not eleve:
            raise RuntimeError("session expirée")
        for identifiant in ids:
            ligne = _lire(client, eleve, identifiant)
            if not ligne or not ev.est_rendue(ligne["reponses"]):
                continue
            if ev.est_du_jour(ligne["reponses"]):
                (client.table(TABLE)
                 .update({"exercices": [], "reponses": ev.trace_supprimee(ligne["reponses"])})
                 .eq("id", identifiant).eq("eleve_id", eleve).execute())
            else:
                _effacer(client, eleve, ligne)
        st.session_state.pop(_OUVERTE, None)
    except Exception:
        st.session_state[_ERREUR] = "Suppression impossible pour le moment. Réessaie."


def _application_de_test():
    """L'application de test d'Amor est sans limite, pour essayer plusieurs
    évaluations le même jour (demande du 28/12). Celle des élèves la garde."""
    return chapitres.application_de_test(st.context.url)


def _essai_disponible(liste_reponses, chapitre):
    return _application_de_test() or ev.essai_disponible(liste_reponses, chapitre=chapitre)


def _commencer(chapitre):
    try:
        client, eleve = _acces()
        if not eleve:
            st.session_state[_ERREUR] = "Connecte-toi pour passer une évaluation."
            return
        passees = [l["reponses"] for l in (
            client.table(TABLE).select("reponses").eq("eleve_id", eleve)
            .not_.is_(ev.SANS_EVALUATION, "null")
            .order("created_at", desc=True).limit(20).execute().data or [])]
        # Déjà commencée (double clic, autre onglet) ou essai du jour utilisé :
        # la page affiche la bonne suite.
        if not all(map(ev.est_rendue, passees)) or not _essai_disponible(passees, chapitre):
            return
        anciennes = (client.table(TABLE).select("exercices").eq("eleve_id", eleve)
                     .order("created_at", desc=True).limit(150).execute().data or [])
        vues = {q for ligne in anciennes for ex in (ligne.get("exercices") or [])
                for q in banque.questions_de(ex)}
        exercices = ev.composer(vues, chapitre)
        if not exercices:
            raise RuntimeError("tirage impossible")
        ligne = (client.table(TABLE).insert({
            "eleve_id": eleve, "code_reprise": ev.nouveau_code(), "exercices": exercices,
            "reponses": ev.nouvelles_reponses(chapitre=chapitre), "progression": 0,
        }).execute().data or [None])[0]
        if not ligne:
            raise RuntimeError("création non confirmée")
        st.session_state[_EN_COURS] = ligne
        st.session_state.pop(_OUVERTE, None)
        st.session_state.pop(_CONFIRMER, None)
    except Exception:
        st.session_state[_ERREUR] = _MESSAGE_RESEAU


def rattraper_reponses():
    """Enregistre les cases affichées qui diffèrent de la dernière copie lue.

    Streamlit peut interrompre un rappel quand une autre case change ou quand
    l'élève ouvre une autre page. On compare donc toutes les cases, à chaque
    passage, au lieu de compter sur le seul rappel de la case modifiée.
    """
    ligne = st.session_state.get(_EN_COURS)
    if not ligne:
        return
    ecarts = {}
    for exercice, champ_id, cle in st.session_state.get(_CASES) or ():
        # Une case absente n'est pas une réponse effacée.
        if cle in st.session_state:
            valeur = str(st.session_state[cle] or "").strip()[:200]
            if valeur != ev.saisies_de(ligne["reponses"], exercice).get(champ_id, ""):
                ecarts.setdefault(exercice, {})[champ_id] = valeur
    if not ecarts:
        return
    try:
        client, eleve = _acces()
        actuelle = _lire(client, eleve, ligne["id"]) if eleve else None
        if not actuelle:
            raise RuntimeError("évaluation introuvable")
        reponses = actuelle["reponses"]
        if (not ev.est_rendue(reponses)
                and ev.secondes_restantes(reponses) > -ev.MARGE_SECONDES):
            reponses = {**reponses, **{
                exercice: {**ev.saisies_de(reponses, exercice), **valeurs}
                for exercice, valeurs in ecarts.items()}}
            if not _ecrire(client, eleve, ligne, reponses):
                raise RuntimeError("écriture refusée")
        st.session_state[_EN_COURS] = {**ligne, "reponses": reponses}
    except Exception:
        st.session_state[_ERREUR] = (
            "Ta dernière réponse n'est pas enregistrée. Vérifie ta connexion, "
            "puis écris-la de nouveau.")


def _enregistrer():
    """Rappel d'une case."""
    st.session_state.pop(_CONFIRMER, None)
    rattraper_reponses()


def _terminer():
    rattraper_reponses()
    ligne = st.session_state.get(_EN_COURS)
    st.session_state.pop(_CONFIRMER, None)
    if not ligne:
        return
    try:
        client, eleve = _acces()
        actuelle = _lire(client, eleve, ligne["id"]) if eleve else None
        if actuelle and not ev.est_rendue(actuelle["reponses"]):
            actuelle = _rendre(client, eleve, actuelle)
        if not actuelle or not ev.est_rendue(actuelle["reponses"]):
            raise RuntimeError("remise non confirmée")
        st.session_state.pop(_EN_COURS, None)
        st.session_state[_OUVERTE] = actuelle
    except Exception:
        st.session_state[_ERREUR] = _MESSAGE_RESEAU


# --- Affichage --------------------------------------------------------------
def _date_fr(ligne):
    debut = datetime.fromisoformat(ligne["reponses"][ev.MARQUEUR]["debut"])
    return debut.astimezone(ZoneInfo("Europe/Paris")).strftime("%d/%m/%Y à %H:%M")


def _afficher_erreur():
    message = st.session_state.pop(_ERREUR, None)
    if message:
        st.error(message, width=850)


def _cle(ligne, question, champ):
    # Une clé neuve à chaque passage sur la page. Avec la même clé, le navigateur
    # renvoyait des cases vides au deuxième retour, et elles étaient enregistrées.
    return f"mc_eval_{ligne['id']}_{st.session_state[_VISITE]}_{question['exercice']}_{champ['id']}"


def _case(ligne, question, champ, signaler_oubli):
    cle = _cle(ligne, question, champ)
    if cle not in st.session_state:
        st.session_state[cle] = ev.saisies_de(
            ligne["reponses"], question["exercice"]).get(champ["id"], "") or (
            None if champ.get("type") == "choix" else "")
    unite = str(champ.get("unite") or "")
    if champ.get("type") == "choix":
        st.selectbox(
            champ.get("libelle") or f"Réponse {question['numero']}", champ["options"],
            index=None, key=cle, placeholder="Choisir...", on_change=_enregistrer,
            label_visibility="visible" if champ.get("jumelle") else "collapsed")
        if signaler_oubli and not st.session_state.get(cle):
            st.html(f'<style>.st-key-{cle} [role="group"]'
                    "{border:2px solid #d92d20!important}</style>")
        return
    st.text_input(
        champ["libelle"] if champ.get("jumelle") else f"Réponse {question['numero']}",
        key=cle, placeholder=f"Ta réponse, en {unite}" if unite else "Ta réponse",
        label_visibility="visible" if champ.get("jumelle") else "collapsed",
        autocomplete="off", on_change=_enregistrer)
    statut, _, motif = analyser_saisie(st.session_state.get(cle), unite)
    if statut == "invalide" or (
            signaler_oubli and not str(st.session_state.get(cle) or "").strip()):
        st.html(f'<style>.st-key-{cle} [data-testid="stTextInputRootElement"]'
                "{border:2px solid #d92d20!important}</style>")
    if statut == "invalide":
        st.caption("✏️ " + message_saisie_invalide(champ, motif))


@st.fragment
def _passer():
    rattraper_reponses()
    relancer_si_clic_perdu()
    ligne = st.session_state.get(_EN_COURS)
    if not ligne:
        st.rerun()
    reponses = ligne["reponses"]
    with st.container(key="mc_eval_minuteur"):
        _MINUTEUR(key=f"mc_eval_horloge_{ligne['id']}", on_termine_change=_terminer, data={
            "id": str(ligne["id"]), "duree": ev.DUREE_MINUTES * 60,
            "restant": max(0, ev.secondes_restantes(reponses))})
    _afficher_erreur()
    vides, illisibles = ev.questions_a_signaler(ligne["exercices"], reponses)
    # Une réponse illisible se voit tout de suite, un oubli au moment de rendre.
    # Seule la case concernée est entourée (demande d'Amor du 28/12).
    signaler_oublis = st.session_state.get(_SIGNALER) == ligne["id"]
    titre = None
    probleme = 0
    for question in ev.questions(ligne["exercices"]):
        if question["contexte"]:
            probleme += 1
        partie = (f"Problème {probleme}" if question["partie"] == ev.PROBLEMES
                  else "Calculs")
        if partie != titre:
            titre = partie
            st.html(f'<div class="mc-eval-partie">{partie}</div>')
        with st.container(key=f"mc_eval_question_{question['numero']}"):
            contexte = "<br>".join(map(escape, question["contexte"]))
            st.html((f'<div class="mc-eval-contexte">{contexte}</div>' if contexte else "")
                    + f'<div class="mc-eval-enonce"><b>{question["numero"]}.</b> '
                    + escape(question["enonce"]) + "</div>")
            if len(question["champs"]) == 1:
                _case(ligne, question, question["champs"][0], signaler_oublis)
            else:
                for colonne, champ in zip(st.columns(len(question["champs"]), gap="small"),
                                          question["champs"]):
                    with colonne:
                        _case(ligne, question, champ, signaler_oublis)
            if signaler_oublis and question["numero"] in vides:
                st.html('<div class="mc-eval-manque">⚠️ Il manque une réponse ici.</div>')

    if not st.session_state.get(_CONFIRMER):
        if st.button("Rendre mon évaluation", key="mc_eval_principal_rendre", type="primary"):
            st.session_state[_CONFIRMER] = True
            st.session_state[_SIGNALER] = ligne["id"]
            st.rerun(scope="fragment")
        return
    restes = [f"**{un if len(numeros) == 1 else plusieurs} :** {', '.join(map(str, numeros))}"
              for un, plusieurs, numeros in (
                  ("Question sans réponse complète", "Questions sans réponse complète", vides),
                  ("Réponse illisible", "Réponses illisibles", illisibles)) if numeros]
    if restes:
        st.error("\n\n".join(restes + ["Ces cases sont entourées en rouge. "
                                       "Si tu rends maintenant, elles comptent zéro."]), width=850)
    st.warning("Après avoir rendu, tu ne pourras plus modifier tes réponses.", width=850)
    if st.button("Oui, je rends mon évaluation", key="mc_eval_principal_oui", type="primary"):
        _terminer()
        st.rerun()
    if st.button("Continuer", key="mc_eval_second_continuer"):
        st.session_state.pop(_CONFIRMER, None)
        st.rerun(scope="fragment")


def _en_lignes(texte):
    return "<br>".join(escape(l.strip()) for l in texte.split("\n") if l.strip())


def _reponse_eleve(question, saisies):
    morceaux = []
    for champ in question["champs"]:
        valeur = str(saisies.get(champ["id"]) or "").strip()
        nom = f"{champ['libelle']} : " if champ.get("jumelle") else ""
        morceaux.append(escape(nom + (valeur or "pas de réponse")))
    return " ; ".join(morceaux)


def _resultat(ligne, aller_vers):
    from mathicap_cours_qcm import COURSE_LABELS, _ouvrir_notion

    rendu = ligne["reponses"][ev.RENDUE]
    cours = chapitres.CHAPITRES[ev.chapitre_de(ligne["reponses"])].cours
    st.html(f'<div class="mc-eval mc-eval-note"><strong>{rendu["note"]} / {rendu["total"]}</strong>'
            f'<span>Évaluation du {_date_fr(ligne)}<br>'
            f'Temps utilisé : {ev.duree_fr(rendu["secondes"])}</span></div>')
    st.markdown("#### Mon résultat par notion")
    lignes = []
    for partie, bonnes, total in rendu["par_partie"]:
        nom = COURSE_LABELS.get(cours.get(partie), partie)
        lignes.append(f'<div class="mc-eval-ligne"><span>{escape(nom)}</span><b>{bonnes} / {total}</b>'
                      f'<div class="mc-eval-jauge"><i style="width:{100 * bonnes / total:.0f}%"></i></div></div>')
    st.html('<div class="mc-eval">' + "".join(lignes) + "</div>")

    a_revoir = [cours[p] for p, bonnes, total in rendu["par_partie"]
                if bonnes < total and p in cours]
    if a_revoir:
        def ouvrir_cours(notion):
            _ouvrir_notion(notion)
            aller_vers("Cours")

        st.markdown("#### À revoir")
        for notion in a_revoir:
            st.button(f"📖 Cours : {COURSE_LABELS[notion]}", key=f"mc_eval_second_cours_{notion}",
                      on_click=ouvrir_cours, args=(notion,))
        st.button("📄 Ouvrir la fiche de révision", key="mc_eval_second_fiche",
                  on_click=aller_vers, args=("Fiches de révision",))
    if rendu["note"] == rendu["total"]:
        st.success("Bravo, tout est juste !", width=850)

    st.markdown("#### Correction")
    for question, statut in ev.corriger(ligne["exercices"], ligne["reponses"]):
        contexte = "<br>".join(map(escape, question["contexte"]))
        saisies = ev.saisies_de(ligne["reponses"], question["exercice"])
        repondu = any(str(saisies.get(c["id"]) or "").strip() for c in question["champs"])
        etat = {JUSTE: "✓ Juste", MANQUANT: "○ Réponse incomplète" if repondu else "○ Pas de réponse",
                INVALIDE: "✗ Réponse illisible"}.get(statut, "✗ Faux")
        st.html(
            (f'<div class="mc-eval mc-eval-contexte">{contexte}</div>' if contexte else "")
            + f'<div class="mc-eval mc-eval-corr{"" if statut is JUSTE else " faux"}">'
            f'<div class="q">{question["numero"]}. {escape(question["enonce"])}</div>'
            f"<div><b>{etat}</b>"
            + (f" · Ta réponse : {_reponse_eleve(question, saisies)}" if repondu else "")
            + f'</div><div>Correction : {_en_lignes(question["correction"])}</div></div>')


def _tableau(rendues):
    plusieurs = len(choix_chapitre.proposes("evaluation")) > 1
    return ('<table class="mc-eval-tableau"><thead><tr>'
            + ("<th>Chapitre</th>" if plusieurs else "") + '<th>Date</th><th>Note</th><th>Temps</th>'
            '</tr></thead><tbody>' + "".join(
                '<tr>' + (f'<td>{escape(ev.chapitre_de(l["reponses"]))}</td>' if plusieurs else '')
                + f'<td>{_date_fr(l)}</td><td><b>{r["note"]} / {r["total"]}</b></td>'
                f'<td>{ev.duree_fr(r["secondes"])}</td></tr>'
                for l in rendues for r in [l["reponses"][ev.RENDUE]]) + "</tbody></table>")


def _ouvrir(ligne):
    st.session_state[_OUVERTE] = ligne


def _demander_suppression(ids):
    st.session_state[_SUPPRIMER] = ids


def _annuler_suppression():
    st.session_state.pop(_SUPPRIMER, None)


@st.dialog("Supprimer", on_dismiss=_annuler_suppression)
def _confirmer_suppression(ids):
    st.warning("Cette évaluation, sa note et sa correction seront définitivement supprimées."
               if len(ids) == 1 else
               f"Ces {len(ids)} évaluations, leurs notes et leurs corrections seront "
               "définitivement supprimées.")
    if not _application_de_test():
        st.caption("Supprimer ne donne pas de nouvel essai aujourd'hui.")
    if st.button("Oui, supprimer définitivement", key="mc_eval_supprimer_oui"):
        _annuler_suppression()
        _supprimer(ids)
        st.rerun()
    if st.button("Annuler", key="mc_eval_annuler"):
        _annuler_suppression()
        st.rerun()


def _titre(chapitre):
    fiche = chapitres.CHAPITRES[chapitre]
    return f"Évaluation du chapitre {fiche.numero} : {fiche.titre}"


def afficher_evaluations(aller_vers):
    """Page « Évaluations »."""
    st.html(_CSS)
    noms = choix_chapitre.proposes("evaluation")
    titre = st.empty()
    titre.subheader(_titre(choix_chapitre.dernier(noms)))
    if not st.session_state.get("eleve_id"):
        st.info("Connecte-toi pour passer l'évaluation : ta note doit être enregistrée.", width=850)
        return
    evaluations, erreur = charger_evaluations()
    if erreur:
        st.error(erreur, width=850)
        return
    en_cours = next((e for e in evaluations if not ev.est_rendue(e["reponses"])), None)
    if en_cours:
        titre.subheader(_titre(ev.chapitre_de(en_cours["reponses"])))
        st.session_state[_EN_COURS] = en_cours
        st.session_state[_VISITE] = st.session_state.get(_VISITE, 0) + 1
        st.session_state.pop(_OUVERTE, None)
        st.session_state[_CASES] = [
            (question["exercice"], champ["id"], _cle(en_cours, question, champ))
            for question in ev.questions(en_cours["exercices"]) for champ in question["champs"]]
        noter_page_affichee()
        _passer()
        return
    st.session_state.pop(_EN_COURS, None)
    _afficher_erreur()

    rendues = _visibles(evaluations)
    ouverte = st.session_state.get(_OUVERTE)
    if ouverte and any(e["id"] == ouverte["id"] for e in rendues):
        st.button("← Mes évaluations", key="mc_eval_retour",
                  on_click=st.session_state.pop, args=(_OUVERTE, None))
        titre.subheader(_titre(ev.chapitre_de(ouverte["reponses"])))
        _resultat(ouverte, aller_vers)
        return

    chapitre = choix_chapitre.choisir(noms, "mc_eval_chapitre")
    titre.subheader(_titre(chapitre))
    faites = [e for e in rendues if ev.chapitre_de(e["reponses"]) == chapitre]

    st.html(f'''<div class="mc-eval mc-eval-tete"><h2>{ev.DUREE_MINUTES} minutes, {ev.NB_QUESTIONS} questions</h2><ul>
        <li>12 calculs, puis 2 problèmes. Une question juste vaut 1 point.</li>
        <li>Réponds dans l'ordre que tu veux. Tu peux changer tes réponses jusqu'à la fin.</li>
        <li>Le temps continue même si tu quittes la page.</li>
        <li>La correction s'affiche quand tu as rendu ton évaluation.</li>
        <li>Tu peux passer une évaluation par jour{" et par chapitre" if len(noms) > 1 else ""}.</li></ul></div>''')
    if _application_de_test():
        st.info("Application de test : évaluations sans limite. "
                "Dans l'application des élèves : une par jour.", width=850)
    if _essai_disponible([e["reponses"] for e in evaluations], chapitre):
        st.caption("Prépare une feuille et un crayon, puis commence quand tu es prêt.")
        st.button("Refaire une évaluation" if faites else "Commencer l'évaluation",
                  key="mc_eval_principal_commencer", type="primary",
                  on_click=_commencer, args=(chapitre,))
    else:
        st.info("Tu as déjà passé ton évaluation d'aujourd'hui. Revois les notions ratées, "
                "puis reviens demain pour une nouvelle évaluation.", width=850)
    # La liste suit le chapitre choisi.
    rendues = faites
    if rendues:
        st.markdown("#### Mes évaluations")
        for e in rendues:
            r = e["reponses"][ev.RENDUE]
            with st.container(horizontal=True, vertical_alignment="center", gap="small",
                              key=f"mc_eval_rang_{e['id']}"):
                st.button(f"{_date_fr(e)} · {r['note']} / {r['total']} · Voir la correction",
                          key=f"mc_eval_second_ouvrir_{e['id']}", on_click=_ouvrir, args=(e,))
                st.button("Supprimer", key=f"mc_eval_supprimer_{e['id']}",
                          on_click=_demander_suppression, args=([e["id"]],))
        if len(rendues) > 1:
            st.button("Tout supprimer", key="mc_eval_supprimer_toutes",
                      on_click=_demander_suppression, args=([e["id"] for e in rendues],))
        a_supprimer = [i for i in st.session_state.get(_SUPPRIMER) or []
                       if any(e["id"] == i for e in rendues)]
        if a_supprimer:
            _confirmer_suppression(a_supprimer)


def afficher_evaluations_profil():
    """« Ma progression » : tableau séparé, sans effet sur le conseil de niveau."""
    st.html(_CSS + '<div class="mc-profile-qcm-heading">Mes évaluations</div>')
    evaluations, erreur = charger_evaluations()
    if erreur:
        st.caption(erreur)
        return
    rendues = _visibles(evaluations)
    if rendues:
        st.html(_tableau(rendues))
        st.caption("Ces notes ne changent pas ton conseil de niveau.")
    else:
        st.caption("Aucune évaluation terminée pour le moment.")
